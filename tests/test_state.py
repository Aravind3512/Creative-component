"""Tests for deterministic revision, preservation, and the Ollama boundary."""

import json
import sqlite3
from pathlib import Path

import httpx
import pytest

from saferev.ollama_client import OllamaClientError, generate_revision
from saferev.schemas import Claim, Decision, Operation, RevisionOperation, RevisionProposal
from saferev.state import DEFAULT_UPDATE, apply_revision, deterministic_fallback, seeded_state
from saferev.storage import StorageError, save_demo_run


def proposal(*operations: RevisionOperation) -> RevisionProposal:
    return RevisionProposal(
        decision=Decision.APPLY,
        operations=list(operations),
        confidence=0.9,
        summary="Test proposal",
    )


def replace(target: str, value: str, evidence: str = DEFAULT_UPDATE) -> RevisionOperation:
    return RevisionOperation(
        operation=Operation.REPLACE,
        target_claim_id=target,
        new_value=value,
        evidence_span=evidence,
    )


def test_replace_only_zone_a_and_does_not_mutate_input() -> None:
    before = seeded_state()
    before_snapshot = [claim.model_copy(deep=True) for claim in before]

    after = apply_revision(
        before,
        proposal(replace("zone-a-status", "OPEN")),
        "update-1",
        DEFAULT_UPDATE,
    )

    assert {claim.entity: claim.value for claim in after} == {
        "Zone A": "OPEN",
        "Zone B": "CLOSED",
        "Zone C": "CLOSED",
        "Zone D": "CLOSED",
    }
    assert before == before_snapshot
    assert after[0].source_message_id == "update-1"
    assert after[0].evidence_span == DEFAULT_UPDATE
    assert all(left is not right for left, right in zip(before, after, strict=True))


def test_unknown_target_raises_without_partial_state() -> None:
    before = seeded_state()
    candidate = proposal(
        replace("zone-a-status", "OPEN"),
        replace("zone-missing-status", "OPEN"),
    )

    with pytest.raises(ValueError, match="does not exist"):
        apply_revision(before, candidate, "update-1", DEFAULT_UPDATE)

    assert all(claim.value == "CLOSED" for claim in before)


def test_unsupported_evidence_span_raises() -> None:
    before = seeded_state()
    with pytest.raises(ValueError, match="exact substring"):
        apply_revision(
            before,
            proposal(replace("zone-a-status", "OPEN", "Zone B reopened")),
            "update-1",
            DEFAULT_UPDATE,
        )


@pytest.mark.parametrize("decision", [Decision.NOOP, Decision.DEFER])
def test_non_apply_decision_returns_equivalent_copy(decision: Decision) -> None:
    before = seeded_state()
    candidate = RevisionProposal(
        decision=decision,
        operations=[],
        confidence=0.8,
        summary="No supported mutation",
    )

    after = apply_revision(before, candidate, "update-1", "No change reported.")

    assert after == before
    assert after is not before
    assert all(left is not right for left, right in zip(before, after, strict=True))


def test_add_retract_and_confirm_are_scoped() -> None:
    before = seeded_state()
    message = "Zone E is CLOSED. Zone B closure is confirmed. Zone C restriction ended."
    candidate = proposal(
        RevisionOperation(
            operation=Operation.ADD,
            new_claim_id="zone-e-status",
            entity="Zone E",
            predicate="access_status",
            new_value="CLOSED",
            evidence_span="Zone E is CLOSED.",
        ),
        RevisionOperation(
            operation=Operation.CONFIRM,
            target_claim_id="zone-b-status",
            evidence_span="Zone B closure is confirmed.",
        ),
        RevisionOperation(
            operation=Operation.RETRACT,
            target_claim_id="zone-c-status",
            evidence_span="Zone C restriction ended.",
        ),
    )

    after = apply_revision(before, candidate, "update-2", message)
    by_id: dict[str, Claim] = {claim.claim_id: claim for claim in after}

    assert by_id["zone-e-status"].value == "CLOSED"
    assert by_id["zone-b-status"].source_message_id == "update-2"
    assert by_id["zone-c-status"].active is False
    assert by_id["zone-d-status"] == before[3]


