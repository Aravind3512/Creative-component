"""Versioned four-predicate development preparation; no model or replay authority."""

import hashlib
from pathlib import Path
from typing import Literal

from pydantic import Field

from saferev.claim_contract import Checksum, ContractModel, SourceContext
from saferev.research_contract import (
    ExtractedCatalog,
    ResearchPacket,
    canonical,
    digest,
    validate_extraction,
)
from saferev.research_native import compact_sources
from saferev.source_views.admission import AdmittedView
from saferev.source_views.domain import (
    PREDICATES,
    DomainInput,
    compare_domain_views,
    input_from_admitted,
)

MAX_INPUT_CHARACTERS = 20_000


class DomainPacketDraft(ContractModel):
    version: Literal["wzdx-domain-packet-draft-v1"] = "wzdx-domain-packet-draft-v1"
    packet: ResearchPacket
    current_extraction: ExtractedCatalog
    predicate_domain: list[str]
    prior_deferred: dict[str, str]
    current_deferred: dict[str, str]
    source_view_sha256: list[Checksum] = Field(min_length=2, max_length=2)
    parent_capture_sha256: list[Checksum] = Field(min_length=2, max_length=2)
    mapping_sha256: list[Checksum] = Field(min_length=2, max_length=2)
    producer_sha256: Checksum
    compact_annotation_characters: int = Field(ge=0)
    annotation_input_status: Literal["WITHIN_CHARACTER_BOUND", "OVERSIZE_DEFERRED"]
    pair_eligibility: Literal["NOT_ESTABLISHED"] = "NOT_ESTABLISHED"
    model_dispatch_authorized: Literal[False] = False
    execution_authorized: Literal[False] = False


class PreparedDomainPacket(ContractModel):
    version: Literal["wzdx-prepared-development-packet-v1"] = "wzdx-prepared-development-packet-v1"
    admissions: list[AdmittedView] = Field(min_length=2, max_length=2)
    draft: DomainPacketDraft
    binding_sha256: Checksum
    status: Literal["PREPARED_NOT_WORKER_ADMITTED"] = "PREPARED_NOT_WORKER_ADMITTED"
    model_dispatch_authorized: Literal[False] = False
    execution_authorized: Literal[False] = False


def annotation_payload(draft: DomainPacketDraft) -> dict[str, object]:
    """Source and scoped facts only; no mechanical outcome labels or reference answers."""
    draft = DomainPacketDraft.model_validate(draft.model_dump(mode="json"))
    packet = ResearchPacket.model_validate(draft.packet.model_dump(mode="json"))
    extracted = validate_extraction(draft.current_extraction, packet)
    payload: dict[str, object] = {
        "packet": packet.model_dump(mode="json"),
        "current_extraction": extracted.model_dump(mode="json"),
    }
    if len(canonical(compact_sources(payload)).decode()) > MAX_INPUT_CHARACTERS:
        raise ValueError("Domain annotation input exceeds 20000 characters; no truncation")
    return payload


def assemble_domain_draft(first: DomainInput, second: DomainInput) -> DomainPacketDraft:
    """Pure source-only assembly. Actual admitted-view verification is a separate boundary."""
    comparison = compare_domain_views(first, second)
    if comparison.ordering == "DEFERRED":
        raise ValueError("Cannot prepare ordered packet from unresolved source observations")
    if any(
        row.status == "DEFERRED" and row.prior is not None and row.current is not None
        for row in comparison.rows
    ):
        raise ValueError("Unresolved claim correspondence; packet deferred")
    prior, current = comparison.observations
    if prior.source_document.source == current.source_document.source:
        raise ValueError("Distinct source observations required")
    reason = "Only observed four-predicate inventory; missing: " + ", ".join(prior.deferred)
    packet = ResearchPacket(
        material_kind="REGISTERED_DEVELOPMENT",
        context=SourceContext(
            relation="OTHER",
            current_source=current.source_document.source,
            header_only=False,
            declared_predecessors=[],
            available_direct_predecessors=[],
            missing_direct_predecessors=[],
            missing_older_predecessors=[],
            older_context_status="UNKNOWN",
            context_reason="Source-clock observation ordering does not establish direct ancestry",
        ),
        documents=[prior.source_document, current.source_document],
        prior_claims=prior.claims,
        prior_inventory_complete=False,
        inventory_reason=reason
        if prior.deferred
        else "Inventory is bounded to four named predicates",
    )
    extraction = validate_extraction(
        ExtractedCatalog(
            claims=current.claims,
            complete=False,
            reason="Four-predicate mapping only; unknown assertion applicability and absent fields "
            "remain explicit deferrals: " + ", ".join(current.deferred),
        ),
        packet,
    )
    payload: dict[str, object] = {
        "packet": packet.model_dump(mode="json"),
        "current_extraction": extraction.model_dump(mode="json"),
    }
    characters = len(canonical(compact_sources(payload)).decode())
    return DomainPacketDraft(
        packet=packet,
        current_extraction=extraction,
        predicate_domain=list(PREDICATES),
        prior_deferred=prior.deferred,
        current_deferred=current.deferred,
        source_view_sha256=[prior.source_view_sha256, current.source_view_sha256],
        parent_capture_sha256=[prior.parent_capture_sha256, current.parent_capture_sha256],
        mapping_sha256=[prior.mapping_sha256, current.mapping_sha256],
        producer_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        compact_annotation_characters=characters,
        annotation_input_status="WITHIN_CHARACTER_BOUND"
        if characters <= MAX_INPUT_CHARACTERS
        else "OVERSIZE_DEFERRED",
    )


def prepare_admitted_packet(first: AdmittedView, second: AdmittedView) -> PreparedDomainPacket:
    """Verify both saved derivations/receipts; never reopen either original parent body."""
    admissions = [AdmittedView.model_validate(v.model_dump()) for v in (first, second)]
    if admissions[0].proof.record_id == admissions[1].proof.record_id:
        raise ValueError("Distinct admitted records required")
    inputs = [input_from_admitted(v) for v in admissions]
    draft = assemble_domain_draft(*inputs)
    body = {
        "admissions": [v.model_dump(mode="json") for v in admissions],
        "draft": draft.model_dump(mode="json"),
    }
    return PreparedDomainPacket(admissions=admissions, draft=draft, binding_sha256=digest(body))


def verify_prepared_packet(value: PreparedDomainPacket) -> DomainPacketDraft:
    """Recompute custody and all derived fields; a checksum alone grants no admission."""
    checked = PreparedDomainPacket.model_validate(value.model_dump())
    regenerated = prepare_admitted_packet(*checked.admissions)
    if checked != regenerated:
        raise ValueError("Prepared domain packet differs from current custody/mapping")
    return regenerated.draft
