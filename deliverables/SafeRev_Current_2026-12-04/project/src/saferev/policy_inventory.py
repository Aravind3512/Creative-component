"""Cross-source local-pair policy gate; no quota, split, label or claim execution.

Provenance assertions in low-level source models must come from receipt binding in
real intake. This inventory never promotes fixtures/legacy records to fresh data.
"""

from collections.abc import Mapping, Sequence
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from saferev.cap_policy import CapInspection, CapSource, inspect_cap
from saferev.cap_validation import CapFieldValidation, validate_cap_fields
from saferev.gtfs_policy import GtfsInspection, GtfsSource, inspect_gtfs
from saferev.ipaws_context import IpawsContextCheck, IpawsUseContext, check_ipaws_context
from saferev.source_schema import SchemaResult, validate_cap_schema, validate_wzdx_schema
from saferev.wzdx_policy import WzdxInspection, WzdxSource, inspect_wzdx


class PairPolicy(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    family: Literal["NWS", "IPAWS", "GTFS_RT", "WZDX"]
    parent: str
    child: str
    relationship: str
    policy_eligible_local_pair: bool = False
    issues: list[str] = Field(default_factory=list)
    semantic_context_gaps: list[str] = Field(default_factory=list)
    semantic_status: Literal["NOT_ASSESSED"] = "NOT_ASSESSED"
    benchmark_eligibility: Literal["NOT_ASSESSED"] = "NOT_ASSESSED"


class PolicyInventory(BaseModel):
    model_config = ConfigDict(extra="forbid")
    cap: CapInspection
    gtfs: GtfsInspection
    wzdx: WzdxInspection
    cap_fields: list[CapFieldValidation]
    syntax_checks: list[SchemaResult]
    ipaws_checks: list[IpawsContextCheck]
    pairs: list[PairPolicy]
    execution_enabled: Literal[False] = False
    fresh_reserved_groups: Literal[0] = 0
    quota_counts: Literal["REQUIRE_SEPARATE_REAL_CAPTURE_EXPOSURE_LEDGER"] = (
        "REQUIRE_SEPARATE_REAL_CAPTURE_EXPOSURE_LEDGER"
    )


def build_policy_inventory(
    *,
    cap_sources: Sequence[CapSource] = (),
    gtfs_sources: Sequence[GtfsSource] = (),
    wzdx_sources: Sequence[WzdxSource] = (),
    ipaws_use_contexts: Mapping[str, IpawsUseContext] | None = None,
) -> PolicyInventory:
    if (
        sum(len(s.data) for s in cap_sources)
        + sum(len(s.data) for s in gtfs_sources)
        + sum(len(s.data) for s in wzdx_sources)
    ) > 50_000_000:
        raise ValueError("Combined source inventory exceeds 50 MB")
    # Every public decoder/checker revalidates copies from original bytes. No edited
    # parsed outputs are accepted as eligibility evidence.
    cap = inspect_cap(cap_sources)
    gtfs = inspect_gtfs(gtfs_sources)
    wzdx = inspect_wzdx(wzdx_sources)
    fields = [validate_cap_fields(s) for s in cap_sources]
    cap_syntax = [validate_cap_schema(s) for s in cap_sources]
    road_syntax = [validate_wzdx_schema(s) for s in wzdx_sources]
    profile_checks = []
    for source, field_validation in zip(cap_sources, fields, strict=True):
        record = field_validation.decoded.record
        if record is not None and field_validation.declared_ipaws:
            context = (
                None if ipaws_use_contexts is None else ipaws_use_contexts.get(record.version_key)
            )
            profile_checks.append(check_ipaws_context(source, context))
    profiles_by_cap = {
        r.fields.decoded.record.version_key: r
        for r in profile_checks
        if r.fields.decoded.record is not None
    }
    by_cap = {r.decoded.record.version_key: r for r in fields if r.decoded.record is not None}
    syntax_by_cap = {
        r.cap.record.version_key: r
        for r in cap_syntax
        if r.cap is not None and r.cap.record is not None
    }
    pairs: list[PairPolicy] = []
    for candidate in cap.candidates:
        child = by_cap[candidate.child_version]
        record = child.decoded.record
        assert record is not None
        issues = [i for i in candidate.issues if i != "IPAWS_PROFILE_VALIDATION_NOT_IMPLEMENTED"]
        semantic_gaps: list[str] = []
        if not candidate.source_order_eligible:
            issues.append(candidate.disposition)
        if not candidate.capture_metadata_complete:
            issues.append("CAPTURE_PROVENANCE_INCOMPLETE")
        if candidate.lifecycle_only:
            issues.append("LIFECYCLE_ONLY_SEPARATE_TASK_INVENTORY")
        for key in (candidate.parent_version, candidate.child_version):
            validation = by_cap.get(key) if key is not None else None
            syntax = syntax_by_cap.get(key) if key is not None else None
            if validation is None or syntax is None or syntax.status != "VALID_SYNTAX":
                issues.append("ENDPOINT_SCHEMA_OR_BODY_UNAVAILABLE")
                continue
            endpoint = validation.decoded.record
            assert endpoint is not None
            semantic_gaps.extend(validation.policy_gaps)
            profile = profiles_by_cap.get(key) if key is not None else None
            if profile is not None:
                semantic_gaps.extend(profile.unresolved)
                issues.extend(f"CONDITIONAL_IPAWS: {i.path}: {i.reason}" for i in profile.issues)
            if not endpoint.infos:
                issues.append("ENDPOINT_BODY_UNAVAILABLE_FOR_REVISION_PAIR")
            if endpoint.status != "Actual" or endpoint.scope != "Public":
                issues.append("ENDPOINT_PUBLIC_ACTUAL_CONTEXT_UNSUPPORTED")
            if endpoint.context.family == "IPAWS" and not validation.declared_ipaws:
                issues.append("DECLARED_IPAWS_PROFILE_MISSING")
            if endpoint.sent.utc is None or (
                endpoint.context.retrieved_at is not None
                and endpoint.sent.utc > endpoint.context.retrieved_at
            ):
                issues.append("ENDPOINT_SOURCE_CLOCK_INVALID")
            for issue in validation.issues:
                # Official XSD intentionally allows the XML-signature wildcard;
                # retain that subset diagnostic without claiming authentication.
                if not (
                    issue.reason == "UNSUPPORTED_ELEMENT_OR_NAMESPACE"
                    and issue.path.startswith("alert/{http://www.w3.org/2000/09/xmldsig#}")
                ):
                    issues.append(f"FIELD_POLICY: {issue.path}: {issue.reason}")
            issues.extend(gap for gap in validation.policy_gaps if "NONCONFORMANT" in gap)
        pairs.append(
            PairPolicy(
                family=record.context.family,
                parent=candidate.parent_version or candidate.reference,
                child=candidate.child_version,
                relationship=candidate.disposition,
                policy_eligible_local_pair=not issues,
                issues=sorted(set(issues)),
                semantic_context_gaps=sorted(set(semantic_gaps)),
            )
        )
    for transit_candidate in gtfs.candidates:
        issues = list(transit_candidate.issues)
        if not transit_candidate.source_order_eligible:
            issues.append(transit_candidate.kind)
        pairs.append(
            PairPolicy(
                family="GTFS_RT",
                parent=transit_candidate.parent_snapshot,
                child=transit_candidate.child_snapshot,
                relationship=transit_candidate.kind,
                policy_eligible_local_pair=not issues,
                issues=issues,
            )
        )
    syntax_by_road = {r.raw_sha256: r for r in road_syntax}
    for road_candidate in wzdx.candidates:
        # An observation gap is disclosed but does not fabricate intermediate
        # versions; an adjacent available local pair can still be inspected.
        issues = [
            i for i in road_candidate.issues if i != "OBSERVATION_GAP_PRESENT_NO_REMOVAL_INFERENCE"
        ]
        if not road_candidate.source_order_eligible:
            issues.append(road_candidate.disposition)
        for key in (road_candidate.parent_snapshot, road_candidate.child_snapshot):
            syntax = syntax_by_road.get(key)
            if syntax is None or syntax.status != "VALID_SYNTAX":
                issues.append("ENDPOINT_SCHEMA_UNAVAILABLE_OR_INVALID")
        pairs.append(
            PairPolicy(
                family="WZDX",
                parent=road_candidate.parent_feature,
                child=road_candidate.child_feature,
                relationship=road_candidate.disposition,
                policy_eligible_local_pair=not issues,
                issues=issues,
            )
        )
    return PolicyInventory(
        cap=cap,
        gtfs=gtfs,
        wzdx=wzdx,
        cap_fields=fields,
        syntax_checks=[*cap_syntax, *road_syntax],
        ipaws_checks=profile_checks,
        pairs=pairs,
    )
