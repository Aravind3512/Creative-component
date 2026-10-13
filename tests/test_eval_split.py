"""A source-bound split must keep review groups intact and preserve missing context."""

import json
import sys
from pathlib import Path

import pytest

from saferev.eval_split import build_eval_split, main


def _pair(index: int, group: str, *, context: str = "present") -> dict[str, object]:
    return {
        "candidate_index": index,
        "review_group_id": group,
        "source": "NWS" if group == "weather" else "IPAWS",
        "child_message_type": "Update" if group == "weather" else "Cancel",
        "parent_message_id": f"parent-{index}",
        "child_message_id": f"child-{index}",
        "parent_fingerprint": f"parent-fingerprint-{index}",
        "child_fingerprint": f"child-fingerprint-{index}",
        "parent_unresolved_references": ["older"] if context == "older" else [],
        "child_unresolved_references": ["direct"] if context == "direct" else [],
        "declared_ancestor_closure_present": context == "present",
    }


def _manifest() -> dict[str, object]:
    return {
        "review_groups": [
            {"group_id": "weather", "candidate_indices": [0, 1]},
            {"group_id": "road", "candidate_indices": [2]},
        ],
        "candidate_pairs": [
            _pair(0, "weather", context="direct"),
            _pair(1, "weather", context="older"),
            _pair(2, "road"),
        ],
    }


def test_whole_group_split_keeps_direct_and_older_gaps_visible() -> None:
    result = build_eval_split(
        _manifest(), {"group_assignments": {"weather": "development", "road": "test"}}
    )
    pairs = result["candidate_pairs"]
    assert isinstance(pairs, list)
    assert [pair["split"] for pair in pairs] == ["development", "development", "test"]
    assert [pair["context_status"] for pair in pairs] == [
        "missing_direct_predecessor",
        "missing_older_ancestor",
        "declared_ancestry_present_in_snapshot",
    ]
    summary = result["summary"]
    assert isinstance(summary, dict)
    assert summary["development"]["candidate_pair_count"] == 2
    assert summary["development"]["review_group_count"] == 1
    assert summary["test"]["by_child_message_type"] == {"Cancel": 1}


def test_pair_cannot_move_outside_declared_group() -> None:
    manifest = _manifest()
    pairs = manifest["candidate_pairs"]
    assert isinstance(pairs, list)
    pairs[0]["review_group_id"] = "road"
    with pytest.raises(ValueError, match="declared review group"):
        build_eval_split(
            manifest, {"group_assignments": {"weather": "development", "road": "test"}}
        )


def test_missing_group_assignment_is_rejected() -> None:
    with pytest.raises(ValueError, match="exactly cover"):
        build_eval_split(_manifest(), {"group_assignments": {"weather": "development"}})


def test_shared_message_cannot_cross_split() -> None:
    manifest = _manifest()
    pairs = manifest["candidate_pairs"]
    assert isinstance(pairs, list)
    pairs[2]["parent_fingerprint"] = pairs[0]["child_fingerprint"]
    with pytest.raises(ValueError, match="fingerprint crosses"):
        build_eval_split(
            manifest, {"group_assignments": {"weather": "development", "road": "test"}}
        )


def test_cli_rejects_policy_for_a_different_manifest(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    manifest = tmp_path / "manifest.json"
    policy = tmp_path / "policy.json"
    output = tmp_path / "split.json"
    manifest.write_text(json.dumps(_manifest()), encoding="utf-8")
    policy.write_text(
        json.dumps(
            {
                "source_manifest_sha256": "0" * 64,
                "group_assignments": {"weather": "development", "road": "test"},
            }
        ),
        encoding="utf-8",
    )
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "eval_split",
            "--manifest",
            str(manifest),
            "--policy",
            str(policy),
            "--output",
            str(output),
        ],
    )
    with pytest.raises(ValueError, match="not bound"):
        main()
    assert not output.exists()
