"""Saved-envelope recovery audit distinguishes content from a pointer to content."""

import json
from pathlib import Path

import pytest

from saferev.recovery_audit import _vtec_event_keys, build_recovery_audit


def _pair(parent_file: Path, child_file: Path) -> dict[str, object]:
    return {
        "candidate_index": 3,
        "source": "NWS",
        "parent_unresolved_references": ["sender@example.org,missing,2026-09-21T09:45:00-05:00"],
        "child_unresolved_references": [],
        "parent_file": str(parent_file),
        "child_file": str(child_file),
        "review_group_id": "review-test",
    }


def _cap(path: Path, vtec: str) -> None:
    path.write_text(
        '<alert xmlns="urn:oasis:names:tc:emergency:cap:1.2">'
        "<sent>2026-09-21T12:00:00-05:00</sent><info><parameter>"
        f"<valueName>VTEC</valueName><value>{vtec}</value>"
        "</parameter></info></alert>",
        encoding="utf-8",
    )


def test_reference_mention_does_not_recover_missing_predecessor(tmp_path: Path) -> None:
    parent = tmp_path / "parent.xml"
    child = tmp_path / "child.xml"
    _cap(parent, "/O.NEW.KDVN.FL.W.0075.000000T0000Z-260925T1800Z/")
    _cap(child, "/O.EXT.KDVN.FL.W.0075.000000T0000Z-260926T1800Z/")
    envelope = tmp_path / "nws-test.json"
    envelope.write_text(
        json.dumps(
            {
                "features": [
                    {
                        "properties": {
                            "id": "available",
                            "sender": "sender@example.org",
                            "sent": "2026-09-22T09:00:00-05:00",
                            "references": [
                                {
                                    "sender": "sender@example.org",
                                    "identifier": "missing",
                                    "sent": "2026-09-21T09:45:00-05:00",
                                }
                            ],
                        }
                    }
                ]
            }
        ),
        encoding="utf-8",
    )

    result = build_recovery_audit([_pair(parent, child)], [envelope])
    summary = result["summary"]
    assert isinstance(summary, dict)
    assert summary["tuples_with_primary_feature"] == 0
    assert summary["tuples_mentioned_as_reference"] == 1
    rows = result["missing_predecessors"]
    assert isinstance(rows, list)
    assert rows[0]["primary_feature_envelopes"] == []
    assert rows[0]["reference_mention_envelopes"] == [str(envelope)]
    cues = result["nws_pair_event_cues"]
    assert isinstance(cues, list)
    assert cues[0]["parent_vtec_event_keys"] == cues[0]["child_vtec_event_keys"]
    assert cues[0]["parent_vtec_event_keys"] == ["2026:O:KDVN:FL:W:0075"]


def test_primary_feature_is_only_a_recovery_candidate(tmp_path: Path) -> None:
    parent = tmp_path / "parent.xml"
    child = tmp_path / "child.xml"
    _cap(parent, "/O.NEW.KDVN.FL.W.0075.000000T0000Z-260925T1800Z/")
    _cap(child, "/O.EXT.KDVN.FL.W.0075.000000T0000Z-260926T1800Z/")
    envelope = tmp_path / "nws-test.json"
    envelope.write_text(
        json.dumps(
            {
                "features": [
                    {
                        "properties": {
                            "id": "missing",
                            "sender": "sender@example.org",
                            "sent": "2026-09-21T14:45:00Z",
                        }
                    }
                ]
            }
        ),
        encoding="utf-8",
    )
    result = build_recovery_audit([_pair(parent, child)], [envelope])
    rows = result["missing_predecessors"]
    assert isinstance(rows, list)
    assert rows[0]["primary_feature_envelopes"] == [str(envelope)]
    assert rows[0]["saved_envelope_recovery_status"] == (
        "primary feature available for separate validation"
    )


def test_invalid_envelope_rejected(tmp_path: Path) -> None:
    envelope = tmp_path / "nws-invalid.json"
    envelope.write_text("{}", encoding="utf-8")
    with pytest.raises(ValueError, match="features list"):
        build_recovery_audit([], [envelope])


def test_unrecognized_vtec_yields_no_event_key(tmp_path: Path) -> None:
    path = tmp_path / "no-key.xml"
    _cap(path, "not P-VTEC")
    assert _vtec_event_keys(path) == []
