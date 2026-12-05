"""Bounded WZDx asserted fields and observation candidates; never executable changes."""

import hashlib
import json
import sqlite3
from contextlib import closing
from datetime import UTC
from importlib.resources import files
from pathlib import Path
from typing import Literal

from pydantic import AwareDatetime

from saferev import claim_contract, wzdx_policy
from saferev.capture_binding import CaptureReceipt
from saferev.claim_contract import (
    Checksum,
    ContractModel,
    ScopedClaim,
    SourceDocument,
    SourceField,
    SourceIdentity,
)
from saferev.research_contract import canonical, digest, validate_quotes
from saferev.source_views.admission import AdmittedView, verify_admitted_view
from saferev.source_views.wzdx import (
    WzdxFeatureView,
    feature_sha256,
    project_wzdx_feature,
    transformation_sha256,
)
from saferev.wzdx_policy import (
    WzdxContext,
    WzdxInspection,
    WzdxSource,
    _utc_time,
    decode_wzdx,
    inspect_wzdx,
)

PREDICATES = ("vehicle_impact", "event_status", "scheduled_start", "scheduled_end")
PATH = "/features/0/properties/"


class DomainInput(ContractModel):
    view: WzdxFeatureView
    context: WzdxContext


class DomainSnapshot(ContractModel):
    version: Literal["wzdx-four-predicate-domain-v1"] = "wzdx-four-predicate-domain-v1"
    source_document: SourceDocument
    source_view_sha256: Checksum
    parent_capture_sha256: Checksum
    mapping_sha256: Checksum
    claims: list[ScopedClaim]
    deferred: dict[str, str]
    event_updated: AwareDatetime | None
    issues: list[str]
    inventory_scope: Literal["FOUR_PREDICATES_ONLY"] = "FOUR_PREDICATES_ONLY"
    assertion_applicability: Literal["UNKNOWN"] = "UNKNOWN"
    execution_authorized: Literal[False] = False


class DomainRow(ContractModel):
    predicate: str
    prior: ScopedClaim | None
    current: ScopedClaim | None
    status: Literal["CHANGED_CANDIDATE", "PRESERVED_CANDIDATE", "DEFERRED"]
    reason: str


class DomainComparison(ContractModel):
    version: Literal["wzdx-domain-comparison-v1"] = "wzdx-domain-comparison-v1"
    observations: list[DomainSnapshot]
    policy: WzdxInspection
    ordering: str
    rows: list[DomainRow]
    policy_input_scope: Literal["SELECTED_FEATURE_DERIVATIONS"] = "SELECTED_FEATURE_DERIVATIONS"
    older_context_status: Literal["UNKNOWN"] = "UNKNOWN"
    intermediate_observations: Literal["UNKNOWN"] = "UNKNOWN"
    semantic_status: Literal["NOT_EVALUATED"] = "NOT_EVALUATED"
    execution_authorized: Literal[False] = False
    real_pair_quota_credit: Literal[0] = 0


def _source(value: DomainInput) -> WzdxSource:
    checked = DomainInput.model_validate(value)
    view, context = checked.view, checked.context
    b = view.binding
    if (
        hashlib.sha256(view.data).hexdigest() != view.derived_sha256
        or context.raw_sha256 != view.derived_sha256
        or context.publisher != b.publisher
        or view.transformation_sha256 != transformation_sha256()
    ):
        raise ValueError("Domain source/derived byte or implementation binding differs")
    rebinding = view.binding.model_copy(
        update={"parent_sha256": view.derived_sha256, "feature_index": 0}
    )
    if project_wzdx_feature(view.data, rebinding).data != view.data:
        raise ValueError("View context is not the pinned minimal projection")
    envelope = json.loads(view.data)
    if len(envelope.get("features", [])) != 1:
        raise ValueError("Only the single selected feature may enter domain mapping")
    feature = envelope["features"][0]
    if feature_sha256(feature) != b.feature_sha256 or feature.get("id") != b.event_id:
        raise ValueError("Domain feature differs from bound original selection")
    return WzdxSource(data=view.data, context=context)


