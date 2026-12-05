"""Saved-CAP reference completeness and conservative evaluation review groups."""

import argparse
import hashlib
import json
from collections import defaultdict
from collections.abc import Sequence
from pathlib import Path

from saferev.chains import inspect_references, message_fingerprint
from saferev.corpus_audit import audit_saved_cap
from saferev.schemas import NormalizedMessage


def _review_group(parent: NormalizedMessage) -> tuple[str, str]:
    """Make a coarse leakage guard, never an authenticated event identity."""
    sender = parent.structured_fields.get("sender")
    sender_text = sender if isinstance(sender, str) and sender.strip() else "unknown sender"
    if parent.source == "NWS":
        basis = "same NWS sender, event type, and parent issue date"
        key = (parent.source, sender_text, parent.event_type, parent.sent_at.date().isoformat())
    else:
        headline = " ".join((parent.headline or "").casefold().split())
        basis = (
            "same source, sender, event type, and parent headline"
            if headline
            else "unique parent because no headline is available"
        )
        key = (parent.source, sender_text, parent.event_type, headline or parent.message_id)
    encoded = json.dumps(key, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return "review-" + hashlib.sha256(encoded).hexdigest()[:12], basis


def build_source_manifest(messages: Sequence[NormalizedMessage]) -> dict[str, object]:
    """Derive source-declared closure and pair review groups from immutable snapshots."""
    inspection = inspect_references(messages)
    by_fingerprint = {
        message_fingerprint(message): message for message in inspection.messages
    }
    resolved_by_child: dict[str, set[str]] = defaultdict(set)
    parents_by_child: dict[str, set[str]] = defaultdict(set)
    adjacency: dict[str, set[str]] = defaultdict(set)
    for link in inspection.links:
        resolved_by_child[link.child_fingerprint].add(link.reference)
        parents_by_child[link.child_fingerprint].add(link.parent_fingerprint)
        adjacency[link.parent_fingerprint].add(link.child_fingerprint)
        adjacency[link.child_fingerprint].add(link.parent_fingerprint)

    unresolved_by_message = {
        fingerprint: sorted(set(message.references) - resolved_by_child[fingerprint])
        for fingerprint, message in by_fingerprint.items()
    }
    closure_cache: dict[str, bool] = {}

    def ancestor_closure_complete(fingerprint: str, visiting: set[str]) -> bool:
        if fingerprint in closure_cache:
            return closure_cache[fingerprint]
        if fingerprint in visiting or unresolved_by_message[fingerprint]:
            return False
        visiting.add(fingerprint)
        complete = all(
            ancestor_closure_complete(parent, visiting)
            for parent in parents_by_child[fingerprint]
        )
        visiting.remove(fingerprint)
        closure_cache[fingerprint] = complete
        return complete

    component_size: dict[str, int] = {}
    components: list[set[str]] = []
    for fingerprint in by_fingerprint:
        if fingerprint in component_size:
            continue
        pending = [fingerprint]
        component: set[str] = set()
        while pending:
            current = pending.pop()
            if current in component:
                continue
            component.add(current)
            pending.extend(adjacency[current] - component)
        components.append(component)
        component_size.update({member: len(component) for member in component})

    message_rows = [
        {
            "fingerprint": fingerprint,
            "source": message.source,
            "message_id": message.message_id,
            "message_type": message.message_type,
            "file": str(message.raw_path),
            "declared_references": sorted(set(message.references)),
            "resolved_references": sorted(resolved_by_child[fingerprint]),
            "unresolved_or_rejected_references": unresolved_by_message[fingerprint],
            "direct_references_resolved": not unresolved_by_message[fingerprint],
            "declared_ancestor_closure_present": ancestor_closure_complete(fingerprint, set()),
            "resolved_component_size": component_size[fingerprint],
        }
        for fingerprint, message in sorted(
            by_fingerprint.items(),
            key=lambda item: (item[1].source, item[1].message_id, item[0]),
        )
    ]

    groups: dict[str, dict[str, object]] = {}
    pair_rows: list[dict[str, object]] = []
    for index, link in enumerate(inspection.links):
        parent = by_fingerprint[link.parent_fingerprint]
        child = by_fingerprint[link.child_fingerprint]
        group_id, basis = _review_group(parent)
        group = groups.setdefault(
            group_id,
            {
                "group_id": group_id,
                "basis": basis,
                "status": "heuristic leakage guard; event identity not verified",
                "candidate_indices": [],
            },
        )
        indices = group["candidate_indices"]
        assert isinstance(indices, list)
        indices.append(index)
        pair_rows.append(
            {
                "candidate_index": index,
                "source": child.source,
                "parent_message_id": parent.message_id,
                "child_message_id": child.message_id,
                "child_message_type": child.message_type,
                "parent_file": str(parent.raw_path),
                "child_file": str(child.raw_path),
                "reference": link.reference,
                "parent_fingerprint": link.parent_fingerprint,
                "child_fingerprint": link.child_fingerprint,
                "parent_unresolved_references": unresolved_by_message[link.parent_fingerprint],
                "child_unresolved_references": unresolved_by_message[link.child_fingerprint],
                "declared_ancestor_closure_present": ancestor_closure_complete(
                    link.child_fingerprint, set()
                ),
                "resolved_component_size": component_size[link.child_fingerprint],
                "review_group_id": group_id,
            }
        )

    incomplete = [
        row["candidate_index"]
        for row in pair_rows
        if not row["declared_ancestor_closure_present"]
    ]
    return {
        "method": (
            "Read saved normalized CAP snapshots and explicit accepted references only. "
            "Closure means all declared ancestors are present in this saved corpus; "
            "it is not authenticated event completeness or semantic verification. "
            "Review groups are coarse leakage guards, not verified incident identities."
        ),
        "summary": {
            "message_count": len(message_rows),
            "candidate_link_count": len(pair_rows),
            "reference_issue_count": len(inspection.issues),
            "messages_with_unresolved_or_rejected_references": sum(
                bool(row["unresolved_or_rejected_references"]) for row in message_rows
            ),
            "candidate_indices_with_incomplete_declared_ancestry": incomplete,
            "resolved_components_with_three_or_more_messages": sum(
                len(component) >= 3 for component in components
            ),
            "review_group_count": len(groups),
        },
        "messages": message_rows,
        "candidate_pairs": pair_rows,
        "review_groups": sorted(groups.values(), key=lambda group: str(group["group_id"])),
        "reference_issues": inspection.issues,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-dir", type=Path, default=Path("data/raw"))
    parser.add_argument(
        "--source-audit", type=Path, default=Path("outputs/CAP_cancellation_audit.json")
    )
    parser.add_argument(
        "--output", type=Path, default=Path("outputs/CAP_source_completeness_groups.json")
    )
    args = parser.parse_args()
    current_audit, messages = audit_saved_cap(args.raw_dir)
    source_audit_bytes = args.source_audit.read_bytes()
    saved_audit = json.loads(source_audit_bytes)
    if saved_audit.get("candidate_reference_links") != current_audit["candidate_reference_links"]:
        raise ValueError("saved source audit does not match current CAP candidate links")
    manifest = build_source_manifest(messages)
    pairs = manifest["candidate_pairs"]
    assert isinstance(pairs, list)
    for pair, saved_pair in zip(pairs, saved_audit["candidate_reference_links"], strict=True):
        assert isinstance(pair, dict)
        if any(pair[key] != saved_pair[key] for key in saved_pair):
            raise ValueError("manifest candidate order does not match the saved audit")
    manifest["source_audit_sha256"] = hashlib.sha256(source_audit_bytes).hexdigest()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
