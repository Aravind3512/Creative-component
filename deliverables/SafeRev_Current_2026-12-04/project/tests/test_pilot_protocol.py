"""Freeze identity and isolation checks; no fresh model predictions are generated here."""

import hashlib
import json
from pathlib import Path

import pytest

from saferev import pilot_protocol as pilot

pytestmark = pytest.mark.usefixtures("frozen_pilot_workspace")


def replace_read(monkeypatch, path, content):
    original = Path.read_bytes

    def changed(candidate):
        return content if candidate == path else original(candidate)

    monkeypatch.setattr(Path, "read_bytes", changed)


def test_preflight_rebuilds_identical_source_only_task_without_writes(monkeypatch):
    original_open = Path.open
    source_packet = json.loads(pilot.PACKET.read_bytes())
    permitted_reads = {
        *source_packet["input_sha256"],
        *pilot.FROZEN_FILES,
        str(pilot.PROTOCOL),
        *(str(Path("src/saferev") / name) for name in pilot.CODE_FILES),
    }
    root = Path.cwd()
    seen = set()

    def guarded_open(path, mode="r", *args, **kwargs):
        assert not any(flag in mode for flag in "wax+"), "preflight must not write"
        relative = str(path.resolve().relative_to(root))
        assert relative in permitted_reads, f"unexpected input: {relative}"
        seen.add(relative)
        return original_open(path, mode, *args, **kwargs)

    monkeypatch.setattr(Path, "open", guarded_open)
    report, task = pilot.check_protocol()
    assert pilot.check_protocol() == (report, task)
    assert report["execution_enabled"] is report["model_called"] is False
    assert report["target_indices"] == [1, 5, 9, 10, 14]
    assert hashlib.sha256(task.encode()).hexdigest() == report["task_utf8_sha256"]
    assert len(task.encode()) == report["task_utf8_bytes"]

    prefix = pilot.PROMPT.read_text() + "\n"
    assert task.startswith(prefix)
    payload = json.loads(task[len(prefix) :])
    assert set(payload) == {"packet_sha256", "source_packet", "proposal_schema"}
    assert payload["source_packet"] == source_packet
    assert payload["proposal_schema"] == json.loads(pilot.SCHEMA.read_bytes())
    assert payload["packet_sha256"] == report["packet_canonical_sha256"]
    assert seen & {"outputs/agent_annotations/v2_update_targets.json"}
    # Curated questions are legitimate inputs; saved model answers and history are not.
    assert {name for name in seen if "/agent_annotations/" in name} == {
        "outputs/agent_annotations/v2_update_targets.json"
    }
    for forbidden in ("claim_decision", "semantic_change", "rationale", "annotator"):
        assert forbidden not in json.dumps(payload["source_packet"])


@pytest.mark.parametrize("path", [pilot.PACKET, pilot.PROMPT, pilot.SCHEMA])
def test_changed_frozen_input_rejected(monkeypatch, path):
    replace_read(monkeypatch, path, path.read_bytes() + b" ")
    with pytest.raises(ValueError, match="frozen input changed"):
        pilot.check_protocol()


def test_rebuilt_source_drift_rejected(monkeypatch):
    changed = json.loads(pilot.PACKET.read_bytes())
    changed["targets"][0]["claim_question"]["geography"] = "another location"
    monkeypatch.setattr(pilot, "build_saved_packet", lambda: changed)
    with pytest.raises(ValueError, match="differs from rebuilt"):
        pilot.check_protocol()


def test_new_schema_metadata_cannot_inject_saved_answers(monkeypatch):
    changed = json.loads(pilot.SCHEMA.read_bytes())
    changed["$defs"]["HeadlineProposal"]["examples"] = [{"decision": "saved answer"}]
    monkeypatch.setattr(pilot.ProposalBatch, "model_json_schema", lambda: changed)
    with pytest.raises(ValueError, match="differs from current contract"):
        pilot.check_protocol()


@pytest.mark.parametrize(
    "section,key,value",
    [
        (None, "execution_enabled", True),
        (None, "execution_enabled", 0),
        (None, "unexpected_metadata", "saved answer"),
        ("model_request", "model", "unapproved model"),
        ("model_request", "fork_turns", "all"),
        ("model_request", "provider_substitution_allowed", 0),
        ("retry_policy", "maximum_attempts", 3),
        ("retry_policy", "maximum_transient_retries", True),
        ("validation_runtime", "pydantic", "changed version"),
        ("output_policy", "unexpected_metadata", "repair JSON silently"),
    ],
)
def test_manifest_config_and_unknown_metadata_drift_rejected(monkeypatch, section, key, value):
    manifest = json.loads(pilot.PROTOCOL.read_bytes())
    destination = manifest if section is None else manifest[section]
    destination[key] = value
    replace_read(monkeypatch, pilot.PROTOCOL, json.dumps(manifest).encode())
    with pytest.raises(ValueError, match="frozen pilot protocol differs"):
        pilot.check_protocol()


def test_checker_code_drift_rejected(monkeypatch):
    path = Path("src/saferev/proposal_dry_run.py")
    replace_read(monkeypatch, path, path.read_bytes() + b"\n# changed checker\n")
    with pytest.raises(ValueError, match="frozen pilot protocol differs"):
        pilot.check_protocol()


@pytest.mark.parametrize(
    "content,match",
    [(b"[]", "JSON object"), (b'{"a":{"b":1,"b":2}}', "duplicate JSON key")],
)
def test_ambiguous_manifest_json_rejected(monkeypatch, content, match):
    replace_read(monkeypatch, pilot.PROTOCOL, content)
    with pytest.raises(ValueError, match=match):
        pilot.check_protocol()


def test_outside_project_input_rejected(monkeypatch, tmp_path):
    outside = tmp_path / "protocol.json"
    outside.write_bytes(pilot.PROTOCOL.read_bytes())
    monkeypatch.setattr(pilot, "PROTOCOL", outside)
    with pytest.raises(ValueError, match="inside the project"):
        pilot.check_protocol()


@pytest.mark.parametrize("task_only", [False, True])
def test_cli_exact_task_or_preflight_report(monkeypatch, capsys, task_only):
    monkeypatch.setattr("sys.argv", ["pilot_protocol"] + (["--task"] if task_only else []))
    pilot.main()
    captured = capsys.readouterr()
    report, task = pilot.check_protocol()
    assert captured.err == ""
    if task_only:
        assert captured.out == task
    else:
        assert json.loads(captured.out) == report
