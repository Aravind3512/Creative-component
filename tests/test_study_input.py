"""Offline input integrity; neither mock nor real source tests dispatch inference."""

import copy
import json
from pathlib import Path

import pytest

from saferev.model_runtime.study_input import (
    MAX_ENTRIES,
    VERSION,
    decode_study_input,
    encode_study_input,
    preparation_configuration,
)
from saferev.research_contract import canonical, digest
from saferev.research_native import compact_sources
from saferev.source_views.packet import PreparedDomainPacket, annotation_payload


def real_payloads():
    """Saved selected-only packet; no registry/custody rescans or original-parent reads."""
    prepared = PreparedDomainPacket.model_validate_json(
        Path("outputs/wzdx_domain_packet_v1/prepared_real.json").read_bytes()
    )
    annotation = annotation_payload(prepared.draft)
    prior = prepared.draft.packet.prior_claims
    current = prepared.draft.current_extraction.claims
    by_predicate = {c.predicate: c for c in current}
    operations = []
    for old in prior:
        new = by_predicate[old.predicate]
        operations.append({
            "operation": "CONFIRM" if old.predicate == "vehicle_impact" else "REPLACE",
            "target_id": old.claim_id,
            "candidate_id": None if old.predicate == "vehicle_impact" else new.claim_id,
            "expected_claim": old.model_dump(mode="json"),
            "proposed_claim": None if old.predicate == "vehicle_impact"
            else new.model_dump(mode="json"),
        })
    verification = {
        **annotation,
        "candidate_contract": "UNTRUSTED_NATIVE_CANDIDATE_NOT_EXECUTABLE",
        "assessment": {
            "decision": "APPLY", "operations": operations, "preserve_ids": [],
            "lifecycle": "NONE", "reference_indices": [], "preserved_claims": [],
        },
    }
    return annotation, verification


def test_real_exact_roundtrip_reduces_full_candidate_below_character_cap():
    annotation, verification = real_payloads()
    assert len(canonical(compact_sources(annotation)).decode()) == 18319
    assert len(canonical(compact_sources(verification)).decode()) == 28842
    for payload in (annotation, verification):
        original = copy.deepcopy(payload)
        encoded = encode_study_input(payload)
        assert encoded["encoding"] == VERSION
        assert len(canonical(encoded).decode()) < 20000
        assert len(canonical(encoded)) < len(canonical(compact_sources(payload)))
        decoded = decode_study_input(json.loads(canonical(encoded)))
        assert canonical(decoded) == canonical(original)
        assert payload == original  # No input mutations or loss of citation/source bytes.
        assert canonical(encode_study_input(payload)) == canonical(encoded)
        assert canonical(encode_study_input(json.loads(canonical(payload)))) == canonical(encoded)


def envelope(payload=None, tables=None):
    return {
        "encoding": VERSION, "sources": [], "tables": tables or {},
        "payload": {} if payload is None else payload, "original_sha256": digest({}),
    }


@pytest.mark.parametrize("marker", ["$study_unknown", "$study_claim", "$source"])
@pytest.mark.parametrize("index", [-1, 9999, True, "0"])
def test_invalid_reference_kinds_and_indices_fail(marker, index):
    with pytest.raises(ValueError, match="reference"):
        decode_study_input(envelope({"x": {marker: index}}, {"claim": [{}]}))


def test_cycles_unused_entries_hash_tampering_and_ambiguous_markers_fail():
    for value in (
        envelope(tables={"claim": [{"$study_claim": 0}]}),
        envelope({"x": {"$study_claim": 0, "extra": 1}}, {"claim": [{}]}),
        envelope({"changed": True}),
        {**envelope(), "extra": "silently dropped"},
        envelope(tables={"unknown": []}),
    ):
        with pytest.raises(ValueError):
            decode_study_input(value)


@pytest.mark.parametrize("key", ["$study_claim", "$study_other", "$source"])
def test_original_reserved_keys_fail_but_opaque_strings_do_not(key):
    with pytest.raises(ValueError, match="Reserved"):
        encode_study_input({"nested": [{key: 0}]})
    payload = {"quote": '{"' + key + '":0}', "unicode": "é🚦", "empty": [], "null": None}
    encoded = encode_study_input(payload)
    assert encoded["encoding"] == "source-identity-table-v1"
    assert canonical(decode_study_input(encoded)) == canonical(payload)


def test_depth_bytes_entries_and_expansion_amplification_are_bounded():
    deep = {}
    for _ in range(70):
        deep = {"x": deep}
    with pytest.raises(ValueError, match="bound"):
        encode_study_input(deep)
    with pytest.raises(ValueError, match="byte bound"):
        encode_study_input({"quote": "x" * 1_000_001})
    with pytest.raises(ValueError, match="entries"):
        decode_study_input(envelope(tables={"claim": [{}] * (MAX_ENTRIES + 1)}))
    tables = {"claim": [{"text": "x" * 40000}]}
    with pytest.raises(ValueError, match="byte bound"):
        decode_study_input(envelope({"x": [{"$study_claim": 0}] * 40}, tables))


@pytest.mark.parametrize("value", [float("nan"), float("inf"), {1, 2}, {1: "bad"}])
def test_non_json_inputs_rejected(value):
    with pytest.raises(ValueError):
        encode_study_input({"x": value})


def test_small_inputs_preserve_legacy_fallback_without_any_dispatch_authority():
    payload = {"source_text": "unchanged", "context": {"missing": True}}
    assert encode_study_input(payload) == compact_sources(payload)
    config = preparation_configuration()
    assert config["model_dispatch_authorized"] is False
    assert config["token_fit"] == "UNMEASURED"
    assert len(config["implementation_sha256"]) == 64
