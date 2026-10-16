"""Verify the completed v6-cohort transaction; never retry, repair or grant pair credit."""

import argparse
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

from saferev.group_registry import Access, GroupRegistry
from saferev.membership import MembershipCard
from saferev.metadata_index import load_registered_index
from saferev.source_acceptance import SourceAcceptance

OUT = Path("outputs/collection_v6_execution_v1/post_intake_audit_v2")
RUN = Path("outputs/membership_runs/seq3-intake-proposed-20261016T065500Z")
CARD = Path("outputs/collection_v6_execution_v1/membership_card.json")
CARD_SHA = "6eb19101809abb01c00a58974010fcf778eaf8df61d5886f1f080dbbf5165082"
LEDGER = Path("data/collection_registry_v1/events.jsonl")
INTAKE_SESSION = "current-chat-v6-cohort-intake-20261016-v1"
SESSION = "current-chat-v6-cohort-post-intake-audit-20261016-v2"


def digest(path: Path) -> str:
    if path.is_symlink():
        raise ValueError("Proof cannot be a symlink")
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_version_count(
    prior_index: Path, expected_sha256: str, incoming: int, actual: int
) -> int:
    """Bind cardinality to retained prior-index bytes, never a cohort-specific literal.

    This is a count gate only. Full current-index/registry and original proof-map
    validation remain mandatory in audit(); the prior index was separately verified.
    """
    if incoming < 0 or actual < 0 or digest(prior_index) != expected_sha256:
        raise ValueError("Invalid cardinality input or changed pinned prior index")
    with prior_index.open("rb") as handle:
        prior_count = sum(1 for line in handle if line.strip())
    if prior_count == 0 or actual != prior_count + incoming:
        raise ValueError("Current complete version count differs from pinned prior plus cohort")
    return prior_count


def save(name: str, value: object) -> None:
    with (OUT / name).open("x") as handle:
        json.dump(value, handle, indent=2, sort_keys=True)
        handle.write("\n")


def boundary(expected: str) -> int:
    h = hashlib.sha256()
    with LEDGER.open("rb") as handle:
        for number, line in enumerate(handle, 1):
            h.update(line)
            if h.copy().hexdigest() == expected:
                return number
    raise ValueError("Committed ledger prefix no longer retained")


def code(value: str) -> str:
    return value if re.fullmatch(r"[A-Z][A-Z_0-9]*", value) else "PATH_OR_DETAIL_RETAINED"


