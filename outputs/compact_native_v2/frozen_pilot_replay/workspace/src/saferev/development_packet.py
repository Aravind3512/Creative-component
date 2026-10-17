"""Build source-only development inputs; never load annotation decisions or execute edits."""

import hashlib
import json
import xml.etree.ElementTree as ET
from pathlib import Path

from saferev.agent_annotation_audit import CandidateLink, _safe_file
from saferev.agent_annotation_v2_update_audit import UpdateTargetManifest
from saferev.corpus_audit import audit_saved_cap
from saferev.eval_split import build_eval_split
from saferev.source_manifest import build_source_manifest


def source_fields(path: Path) -> list[dict[str, str]]:
    """Retain indexed XML leaf paths, avoiding ambiguity across CAP info blocks."""
    root = ET.fromstring(path.read_bytes())
    if root.tag != "{urn:oasis:names:tc:emergency:cap:1.2}alert":
        raise ValueError("source must be a CAP 1.2 alert")
    fields: list[dict[str, str]] = []

    def visit(node: ET.Element, selector: str) -> None:
        counts: dict[str, int] = {}
        for child in node:
            tag = child.tag.rsplit("}", 1)[-1]
            counts[tag] = counts.get(tag, 0) + 1
            child_path = f"{selector}/{tag}[{counts[tag]}]"
            if len(child):
                visit(child, child_path)
            else:
                fields.append({"field": child_path, "text": child.text or ""})

    visit(root, "alert")
    headlines = [row for row in fields if row["field"].endswith("/headline[1]")]
    if not headlines or any(not row["text"].strip() for row in headlines):
        raise ValueError("headline target requires nonblank source headlines")
    return fields


def build_saved_packet() -> dict[str, object]:
    """Rebuild audit, manifest and frozen split before selecting development targets."""
    hashes: dict[str, str] = {}

    def read(path: str) -> bytes:
        data = _safe_file(Path.cwd(), path).read_bytes()
        hashes[path] = hashlib.sha256(data).hexdigest()
        return data

    def read_object(path: str) -> dict[str, object]:
        value = json.loads(read(path))
        if not isinstance(value, dict):
            raise ValueError("expected a JSON object")
        return value

    audit_path = "outputs/CAP_cancellation_audit.json"
    manifest_path = "outputs/CAP_source_completeness_groups.json"
    policy_path = "outputs/CAP_event_split_policy.json"
    audit = read_object(audit_path)
    manifest = read_object(manifest_path)
    policy = read_object(policy_path)
    saved_split = read_object("outputs/CAP_event_level_dev_test_split.json")
    if manifest.get("source_audit_sha256") != hashes[audit_path]:
        raise ValueError("manifest audit hash mismatch")
    if policy.get("source_manifest_sha256") != hashes[manifest_path]:
        raise ValueError("policy manifest hash mismatch")
    current_audit, messages = audit_saved_cap(Path("data/raw"))
    if current_audit != audit:
        raise ValueError("saved audit is stale relative to raw sources")
    current_manifest = build_source_manifest(messages)
    current_manifest["source_audit_sha256"] = hashes[audit_path]
    if current_manifest != manifest:
        raise ValueError("saved manifest is stale relative to raw sources")
    split = build_eval_split(manifest, policy)
    split.update(
        source_manifest_sha256=hashes[manifest_path],
        policy_sha256=hashes[policy_path],
        policy_unit=policy.get("unit"),
        selection_rationale=policy.get("selection_rationale"),
    )
    if split != saved_split:
        raise ValueError("saved split differs from frozen policy")
    raw_links = audit.get("candidate_reference_links")
    pairs = split.get("candidate_pairs")
    contexts = manifest.get("candidate_pairs")
    if not isinstance(raw_links, list) or not isinstance(pairs, list):
        raise ValueError("audit or split lacks candidate rows")
    if not isinstance(contexts, list):
        raise ValueError("manifest lacks context rows")
    links = [CandidateLink.model_validate(row) for row in raw_links]
    targets = UpdateTargetManifest.model_validate_json(
        read("outputs/agent_annotations/v2_update_targets.json")
    )
    if targets.source_audit_sha256 != hashes[audit_path]:
        raise ValueError("target manifest audit hash mismatch")
    expected = [i for i, link in enumerate(links) if link.child_message_type == "Update"]
    if sorted(target.candidate_index for target in targets.targets) != expected:
        raise ValueError("targets must cover Updates exactly once")
    # Hash the corpus used for context validation, without loading annotation runs.
    for message in messages:
        read(str(message.raw_path))
    rows = []
    for target in targets.targets:
        index = target.candidate_index
        pair = pairs[index]
        link = links[index]
        if not (
            pair["split"] == "development"
            and link.source == "NWS"
            and target.claim_target.predicate == "headline-stated warning end time"
        ):
            continue
        sources = {}
        for side, filename in (("parent", link.parent_file), ("child", link.child_file)):
            path = _safe_file(Path.cwd(), filename)
            fields = source_fields(path)
            if hashlib.sha256(path.read_bytes()).hexdigest() != hashes[filename]:
                raise ValueError("source changed during packet construction")
            sources[side] = {"file": filename, "sha256": hashes[filename], "fields": fields}
        context = contexts[index]
        rows.append(
            {
                "candidate_index": index,
                "review_group_id": pair["review_group_id"],
                "claim_question": target.claim_target.model_dump(),
                "source_relation": link.model_dump(exclude={"parent_file", "child_file"}),
                "context_status": pair["context_status"],
                "declared_ancestor_closure_present": pair["declared_ancestor_closure_present"],
                "missing_direct_references": context["child_unresolved_references"],
                "missing_parent_references": context["parent_unresolved_references"],
                "sources": sources,
            }
        )
    if len(rows) != 5:
        raise ValueError("this pilot requires exactly five development headline targets")
    return {
        "protocol_version": "saferev-source-only-development-v1",
        "execution_enabled": False,
        "subset": "development",
        "limits": [
            "Fixed target questions are curated pilot metadata, not source facts or labels.",
            "No saved decisions, proposed changes, model calls, or executable values.",
            "Explicit references are source-declared candidates, not authenticated chains.",
            "Prior exposure prevents independent accuracy claims; context gaps remain visible.",
            "XML leaf text is parser-decoded; raw bytes are bound by SHA-256.",
        ],
        "targets": rows,
        "input_sha256": dict(sorted(hashes.items())),
    }


def main() -> None:
    # A fixed output prevents overwriting raw sources or frozen annotation artifacts.
    packet = build_saved_packet()
    destination = Path("outputs/development_packet.json")
    if destination.is_symlink():
        raise ValueError("packet output must not be a symlink")
    if destination.resolve() != Path.cwd() / "outputs/development_packet.json":
        raise ValueError("packet output must remain inside project outputs")
    destination.write_text(json.dumps(packet, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
