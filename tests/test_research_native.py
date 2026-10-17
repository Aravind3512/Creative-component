"""Compact native outputs are bound explicitly; earlier raw failures are never repaired."""

import copy

import pytest
from pydantic import ValidationError

from saferev.research_contract import ResearchPacket, digest, guarded_replay
from saferev.research_demo import FAMILIES, AuthoredGateway, fixture_packet, make_permit
from saferev.research_native import (
    NativeAssessment,
    NativeReview,
    bind_assessment,
    bind_review,
    declared_extraction,
)
from saferev.research_store import ResearchStore
from saferev.research_worker import run_worker


class CompactGateway(AuthoredGateway):
    def configuration(self):
        return {**super().configuration(), "interface": "compact-native-v2"}

    def generate(self, stage, payload, schema, *, timeout, raw_sink):
        packet = ResearchPacket.model_validate(payload["packet"])
        if stage in {"compact-propose", "compact-direct"}:
            old = packet.prior_claims[0]
            result = {
                "decision": "APPLY",
                "operations": [
                    {
                        "operation": "REPLACE",
                        "target_id": old.claim_id,
                        "candidate_id": old.claim_id,
                    }
                ],
                "preserve_ids": [],
                "lifecycle": "NONE",
                "reference_indices": [],
                "reason": "Explicit value changed to OPEN",
            }
        elif stage == "compact-review":
            result = {
                "verdict": "SUPPORTED",
                "reason": "Checked source fields and scoped target",
                "limitations": "Authored test review, not independent accuracy",
            }
        else:
            raise AssertionError("Compact pipeline must not request full extraction/schema")
        from saferev.research_contract import canonical

        raw_sink(canonical(result))
        return result


@pytest.mark.parametrize("family", FAMILIES)
@pytest.mark.parametrize("method", ["structured", "direct"])
def test_compact_pipeline_binds_raw_native_and_full_scoped_results(tmp_path, family, method):
    packet = fixture_packet(family)
    gateway = CompactGateway()
    store = ResearchStore(tmp_path / "research.sqlite")
    store.create_catalog("test", packet.prior_claims)
    job = store.enqueue(packet, make_permit(packet, "test", method, gateway.configuration()))
    run_worker(store, gateway, max_seconds=10)
    assert store.job(job).status == "APPLIED"
    assert store.catalog("test")[0].value == "OPEN"
    assert len(store.attempts(job)) == 2
    assert store.artifact(job, "extract")["complete"] is True
    assessment = store.artifact(job, "propose" if method == "structured" else "direct")
    assert assessment["execution_authorized"] is False
    review = store.artifact(job, "review")
    assert review["assessment_sha256"] == digest(assessment)
    assert len(assessment["operations"][0]["proposed_claim"]["citations"]) == 7


def native(packet):
    target = packet.prior_claims[0].claim_id
    return NativeAssessment(
        decision="APPLY",
        operations=[{"operation": "REPLACE", "target_id": target, "candidate_id": target}],
        preserve_ids=[],
        lifecycle="NONE",
        reference_indices=[],
        reason="Source-declared OPEN value",
    )


@pytest.mark.parametrize(
    "field", ["geography", "affected_scope", "start_date", "end_date", "value"]
)
def test_missing_declared_fields_are_not_replaced_with_defaults(field):
    packet = fixture_packet("WZDX")
    data = packet.model_dump(mode="json")
    data["documents"][1]["fields"] = [
        f for f in data["documents"][1]["fields"] if f["field_path"] != field
    ]
    packet = ResearchPacket.model_validate(data)
    extraction = declared_extraction(packet)
    assert not extraction.complete and not extraction.claims


def test_unknown_scope_cannot_be_applied_after_compact_conversion():
    packet = fixture_packet("WZDX")
    data = packet.model_dump(mode="json")
    import json

    for d in data["documents"]:
        next(f for f in d["fields"] if f["field_path"] == "geography")["text"] = json.dumps(
            {"status": "UNKNOWN", "identifiers": [], "description": None, "reason": "No geography"}
        )
    data["prior_claims"][0]["geography"] = {
        "status": "UNKNOWN",
        "identifiers": [],
        "description": None,
        "reason": "No geography",
    }
    packet = ResearchPacket.model_validate(data)
    extraction = declared_extraction(packet)
    proposal = bind_assessment(native(packet), packet, extraction)
    review = bind_review(
        NativeReview(verdict="SUPPORTED", reason="test", limitations="test"), proposal
    )
    permit = make_permit(packet, "test", "structured", CompactGateway().configuration())
    with pytest.raises(ValueError):
        guarded_replay(packet, proposal, review, permit, packet.prior_claims)


