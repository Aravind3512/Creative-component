"""Packet preparation is not real admission, inference or research eligibility."""

import pytest
from test_view_admission import setup
from test_wzdx_domain import make

from saferev.research_contract import canonical, validate_quotes
from saferev.research_demo import make_permit
from saferev.research_store import ResearchStore
from saferev.source_views.admission import admit_wzdx_view
from saferev.source_views.packet import (
    PreparedDomainPacket,
    annotation_payload,
    assemble_domain_draft,
    prepare_admitted_packet,
    verify_prepared_packet,
)


def missing_status(e):
    e["features"][0]["properties"].pop("event_status")


def inputs():
    return make(mutate=missing_status), make("2026-10-13T01:00:00Z", 5, missing_status)


def test_draft_keeps_source_only_payload_unknowns_and_exact_citations():
    draft = assemble_domain_draft(*reversed(inputs()))
    packet = draft.packet
    assert not packet.prior_inventory_complete and not draft.current_extraction.complete
    assert packet.context.relation == "OTHER"
    assert packet.context.older_context_status == "UNKNOWN"
    assert (
        packet.context.declared_predecessors == packet.context.available_direct_predecessors == []
    )
    assert draft.prior_deferred.keys() == draft.current_deferred.keys() == {"event_status"}
    assert len(packet.prior_claims) == len(draft.current_extraction.claims) == 3
    for claim in [*packet.prior_claims, *draft.current_extraction.claims]:
        validate_quotes(claim, packet.documents)
        assert claim.validity_periods[0].start.status == "UNKNOWN"
    payload = annotation_payload(draft)
    text = canonical(payload).decode()
    assert set(payload) == {"packet", "current_extraction"}
    assert "CHANGED_CANDIDATE" not in text and "PRESERVED_CANDIDATE" not in text
    assert draft.pair_eligibility == "NOT_ESTABLISHED"
    assert not draft.model_dispatch_authorized and not draft.execution_authorized


def test_oversized_evidence_is_retained_but_dispatch_payload_is_rejected():
    first, second = make(), make("2026-10-13T01:00:00Z", 5)
    draft = assemble_domain_draft(first, second)
    assert draft.annotation_input_status == "OVERSIZE_DEFERRED"
    assert draft.compact_annotation_characters > 20_000
    assert len(draft.current_extraction.claims) == len(draft.packet.prior_claims) == 4
    with pytest.raises(ValueError, match="no truncation"):
        annotation_payload(draft)


def test_ambiguous_order_and_unchecked_citation_tampering_fail():
    first, second = inputs()
    second.context.retrieved_at = first.context.retrieved_at
    with pytest.raises(ValueError, match="unresolved source observations"):
        assemble_domain_draft(first, second)
    draft = assemble_domain_draft(*inputs())
    changed = draft.model_dump(mode="json")
    changed["current_extraction"]["claims"][0]["citations"][0]["quote"] = "X" * len(
        changed["current_extraction"]["claims"][0]["citations"][0]["quote"]
    )
    from saferev.source_views.packet import DomainPacketDraft

    with pytest.raises(ValueError, match="citation"):
        annotation_payload(DomainPacketDraft.model_validate(changed))


def test_changed_geometry_does_not_become_an_admitted_correspondence():
    first = make(mutate=missing_status)

    def changed_scope(e):
        missing_status(e)
        e["features"][0]["geometry"]["coordinates"][0][0] = 2

    second = make("2026-10-13T01:00:00Z", 5, changed_scope)
    with pytest.raises(ValueError, match="Unresolved claim correspondence"):
        assemble_domain_draft(first, second)


def test_prepared_boundary_rechecks_custody_and_round_trips_bytes(tmp_path, monkeypatch):
    _, proof, _, _ = setup(tmp_path)
    first = admit_wzdx_view(proof)
    second = first.model_copy(
        update={"proof": first.proof.model_copy(update={"record_id": "second"})}
    )
    a, b = inputs()
    calls = []

    def verified(value):
        calls.append(value.proof.record_id)
        return b if value.proof.record_id == "second" else a

    # This test isolates wrapper wiring; synthetic custody responses confer no real eligibility.
    monkeypatch.setattr("saferev.source_views.packet.input_from_admitted", verified)
    prepared = prepare_admitted_packet(first, second)
    assert calls == [first.proof.record_id, "second"]
    restored = PreparedDomainPacket.model_validate_json(prepared.model_dump_json())
    assert restored == prepared
    assert verify_prepared_packet(restored) == prepared.draft
    altered = prepared.model_copy(update={"binding_sha256": "f" * 64})
    with pytest.raises(ValueError, match="differs"):
        verify_prepared_packet(altered)
    monkeypatch.setattr(
        "saferev.source_views.packet.input_from_admitted",
        lambda value: (_ for _ in ()).throw(ValueError("custody revoked")),
    )
    with pytest.raises(ValueError, match="custody revoked"):
        verify_prepared_packet(restored)
    with pytest.raises(ValueError, match="Distinct admitted"):
        prepare_admitted_packet(first, first)


def test_existing_store_cannot_treat_preparation_as_real_packet_admission(tmp_path):
    packet = assemble_domain_draft(*inputs()).packet
    store = ResearchStore(tmp_path / "research.sqlite")
    store.create_catalog("isolated", packet.prior_claims)
    permit = make_permit(packet, "isolated", "structured", {})
    with pytest.raises(PermissionError, match="externally bound registry proof"):
        store.enqueue(packet, permit)
    assert not store.jobs()
    assert store.catalog("isolated") == packet.prior_claims
