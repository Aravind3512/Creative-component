"""Decision replay must expose gaps and avoid turning lifecycle labels into claim scores."""

import json
from copy import deepcopy
from pathlib import Path

import pytest

from saferev.agent_annotation_v2 import AgentAnnotationV2
from saferev.agent_annotation_v2_audit import AgentV2Run
from saferev.decision_replay import build_decision_replay, build_saved_report, main


def _fixture() -> tuple[dict, list[AgentV2Run]]:
    pairs = []
    items = []
    for index, context in enumerate(
        [
            "missing_direct_predecessor",
            "missing_older_ancestor",
            "declared_ancestry_present_in_snapshot",
        ]
    ):
        cancel = index == 2
        pair = {
            "candidate_index": index,
            "review_group_id": "road" if cancel else "weather",
            "split": "test" if cancel else "development",
            "source": "IPAWS" if cancel else "NWS",
            "child_message_type": "Cancel" if cancel else "Update",
            "parent_message_id": f"parent-{index}",
            "child_message_id": f"child-{index}",
            "parent_fingerprint": f"p-{index}",
            "child_fingerprint": f"c-{index}",
            "declared_ancestor_closure_present": cancel,
            "context_status": context,
        }
        pairs.append(pair)
        items.append(
            AgentAnnotationV2.model_validate(
                {
                    "candidate_index": index,
                    "parent_message_id": pair["parent_message_id"],
                    "child_message_id": pair["child_message_id"],
                    "declared_reference": f"sender,parent-{index},time",
                    "source_relation": "CANCEL" if cancel else "UPDATE",
                    "lifecycle_action": (
                        "CANCEL_REFERENCED_ALERT" if cancel else "SUPERSEDE_REFERENCED_ALERT"
                    ),
                    "claim_target": None
                    if cancel
                    else {
                        "domain": "flood",
                        "entity": f"river-{index}",
                        "predicate": "end time",
                        "geography": "county",
                        "valid_time": "at child issue time",
                    },
                    "claim_decision": "NOT_ASSESSED"
                    if cancel
                    else ("DEFER" if index == 0 else "APPLY"),
                    "semantic_change": "Extend end time" if index == 1 else None,
                    "semantic_evidence": (
                        [{"file": "child.xml", "field": "info/headline", "quote": "until 6 PM"}]
                        if index == 1
                        else []
                    ),
                    "missing_context": ["Missing direct parent"] if index == 0 else [],
                    "rationale": "Synthetic fixture for report boundaries.",
                }
            )
        )
    return {"candidate_pairs": pairs}, [
        AgentV2Run(annotator="A", items=items),
        AgentV2Run(annotator="B", items=deepcopy(items)),
    ]


def test_cancel_only_subset_has_no_claim_denominator_or_accuracy() -> None:
    split, runs = _fixture()
    result = build_decision_replay(split, runs)
    subset = result["subsets"]["test"]
    assert subset["candidate_pair_count"] == 1
    assert subset["update_claim_target_count"] == 0
    assert subset["cancel_lifecycle_only_count"] == 1
    assert subset["cancel_claim_scoring_denominator"] == 0
    assert subset["saved_decision_replays"][0]["update_claim_decision_counts"] == {}
    assert all(value is None for value in result["unmeasured"].values())
    assert result["new_predictions_generated"] is False
    assert result["claim_state_mutations_executed"] is False
    assert result["candidate_rows"][2]["baseline"]["claim_action"] == "NO_CLAIM_CHANGE"


def test_direct_and_older_gaps_remain_separate_and_baseline_does_not_defer() -> None:
    split, runs = _fixture()
    result = build_decision_replay(split, runs)
    subset = result["subsets"]["development"]
    assert subset["review_group_count"] == 1
    assert subset["update_claim_target_count"] == 2
    replay = subset["saved_decision_replays"][0]
    assert replay["baseline_no_claim_change_by_silver_decision"] == {"APPLY": 1, "DEFER": 1}
    contexts = replay["context_diagnostics"]
    assert contexts["missing_direct_predecessor"]["candidate_indices"] == [0]
    assert contexts["missing_direct_predecessor"]["update_claim_decision_counts"] == {"DEFER": 1}
    assert contexts["missing_older_ancestor"]["candidate_indices"] == [1]
    assert contexts["missing_older_ancestor"]["update_claim_decision_counts"] == {"APPLY": 1}
    assert result["candidate_rows"][0]["baseline"]["missing_context_assessment"] == "NONE"


