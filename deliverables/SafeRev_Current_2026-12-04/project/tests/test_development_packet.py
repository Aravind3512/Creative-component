"""Source packets must retain provenance and exclude saved model answers."""

import hashlib
import json
from pathlib import Path

import pytest

from saferev.development_packet import build_saved_packet, source_fields

pytestmark = pytest.mark.usefixtures("frozen_pilot_workspace")


def test_saved_packet_is_reproducible_source_only(monkeypatch):
    original = Path.read_bytes

    def guarded_read(path):
        if path.name.startswith(("v2_updates_a", "v2_updates_b", "v2_cancels_", "audit.json")):
            raise AssertionError("annotation answers must not be read")
        return original(path)

    monkeypatch.setattr(Path, "read_bytes", guarded_read)
    packet = build_saved_packet()
    assert packet == build_saved_packet()
    assert packet["execution_enabled"] is False
    assert len(packet["targets"]) == 5
    assert {row["candidate_index"] for row in packet["targets"]} == {1, 5, 9, 10, 14}
    for row in packet["targets"]:
        assert row["context_status"] == "missing_older_ancestor"
        assert row["missing_direct_references"] == []
        assert row["missing_parent_references"]
        assert set(row["claim_question"]) >= {"entity", "geography", "valid_time", "predicate"}
        for source in row["sources"].values():
            assert source["sha256"] == hashlib.sha256(original(Path(source["file"]))).hexdigest()
            assert any(field["field"].endswith("/headline[1]") for field in source["fields"])
    encoded = json.dumps(packet)
    for forbidden in ("claim_decision", "semantic_change", "rationale", "annotator"):
        assert forbidden not in encoded


def test_indexed_fields_preserve_multiple_info_blocks(tmp_path):
    path = tmp_path / "alert.xml"
    path.write_text(
        '<alert xmlns="urn:oasis:names:tc:emergency:cap:1.2">'
        "<info><headline>A &amp; B</headline></info>"
        "<info><headline>C</headline></info></alert>"
    )
    assert source_fields(path) == [
        {"field": "alert/info[1]/headline[1]", "text": "A & B"},
        {"field": "alert/info[2]/headline[1]", "text": "C"},
    ]


@pytest.mark.parametrize(
    "xml",
    [
        "<alert><info><headline>A</headline></info></alert>",
        '<alert xmlns="urn:oasis:names:tc:emergency:cap:1.2"><info/></alert>',
        '<alert xmlns="urn:oasis:names:tc:emergency:cap:1.2">'
        "<info><headline> </headline></info></alert>",
    ],
)
def test_invalid_headline_sources_rejected(tmp_path, xml):
    path = tmp_path / "source.xml"
    path.write_text(xml)
    with pytest.raises(ValueError):
        source_fields(path)


def test_stale_target_binding_rejected(monkeypatch):
    original = Path.read_bytes

    def changed_read(path):
        data = original(path)
        if path.name == "v2_update_targets.json":
            value = json.loads(data)
            value["source_audit_sha256"] = "0" * 64
            return json.dumps(value).encode()
        return data

    monkeypatch.setattr(Path, "read_bytes", changed_read)
    with pytest.raises(ValueError, match="target manifest audit hash mismatch"):
        build_saved_packet()
