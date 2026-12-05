"""Assess retained NWS context blockers; never decode source text or promote a node.

Run once from the repository root. Registry structural ACCESS events are expected;
all preexisting tracked files must remain byte-identical. The saved index is checked
against the complete registry by the existing pinned import auditor. This script
does not claim an exhaustive search of other retained or external evidence.
"""

import hashlib
import json
import re
import subprocess
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path

from saferev.group_registry import Access, GroupRegistry
from saferev.nws_attachment import NwsAttachmentAssessment
from saferev.nws_cohort_audit import audit_nws_import

OUT = Path("outputs/nws_context_gap_audit_v1")
RUN = Path("outputs/nws_cohort_runs/seq3-nws-conservative-import-20261015-v1")
CARD = Path("outputs/nws_cohort_v1/actual_cohort_card_v5.json")
CARD_SHA = "ad280cdd02acfba7a057c298409ee5ea405730e063af0375978dcaa4df2fa3c3"
RESULT_SHA = "7eaf85b04ef370b291b7009ab61d719ba478d9f850d23ed5b9039ea1400986e7"
INDEX_SHA = "f521990ad49a672fd52f8a20c0d6450c7c798161a6ebe7759fd0df3a04b85bff"
LEDGER = Path("data/collection_registry_v1/events.jsonl")
SESSION = "current-chat-nws-context-gap-audit-20261015-v1"
DISSEMINATION = "IPAWS_DISSEMINATION_CONTEXT_REQUIRED"
RELATED = "IPAWS_RELATED_UNEXPIRED_REFERENCE_SET_UNVERIFIED"


def digest(path: Path) -> str:
    if path.is_symlink():
        raise ValueError(f"Refuse symlink: {path}")
    result = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            result.update(chunk)
    return result.hexdigest()


def save(name: str, value: object) -> None:
    with (OUT / name).open("x", encoding="utf-8") as handle:
        json.dump(value, handle, indent=2, sort_keys=True)
        handle.write("\n")


def fixed_codes(values: list[str]) -> list[str]:
    if any(re.fullmatch(r"[A-Z][A-Z_0-9]*", value) is None for value in values):
        raise ValueError("Unexpected free-form code; do not expose source-bearing details")
    return values