def audit(result_sha: str) -> None:
    save("intake_audit_started.json", {"session": SESSION, "expected_result_sha256": result_sha})
    registry = GroupRegistry(LEDGER)
    registry.record_access(
        Access(
            record_ids=[],
            material_paths_hashes={str(CARD): CARD_SHA, str(RUN / "result.json"): result_sha},
            kind="STRUCTURAL",
            purpose="Verify actual cohort result, proof/event counters and current metadata only",
            allowed_split="STRUCTURAL_ONLY",
            decision="ALLOWED",
        ),
        actor="CURRENT_CHAT_SERIES",
        role="post_intake_audit",
        session=SESSION,
    )
    if digest(CARD) != CARD_SHA or digest(RUN / "result.json") != result_sha:
        raise ValueError("External card/result pin mismatch")
    card = MembershipCard.model_validate_json(CARD.read_bytes())
    result = json.loads((RUN / "result.json").read_bytes())
    if (
        result["status"] != "MEMBERSHIP_COMMITTED_NO_SEMANTIC_ACCESS"
        or result["card_sha256"] != CARD_SHA
        or result["eligible_real_pairs"] != 0
        or result["model_calls"] != 0
    ):
        raise ValueError("Unexpected transaction status/permission")
    committed_boundary = boundary(result["registry_sha256"])
    events = registry.events()
    if any(
        e.kind != "ACCESS" or e.data.get("kind") != "STRUCTURAL"
        for e in events[committed_boundary:]
    ):
        raise ValueError("Later membership/context/semantic activity invalidates this audit")
    proofs_events = []
    for event in events[:committed_boundary]:
        materials = event.data.get("material_paths_hashes")
        if (event.kind == "ACCESS" and event.role == "membership"
                and event.session == INTAKE_SESSION and isinstance(materials, dict)
                and str(RUN / "screening.json") in materials):
            proofs_events.append(event)
    if len(proofs_events) != 1:
        raise ValueError("Unique original precommit proof event not found")
    proof = Access.model_validate(proofs_events[0].data)
    if proof.kind != "STRUCTURAL" or proof.decision != "ALLOWED":
        raise ValueError("Original precommit audit did not permit structural access")
    required = {
        str(CARD): CARD_SHA,
        **card.dependency_hashes,
        card.registry_index.path: card.registry_index.sha256,
        str(Path(card.capture_store) / "config.json"): card.config_sha256,
        str(Path(card.capture_store) / "captures.sqlite"): card.captures_db_sha256,
    }
    if card.static_context_card is not None:
        required[card.static_context_card.path] = card.static_context_card.sha256
    if any(proof.material_paths_hashes.get(p) != h for p, h in required.items()):
        raise ValueError("Original proof map does not cover this card/index/dependency set")
    registry.record_access(
        Access(
            record_ids=[],
            material_paths_hashes=proof.material_paths_hashes,
            kind="STRUCTURAL",
            purpose="Recheck original intake proof bytes without source text",
            allowed_split="STRUCTURAL_ONLY",
            decision="ALLOWED",
        ),
        actor="CURRENT_CHAT_SERIES",
        role="post_intake_audit",
        session=SESSION,
    )
    if any(digest(Path(p)) != h for p, h in proof.material_paths_hashes.items()):
        raise ValueError("Original source/report/implementation proof changed")
    index = result["next_metadata_index"]
    if index["path"] != str(RUN / "metadata_index.jsonl"):
        raise ValueError("Published index is not this transaction's output")
    nodes = load_registered_index(
        Path(index["path"]),
        expected_sha256=index["sha256"],
        registry=registry,
        actor="CURRENT_CHAT_SERIES",
        session=SESSION,
    )
    head = digest(LEDGER)
    committed = [e for e in events[:committed_boundary] if e.session == INTAKE_SESSION]
    counts = Counter(e.kind for e in committed)
    if (
        counts["VERSION"] != result["incoming_records"]
        or counts["LINK"] != result["new_link_events"]
        or counts["ASSIGNMENT"] != result["new_assignment_keys"]
        or counts["CONTEXT"] != 0
    ):
        raise ValueError("Actual committed event counters differ from saved result")
    added = {str(e.data["record_id"]): e.data for e in committed if e.kind == "VERSION"}
    by_id = {n.version.record_id: n.version.model_dump(mode="json") for n in nodes}
    if len(added) != counts["VERSION"] or any(by_id.get(k) != v for k, v in added.items()):
        raise ValueError("Imported versions missing/duplicated/different in current complete index")
    prior_count = verify_version_count(
        Path(card.registry_index.path), card.registry_index.sha256,
        result["incoming_records"], len(nodes),
    )
    gaps: Counter[str] = Counter()
    exclusions: Counter[str] = Counter()
    policy_records = 0
    for number, attempt in enumerate(card.all_attempt_ids):
        path = RUN / f"policy_{number:03d}.json"
        if str(path) not in proof.material_paths_hashes or path.stat().st_size > 20_000_000:
            raise ValueError("Policy report missing/beyond audit bound")
        assessment = SourceAcceptance.model_validate_json(path.read_bytes())
        if assessment.intake.retained_receipt.get("id") != attempt:
            raise ValueError("Policy report belongs to another capture attempt")
        policy_records += len(assessment.records)
        for row in assessment.records:
            gaps.update(code(v) for v in row.context_gaps)
            exclusions.update(code(v) for v in row.exclusions)
    if (
        policy_records != result["incoming_records"]
        or len(card.all_attempt_ids) != result["all_attempts"]
    ):
        raise ValueError("Policy/attempt inventory differs from actual committed nodes")
    components = registry.components()
    statuses = Counter(c.status for c in components)
    if len(components) != result["components"] or statuses != Counter(result["component_statuses"]):
        raise ValueError("Component state differs from retained transaction result")
    prohibited = sum("PROHIBITED_SPLIT_OR_EXPOSURE_MERGE_LEAKAGE" in c.reasons for c in components)
    if prohibited:
        raise ValueError("Prohibited split/exposure merge retained; no passing gate")
    ready = Counter(n.version.fields.family for n in nodes if n.version.source_policy_ready)
    if digest(LEDGER) != head:
        raise ValueError("Concurrent registry writer; refuse stale audit publication")
    save(
        "intake_audit.json",
        {
            "status": "ACTUAL_CLOSED_COHORT_METADATA_AND_EVENTS_VERIFIED",
            "attempts": len(card.all_attempt_ids),
            "incoming_records": result["incoming_records"],
            "current_registered_versions": len(nodes),
            "prior_registered_versions": prior_count,
            "current_index": index,
            "components": len(components),
            "component_status_counts": dict(statuses),
            "new_link_events": counts["LINK"],
            "new_assignment_keys": counts["ASSIGNMENT"],
            "prohibited_merge_components": prohibited,
            "source_ready_records_by_family": dict(ready),
            "policy_context_gap_codes": dict(gaps),
            "policy_exclusion_codes": dict(exclusions),
            "original_proof_files_reverified": len(proof.material_paths_hashes),
            "committed_registry_sha256": result["registry_sha256"],
            "audited_registry_sha256": head,
            "source_meaning_inspected": False,
            "new_pair_or_sequence_credit": 0,
            "limits": "Source-policy/membership checks are not semantic truth, "
            "pair coverage or references",
        },
    )
    print("PASS: completed intake proof/index/event/component metadata verified; no pair credit.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--result-sha256", required=True)
    args = parser.parse_args()
    try:
        audit(args.result_sha256)
    except Exception as exc:
        save("intake_audit_failure.json", {"type": type(exc).__name__, "detail": str(exc)})
        raise
