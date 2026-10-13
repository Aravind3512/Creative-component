"""Compare preserve-all behavior with saved silver decisions, without scoring accuracy."""

import argparse
import hashlib
import json
from collections import Counter
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Literal

from pydantic import Field

from saferev.agent_annotation_audit import CandidateLink
from saferev.agent_annotation_v2_audit import AgentV2Run, validate_cancel_run
from saferev.agent_annotation_v2_update_audit import UpdateTargetManifest, validate_update_run
from saferev.corpus_audit import audit_saved_cap
from saferev.eval_split import build_eval_split
from saferev.schemas import StrictModel
from saferev.source_manifest import build_source_manifest

Context = Literal[
    "missing_direct_predecessor",
    "missing_older_ancestor",
    "declared_ancestry_present_in_snapshot",
]
CONTEXTS: tuple[Context, ...] = (
    "missing_direct_predecessor",
    "missing_older_ancestor",
    "declared_ancestry_present_in_snapshot",
)


class ReplayPair(StrictModel):
    candidate_index: int = Field(ge=0)
    review_group_id: str
    split: Literal["development", "test"]
    source: str
    child_message_type: Literal["Update", "Cancel"]
    parent_message_id: str
    child_message_id: str
    parent_fingerprint: str
    child_fingerprint: str
    declared_ancestor_closure_present: bool
    context_status: Context