def extract_domain(value: DomainInput) -> DomainSnapshot:
    value = DomainInput.model_validate(value)
    source = _source(value)
    policy = decode_wzdx(source)
    feature = policy.features[0] if policy.features else None
    issues = [*policy.issues, *policy.context_gaps, *(feature.issues if feature else [])]
    envelope = json.loads(value.view.data)
    raw = envelope["features"][0]
    properties, core = raw["properties"], raw["properties"]["core_details"]
    b = value.view.binding
    entity = "wzdx-event:" + digest(
        [
            b.publisher,
            value.context.stream_id,
            value.context.endpoint,
            b.source_organization,
            b.data_source_id,
            b.event_id,
        ]
    )
    identity = SourceIdentity(
        family="WZDX",
        provider_id=b.publisher,
        message_id=entity,
        version_id=digest([b.parent_sha256, b.feature_sha256]),
        raw_sha256=value.view.derived_sha256,
    )
    # Full selected evidence stays available, alongside exact indexed quote fields.
    texts = {
        "/": canonical(envelope).decode(),
        "/features/0/id": b.event_id,
        "/features/0/geometry": canonical(raw.get("geometry")).decode(),
        PATH + "core_details/road_names": canonical(core.get("road_names")).decode(),
        PATH + "core_details/direction": str(core.get("direction", "")),
    }
    for key in (
        "vehicle_impact",
        "event_status",
        "start_date",
        "end_date",
        "start_date_accuracy",
        "end_date_accuracy",
    ):
        if key in properties:
            texts[PATH + key] = (
                properties[key]
                if isinstance(properties[key], str)
                else canonical(properties[key]).decode()
            )
    document = SourceDocument(
        source=identity,
        fields=[SourceField(field_path=k, field_index=0, text=v) for k, v in texts.items()],
    )
    definitions = json.loads(
        files("saferev").joinpath("specs/wzdx4.0/RoadEventFeature.json").read_bytes()
    )["definitions"]
    direction = core.get("direction")
    if (
        not isinstance(direction, str)
        or direction in {"", "unknown", "unspecified"}
        or not core.get("road_names")
    ):
        issues.append("Declared directional road scope is unknown")
    claims, deferred = [], {}
    scope_quotes = [
        "/features/0/id",
        "/features/0/geometry",
        PATH + "core_details/road_names",
        PATH + "core_details/direction",
    ]
    for predicate in PREDICATES:
        if issues:
            deferred[predicate] = "Source policy/context has unresolved issues"
            continue
        key = {"scheduled_start": "start_date", "scheduled_end": "end_date"}.get(
            predicate, predicate
        )
        raw_value = properties.get(key)
        quote_paths = [*scope_quotes, PATH + key]
        if predicate.startswith("scheduled_"):
            accuracy = properties.get(key + "_accuracy")
            time_issues: list[str] = []
            instant = _utc_time(raw_value, key, time_issues, required=True)
            if instant is None or accuracy not in ("estimated", "verified"):
                deferred[predicate] = "Scheduled instant or accuracy is missing/unsupported"
                continue
            text = canonical(
                {"instant": instant.astimezone(UTC).isoformat(), "accuracy": accuracy}
            ).decode()
            quote_paths.append(PATH + key + "_accuracy")
        else:
            allowed = definitions[
                "VehicleImpact" if predicate == "vehicle_impact" else "EventStatus"
            ]["enum"]
            if not isinstance(raw_value, str) or raw_value not in allowed or raw_value == "unknown":
                deferred[predicate] = (
                    "Field is absent, unknown or unsupported; no inference from other fields"
                )
                continue
            text = raw_value
        claim = ScopedClaim.model_validate(
            {
                "contract_version": "scoped-claim-v1",
                "claim_id": "wzdx-claim:" + digest([entity, predicate]),
                "entity": entity,
                "predicate": predicate,
                "value": text,
                "active": True,
                "geography": {
                    "status": "KNOWN",
                    "identifiers": [
                        {
                            "namespace": "wzdx-exact-geojson",
                            "identifier": digest(raw["geometry"]),
                            "kind": "geography",
                        }
                    ],
                    "description": None,
                    "reason": None,
                },
                "affected_scope": {
                    "status": "KNOWN",
                    "identifiers": [
                        {
                            "namespace": "wzdx-declared-roads",
                            "identifier": digest(core["road_names"]),
                            "kind": "road",
                        },
                        {
                            "namespace": "wzdx-declared-direction",
                            "identifier": core["direction"],
                            "kind": "direction",
                        },
                    ],
                    "reason": None,
                },
                "validity_periods": [
                    {
                        "start": {
                            "status": "UNKNOWN",
                            "instant": None,
                            "reason": "Schedule values do not establish assertion applicability",
                        },
                        "end": {
                            "status": "UNKNOWN",
                            "instant": None,
                            "reason": "No inferred expiration or reopening",
                        },
                    }
                ],
                "source": identity.model_dump(),
                "citations": [
                    {
                        "source": identity.model_dump(),
                        "field_path": path,
                        "field_index": 0,
                        "start": 0,
                        "end": len(texts[path]),
                        "quote": texts[path],
                    }
                    for path in quote_paths
                ],
            }
        )
        validate_quotes(claim, [document])
        claims.append(claim)
    return DomainSnapshot(
        source_document=document,
        source_view_sha256=value.view.derived_sha256,
        parent_capture_sha256=b.parent_sha256,
        mapping_sha256=digest(
            {
                "mapping": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                "policy": hashlib.sha256(Path(wzdx_policy.__file__).read_bytes()).hexdigest(),
                "claim_contract": hashlib.sha256(
                    Path(claim_contract.__file__).read_bytes()
                ).hexdigest(),
                "schema": hashlib.sha256(
                    files("saferev").joinpath("specs/wzdx4.0/RoadEventFeature.json").read_bytes()
                ).hexdigest(),
            }
        ),
        claims=claims,
        deferred=deferred,
        event_updated=feature.event_update if feature else None,
        issues=issues,
    )


