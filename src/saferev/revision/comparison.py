"""Authored scoped-field comparison, never a semantic verdict or execution plan."""

from collections import defaultdict
from typing import Literal

from saferev.claim_contract import ContractModel, ScopedClaim
from saferev.research_contract import (
    ExtractedCatalog,
    ResearchPacket,
    canonical,
    validate_catalog,
    validate_extraction,
)


class ClaimDifference(ContractModel):
    prior: ScopedClaim | None
    current: ScopedClaim | None
    status: Literal["CHANGED", "PRESERVED", "DEFERRED", "NEW_CANDIDATE"]
    changed_fields: list[Literal["value", "active", "validity_periods"]]
    reason: str


class ClaimComparison(ContractModel):
    version: Literal["authored-claim-comparison-v1"] = "authored-claim-comparison-v1"
    packet: ResearchPacket
    current_extraction: ExtractedCatalog
    rows: list[ClaimDifference]
    semantic_status: Literal["NOT_EVALUATED"] = "NOT_EVALUATED"
    execution_authorized: Literal[False] = False
    real_pair_quota_credit: Literal[0] = 0


def _scope_key(claim: ScopedClaim) -> bytes:
    return canonical(
        [
            claim.entity,
            claim.predicate,
            claim.geography.model_dump(mode="json"),
            claim.affected_scope.model_dump(mode="json"),
        ]
    )


def _known(claim: ScopedClaim) -> bool:
    return (
        claim.geography.status == "KNOWN"
        and claim.affected_scope.status != "UNKNOWN"
        and all(
            bound.status != "UNKNOWN"
            for period in claim.validity_periods
            for bound in (period.start, period.end)
        )
    )


def compare_authored_claims(packet: ResearchPacket, current: ExtractedCatalog) -> ClaimComparison:
    """Compare unique exact scoped targets; omission never means retraction."""
    packet = ResearchPacket.model_validate(packet)
    if packet.material_kind != "AUTHORED_FIXTURE":
        raise ValueError("Authored comparison cannot admit real development material")
    current = validate_extraction(ExtractedCatalog.model_validate(current), packet)
    current_claims = validate_catalog(current.claims)
    previous: dict[bytes, list[ScopedClaim]] = defaultdict(list)
    candidates: dict[bytes, list[ScopedClaim]] = defaultdict(list)
    for claim in packet.prior_claims:
        previous[_scope_key(claim)].append(claim)
    for claim in current_claims:
        candidates[_scope_key(claim)].append(claim)

    reason = None
    if not packet.prior_inventory_complete:
        reason = "Prior inventory is incomplete: " + str(packet.inventory_reason)
    elif not current.complete:
        reason = "Current extraction is incomplete: " + current.reason
    elif packet.context.relation == "CANCEL":
        reason = "Cancellation changes lifecycle; no claim retraction or all-clear is inferred"
    elif packet.context.missing_direct_predecessors:
        reason = "Direct predecessor context is missing"
    elif packet.context.older_context_status != "COMPLETE":
        reason = "Older context is unresolved: " + str(packet.context.context_reason)

    rows = []
    prior_ids = {claim.claim_id for claim in packet.prior_claims}
    for old in sorted(packet.prior_claims, key=lambda c: c.claim_id):
        matches = candidates[_scope_key(old)]
        new = matches[0] if len(matches) == 1 else None
        blocked = reason
        if blocked is None and (old.source.family, old.source.provider_id) != (
            packet.context.current_source.family,
            packet.context.current_source.provider_id,
        ):
            blocked = "Cross-namespace target correspondence is not established"
        if blocked is None and old.source not in packet.context.available_direct_predecessors:
            blocked = "Prior claim source is not a supplied direct predecessor"
        if blocked is None and (len(matches) != 1 or len(previous[_scope_key(old)]) != 1):
            blocked = "No unique current target with the same entity, predicate and scope"
        if blocked is None and (not _known(old) or new is None or not _known(new)):
            blocked = "Geography, affected scope or validity is unknown"
        if (
            blocked is None
            and new is not None
            and new.claim_id in prior_ids
            and new.claim_id != old.claim_id
        ):
            blocked = "Candidate ID belongs to a different prior target"
        if blocked is not None:
            rows.append(
                ClaimDifference(
                    prior=old, current=new, status="DEFERRED", changed_fields=[], reason=blocked
                )
            )
            continue
        assert new is not None
        changed: list[Literal["value", "active", "validity_periods"]] = []
        if old.value != new.value:
            changed.append("value")
        if old.active != new.active:
            changed.append("active")
        if old.validity_periods != new.validity_periods:
            changed.append("validity_periods")
        rows.append(
            ClaimDifference(
                prior=old,
                current=new,
                status="CHANGED" if changed else "PRESERVED",
                changed_fields=changed,
                reason="Exact supplied scoped fields compared; semantic support is not assessed",
            )
        )
    for new in sorted(current_claims, key=lambda c: c.claim_id):
        if previous[_scope_key(new)]:
            continue
        blocked = reason
        if blocked is None and (len(candidates[_scope_key(new)]) != 1 or not _known(new)):
            blocked = "New target is ambiguous or its scope/time is unknown"
        if new.claim_id in prior_ids:
            blocked = "Existing claim ID has different scope; correspondence is not established"
        rows.append(
            ClaimDifference(
                prior=None,
                current=new,
                status="DEFERRED" if blocked else "NEW_CANDIDATE",
                changed_fields=[],
                reason=blocked or "No prior scoped match; candidate only, not an authorized ADD",
            )
        )
    return ClaimComparison(packet=packet, current_extraction=current, rows=rows)