def build_decision_replay(
    split: Mapping[str, object], runs: Sequence[AgentV2Run]
) -> dict[str, object]:
    """Tabulate both saved runs independently; do not choose either as semantic truth.

    The file loader below performs raw-source/target/hash validation. This pure
    tabulation also rejects missing, duplicate, or misaligned run identities.
    """
    raw_pairs = split.get("candidate_pairs")
    if not isinstance(raw_pairs, list) or not raw_pairs:
        raise ValueError("split must contain candidate pairs")
    pairs = sorted(
        (ReplayPair.model_validate(row) for row in raw_pairs), key=lambda p: p.candidate_index
    )
    expected = list(range(len(pairs)))
    if [pair.candidate_index for pair in pairs] != expected:
        raise ValueError("split indices must cover contiguous candidates exactly once")
    if len(runs) != 2 or len({run.annotator for run in runs}) != 2:
        raise ValueError("two distinctly named saved runs are required")
    for run in runs:
        if sorted(item.candidate_index for item in run.items) != expected:
            raise ValueError("each run must cover every candidate exactly once")
        for item in run.items:
            pair = pairs[item.candidate_index]
            if (
                item.parent_message_id != pair.parent_message_id
                or item.child_message_id != pair.child_message_id
                or item.source_relation != pair.child_message_type.upper()
            ):
                raise ValueError("annotation identity does not match split")
            if (pair.child_message_type == "Update") != (item.claim_target is not None):
                raise ValueError("Updates need a target and Cancels must be lifecycle-only")
            if (
                pair.context_status == "missing_direct_predecessor"
                and item.claim_target is not None
                and item.claim_decision != "DEFER"
            ):
                raise ValueError("missing direct predecessor requires DEFER")
    indexed = [{item.candidate_index: item for item in run.items} for run in runs]
    for index in expected:
        first, second = (items[index] for items in indexed)
        if first.claim_target != second.claim_target:
            raise ValueError("saved runs must assess the same fixed target")
        if first.declared_reference != second.declared_reference:
            raise ValueError("saved runs must name the same declared reference")

    subsets: dict[str, object] = {}
    for split_name in ("development", "test"):
        selected = [pair for pair in pairs if pair.split == split_name]
        replay_runs: list[dict[str, object]] = []
        for run, items in zip(runs, indexed, strict=True):
            updates = [
                items[p.candidate_index] for p in selected if p.child_message_type == "Update"
            ]
            cancels = [
                items[p.candidate_index] for p in selected if p.child_message_type == "Cancel"
            ]
            replay_runs.append(
                {
                    "annotator": run.annotator,
                    "update_claim_decision_counts": dict(
                        sorted(Counter(item.claim_decision for item in updates).items())
                    ),
                    "update_lifecycle_action_counts": dict(
                        sorted(Counter(item.lifecycle_action for item in updates).items())
                    ),
                    "cancel_lifecycle_action_counts": dict(
                        sorted(Counter(item.lifecycle_action for item in cancels).items())
                    ),
                    "cancel_claim_not_assessed_count": len(cancels),
                    "baseline_no_claim_change_by_silver_decision": dict(
                        sorted(Counter(item.claim_decision for item in updates).items())
                    ),
                    "context_diagnostics": {
                        context: {
                            "candidate_indices": [
                                p.candidate_index for p in selected if p.context_status == context
                            ],
                            "update_claim_decision_counts": dict(
                                sorted(
                                    Counter(
                                        items[p.candidate_index].claim_decision
                                        for p in selected
                                        if p.context_status == context
                                        and p.child_message_type == "Update"
                                    ).items()
                                )
                            ),
                        }
                        for context in CONTEXTS
                    },
                }
            )
        subsets[split_name] = {
            "interpretation": (
                "development diagnostics"
                if split_name == "development"
                else "fixed exploratory evaluation; all examples inspected before split"
            ),
            "review_group_count": len({p.review_group_id for p in selected}),
            "candidate_pair_count": len(selected),
            "update_claim_target_count": sum(p.child_message_type == "Update" for p in selected),
            "cancel_lifecycle_only_count": sum(p.child_message_type == "Cancel" for p in selected),
            "cancel_claim_scoring_denominator": 0,
            "baseline_no_lifecycle_transition_count": len(selected),
            "saved_decision_replays": replay_runs,
        }

    rows = []
    disagreements = []
    for pair in pairs:
        first, second = (items[pair.candidate_index] for items in indexed)
        decisions = {
            run.annotator: {
                "lifecycle_action": items[pair.candidate_index].lifecycle_action,
                "claim_decision": items[pair.candidate_index].claim_decision,
                "historical_retention": items[pair.candidate_index].historical_retention,
            }
            for run, items in zip(runs, indexed, strict=True)
        }
        rows.append(
            {
                **pair.model_dump(),
                "claim_target": first.claim_target.model_dump() if first.claim_target else None,
                "baseline": {
                    "lifecycle_action": "NO_LIFECYCLE_TRANSITION",
                    "claim_action": "NO_CLAIM_CHANGE",
                    "missing_context_assessment": "NONE",
                    "historical_retention": "RETAIN_RAW_SNAPSHOT",
                },
                "saved_decisions": decisions,
            }
        )
        if first.claim_decision != second.claim_decision:
            disagreements.append({"candidate_index": pair.candidate_index, "runs": decisions})
    return {
        "protocol_version": "saferev-decision-replay-v1",
        "mode": "saved_silver_decision_replay",
        "new_predictions_generated": False,
        "claim_state_mutations_executed": False,
        "baseline_policy": (
            "Preserve all: no lifecycle transition, no claim change, no missing-context "
            "assessment; retain raw history. NO_CLAIM_CHANGE is not rubric PRESERVE or DEFER."
        ),
        "limits": [
            "Model-produced silver labels; no human gold or independent accuracy.",
            "Fixed exploratory split; every example was inspected before assignment.",
            "Saved decisions are replayed, not newly predicted; counts are descriptive.",
            "Proposed change text, evidence entailment, and final claim states are not scored.",
            "NOT_ASSESSED Cancel claims are excluded; v1 claim disputes remain unresolved.",
            "Declared links and snapshot ancestry do not authenticate complete real chains.",
        ],
        "unmeasured": {
            "semantic_accuracy": None,
            "final_state_correctness": None,
            "unsupported_mutation_rate": None,
        },
        "subsets": subsets,
        "v2_claim_category_disagreements": disagreements,
        "candidate_rows": rows,
    }


