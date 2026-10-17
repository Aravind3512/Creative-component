"""Contract tests use authored inputs, not fresh model predictions."""

import json
from copy import deepcopy
from pathlib import Path

import pytest

from saferev.proposal_dry_run import ProposalBatch, check_saved_proposals, main, packet_digest


@pytest.fixture
def authored():
    packet = json.loads(Path("outputs/development_packet.json").read_text())
    batch = {
        "protocol_version": "headline-proposal-dry-run-v1",
        "packet_sha256": packet_digest(packet),
        "producer": "developer-authored contract fixture",
        "items": [],
    }
    for row in packet["targets"]:
        evidence = {}
        for side in ("parent", "child"):
            field = next(
                f
                for f in row["sources"][side]["fields"]
                if f["field"] == "alert/info[1]/headline[1]"
            )
            evidence[side] = {"field": field["field"], "quote": field["text"]}
        batch["items"].append(
            {
                "candidate_index": row["candidate_index"],
                "claim_question": row["claim_question"],
                "decision": "APPLY",
                "reason": "Authored structural fixture only.",
                "old_value": evidence["parent"]["quote"],
                "new_value": evidence["child"]["quote"],
                "parent_evidence": evidence["parent"],
                "child_evidence": evidence["child"],
            }
        )
    return batch


pytestmark = pytest.mark.usefixtures("frozen_pilot_workspace")


def test_real_packet_dry_run_never_claims_semantic_verification(authored):
    original = deepcopy(authored)
    result = check_saved_proposals(ProposalBatch.model_validate(authored))
    assert authored == original
    assert result["execution_enabled"] is False
    assert result["claim_state_mutations_executed"] is False
    assert result["model_called"] is False
    assert len(result["items"]) == 5
    # Full headlines deliberately pass as values: presence is not date understanding.
    assert all(row["semantic_status"] == "NOT_EVALUATED" for row in result["items"])
    assert all(row["missing_parent_references"] for row in result["items"])


@pytest.mark.parametrize(
    "change,match",
    [
        ("hash", "different source packet"),
        ("scope", "scope differs"),
        ("duplicate", "exactly once"),
        ("wrong_field", "indexed headline"),
        ("quote", "quote absent"),
        ("value", "explicit value"),
    ],
)
def test_rejects_mismatched_proposals(authored, change, match):
    item = authored["items"][0]
    if change == "hash":
        authored["packet_sha256"] = "0" * 64
    elif change == "scope":
        item["claim_question"]["geography"] = "Unrelated county"
    elif change == "duplicate":
        authored["items"][1] = deepcopy(item)
    elif change == "wrong_field":
        item["child_evidence"]["field"] = "alert/info[1]/description[1]"
    elif change == "quote":
        item["child_evidence"]["quote"] = "invented quotation"
    else:
        item["new_value"] = "invented value"
    with pytest.raises(ValueError, match=match):
        check_saved_proposals(ProposalBatch.model_validate(authored))


def test_defer_has_no_values(authored):
    for item in authored["items"]:
        item["decision"] = "DEFER"
        for field in ("old_value", "new_value", "parent_evidence", "child_evidence"):
            item.pop(field)
    assert len(check_saved_proposals(ProposalBatch.model_validate(authored))["items"]) == 5
    authored["items"][0]["new_value"] = "unsupported edit"
    with pytest.raises(ValueError, match="DEFER must not"):
        ProposalBatch.model_validate(authored)


def test_preserve_requires_same_value_and_both_quotes(authored):
    for item in authored["items"]:
        item["decision"] = "PRESERVE"
        item["old_value"] = item["new_value"] = "Flood Warning"
    result = check_saved_proposals(ProposalBatch.model_validate(authored))
    assert result["items"][0]["semantic_status"] == "NOT_EVALUATED"
    authored["items"][0]["new_value"] = "changed"
    with pytest.raises(ValueError, match="unchanged value"):
        ProposalBatch.model_validate(authored)


def test_cli_smoke_on_authored_input(authored, tmp_path, monkeypatch, capsys):
    path = tmp_path / "proposals.json"
    path.write_text(json.dumps(authored))
    monkeypatch.setattr("sys.argv", ["dry_run", "--proposals", str(path)])
    main()
    assert json.loads(capsys.readouterr().out)["execution_enabled"] is False


def test_unchecked_model_copy_is_revalidated(authored):
    batch = ProposalBatch.model_validate(authored)
    batch.items[0] = batch.items[0].model_copy(update={"reason": " "})
    with pytest.raises(ValueError):
        check_saved_proposals(batch)


def test_saved_packet_tampering_rejected(authored, monkeypatch):
    read_bytes = Path.read_bytes

    def changed(path):
        data = read_bytes(path)
        if path.name == "development_packet.json":
            packet = json.loads(data)
            packet["execution_enabled"] = True
            return json.dumps(packet).encode()
        return data

    monkeypatch.setattr(Path, "read_bytes", changed)
    with pytest.raises(ValueError, match="saved development packet differs"):
        check_saved_proposals(ProposalBatch.model_validate(authored))


@pytest.mark.parametrize("mutation", ["unchanged", "missing_evidence", "unknown_operation"])
def test_invalid_operation_shape_rejected(authored, mutation):
    item = authored["items"][0]
    if mutation == "unchanged":
        item["new_value"] = item["old_value"]
    elif mutation == "missing_evidence":
        item.pop("parent_evidence")
    else:
        item["operation"] = "ADD"
    with pytest.raises(ValueError):
        ProposalBatch.model_validate(authored)
