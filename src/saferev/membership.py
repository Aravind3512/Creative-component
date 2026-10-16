"""Closed-cohort policy/exposure transaction with pinned inputs and retained receipts.

Assignment uses the unchanged v1 encoding and salt. This does not count eligible
pairs, produce references, grant semantic access or make network requests.
"""

import fcntl
import hashlib
import json
import sqlite3
from collections.abc import Callable
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from saferev.cap_policy import Digest, Text
from saferev.capture_worker import CaptureConfig
from saferev.group_registry import Access, GroupRegistry, VersionRecord
from saferev.mechanical_groups import MetadataNode, token
from saferev.metadata_index import load_registered_index, screen_registered_intake
from saferev.source_acceptance import assess_capture_policy
from saferev.static_acceptance import FilePin

DEPENDENCIES = (
    "src/saferev/registry_snapshot.py",
    "src/saferev/bounded_http.py",
    "src/saferev/membership.py",
    "src/saferev/group_registry.py",
    "src/saferev/mechanical_groups.py",
    "src/saferev/metadata_index.py",
    "src/saferev/source_acceptance.py",
    "src/saferev/fresh_intake.py",
    "src/saferev/static_acceptance.py",
    "src/saferev/static_context.py",
    "src/saferev/capture_binding.py",
    "src/saferev/capture_worker.py",
    "src/saferev/cap_carrier.py",
    "src/saferev/cap_policy.py",
    "src/saferev/cap_validation.py",
    "src/saferev/ipaws_context.py",
    "src/saferev/gtfs_policy.py",
    "src/saferev/wzdx_policy.py",
    "src/saferev/source_schema.py",
    "src/saferev/specs/manifest.json",
    "outputs/source_policies_v1/README.md",
    "outputs/evaluation_protocol_v1/protocol.md",
)