def build_saved_report() -> dict[str, object]:
    """Read the frozen pilot from the project cwd, rejecting stale/misaligned inputs."""
    hashes: dict[str, str] = {}

    def read(path: str) -> bytes:
        data = Path(path).read_bytes()
        hashes[path] = hashlib.sha256(data).hexdigest()
        return data

    def read_object(path: str) -> dict[str, object]:
        value = json.loads(read(path))
        if not isinstance(value, dict):
            raise ValueError(f"expected a JSON object: {path}")
        return value

    audit_path = "outputs/CAP_cancellation_audit.json"
    manifest_path = "outputs/CAP_source_completeness_groups.json"
    policy_path = "outputs/CAP_event_split_policy.json"
    audit = read_object(audit_path)
    manifest = read_object(manifest_path)
    policy = read_object(policy_path)
    saved_split = read_object("outputs/CAP_event_level_dev_test_split.json")
    if manifest.get("source_audit_sha256") != hashes[audit_path]:
        raise ValueError("source manifest is not bound to this CAP audit")
    if policy.get("source_manifest_sha256") != hashes[manifest_path]:
        raise ValueError("split policy is not bound to this source manifest")
    current_audit, messages = audit_saved_cap(Path("data/raw"))
    if current_audit != audit:
        raise ValueError("saved CAP audit is stale relative to raw sources")
    current_manifest = build_source_manifest(messages)
    current_manifest["source_audit_sha256"] = hashes[audit_path]
    if current_manifest != manifest:
        raise ValueError("source manifest is stale relative to raw sources")
    split = build_eval_split(manifest, policy)
    split.update(
        source_manifest_sha256=hashes[manifest_path],
        policy_sha256=hashes[policy_path],
        policy_unit=policy.get("unit"),
        selection_rationale=policy.get("selection_rationale"),
    )
    if split != saved_split:
        raise ValueError("saved split does not match its frozen manifest and policy")
    raw_links = audit.get("candidate_reference_links")
    if not isinstance(raw_links, list):
        raise ValueError("CAP audit lacks candidate links")
    links = [CandidateLink.model_validate(link) for link in raw_links]
    for message in messages:
        read(str(message.raw_path))

    base = "outputs/agent_annotations/"
    targets = UpdateTargetManifest.model_validate_json(read(base + "v2_update_targets.json"))
    if targets.source_audit_sha256 != hashes[audit_path]:
        raise ValueError("fixed targets are not bound to this CAP audit")
    read(base + "RUBRIC_v2.md")
    runs = []
    for suffix in ("a", "b"):
        updates = AgentV2Run.model_validate_json(read(base + f"v2_updates_{suffix}.json"))
        cancels = AgentV2Run.model_validate_json(read(base + f"v2_cancels_{suffix}.json"))
        if updates.annotator != cancels.annotator:
            raise ValueError("Update and Cancel runs must name the same annotator")
        validate_update_run(updates, links, targets, Path.cwd())
        validate_cancel_run(cancels, links, Path.cwd())
        runs.append(AgentV2Run(annotator=updates.annotator, items=updates.items + cancels.items))
    # Existing evidence audits pin the original runs/rubric; do not silently relabel the pilot.
    for name in ("v2_updates_audit.json", "v2_cancels_audit.json"):
        recorded = read_object(base + name).get("input_sha256")
        if not isinstance(recorded, dict) or not recorded:
            raise ValueError("saved evidence audit lacks input hashes")
        if any(hashes.get(path) != digest for path, digest in recorded.items()):
            raise ValueError("frozen pilot input differs from its saved evidence audit")
    historical = read_object(base + "audit.json").get("decision_agreement")
    if not isinstance(historical, dict) or not isinstance(historical.get("disagreements"), list):
        raise ValueError("historical audit lacks unresolved v1 disagreements")
    result = build_decision_replay(split, runs)
    result["unresolved_v1_claim_disagreements"] = historical["disagreements"]
    result["input_sha256"] = dict(sorted(hashes.items()))
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("outputs/CAP_decision_replay.json"))
    args = parser.parse_args()
    result = build_saved_report()
    hashes = result["input_sha256"]
    assert isinstance(hashes, dict)
    destination = args.output.resolve()
    protected_directories = (
        Path("data/raw").resolve(),
        Path("outputs/agent_annotations").resolve(),
    )
    if destination in {Path(path).resolve() for path in hashes} or any(
        destination.is_relative_to(directory) for directory in protected_directories
    ):
        raise ValueError("output must not overwrite a preserved input")
    if destination.suffix != ".json":
        raise ValueError("decision replay output must be a JSON file")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