def test_reordering_never_changes_the_report() -> None:
    split, runs = _fixture()
    expected = build_decision_replay(split, runs)
    split["candidate_pairs"].reverse()
    for run in runs:
        run.items.reverse()
    assert build_decision_replay(split, runs) == expected


@pytest.mark.parametrize("mutation", ["missing", "duplicate", "identity", "target", "direct_apply"])
def test_bad_coverage_or_claim_alignment_is_rejected(mutation: str) -> None:
    split, runs = _fixture()
    if mutation == "missing":
        runs[1].items.pop()
    elif mutation == "duplicate":
        runs[1].items[2] = runs[1].items[0]
    else:
        position = 0 if mutation == "direct_apply" else 1
        changed = runs[1].items[position].model_dump()
        if mutation == "identity":
            changed["child_message_id"] = "different-child"
        elif mutation == "target":
            changed["claim_target"]["entity"] = "different-river"
        else:
            changed.update(
                claim_decision="APPLY",
                missing_context=[],
                semantic_change="Change time",
                semantic_evidence=[{"file": "child.xml", "field": "info/headline", "quote": "x"}],
            )
        runs[1].items[position] = AgentAnnotationV2.model_validate(changed)
    with pytest.raises(ValueError):
        build_decision_replay(split, runs)


def test_disagreement_is_retained_without_majority_or_prose_scoring() -> None:
    split, runs = _fixture()
    changed = runs[1].items[1].model_dump()
    changed.update(claim_decision="DEFER", semantic_change=None, missing_context=["Scope unclear"])
    runs[1].items[1] = AgentAnnotationV2.model_validate(changed)
    result = build_decision_replay(split, runs)
    assert [row["candidate_index"] for row in result["v2_claim_category_disagreements"]] == [1]
    replays = result["subsets"]["development"]["saved_decision_replays"]
    assert replays[0]["update_claim_decision_counts"] == {"APPLY": 1, "DEFER": 1}
    assert replays[1]["update_claim_decision_counts"] == {"DEFER": 2}


def test_loader_rejects_stale_manifest_before_replaying(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.chdir(tmp_path)
    (tmp_path / "outputs").mkdir()
    for name in (
        "CAP_cancellation_audit",
        "CAP_source_completeness_groups",
        "CAP_event_split_policy",
        "CAP_event_level_dev_test_split",
    ):
        (tmp_path / "outputs" / f"{name}.json").write_text("{}")
    with pytest.raises(ValueError, match="not bound to this CAP audit"):
        build_saved_report()


def test_cli_cannot_overwrite_original_input(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import saferev.decision_replay as module

    original = tmp_path / "rubric.md"
    original.write_text("preserve this input")
    monkeypatch.setattr(
        module, "build_saved_report", lambda: {"input_sha256": {str(original): "x"}}
    )
    monkeypatch.setattr("sys.argv", ["decision_replay", "--output", str(original)])
    with pytest.raises(ValueError, match="overwrite a preserved input"):
        main()
    assert original.read_text() == "preserve this input"


def test_cli_writes_explicit_replay_metadata(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import saferev.decision_replay as module

    split, runs = _fixture()
    report = build_decision_replay(split, runs)
    report["input_sha256"] = {}
    output = tmp_path / "report.json"
    monkeypatch.setattr(module, "build_saved_report", lambda: report)
    monkeypatch.setattr("sys.argv", ["decision_replay", "--output", str(output)])
    main()
    saved = json.loads(output.read_text())
    assert saved["mode"] == "saved_silver_decision_replay"
    assert "inspected before" in saved["subsets"]["test"]["interpretation"]


@pytest.mark.parametrize(
    "relative_path",
    [
        "outputs/agent_annotations/annotator_a.json",
        "data/raw/original-envelope.json",
    ],
)
def test_cli_protects_originals_not_used_by_report(
    relative_path: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import saferev.decision_replay as module

    monkeypatch.chdir(tmp_path)
    original = tmp_path / relative_path
    original.parent.mkdir(parents=True)
    original.write_text("original bytes")
    monkeypatch.setattr(module, "build_saved_report", lambda: {"input_sha256": {}})
    monkeypatch.setattr("sys.argv", ["decision_replay", "--output", relative_path])
    with pytest.raises(ValueError, match="overwrite a preserved input"):
        main()
    assert original.read_text() == "original bytes"