@pytest.mark.parametrize(
    "change", ["target", "candidate", "duplicate", "reference", "authorization"]
)
def test_native_unknown_ids_duplicates_and_authorization_are_failures(change):
    packet = fixture_packet("WZDX")
    data = native(packet).model_dump()
    if change == "target":
        data["operations"][0]["target_id"] = "invented"
    elif change == "candidate":
        data["operations"][0]["candidate_id"] = "invented"
    elif change == "duplicate":
        data["operations"] *= 2
    elif change == "reference":
        data["reference_indices"] = [99]
    else:
        data["execution_authorized"] = True
    with pytest.raises((ValueError, ValidationError)):
        bind_assessment(NativeAssessment.model_validate(data), packet, declared_extraction(packet))


def test_ambiguous_target_correspondence_is_not_guessed():
    packet = fixture_packet("NWS")
    data = packet.model_dump()
    extra = copy.deepcopy(data["prior_claims"][0])
    extra["claim_id"] = "second"
    data["prior_claims"].append(extra)
    with pytest.raises(ValueError, match="Multiple prior targets"):
        declared_extraction(ResearchPacket.model_validate(data))


def test_retained_derived_artifacts_are_idempotent_but_never_replaced(tmp_path):
    packet = fixture_packet("WZDX")
    store = ResearchStore(tmp_path / "research.sqlite")
    store.create_catalog("test", packet.prior_claims)
    job = store.enqueue(
        packet, make_permit(packet, "test", "structured", CompactGateway().configuration())
    )
    store.save_artifact(job, "declared", {"one": 1})
    store.save_artifact(job, "declared", {"one": 1})
    with pytest.raises(ValueError, match="Cannot replace"):
        store.save_artifact(job, "declared", {"one": 2})
    assert store.artifact(job, "declared") == {"one": 1}


@pytest.mark.parametrize("decision", ["PRESERVE", "DEFER", "NOT_ASSESSED"])
def test_native_inconsistent_decision_is_schema_failure_before_host_binding(decision):
    packet = fixture_packet("WZDX")
    data = native(packet).model_dump()
    data["decision"] = decision
    with pytest.raises(ValidationError, match="Only APPLY"):
        NativeAssessment.model_validate(data)


def test_source_table_is_lossless_and_keeps_field_text_and_citations():
    from saferev.research_contract import canonical
    from saferev.research_native import compact_sources, expand_sources

    packet = fixture_packet("WZDX")
    assessment = bind_assessment(native(packet), packet, declared_extraction(packet))
    payload = {
        "packet": packet.model_dump(mode="json"),
        "assessment": assessment.model_dump(mode="json"),
    }
    encoded = compact_sources(payload)
    assert canonical(expand_sources(encoded)) == canonical(payload)
    assert len(canonical(encoded)) < len(canonical(payload))
    assert len(encoded["sources"]) == 2
    # Citation source identities are interned; no source field, quote or scope is dropped.
    assert packet.documents[1].fields[0].text in canonical(encoded).decode()


def test_source_table_rejects_ambiguous_input_and_invalid_references():
    from saferev.research_native import compact_sources, expand_sources

    with pytest.raises(ValueError, match="Reserved"):
        compact_sources({"untrusted": {"$source": 0}})
    encoded = compact_sources(
        {"source": fixture_packet("WZDX").context.current_source.model_dump(mode="json")}
    )
    encoded["payload"] = {"$source": True}
    with pytest.raises(ValueError, match="Invalid"):
        expand_sources(encoded)


def test_unimplemented_extraction_is_failure_not_semantic_deferral(tmp_path):
    data = fixture_packet("WZDX").model_dump(mode="json")
    data["documents"][1]["fields"] = [
        f for f in data["documents"][1]["fields"] if f["field_path"] != "geography"
    ]
    packet = ResearchPacket.model_validate(data)
    store = ResearchStore(tmp_path / "research.sqlite")
    store.create_catalog("test", packet.prior_claims)
    gateway = CompactGateway()
    job = store.enqueue(packet, make_permit(packet, "test", "structured", gateway.configuration()))
    run_worker(store, gateway, max_seconds=10)
    assert store.job(job).status == "FAILED"
    assert "METHOD_NOT_IMPLEMENTED" in str(store.job(job).outcome)
    assert not store.attempts(job)


def test_native_unmappable_output_is_failed_without_review_or_resampling(tmp_path):
    class Unmappable(CompactGateway):
        def generate(self, stage, payload, schema, *, timeout, raw_sink):
            result = super().generate(
                stage, payload, schema, timeout=timeout, raw_sink=lambda b: None
            )
            result["operations"][0]["candidate_id"] = "invented"
            from saferev.research_contract import canonical

            raw_sink(canonical(result))
            return result

    packet = fixture_packet("WZDX")
    gateway = Unmappable()
    store = ResearchStore(tmp_path / "research.sqlite")
    store.create_catalog("test", packet.prior_claims)
    job = store.enqueue(packet, make_permit(packet, "test", "structured", gateway.configuration()))
    run_worker(store, gateway, max_seconds=10)
    assert store.job(job).status == "FAILED"
    assert len(store.attempts(job)) == 1
    assert store.catalog("test") == packet.prior_claims