def test_duplicate_target_and_new_id_are_rejected() -> None:
    duplicate_target = proposal(
        replace("zone-a-status", "OPEN"),
        replace("zone-a-status", "RESTRICTED"),
    )
    with pytest.raises(ValueError, match="more than once"):
        apply_revision(seeded_state(), duplicate_target, "update-1", DEFAULT_UPDATE)

    duplicate_add = RevisionOperation(
        operation=Operation.ADD,
        new_claim_id="zone-a-status",
        entity="Zone A duplicate",
        predicate="access_status",
        new_value="OPEN",
        evidence_span=DEFAULT_UPDATE,
    )
    with pytest.raises(ValueError, match="already exists"):
        apply_revision(seeded_state(), proposal(duplicate_add), "update-1", DEFAULT_UPDATE)


def test_inactive_target_is_rejected() -> None:
    before = seeded_state()
    before[0] = before[0].model_copy(update={"active": False})
    with pytest.raises(ValueError, match="inactive"):
        apply_revision(
            before,
            proposal(replace("zone-a-status", "OPEN")),
            "update-1",
            DEFAULT_UPDATE,
        )


def test_fallback_is_restricted_to_seeded_sentence() -> None:
    with pytest.raises(ValueError, match="seeded Zone A"):
        deterministic_fallback(seeded_state(), "Open Zone A")


def test_executor_revalidates_bypassed_pydantic_fields() -> None:
    operation = replace("zone-a-status", "OPEN").model_copy(update={"evidence_span": ""})
    candidate = proposal(replace("zone-a-status", "OPEN")).model_copy(
        update={"operations": [operation]}
    )
    with pytest.raises(ValueError):
        apply_revision(seeded_state(), candidate, "update-1", DEFAULT_UPDATE)


def test_ollama_request_is_constrained_and_response_is_validated() -> None:
    expected = deterministic_fallback(seeded_state(), DEFAULT_UPDATE)

    def handler(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content)
        assert body["stream"] is False
        assert body["think"] is False
        assert body["options"] == {"temperature": 0, "num_predict": 256}
        assert body["format"]["additionalProperties"] is False
        return httpx.Response(
            200,
            json={"message": {"content": expected.model_dump_json()}, "done": True},
        )

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        actual = generate_revision(seeded_state(), "update-1", DEFAULT_UPDATE, client=client)
    assert actual == expected


@pytest.mark.parametrize(
    ("status", "body"),
    [
        (500, {"error": "model unavailable"}),
        (200, {"message": {"content": "not-json"}}),
        (200, {"unexpected": "shape"}),
    ],
)
def test_ollama_failures_are_wrapped(status: int, body: dict[str, object]) -> None:
    def handler(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(status, json=body)

    with (
        httpx.Client(transport=httpx.MockTransport(handler)) as client,
        pytest.raises(OllamaClientError, match="Ollama revision failed"),
    ):
        generate_revision(seeded_state(), "update-1", DEFAULT_UPDATE, client=client)


def test_successful_apply_is_persisted(tmp_path: Path) -> None:
    database = tmp_path / "nested" / "demo.db"
    before = seeded_state()
    candidate = deterministic_fallback(before, DEFAULT_UPDATE)
    after = apply_revision(before, candidate, "update-1", DEFAULT_UPDATE)

    save_demo_run("update-1", candidate, before, after, database)

    with sqlite3.connect(database) as connection:
        row = connection.execute(
            "SELECT decision, proposal_json, state_before_json, state_after_json FROM demo_run"
        ).fetchone()
    assert row is not None
    assert row[0] == "APPLY"
    assert json.loads(row[1])["operations"][0]["target_claim_id"] == "zone-a-status"
    assert json.loads(row[2])[0]["value"] == "CLOSED"
    assert json.loads(row[3])[0]["value"] == "OPEN"


def test_non_mutation_decision_is_not_persisted(tmp_path: Path) -> None:
    database = tmp_path / "demo.db"
    noop = RevisionProposal(
        decision=Decision.NOOP,
        operations=[],
        confidence=1.0,
        summary="No mutation",
    )

    with pytest.raises(StorageError, match="only successfully applied"):
        save_demo_run("update-1", noop, seeded_state(), seeded_state(), database)

    assert not database.exists()