class MembershipCard(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    version: Literal["closed-cohort-membership-v1", "sealed-cohort-membership-v2"]
    capture_store: Text
    config_sha256: Digest
    captures_db_sha256: Digest
    all_attempt_ids: list[Text] = Field(min_length=1, max_length=100)
    registry_index: FilePin
    static_context_card: FilePin | None = None
    sealed_batch: FilePin | None = None
    dependency_hashes: dict[str, Digest]
    gtfs_identity_rule: Literal["dataset_id,zip_sha256,entity_id,content_sha256"]

    @model_validator(mode="after")
    def exact_sets(self) -> "MembershipCard":
        if (self.version == "sealed-cohort-membership-v2") != (self.sealed_batch is not None):
            raise ValueError("Only version 2 requires a separately pinned terminal-batch seal")
        if self.all_attempt_ids != sorted(set(self.all_attempt_ids)):
            raise ValueError("Cohort attempt IDs must be sorted and unique")
        if set(self.dependency_hashes) != set(DEPENDENCIES):
            raise ValueError("Complete exact dependency pins required")
        return self


def _digest(path: Path) -> str:
    if path.is_symlink():
        raise ValueError("Membership proof paths cannot be symlinks")
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _json(path: Path, value: object) -> None:
    with path.open("x") as handle:
        json.dump(value, handle, indent=2, ensure_ascii=False)
        handle.write("\n")
        handle.flush()
        import os

        os.fsync(handle.fileno())


def ingest_closed_cohort(
    card_path: Path,
    *,
    expected_card_sha256: str,
    registry: GroupRegistry,
    run_folder: Path,
    actor: str,
    session: str,
    clock: Callable[[], datetime] = lambda: datetime.now(UTC),
) -> dict[str, object]:
    """Recompute policy, screen the complete index and commit under a digest guard.

    Capture lock is held shared across the operation. The source window must have
    ended; every stored attempt, including failures, is included. Interrupted run
    folders/log tails are retained and never silently reused or repaired.
    """
    run_folder.mkdir(parents=True, exist_ok=False)
    _json(
        run_folder / "pending.json",
        {
            "card_path": str(card_path),
            "card_sha256": expected_card_sha256,
            "started_at": clock().isoformat(),
            "status": "PENDING_NO_SEMANTIC_ACCESS",
        },
    )
    try:
        return _ingest(card_path, expected_card_sha256, registry, run_folder, actor, session, clock)
    except Exception as error:
        _json(
            run_folder / "failure.json",
            {
                "status": "FAILED_OR_INTERRUPTED_EVIDENCE_RETAINED",
                "error_type": type(error).__name__,
                "error": str(error),
            },
        )
        raise


def _ingest(
    card_path: Path,
    expected_card_sha256: str,
    registry: GroupRegistry,
    run_folder: Path,
    actor: str,
    session: str,
    clock: Callable[[], datetime],
) -> dict[str, object]:
    registry.record_access(
        Access(
            record_ids=[],
            material_paths_hashes={str(card_path): expected_card_sha256},
            kind="STRUCTURAL",
            purpose="Closed cohort pinned policy/membership transaction",
            allowed_split="structural only",
            decision="ALLOWED",
        ),
        actor=actor,
        role="membership",
        session=session,
    )
    if card_path.stat().st_size > 100_000 or _digest(card_path) != expected_card_sha256:
        raise ValueError("Membership card differs from external pin or exceeds bound")
    card = MembershipCard.model_validate_json(card_path.read_bytes())
    for path, digest in card.dependency_hashes.items():
        if _digest(Path(path)) != digest:
            raise ValueError(f"Membership dependency changed: {path}")
    store = Path(card.capture_store)
    if store.is_symlink() or (store / "worker.lock").is_symlink():
        raise ValueError("Cohort/lock cannot be symlinks")
    with (store / "worker.lock").open("rb") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_SH | fcntl.LOCK_NB)
        except BlockingIOError as error:
            raise RuntimeError("Active capture; no membership commit") from error
        material = {
            str(store / "config.json"): card.config_sha256,
            str(store / "captures.sqlite"): card.captures_db_sha256,
        }
        registry.record_access(
            Access(
                record_ids=[],
                material_paths_hashes=material,
                kind="STRUCTURAL",
                purpose="Closed cohort configuration and complete receipt inventory",
                allowed_split="structural only",
                decision="ALLOWED",
            ),
            actor=actor,
            role="membership",
            session=session,
        )
        if (
            _digest(store / "config.json") != card.config_sha256
            or _digest(store / "captures.sqlite") != card.captures_db_sha256
        ):
            raise ValueError("Capture configuration/database differs from cohort pin")
        config = CaptureConfig.model_validate_json((store / "config.json").read_bytes())
        if card.version == "closed-cohort-membership-v1" and clock() < config.ends_at:
            raise ValueError("Cohort capture window has not ended")
        if card.sealed_batch is not None:
            from saferev.sealed_membership import verify_sealed_batch

            verify_sealed_batch(
                card.sealed_batch,
                store,
                card.config_sha256,
                card.captures_db_sha256,
                card.all_attempt_ids,
            )
        with closing(
            sqlite3.connect((store / "captures.sqlite").resolve().as_uri() + "?mode=ro", uri=True)
        ) as db:
            attempts = [r[0] for r in db.execute("SELECT id FROM attempts ORDER BY id")]
        if attempts != card.all_attempt_ids:
            raise ValueError("Card does not include every stored attempt")
        old = load_registered_index(
            Path(card.registry_index.path),
            expected_sha256=card.registry_index.sha256,
            registry=registry,
            actor=actor,
            session=session,
        )
        incoming: list[MetadataNode] = []
        proof_hashes = {
            str(card_path): expected_card_sha256,
            card.registry_index.path: card.registry_index.sha256,
            **card.dependency_hashes,
            **material,
        }
        if card.sealed_batch is not None:
            from saferev import sealed_membership

            seal_path = Path(sealed_membership.__file__)
            proof_hashes[str(seal_path)] = _digest(seal_path)
            proof_hashes[card.sealed_batch.path] = card.sealed_batch.sha256
        for index, attempt in enumerate(attempts):
            assessment = assess_capture_policy(
                store,
                attempt,
                expected_config_sha256=card.config_sha256,
                registry=registry,
                actor=actor,
                session=session,
                static_context_card=card.static_context_card,
            )
            policy_path = run_folder / f"policy_{index:03d}.json"
            _json(policy_path, assessment.model_dump(mode="json"))
            proof_hashes[str(policy_path)] = _digest(policy_path)
            proof_hashes.update(assessment.proof_paths_hashes)
            decisions = {r.record_id: r for r in assessment.records}
            for node in assessment.intake.nodes:
                checked = MetadataNode.model_validate(node.model_dump())
                decision = decisions[checked.version.record_id]
                if decision.source_checks_passed:
                    values = checked.version.model_dump()
                    values.update(source_policy_ready=True, unresolved_membership=False, reasons=[])
                    if checked.version.fields.family == "GTFS_RT":
                        scope = assessment.static_scope
                        if scope is None or checked.version.fields.source_identity is None:
                            raise ValueError("Accepted GTFS policy lacks static identity proof")
                        values["fields"]["static_feed_version"] = scope.feed_version
                        values["fields"]["source_identity"] = (
                            scope.dataset_id,
                            scope.zip_sha256,
                            *checked.version.fields.source_identity,
                        )
                    checked.version = VersionRecord.model_validate(values)
                    checked.unknown_scope = False
                    if checked.version.fields.family == "GTFS_RT":
                        identity = checked.version.fields.source_identity
                        assert identity is not None
                        checked.series_keys.append(
                            token(
                                "GTFS_BOUND_SERIES",
                                checked.version.fields.publisher or "",
                                checked.version.fields.stream or "",
                                *identity[:3],
                            )
                        )
                incoming.append(checked)
        native = {key for node in [*old, *incoming] for key in node.native_version_keys}
        for node in incoming:
            if any(parent not in native for parent in node.parent_keys):
                values = node.version.model_dump()
                values.update(
                    source_policy_ready=False,
                    unresolved_membership=True,
                    reasons=[*node.version.reasons, "UNRESOLVED_REFERENCE_MEMBERSHIP"],
                )
                node.version = VersionRecord.model_validate(values)
        # Pin before any registry-dependent screening. Own audit appends must
        # advance this exact head atomically, never adopt a concurrent writer.
        head = _digest(registry.path)
        assignment_count = len(registry._state()[2])
        links = screen_registered_intake(old, incoming, registry=registry)
        old_ids = {n.version.record_id for n in old}
        prior_links = {(e.left, e.right, e.kind, e.evidence): e for e in registry._state()[1]}
        links = [
            prior_links.get((e.left, e.right, e.kind, e.evidence), e)
            if e.left in old_ids and e.right in old_ids
            else e
            for e in links
        ]
        by_id = {n.version.record_id: n for n in [*old, *incoming]}
        # A tested same-series clue between two policy-accepted bound versions
        # resolves redundant scope/ID suspicion, never a native clock conflict.
        for link in links:
            if link.left in old_ids and link.right in old_ids:
                continue
            if link.kind != "POSSIBLE_MIRROR" or link.blocks_reservation:
                continue
            a, b = by_id[link.left], by_id[link.right]
            if (
                a.version.source_policy_ready
                and b.version.source_policy_ready
                and (set(a.series_keys) & set(b.series_keys) or set(a.copy_keys) & set(b.copy_keys))
            ):
                link.resolved = True
        # Keep the complete screening artifact, but do not append unchanged
        # ledger facts again for every later observation of the same cohort.
        delta_links = [
            link
            for link in links
            if prior_links.get((link.left, link.right, link.kind, link.evidence)) != link
        ]
        _json(
            run_folder / "screening.json",
            {
                "links": [e.model_dump(mode="json") for e in links],
                "incoming_record_ids": [n.version.record_id for n in incoming],
            },
        )
        proof_hashes[str(run_folder / "screening.json")] = _digest(run_folder / "screening.json")
        head = registry.record_access(
            Access(
                record_ids=[],
                material_paths_hashes=proof_hashes,
                kind="STRUCTURAL",
                purpose=(
                    "Recomputed source acceptance and complete mechanical screening "
                    "before assignment"
                ),
                allowed_split="structural only",
                decision="ALLOWED",
            ),
            actor=actor,
            role="membership",
            session=session,
            expected_registry_sha256=head,
        )
        # Recheck pins immediately before the guarded mutation; source capture is
        # still locked and the original frozen encoding remains in GroupRegistry.
        for path, digest in proof_hashes.items():
            if _digest(Path(path)) != digest:
                raise ValueError(f"Membership proof changed before commit: {path}")
        if card.sealed_batch is not None:
            verify_sealed_batch(
                card.sealed_batch,
                store,
                card.config_sha256,
                card.captures_db_sha256,
                card.all_attempt_ids,
            )
        commit = registry.ingest_with_receipt(
            [n.version for n in incoming],
            delta_links,
            actor=actor,
            role="membership",
            session=session,
            expected_registry_sha256=head,
        )
        components = commit.components
        index_path = run_folder / "metadata_index.jsonl"
        with index_path.open("x") as output:
            for node in sorted([*old, *incoming], key=lambda n: n.version.record_id):
                output.write(node.model_dump_json() + "\n")
            output.flush()
            import os

            os.fsync(output.fileno())
        result: dict[str, object] = {
            "status": "MEMBERSHIP_COMMITTED_NO_SEMANTIC_ACCESS",
            "card_sha256": expected_card_sha256,
            "all_attempts": len(attempts),
            "incoming_records": len(incoming),
            "components": len(components),
            "new_assignment_keys": commit.assignment_count - assignment_count,
            "new_link_events": len(delta_links),
            "component_statuses": [c.status for c in components],
            "registry_sha256": commit.registry_sha256,
            "next_metadata_index": {"path": str(index_path), "sha256": _digest(index_path)},
            "eligible_real_pairs": 0,
            "model_calls": 0,
            "limits": (
                "Membership is not pair quota eligibility, semantic truth "
                "or enforced role isolation"
            ),
        }
        _json(run_folder / "result.json", result)
        return result
