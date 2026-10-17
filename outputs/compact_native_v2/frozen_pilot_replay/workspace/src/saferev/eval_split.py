"""Freeze a conservative, source-manifest-bound CAP candidate split."""

import argparse
import hashlib
import json
from collections import Counter
from collections.abc import Mapping
from pathlib import Path


def _rows(value: object, name: str) -> list[dict[str, object]]:
    if not isinstance(value, list) or not all(isinstance(row, dict) for row in value):
        raise ValueError(f"{name} must be a list of objects")
    return value


def _string(value: object, name: str) -> str:
    if not isinstance(value, str) or not value:
        raise ValueError(f"{name} must be a nonempty string")
    return value


def _indices(value: object, name: str) -> list[int]:
    if not isinstance(value, list) or not all(type(index) is int for index in value):
        raise ValueError(f"{name} must be a list of integer indices")
    if len(value) != len(set(value)):
        raise ValueError(f"{name} contains a duplicate index")
    return value


def build_eval_split(
    manifest: Mapping[str, object], policy: Mapping[str, object]
) -> dict[str, object]:
    """Validate whole-group coverage and expose honest pair/context denominators."""
    groups = _rows(manifest.get("review_groups"), "review_groups")
    pairs = _rows(manifest.get("candidate_pairs"), "candidate_pairs")
    assignments = policy.get("group_assignments")
    if not isinstance(assignments, dict) or not all(
        isinstance(key, str) and isinstance(value, str) and value in {"development", "test"}
        for key, value in assignments.items()
    ):
        raise ValueError("group_assignments must map group IDs to development or test")

    group_indices: dict[str, set[int]] = {}
    all_group_indices: set[int] = set()
    for group in groups:
        group_id = _string(group.get("group_id"), "group_id")
        if group_id in group_indices:
            raise ValueError(f"duplicate review group: {group_id}")
        indices = set(_indices(group.get("candidate_indices"), "candidate_indices"))
        if not indices or all_group_indices & indices:
            raise ValueError("review groups are empty or overlap")
        group_indices[group_id] = indices
        all_group_indices.update(indices)
    if set(assignments) != set(group_indices):
        raise ValueError("group assignments do not exactly cover the source review groups")
    if set(assignments.values()) != {"development", "test"}:
        raise ValueError("both development and test groups are required")

    indexed_rows: list[tuple[int, dict[str, object]]] = []
    pair_indices: set[int] = set()
    for pair in pairs:
        index = pair.get("candidate_index")
        if type(index) is not int or index in pair_indices:
            raise ValueError("candidate indices must be unique integers")
        pair_indices.add(index)
        group_id = _string(pair.get("review_group_id"), "review_group_id")
        if index not in group_indices.get(group_id, set()):
            raise ValueError("candidate pair is not in its declared review group")
        parent_missing = _references(pair.get("parent_unresolved_references"))
        child_missing = _references(pair.get("child_unresolved_references"))
        closure = pair.get("declared_ancestor_closure_present")
        if type(closure) is not bool:
            raise ValueError("candidate pair lacks a Boolean closure flag")
        if child_missing:
            context_status = "missing_direct_predecessor"
        elif not closure:
            context_status = "missing_older_ancestor"
        else:
            context_status = "declared_ancestry_present_in_snapshot"
        if closure and (parent_missing or child_missing):
            raise ValueError("closure flag conflicts with unresolved pair references")
        indexed_rows.append(
            (
                index,
                {
                    "candidate_index": index,
                    "review_group_id": group_id,
                    "split": assignments[group_id],
                    "source": _string(pair.get("source"), "source"),
                    "child_message_type": _string(
                        pair.get("child_message_type"), "child_message_type"
                    ),
                    "parent_message_id": _string(
                        pair.get("parent_message_id"), "parent_message_id"
                    ),
                    "child_message_id": _string(pair.get("child_message_id"), "child_message_id"),
                    "parent_fingerprint": _string(
                        pair.get("parent_fingerprint"), "parent_fingerprint"
                    ),
                    "child_fingerprint": _string(
                        pair.get("child_fingerprint"), "child_fingerprint"
                    ),
                    "declared_ancestor_closure_present": closure,
                    "context_status": context_status,
                },
            )
        )
    if pair_indices != all_group_indices or pair_indices != set(range(len(pairs))):
        raise ValueError("review groups and candidate pairs must exactly cover contiguous indices")
    pair_rows = [row for _, row in sorted(indexed_rows, key=lambda item: item[0])]
    fingerprints_by_split: dict[str, set[str]] = {"development": set(), "test": set()}
    for row in pair_rows:
        split = row["split"]
        parent = row["parent_fingerprint"]
        child = row["child_fingerprint"]
        assert isinstance(split, str) and isinstance(parent, str) and isinstance(child, str)
        fingerprints_by_split[split].update((parent, child))
    if fingerprints_by_split["development"] & fingerprints_by_split["test"]:
        raise ValueError("a saved message fingerprint crosses the split")

    summary: dict[str, object] = {}
    for split in ("development", "test"):
        selected = [row for row in pair_rows if row["split"] == split]
        summary[split] = {
            "review_group_count": sum(value == split for value in assignments.values()),
            "candidate_pair_count": len(selected),
            "by_source": dict(sorted(Counter(row["source"] for row in selected).items())),
            "by_child_message_type": dict(
                sorted(Counter(row["child_message_type"] for row in selected).items())
            ),
            "by_context_status": dict(
                sorted(Counter(row["context_status"] for row in selected).items())
            ),
        }
    return {
        "method": (
            "Fixed assignment of entire heuristic leakage-review groups. Candidate pairs "
            "are source-declared links, not verified complete chains; agent labels are silver."
        ),
        "summary": summary,
        "group_assignments": dict(sorted(assignments.items())),
        "candidate_pairs": pair_rows,
    }


def _references(value: object) -> list[str]:
    if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
        raise ValueError("unresolved references must be a list of strings")
    return value


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--manifest", type=Path, default=Path("outputs/CAP_source_completeness_groups.json")
    )
    parser.add_argument("--policy", type=Path, default=Path("outputs/CAP_event_split_policy.json"))
    parser.add_argument(
        "--output", type=Path, default=Path("outputs/CAP_event_level_dev_test_split.json")
    )
    args = parser.parse_args()
    manifest_bytes = args.manifest.read_bytes()
    policy_bytes = args.policy.read_bytes()
    manifest = json.loads(manifest_bytes)
    policy = json.loads(policy_bytes)
    if not isinstance(manifest, dict) or not isinstance(policy, dict):
        raise ValueError("manifest and policy must be JSON objects")
    manifest_sha = hashlib.sha256(manifest_bytes).hexdigest()
    if policy.get("source_manifest_sha256") != manifest_sha:
        raise ValueError("split policy is not bound to this source manifest")
    result = build_eval_split(manifest, policy)
    result["source_manifest_sha256"] = manifest_sha
    result["policy_sha256"] = hashlib.sha256(policy_bytes).hexdigest()
    result["policy_unit"] = policy.get("unit")
    result["selection_rationale"] = policy.get("selection_rationale")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
