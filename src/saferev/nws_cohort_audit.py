"""Read-only verification of a completed conservative NWS import, never recovery.

Source bodies are hashed, not interpreted. Only structural access logs may follow
the saved commit snapshot. Missing publication/evidence fails explicitly; the
auditor never repairs an index, reimports records or grants eligibility.
"""

import hashlib
import json
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict

from saferev.group_registry import Access, GroupRegistry, VersionRecord
from saferev.mechanical_groups import MetadataNode
from saferev.metadata_index import MAX_INDEX_BYTES, MAX_NODES
from saferev.nws_attachment import NwsAttachmentAssessment
from saferev.nws_cohort import NwsCohortCard


class NwsImportAudit(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    status: Literal["CONSERVATIVE_IMPORT_VERIFIED_NO_ELIGIBILITY"]
    attempts: int
    imported_records: int
    current_index_records: int
    new_link_events: int
    proof_files_verified: int
    registry_snapshot_sha256: str
    audited_registry_sha256: str
    eligible_real_pairs: Literal[0] = 0
    semantic_access: Literal[False] = False


def _digest(path: Path) -> str:
    if path.is_symlink():
        raise ValueError("Audit proof cannot be a symlink")
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _read(path: Path, digest: str, limit: int) -> bytes:
    if path.is_symlink():
        raise ValueError("Audit proof cannot be a symlink")
    with path.open("rb") as handle:
        data = handle.read(limit + 1)
    if len(data) > limit or hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("Audit proof exceeds bound or differs from its pin")
    return data


def _boundary(path: Path, digest: str) -> int:
    """Locate the exact whole-file digest of the immutable committed prefix."""
    running = hashlib.sha256()
    with path.open("rb") as handle:
        for count, line in enumerate(handle, start=1):
            running.update(line)
            if running.copy().hexdigest() == digest:
                return count
    raise ValueError("Committed registry snapshot is not a retained ledger prefix")


def audit_nws_import(
    run: Path,
    *,
    card_path: Path,
    expected_card_sha256: str,
    expected_result_sha256: str,
    registry: GroupRegistry,
    actor: str,
    session: str,
) -> NwsImportAudit:
    """Reproduce metadata publication and commit accounting against retained proofs.

    External card/result pins bind this particular run. Later structural audit logs
    are permitted; version/link/context/assignment or nonstructural access tails
    require a new current-state audit and cannot inherit this completion verdict.
    """
    result_path = run / "result.json"
    head = registry.record_access(
        Access(
            record_ids=[],
            material_paths_hashes={
                str(card_path): expected_card_sha256,
                str(result_path): expected_result_sha256,
            },
            kind="STRUCTURAL",
            purpose="Verify completed conservative NWS import metadata and hashes only",
            allowed_split="structural only",
            decision="ALLOWED",
        ),
        actor=actor,
        role="nws_cohort_audit",
        session=session,
    )
    card = NwsCohortCard.model_validate_json(_read(card_path, expected_card_sha256, 200_000))
    result = json.loads(_read(result_path, expected_result_sha256, 200_000))
    if (
        not isinstance(result, dict)
        or result.get("status") != "CONSERVATIVE_IMPORT_COMMITTED_NO_ELIGIBILITY_GRANTED"
    ):
        raise ValueError("Run has no completed conservative-import result")
    snapshot = result.get("registry_sha256")
    if not isinstance(snapshot, str):
        raise ValueError("Missing commit-snapshot digest")
    boundary = _boundary(registry.path, snapshot)
    events = registry.events()  # validates the complete append-only chain
    if any(e.kind != "ACCESS" or e.data.get("kind") != "STRUCTURAL" for e in events[boundary:]):
        raise ValueError("Later nonstructural or membership events invalidate this snapshot audit")
    candidates = []
    for i, event in enumerate(events[:boundary]):
        material = event.data.get("material_paths_hashes")
        if (
            event.kind == "ACCESS"
            and event.role == "nws_cohort"
            and isinstance(material, dict)
            and str(run / "screening.json") in material
        ):
            candidates.append((i, event))
    if len(candidates) != 1:
        raise ValueError("Unique precommit proof audit is missing or ambiguous")
    start, audit = candidates[0]
    proof_access = Access.model_validate(audit.data)
    if proof_access.kind != "STRUCTURAL" or proof_access.decision != "ALLOWED":
        raise ValueError("Precommit proof audit is not an allowed structural access")
    proofs = proof_access.material_paths_hashes
    if proofs.get(str(card_path)) != expected_card_sha256:
        raise ValueError("Precommit audit belongs to another cohort card")
    required = {
        card.registry_index.path: card.registry_index.sha256,
        str(Path(card.store) / "card.json"): card.body_card_sha256,
        str(Path(card.store) / "result.json"): card.result_sha256,
        **card.dependency_hashes,
    }
    if any(proofs.get(name) != digest for name, digest in required.items()):
        raise ValueError("Precommit audit lacks required source/implementation proofs")
    head = registry.record_access(
        Access(
            record_ids=[],
            material_paths_hashes=proofs,
            kind="STRUCTURAL",
            purpose="Recheck every retained cohort proof without interpreting source bodies",
            allowed_split="structural only",
            decision="ALLOWED",
        ),
        actor=actor,
        role="nws_cohort_audit",
        session=session,
        expected_registry_sha256=head,
    )
    for name, digest in proofs.items():
        if _digest(Path(name)) != digest:
            raise ValueError("Retained cohort proof changed")
    index = result.get("next_metadata_index")
    if (
        not isinstance(index, dict)
        or index.get("path") != str(run / "metadata_index.jsonl")
        or not isinstance(index.get("sha256"), str)
    ):
        raise ValueError("Published complete index pin is missing or belongs to another run")
    index_data = _read(Path(index["path"]), index["sha256"], MAX_INDEX_BYTES)
    if not index_data.endswith(b"\n") or len(index_data.splitlines()) > MAX_NODES:
        raise ValueError("Published metadata index is incomplete or exceeds bounds")
    nodes = [MetadataNode.model_validate_json(line) for line in index_data.splitlines()]
    indexed = {n.version.record_id: n.version for n in nodes}
    versions, _, _, _ = registry._state()
    if len(indexed) != len(nodes) or indexed != versions:
        raise ValueError("Published index does not exactly cover registry versions")
    imported: dict[str, VersionRecord] = {}
    for number, attempt in enumerate(card.all_attempt_ids):
        path = run / f"attempt_{number:03d}.json"
        pin = proofs.get(str(path))
        if pin is None:
            raise ValueError("Attempt report is missing from committed proofs")
        assessment = NwsAttachmentAssessment.model_validate_json(_read(path, pin, 200_000))
        if assessment.attempt_id != attempt:
            raise ValueError("Attempt report inventory is mismatched")
        if assessment.node is not None:
            version = assessment.node.version
            if (
                version.record_id in imported
                or version.source_policy_ready
                or not version.unresolved_membership
            ):
                raise ValueError("Imported node duplicated or improperly promoted")
            imported[version.record_id] = version
    commit_events = events[start + 1 : boundary]
    committed_versions = {
        e.data.get("record_id"): e.data for e in commit_events if e.kind == "VERSION"
    }
    if len(committed_versions) != sum(
        e.kind == "VERSION" for e in commit_events
    ) or committed_versions != {k: v.model_dump(mode="json") for k, v in imported.items()}:
        raise ValueError("Commit version events do not match retained attempts")
    if any(indexed.get(k) != v for k, v in imported.items()):
        raise ValueError("Imported versions differ from published registry state")
    links = sum(e.kind == "LINK" for e in commit_events)
    expected_counts = {
        "all_attempts": len(card.all_attempt_ids),
        "incoming_records": len(imported),
        "retained_existing_records": len(indexed) - len(imported),
        "new_link_events": links,
        "new_assignment_keys": 0,
        "eligible_real_pairs": 0,
        "model_calls": 0,
        "claim_changes": 0,
    }
    if any(
        type(result.get(k)) is not int or result[k] != v for k, v in expected_counts.items()
    ) or any(e.kind in ("ASSIGNMENT", "CONTEXT") for e in commit_events):
        raise ValueError("Saved import counters disagree with actual committed events")
    head = registry.record_access(
        Access(
            record_ids=[],
            material_paths_hashes={
                **proofs,
                str(result_path): expected_result_sha256,
                str(index["path"]): index["sha256"],
            },
            kind="STRUCTURAL",
            purpose="Completed conservative NWS import verification; zero eligibility granted",
            allowed_split="structural only",
            decision="ALLOWED",
        ),
        actor=actor,
        role="nws_cohort_audit",
        session=session,
        expected_registry_sha256=head,
    )
    return NwsImportAudit(
        status="CONSERVATIVE_IMPORT_VERIFIED_NO_ELIGIBILITY",
        attempts=len(card.all_attempt_ids),
        imported_records=len(imported),
        current_index_records=len(indexed),
        new_link_events=links,
        proof_files_verified=len(proofs) + 2,
        registry_snapshot_sha256=snapshot,
        audited_registry_sha256=head,
    )