def compare_domain_views(first: DomainInput, second: DomainInput) -> DomainComparison:
    inputs = [DomainInput.model_validate(first), DomainInput.model_validate(second)]
    tie = (
        any(i.context.retrieved_at is None for i in inputs)
        or inputs[0].context.retrieved_at == inputs[1].context.retrieved_at
    )
    if not tie:
        inputs.sort(
            key=lambda i: i.context.retrieved_at.timestamp() if i.context.retrieved_at else 0
        )
    sources = [_source(i) for i in inputs]
    policy = inspect_wzdx(sources)
    snapshots = [extract_domain(i) for i in inputs]
    disposition = (
        policy.candidates[0].disposition
        if len(policy.candidates) == 1
        else "NO_UNIQUE_POLICY_RELATIONSHIP"
    )
    blocked = None
    if tie:
        blocked = "Capture observation order is missing or tied"
    elif disposition not in {"CHANGED_OBSERVATION", "REPEAT", "CLOCK_ONLY_OBSERVATION"}:
        blocked = "Policy relationship is unresolved: " + disposition
    elif policy.candidates[0].issues:
        blocked = "Policy candidate retains unresolved context/gap issues"
    prior = {c.predicate: c for c in snapshots[0].claims}
    current = {c.predicate: c for c in snapshots[1].claims}
    rows = []
    for predicate in PREDICATES:
        a, b = prior.get(predicate), current.get(predicate)
        reason = (
            blocked or snapshots[0].deferred.get(predicate) or snapshots[1].deferred.get(predicate)
        )
        if reason is None and (
            a is None
            or b is None
            or a.entity != b.entity
            or a.geography != b.geography
            or a.affected_scope != b.affected_scope
        ):
            reason = "Identity, geometry, direction or road-scope correspondence is not established"
        rows.append(
            DomainRow(
                predicate=predicate,
                prior=a,
                current=b,
                status="DEFERRED"
                if reason
                else "PRESERVED_CANDIDATE"
                if a is not None and b is not None and a.value == b.value
                else "CHANGED_CANDIDATE",
                reason=reason
                or "Bound field values compared; semantic judgment/applicability remain unresolved",
            )
        )
    return DomainComparison(
        observations=snapshots,
        policy=policy,
        ordering="DEFERRED" if blocked else disposition,
        rows=rows,
    )


def input_from_admitted(admitted: AdmittedView) -> DomainInput:
    admitted = AdmittedView.model_validate(admitted)
    view = verify_admitted_view(admitted)
    path = Path(admitted.proof.capture_store) / "captures.sqlite"
    if path.is_symlink() or path.stat().st_size > 128_000_000:
        raise ValueError("Capture receipt database path or size invalid")
    with closing(sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        db.row_factory = sqlite3.Row
        row = db.execute(
            "SELECT * FROM attempts WHERE id=?", (admitted.proof.capture_id,)
        ).fetchone()
    if row is None or digest(dict(row)) != admitted.proof.capture_receipt_sha256:
        raise ValueError("Original capture receipt changed after feature admission")
    receipt = CaptureReceipt.model_validate_json(json.dumps(dict(row)))
    # Receipt-bound through derivation custody, not a new full-feed capture.
    return DomainInput(
        view=view,
        context=WzdxContext(
            publisher=view.binding.publisher,
            stream_id=receipt.stream,
            endpoint=receipt.endpoint,
            raw_path="derived-view:" + view.derived_sha256,
            raw_sha256=view.derived_sha256,
            capture_id=receipt.id,
            retrieved_at=receipt.finished,
            receipt_bound=True,
            truncated=False,
            response_status=receipt.http_status,
        ),
    )
