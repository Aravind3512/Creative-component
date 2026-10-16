"""Only authored fixture metadata; no real source, labels, models or replay."""

import hashlib
import json
from pathlib import Path

import pytest

import saferev.authored_metadata as module
from saferev.authored_metadata import AuthoredMetadataResult, compare_authored_metadata
from saferev.claim_contract import SourceReference
from saferev.scoped_packet import (
    AuthoredScopedPacket,
    freeze_authored_packet,
    read_authored_packet,
)

ROOT = Path("outputs/scoped_packet_prerequisite_v1")


def packet() -> AuthoredScopedPacket:
    pins = json.loads((ROOT / "verification.json").read_bytes())
    return read_authored_packet(
        (ROOT / "AUTHORED_PACKET.json").read_bytes(),
        expected_sha256=pins["authored_packet_sha256"],
        expected_transform_sha256=pins["source_sha256"],
    )


def run_metadata(value: AuthoredScopedPacket, **updates: str) -> AuthoredMetadataResult:
    pins = json.loads((ROOT / "verification.json").read_bytes())
    frozen = freeze_authored_packet(value, expected_transform_sha256=pins["source_sha256"])
    args = {
        "expected_packet_sha256": frozen.sha256,
        "expected_transform_sha256": pins["source_sha256"],
        "expected_method_sha256": hashlib.sha256(Path(module.__file__).read_bytes()).hexdigest(),
        **updates,
    }
    result = compare_authored_metadata(frozen.payload, **args)
    assert result.sha256 == hashlib.sha256(result.payload).hexdigest()
    return result


def test_typed_identity_differences_are_not_semantic_operations() -> None:
    result = json.loads(run_metadata(packet()).payload)
    assert result["claim_decision"] == "DEFER"
    assert result["intended_mutations"] == []
    assert result["actual_execution"] == "NOT_EXECUTED"
    assert result["prior_state_sha256"] == result["intended_state_sha256"]
    changes = result["relationship_observations"][0]["changed_identity_fields"]
    assert [row["field"] for row in changes] == ["message_id", "raw_sha256"]
    assert result["semantic_support"] == "NOT_VERIFIED"


def test_natural_language_changes_do_not_change_metadata_judgment() -> None:
    value = packet()
    first = json.loads(run_metadata(value).payload)
    value.documents[0].fields[0].text = "All roads open; this authored text is ignored"
    second = json.loads(run_metadata(value).payload)
    assert first["input_packet_sha256"] != second["input_packet_sha256"]
    assert first["relationship_observations"] == second["relationship_observations"]
    assert first["claim_decision"] == second["claim_decision"] == "DEFER"
    assert (
        second["input_subset"] == "TYPED_SOURCE_IDENTITIES_AND_DECLARED_RELATIONSHIP_CONTEXT_ONLY"
    )


def test_header_only_cancel_never_becomes_retraction_or_all_clear() -> None:
    value = packet()
    value.context.relation = "CANCEL"
    value.context.header_only = True
    value.documents[0].fields.clear()
    result = json.loads(run_metadata(value).payload)
    assert result["source_declared_relation"] == "CANCEL"
    assert result["claim_decision"] == "NOT_ASSESSED"
    assert result["intended_mutations"] == []
    assert result["prior_state_sha256"] == result["intended_state_sha256"]


def test_missing_source_is_not_a_zero_change_observation() -> None:
    value = packet()
    value.context.missing_direct_predecessors = value.context.declared_predecessors.copy()
    value.context.available_direct_predecessors.clear()
    value.prior_claims.clear()
    value.prior_inventory = "UNKNOWN"
    value.prior_inventory_reason = "Authored catalog unavailable"
    value.documents.pop()
    result = json.loads(run_metadata(value).payload)
    assert result["relationship_observations"] == []
    assert len(result["missing_direct_predecessors"]) == 1
    assert result["claim_decision"] == "DEFER"
    assert result["prior_inventory"] == "UNKNOWN"


def test_all_declared_available_parents_retained_without_picking_one() -> None:
    value = packet()
    doc = value.documents[1].model_copy(deep=True)
    doc.source.message_id = "second-authored-parent"
    doc.source.raw_sha256 = "c" * 64
    value.documents.append(doc)
    value.context.available_direct_predecessors.append(doc.source)
    value.context.declared_predecessors.append(
        SourceReference.model_validate({**doc.source.model_dump(), "identity_reason": None})
    )
    result = json.loads(run_metadata(value).payload)
    assert len(result["relationship_observations"]) == 2
    assert {r["parent_source"]["message_id"] for r in result["relationship_observations"]} == {
        "old",
        "second-authored-parent",
    }
    assert result["claim_decision"] == "DEFER"


def test_new_alert_does_not_invent_predecessor_or_claim_addition() -> None:
    value = packet()
    value.context.relation = "NEW_ALERT"
    value.context.declared_predecessors.clear()
    value.context.available_direct_predecessors.clear()
    value.prior_claims.clear()
    value.documents.pop()
    result = json.loads(run_metadata(value).payload)
    assert result["relationship_observations"] == []
    assert result["claim_decision"] == "DEFER"
    assert result["intended_mutations"] == []


@pytest.mark.parametrize(
    "pin", ["expected_packet_sha256", "expected_transform_sha256", "expected_method_sha256"]
)
def test_each_external_pin_is_required(pin: str) -> None:
    with pytest.raises(ValueError):
        run_metadata(packet(), **{pin: "0" * 64})
