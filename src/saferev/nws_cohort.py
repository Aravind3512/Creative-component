"""Closed NWS cohort conservative import; no readiness promotion or new assignment.

Failed attempts and advertisement provenance remain in durable reports. Every body
node stays unready. Quarantine and inherited assignment/exposure rules are unchanged;
importing metadata cannot establish benchmark eligibility or semantic access.
"""

import fcntl
import hashlib
import json
import os
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from saferev.cap_policy import Digest, Text
from saferev.group_registry import Access, GroupRegistry
from saferev.mechanical_groups import MetadataNode
from saferev.metadata_index import load_registered_index, screen_registered_intake
from saferev.nws_attachment import assess_nws_attachment
from saferev.nws_body import NWS_BODY_DEPENDENCIES, NwsBodyCard
from saferev.static_acceptance import FilePin

DEPENDENCIES = (
    *NWS_BODY_DEPENDENCIES,
    "src/saferev/nws_body_binding.py",
    "src/saferev/nws_attachment.py",
    "src/saferev/nws_cohort.py",
)


class NwsCohortCard(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    version: Literal["closed-nws-conservative-import-v1"]
    store: Text
    body_card_sha256: Digest
    result_sha256: Digest
    registry_index: FilePin
    all_attempt_ids: list[str] = Field(min_length=1, max_length=64)
    dependency_hashes: dict[str, Digest]

    @model_validator(mode="after")
    def exact_inventory(self) -> "NwsCohortCard":
        if len(set(self.all_attempt_ids)) != len(self.all_attempt_ids) or any(
            len(i) != 32 or any(c not in "0123456789abcdef" for c in i)
            for i in self.all_attempt_ids
        ):
            raise ValueError("Cohort attempt IDs must be unique lowercase identifiers")
        if set(self.dependency_hashes) != set(DEPENDENCIES):
            raise ValueError("Exact current cohort dependency pins required")
        return self


def _digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _read(path: Path, digest: str) -> bytes:
    if path.is_symlink():
        raise ValueError("Cohort proof cannot be a symlink")
    with path.open("rb") as handle:
        data = handle.read(200_001)
    if len(data) > 200_000 or hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("Cohort proof changed or exceeds size bound")
    return data


def _save(path: Path, value: object) -> None:
    with path.open("x") as handle:
        json.dump(value, handle, indent=2)
        handle.write("\n")
        handle.flush()
        os.fsync(handle.fileno())


def ingest_nws_cohort(
    card_path: Path,
    *,
    expected_card_sha256: str,
    registry: GroupRegistry,
    run_folder: Path,
    actor: str,
    session: str,
    clock: Callable[[], datetime] = lambda: datetime.now(UTC),
) -> dict[str, object]:
    """Recompute every attempt and combined links; CAS imports unready metadata.

    Run folders are single-use. A crash after commit but before index publication is
    not rolled back; pending/failure receipts remain and require explicit recovery.
    """
    run_folder.mkdir(parents=True, exist_ok=False)
    _save(
        run_folder / "pending.json",
        {
            "status": "PENDING_CONSERVATIVE_IMPORT",
            "card_path": str(card_path),
            "card_sha256": expected_card_sha256,
            "started_at": clock().isoformat(),
        },
    )
    try:
        return _ingest(card_path, expected_card_sha256, registry, run_folder, actor, session, clock)
    except Exception as error:
        _save(
            run_folder / "failure.json",
            {
                "error_type": type(error).__name__,
                "status": "FAILED_OR_INTERRUPTED_RETAINED; inspect ledger before recovery",
            },
        )
        raise


def _ingest(
    card_path: Path,
    card_sha256: str,
    registry: GroupRegistry,
    run: Path,
    actor: str,
    session: str,
    clock: Callable[[], datetime],
) -> dict[str, object]:
    registry.record_access(
        Access(
            record_ids=[],
            material_paths_hashes={str(card_path): card_sha256},
            kind="STRUCTURAL",
            purpose="Pinned complete NWS conservative import",
            allowed_split="structural only",
            decision="ALLOWED",
        ),
        actor=actor,
        role="nws_cohort",
        session=session,
    )
    card = NwsCohortCard.model_validate_json(_read(card_path, card_sha256))
    for name, digest in card.dependency_hashes.items():
        if Path(name).is_symlink() or _digest(Path(name)) != digest:
            raise ValueError("NWS cohort implementation dependency changed")
    store = Path(card.store)
    if store.is_symlink() or (store / "capture.lock").is_symlink():
        raise ValueError("NWS cohort store/lock cannot be symlinks")
    with (store / "capture.lock").open("rb") as lock:
        fcntl.flock(lock, fcntl.LOCK_SH | fcntl.LOCK_NB)
        body_card = NwsBodyCard.model_validate_json(
            _read(store / "card.json", card.body_card_sha256)
        )
        if clock() < body_card.ends_at:
            raise ValueError("NWS cohort window has not ended")
        summary = json.loads(_read(store / "result.json", card.result_sha256))
        attempts = summary.get("attempts") if isinstance(summary, dict) else None
        if (
            not isinstance(attempts, list)
            or [r.get("id") if isinstance(r, dict) else None for r in attempts]
            != card.all_attempt_ids
        ):
            raise ValueError("NWS card must include every controller attempt in order")
        old = load_registered_index(
            Path(card.registry_index.path),
            expected_sha256=card.registry_index.sha256,
            registry=registry,
            actor=actor,
            session=session,
        )
        incoming: list[MetadataNode] = []
        materials = {
            str(card_path): card_sha256,
            str(store / "result.json"): card.result_sha256,
            str(store / "card.json"): card.body_card_sha256,
            card.registry_index.path: card.registry_index.sha256,
            **card.dependency_hashes,
        }
        for index, attempt in enumerate(card.all_attempt_ids):
            assessment = assess_nws_attachment(
                store,
                attempt,
                expected_card_sha256=card.body_card_sha256,
                registry_index=card.registry_index,
                registry=registry,
                actor=actor,
                session=session,
            )
            path = run / f"attempt_{index:03d}.json"
            _save(path, assessment.model_dump(mode="json"))
            materials.update(assessment.proof_paths_hashes)
            materials[str(path)] = _digest(path)
            if assessment.node is not None:
                node = assessment.node
                if node.version.source_policy_ready or not node.version.unresolved_membership:
                    raise ValueError("Conservative import cannot promote source-policy readiness")
                incoming.append(node)
        # All structural appends are complete. Pin before any final screening,
        # and advance only this exact head through the audit and guarded commit.
        head = _digest(registry.path)
        if any(c.proposed_assignment is not None for c in registry.components()):
            raise ValueError("Conservative import cannot trigger unrelated pending assignments")
        assignment_count = len(registry._state()[2])
        links = screen_registered_intake(old, incoming, registry=registry)
        old_ids = {n.version.record_id for n in old}
        prior = {(e.left, e.right, e.kind, e.evidence): e for e in registry._state()[1]}
        links = [
            prior.get((e.left, e.right, e.kind, e.evidence), e)
            if e.left in old_ids and e.right in old_ids
            else e
            for e in links
        ]
        # The full screening stays in the run artifact. Existing identical ledger
        # facts need no duplicate LINK event; retain only new/changed facts here.
        delta_links = [e for e in links if prior.get((e.left, e.right, e.kind, e.evidence)) != e]
        _save(
            run / "screening.json",
            {
                "links": [e.model_dump(mode="json") for e in links],
                "incoming_record_ids": [n.version.record_id for n in incoming],
            },
        )
        materials[str(run / "screening.json")] = _digest(run / "screening.json")
        head = registry.record_access(
            Access(
                record_ids=[],
                material_paths_hashes=materials,
                kind="STRUCTURAL",
                purpose="Complete old+all-fresh NWS metadata links; no readiness promotion",
                allowed_split="structural only",
                decision="ALLOWED",
            ),
            actor=actor,
            role="nws_cohort",
            session=session,
            expected_registry_sha256=head,
        )
        for name, digest in materials.items():
            if Path(name).is_symlink() or _digest(Path(name)) != digest:
                raise ValueError("NWS cohort proof changed before commit")
        commit = registry.ingest_with_receipt(
            [n.version for n in incoming],
            delta_links,
            actor=actor,
            role="nws_cohort",
            session=session,
            expected_registry_sha256=head,
        )
        if commit.assignment_count != assignment_count:
            raise RuntimeError("Unexpected assignment event; retain ledger for investigation")
        index_path = run / "metadata_index.jsonl"
        with index_path.open("x") as handle:
            for node in sorted([*old, *incoming], key=lambda n: n.version.record_id):
                handle.write(node.model_dump_json() + "\n")
            handle.flush()
            os.fsync(handle.fileno())
        result: dict[str, object] = {
            "status": "CONSERVATIVE_IMPORT_COMMITTED_NO_ELIGIBILITY_GRANTED",
            "all_attempts": len(attempts),
            "incoming_records": len(incoming),
            "retained_existing_records": len(old),
            "new_assignment_keys": 0,
            "new_link_events": len(delta_links),
            "registry_sha256": commit.registry_sha256,
            "component_statuses": [c.status for c in commit.components],
            "next_metadata_index": {"path": str(index_path), "sha256": _digest(index_path)},
            "eligible_real_pairs": 0,
            "model_calls": 0,
            "claim_changes": 0,
        }
        _save(run / "result.json", result)
        return result
