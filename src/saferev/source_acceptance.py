"""Recomputed receipt-bound source-policy decisions; membership remains separate.

No caller-supplied successful report, edited node, label, prediction or preferred
split can establish acceptance. This module never commits registry readiness.
"""

import hashlib
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from saferev.cap_carrier import inspect_cap_carrier
from saferev.cap_policy import CapSource
from saferev.cap_validation import validate_cap_fields
from saferev.capture_binding import bind_capture
from saferev.capture_worker import CaptureConfig
from saferev.fresh_intake import StructuralIntake, inspect_fresh_capture
from saferev.group_registry import GroupRegistry
from saferev.gtfs_policy import GtfsContext, GtfsSource, StaticScope, decode_gtfs
from saferev.ipaws_context import check_ipaws_context
from saferev.source_schema import validate_cap_schema, validate_wzdx_schema
from saferev.static_acceptance import FilePin, assess_static_context
from saferev.wzdx_policy import WzdxContext, WzdxSource


class RecordAcceptance(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    record_id: str
    source_checks_passed: bool = False
    exclusions: list[str] = Field(default_factory=list)
    context_gaps: list[str] = Field(default_factory=list)
    membership_status: Literal["REQUIRE_COMPLETE_COHORT_SCREENING"] = (
        "REQUIRE_COMPLETE_COHORT_SCREENING"
    )
    benchmark_eligibility: Literal["NOT_ASSESSED"] = "NOT_ASSESSED"

    @model_validator(mode="after")
    def no_pass_with_gaps(self) -> "RecordAcceptance":
        if self.source_checks_passed and (self.exclusions or self.context_gaps):
            raise ValueError("Source acceptance cannot conceal exclusions/context gaps")
        return self


class SourceAcceptance(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    intake: StructuralIntake
    records: list[RecordAcceptance]
    proof_paths_hashes: dict[str, str]
    static_scope: StaticScope | None = None
    automatic_assignment: Literal[False] = False
    eligible_real_pairs: Literal[0] = 0


def assess_capture_policy(
    store: Path,
    attempt_id: str,
    *,
    expected_config_sha256: str,
    registry: GroupRegistry,
    actor: str,
    session: str,
    static_context_card: FilePin | None = None,
) -> SourceAcceptance:
    """Rebind/read source data only after the structural access boundary logs it.

    Context compatibility or syntax alone is insufficient for acceptance. Each
    source record retains exclusions and requires later complete-cohort membership
    screening. A commit must recheck pinned bytes/state; this report grants no access.
    """
    intake = inspect_fresh_capture(
        store,
        attempt_id,
        expected_config_sha256=expected_config_sha256,
        registry=registry,
        actor=actor,
        session=session,
    )
    decisions = {
        n.version.record_id: RecordAcceptance(
            record_id=n.version.record_id, exclusions=["SOURCE_POLICY_NOT_ASSESSED"]
        )
        for n in intake.nodes
    }
    answer = SourceAcceptance(
        intake=intake,
        records=list(decisions.values()),
        proof_paths_hashes=intake.material_hashes.copy(),
    )
    if intake.status != "BOUND_STRUCTURAL_ONLY":
        return answer
    binding = bind_capture(store, attempt_id, expected_config_sha256=expected_config_sha256)
    if (
        binding.retained_receipt != intake.retained_receipt
        or not binding.capture_usable
        or binding.receipt is None
        or binding.body is None
    ):
        raise ValueError("Capture changed between metadata and policy binding")
    receipt = binding.receipt
    data = (store / "config.json").read_bytes()
    if hashlib.sha256(data).hexdigest() != expected_config_sha256:
        raise ValueError("Configuration changed before source policy assessment")
    config = CaptureConfig.model_validate_json(data)
    feed = next(f for f in config.feeds if f.stream_id == receipt.stream)
    by_path = {
        n.version.raw_path.rsplit("#", 1)[-1]: decisions[n.version.record_id] for n in intake.nodes
    }
    by_path["/RAW_MATERIAL"].exclusions = ["RAW_CONTAINER_NOT_A_SOURCE_VERSION"]
    if receipt.family == "NWS":
        for path, decision in by_path.items():
            if path != "/RAW_MATERIAL":
                decision.exclusions = ["CAP_BODY_RECEIPTS_REQUIRED"]
    elif receipt.family == "IPAWS":
        carrier = inspect_cap_carrier(
            store, attempt_id, expected_config_sha256=expected_config_sha256
        )
        if carrier.binding != binding:
            raise ValueError("Capture changed before CAP policy assessment")
        for embedded in carrier.embedded_caps:
            found_decision = by_path.get(embedded.field_path)
            if found_decision is None or embedded.cap is None or embedded.cap.record is None:
                continue
            decision = found_decision
            source = CapSource(data=embedded.derived_bytes, context=embedded.cap.context)
            schema = validate_cap_schema(source)
            fields = validate_cap_fields(source)
            profile = check_ipaws_context(source)
            record = embedded.cap.record
            problems = [] if schema.status == "VALID_SYNTAX" else ["CAP_SCHEMA_NOT_VALID"]
            problems.extend(
                f"{i.path}: {i.reason}"
                for i in fields.issues
                if i.reason != "FOREIGN_NAMESPACE_NOT_VALIDATED"
            )
            problems.extend(f"{i.path}: {i.reason}" for i in profile.issues)
            if not fields.declared_ipaws:
                problems.append("DECLARED_IPAWS_PROFILE_MISSING")
            if record.status != "Actual" or record.scope != "Public":
                problems.append("SOURCE_NOT_ACTUAL_PUBLIC")
            if (
                record.sent.utc is None
                or receipt.finished is None
                or record.sent.utc > receipt.finished
            ):
                problems.append("SOURCE_CLOCK_INVALID")
            decision.exclusions = sorted(set([*problems, *embedded.cap.failures]))
            decision.context_gaps = sorted(set([*fields.policy_gaps, *profile.unresolved]))
    elif receipt.family == "GTFS_RT":
        scope = None
        context_issues = ["STATIC_CONTEXT_UNKNOWN"]
        if static_context_card is not None:
            pin = FilePin.model_validate(static_context_card.model_dump())
            context = assess_static_context(
                Path(pin.path),
                expected_card_sha256=pin.sha256,
                store=store,
                attempt_id=attempt_id,
                expected_config_sha256=expected_config_sha256,
                registry=registry,
                actor=actor,
                session=session,
            )
            answer.proof_paths_hashes.update(context.material_hashes)
            context_issues = context.issues
            scope = context.scope
            if context.status != "COMPATIBLE_EXPLICIT_VERSION" and not context_issues:
                context_issues = ["STATIC_CONTEXT_ACCEPTANCE_BLOCKED"]
            if context.material_hashes.get(str(receipt.raw_path)) != receipt.sha256:
                raise ValueError("Static context assessment does not bind the same realtime body")
        snapshot = decode_gtfs(
            GtfsSource(
                data=binding.body,
                context=GtfsContext(
                    publisher=feed.publisher,
                    stream_id=receipt.stream,
                    endpoint=receipt.endpoint,
                    raw_path=str(receipt.raw_path),
                    raw_sha256=receipt.sha256 or "",
                    capture_id=receipt.id,
                    retrieved_at=receipt.finished,
                    receipt_bound=True,
                    truncated=bool(receipt.truncated),
                    response_status=receipt.http_status,
                    static=scope,
                ),
            )
        )
        answer.static_scope = scope
        for entity in snapshot.entities:
            decision = by_path[entity.path]
            decision.exclusions = sorted(set([*snapshot.issues, *entity.issues]))
            if entity.alert is None:
                decision.exclusions.append("NOT_AN_ALERT_VERSION")
            if (
                snapshot.source_timestamp is None
                or receipt.finished is None
                or snapshot.source_timestamp > receipt.finished
            ):
                decision.exclusions.append("SOURCE_CLOCK_INVALID")
            decision.context_gaps = sorted(set([*context_issues, *snapshot.context_gaps]))
    else:
        source_road = WzdxSource(
            data=binding.body,
            context=WzdxContext(
                publisher=feed.publisher,
                stream_id=receipt.stream,
                endpoint=receipt.endpoint,
                raw_path=str(receipt.raw_path),
                raw_sha256=receipt.sha256 or "",
                capture_id=receipt.id,
                retrieved_at=receipt.finished,
                receipt_bound=True,
                truncated=bool(receipt.truncated),
                response_status=receipt.http_status,
            ),
        )
        schema = validate_wzdx_schema(source_road)
        road = schema.wzdx
        if road is not None:
            for feature in road.features:
                decision = by_path[feature.path]
                problems = [] if schema.status == "VALID_SYNTAX" else ["WZDX_SCHEMA_NOT_VALID"]
                decision.exclusions = sorted(set([*problems, *road.issues, *feature.issues]))
                decision.context_gaps = list(road.context_gaps)
                raw = feature.raw_feature
                if isinstance(raw, dict):
                    properties = raw.get("properties")
                    core = properties.get("core_details") if isinstance(properties, dict) else None
                    if isinstance(core, dict) and (
                        core.get("relationship") or core.get("related_road_events")
                    ):
                        decision.context_gaps.append("RELATED_EVENT_MEMBERSHIP_UNRESOLVED")
    for decision in decisions.values():
        decision.source_checks_passed = not decision.exclusions and not decision.context_gaps
    return SourceAcceptance.model_validate(answer.model_dump())
