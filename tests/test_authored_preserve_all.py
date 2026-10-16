"""Synthetic prior-state intentions; no sources, models, reference labels or replay."""

import hashlib
import json
from pathlib import Path

import pytest

import saferev.authored_preserve_all as module
from saferev.authored_preserve_all import preserve_all_authored
from saferev.scoped_packet import freeze_authored_packet, read_authored_packet

FIXTURE = Path("outputs/scoped_packet_prerequisite_v1/AUTHORED_PACKET.json")
PIN = Path("outputs/scoped_packet_prerequisite_v1/verification.json")


def run_method(payload: bytes | None = None, **updates: str) -> bytes:
    pins = json.loads(PIN.read_bytes())
    args = {
        "expected_packet_sha256": pins["authored_packet_sha256"],
        "expected_transform_sha256": pins["source_sha256"],
        "expected_method_sha256": hashlib.sha256(Path(module.__file__).read_bytes()).hexdigest(),
        **updates,
    }
    return preserve_all_authored(
        FIXTURE.read_bytes() if payload is None else payload, **args
    ).payload


def test_preserve_all_is_inaction_without_semantic_or_applied_success() -> None:
    result = json.loads(run_method())
    assert result["intended_action"] == "INACTION"
    assert result["semantic_decision"] is None
    assert result["semantic_judgment"] == "NOT_PROVIDED"
    assert result["actual_execution"] == "NOT_EXECUTED"
    assert result["intended_mutations"] == []
    assert result["reference_answers_consumed"] is False
    assert result["isolation"] == "NOT_ESTABLISHED_BY_THIS_BOUNDARY"


def test_full_scoped_prior_state_and_uncertainty_preserved() -> None:
    pins = json.loads(PIN.read_bytes())
    packet = read_authored_packet(
        FIXTURE.read_bytes(),
        expected_sha256=pins["authored_packet_sha256"],
        expected_transform_sha256=pins["source_sha256"],
    )
    result = json.loads(run_method())
    assert result["intended_claims"] == [c.model_dump(mode="json") for c in packet.prior_claims]
    assert result["prior_inventory"] == packet.prior_inventory == "PARTIAL"
    assert result["prior_inventory_reason"] == packet.prior_inventory_reason
    assert result["prior_state_sha256"] == result["intended_state_sha256"]
    assert result["prior_state_sha256"] == pins["prior_state_sha256"]


def test_input_unchanged_and_result_deterministic() -> None:
    original = FIXTURE.read_bytes()
    first = run_method(original)
    second = run_method(original)
    assert first == second
    assert FIXTURE.read_bytes() == original
    assert json.loads(first)["material_kind"] == "AUTHORED_FIXTURE"


@pytest.mark.parametrize(
    "pin", ["expected_packet_sha256", "expected_transform_sha256", "expected_method_sha256"]
)
def test_all_external_pins_checked(pin: str) -> None:
    with pytest.raises(ValueError):
        run_method(**{pin: "0" * 64})


def test_modified_input_not_silently_repaired() -> None:
    with pytest.raises(ValueError, match="digest"):
        run_method(FIXTURE.read_bytes().replace(b"Closed", b"Opened"))


@pytest.mark.parametrize(
    "scenario", ["inactive", "header_cancel", "empty_unknown", "empty_complete"]
)
def test_boundary_cases_do_not_become_semantic_preserve_or_retraction(scenario: str) -> None:
    pins = json.loads(PIN.read_bytes())
    packet = read_authored_packet(
        FIXTURE.read_bytes(),
        expected_sha256=pins["authored_packet_sha256"],
        expected_transform_sha256=pins["source_sha256"],
    )
    if scenario == "inactive":
        packet.prior_claims[0].active = False
    elif scenario == "header_cancel":
        packet.context.relation = "CANCEL"
        packet.context.header_only = True
        packet.documents[0].fields.clear()
    else:
        packet.prior_claims.clear()
        packet.prior_inventory = "COMPLETE" if scenario == "empty_complete" else "UNKNOWN"
        packet.prior_inventory_reason = None if scenario == "empty_complete" else "Not enumerated"
    frozen = freeze_authored_packet(packet, expected_transform_sha256=pins["source_sha256"])
    result = json.loads(run_method(frozen.payload, expected_packet_sha256=frozen.sha256))
    assert result["intended_claims"] == [c.model_dump(mode="json") for c in packet.prior_claims]
    assert result["prior_inventory"] == packet.prior_inventory
    assert result["prior_inventory_reason"] == packet.prior_inventory_reason
    assert result["prior_state_sha256"] == result["intended_state_sha256"]
    assert result["intended_mutations"] == []
    assert result["semantic_decision"] is None
    assert result["intended_action"] == "INACTION"