def main() -> None:
    # Receipt first; failed or interrupted attempts cannot silently replace outputs.
    save("started.json", {"session": SESSION, "started_utc": datetime.now(UTC).isoformat()})
    tracked = subprocess.check_output(["git", "ls-files", "-z"]).split(b"\0")
    protected = {path.decode(): digest(Path(path.decode())) for path in tracked if path}
    save("protected_before.json", protected)
    ledger_before = digest(LEDGER)
    offset = LEDGER.stat().st_size
    save("registry_before.json", {"sha256": ledger_before, "bytes": offset})
    registry = GroupRegistry(LEDGER)

    # The existing verifier logs before reading metadata and checks all original
    # proof hashes, index equality, committed counters and structural-only tails.
    audit = audit_nws_import(
        RUN,
        card_path=CARD,
        expected_card_sha256=CARD_SHA,
        expected_result_sha256=RESULT_SHA,
        registry=registry,
        actor="CURRENT_CHAT_SERIES",
        session=SESSION,
    )
    save("import_reverification.json", audit.model_dump(mode="json"))
    if audit.current_index_records != 19768 or audit.attempts != 64:
        raise ValueError("Current import/index differs from this bounded audit")
    if digest(RUN / "metadata_index.jsonl") != INDEX_SHA:
        raise ValueError("Current index differs from external checkpoint pin")

    paths = sorted(RUN.glob("attempt_*.json"))
    if len(paths) != 64:
        raise ValueError("Incomplete or expanded report inventory")
    pins = {str(path): digest(path) for path in paths}
    source_paths = [
        "src/saferev/nws_attachment.py",
        "src/saferev/cap_policy.py",
        "src/saferev/cap_validation.py",
        "src/saferev/ipaws_context.py",
        "src/saferev/group_registry.py",
        "src/saferev/nws_cohort_audit.py",
        "outputs/source_policies_v1/README.md",
    ]
    pins.update({path: digest(Path(path)) for path in source_paths})
    pins[str(RUN / "metadata_index.jsonl")] = INDEX_SHA
    head = registry.record_access(
        Access(
            record_ids=[],
            material_paths_hashes=pins,
            kind="STRUCTURAL",
            purpose="Fixed NWS context/issue codes only; bounded blocker evidence matrix",
            allowed_split="STRUCTURAL_ONLY",
            decision="ALLOWED",
        ),
        actor="CURRENT_CHAT_SERIES",
        role="nws_context_gap_audit",
        session=SESSION,
        expected_registry_sha256=audit.audited_registry_sha256,
    )
    rows: list[dict[str, object]] = []
    gaps: Counter[str] = Counter()
    issues: Counter[str] = Counter()
    record_ids: set[str] = set()
    for number, path in enumerate(paths):
        if path.name != f"attempt_{number:03d}.json":
            raise ValueError("Noncontiguous attempt inventory")
        with path.open("rb") as handle:
            raw = handle.read(200_001)
        if len(raw) > 200_000 or hashlib.sha256(raw).hexdigest() != pins[str(path)]:
            raise ValueError("Report changed or exceeds bound")
        report = NwsAttachmentAssessment.model_validate_json(raw)
        node = report.node
        if node is None or node.version.record_id in record_ids:
            raise ValueError("Missing or duplicate imported node")
        version = node.version
        if version.source_policy_ready or not version.unresolved_membership:
            raise ValueError("Unexpected node promotion")
        if report.eligible_real_pairs != 0 or report.semantic_access:
            raise ValueError("Unexpected permission or eligibility")
        record_ids.add(version.record_id)
        row_gaps = fixed_codes(report.context_gaps)
        row_issues = fixed_codes(report.issues)
        gaps.update(row_gaps)
        issues.update(row_issues)
        rows.append(
            {
                "report_path": str(path),
                "report_sha256": pins[str(path)],
                "record_id": version.record_id,
                "attempt_id": report.attempt_id,
                "context_gaps": row_gaps,
                "issues": row_issues,
                "source_policy_ready": False,
                "resolution_established_in_this_audit": False,
            }
        )
    if gaps != Counter({DISSEMINATION: 64, RELATED: 48, "ORDINARY_PUBLIC_CONTEXT_UNSUPPORTED": 1}):
        raise ValueError("Context counts differ from the retained checkpoint")
    if issues != Counter({"ORDINARY_PUBLIC_CLAIM_CONTEXT_UNSUPPORTED": 1,
                          "SOURCE_NOT_ACTUAL_PUBLIC": 1}):
        raise ValueError("Hard failures differ from the retained checkpoint")

    changed = [path for path, pin in protected.items() if digest(Path(path)) != pin]
    if changed or any(digest(Path(path)) != pin for path, pin in pins.items()):
        raise ValueError("Preexisting files changed during bounded audit")
    if digest(LEDGER) != head:
        raise ValueError("Concurrent registry writer; reject this snapshot conclusion")
    # Prove retained prefix and restrict every appended event to this session's
    # permitted ACCESS kind. No source meaning, VERSION/LINK/CONTEXT/ASSIGNMENT.
    prefix = hashlib.sha256()
    with LEDGER.open("rb") as handle:
        remaining = offset
        while remaining:
            data = handle.read(min(65536, remaining))
            if not data:
                raise ValueError("Ledger prefix truncated")
            prefix.update(data)
            remaining -= len(data)
        tail = [json.loads(line)["event"] for line in handle]
    if prefix.hexdigest() != ledger_before or len(tail) != 4:
        raise ValueError("Ledger prefix or expected access count changed")
    if any(
        event["kind"] != "ACCESS"
        or event["session"] != SESSION
        or event["data"]["kind"] != "STRUCTURAL"
        or event["data"]["decision"] != "ALLOWED"
        for event in tail
    ):
        raise ValueError("Unexpected ledger mutation")
    # Full chain validation as well as the final exact-byte CAS.
    registry.events()
    if digest(LEDGER) != head:
        raise ValueError("Registry changed before publication")
    save("attempt_context_matrix.json", rows)
    save("proof_pins.json", pins)
    save("checks.json", {
        "status": "PASS",
        "protected_tracked_files": len(protected),
        "preexisting_tracked_files_changed": changed,
        "report_inventory_contiguous": True,
        "reports_bound_to_original_import": True,
        "current_complete_index_records": audit.current_index_records,
        "index_sha256": INDEX_SHA,
        "original_import_proof_files_verified": audit.proof_files_verified,
        "registry_before_sha256": ledger_before,
        "registry_after_sha256": head,
        "registry_preserved_prefix_bytes": offset,
        "new_structural_access_events": len(tail),
        "new_membership_context_assignment_events": 0,
        "full_registry_chain_validated": True,
    })
    save("summary.json", {
        "status": "BOUNDED_RETAINED_NWS_CONTEXT_GAPS_VERIFIED_NO_RESOLUTION_GRANTED",
        "attempts": len(rows),
        "context_gap_counts": dict(gaps),
        "hard_issue_counts": dict(issues),
        "context_gaps_discharged": 0,
        "nodes_promoted": 0,
        "new_quota_credit": 0,
        "source_bodies_decoded_by_this_audit": 0,
        "new_collection_network_or_model_calls": 0,
        "semantic_inspection": False,
        "scope_limit": "64 pinned import reports, complete current index and original "
        "proof bundle; not an exhaustive search for context evidence elsewhere",
        "next_gate": "Identify source-bound dissemination/completeness proof and review a "
        "non-promoting validation path before any context resolution; no repeat import",
    })
    print("PASS: 64 reports, 19,768 current index records; zero context/eligibility promotion.")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        save("failure.json", {"error_type": type(exc).__name__, "detail": str(exc)})
        raise
