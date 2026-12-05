"""SQLite job/attempt/state ledger for the isolated local research workflow."""

import json
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path
from typing import Literal
from uuid import uuid4

from pydantic import Field

from saferev.claim_contract import ContractModel, ScopedClaim
from saferev.research_contract import (
    Method,
    ResearchPacket,
    ResearchPermit,
    canonical,
    catalog_hash,
    digest,
    validate_catalog,
)

Status = Literal[
    "PENDING",
    "RUNNING",
    "APPLIED",
    "PRESERVED",
    "DEFERRED",
    "NOT_ASSESSED",
    "INACTION",
    "OFFLINE_COMPARISON",
    "REJECTED",
    "FAILED",
    "INTERRUPTED",
]


class Job(ContractModel):
    job_id: str
    catalog_id: str
    packet: ResearchPacket
    permit: ResearchPermit
    method: Method
    status: Status
    outcome: dict[str, object] = Field(default_factory=dict)


def _now() -> str:
    return datetime.now(UTC).isoformat()


def _object(payload: str) -> dict[str, object]:
    value: object = json.loads(payload)
    if not isinstance(value, dict) or any(not isinstance(k, str) for k in value):
        raise ValueError("Invalid persisted research object")
    return value


def job_identity(
    packet: ResearchPacket,
    permit: ResearchPermit,
    workflow_admission: dict[str, object] | None = None,
) -> str:
    """Preserve legacy job identities; optionally bind the full external workflow receipt."""
    identity: dict[str, object] = {
        "packet": packet.model_dump(mode="json"),
        "permit": permit.model_dump(mode="json"),
        "pipeline": "research-pipeline-v1",
    }
    if workflow_admission is not None:
        identity["workflow_admission_sha256"] = digest(workflow_admission)
    return digest(identity)


class ResearchStore:
    def __init__(self, path: Path) -> None:
        if path.is_symlink():
            raise ValueError("Research database cannot be a symlink")
        self.path = path
        path.parent.mkdir(parents=True, exist_ok=True)
        with self._db() as db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS research_catalog (
                    id TEXT PRIMARY KEY, claims TEXT NOT NULL, sha256 TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS research_job (
                    id TEXT PRIMARY KEY, catalog_id TEXT NOT NULL,
                    packet TEXT NOT NULL, permit TEXT NOT NULL, method TEXT NOT NULL,
                    status TEXT NOT NULL, outcome TEXT NOT NULL DEFAULT '{}',
                    created_at TEXT NOT NULL, updated_at TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS research_attempt (
                    id TEXT PRIMARY KEY, job_id TEXT NOT NULL, stage TEXT NOT NULL,
                    request TEXT NOT NULL, status TEXT NOT NULL, response_status INTEGER,
                    failure TEXT, started_at TEXT NOT NULL, ended_at TEXT,
                    UNIQUE(job_id, stage));
                CREATE TABLE IF NOT EXISTS research_chunk (
                    attempt_id TEXT NOT NULL, seq INTEGER NOT NULL, bytes BLOB NOT NULL,
                    PRIMARY KEY(attempt_id, seq));
                CREATE TABLE IF NOT EXISTS research_artifact (
                    job_id TEXT NOT NULL, stage TEXT NOT NULL, payload TEXT NOT NULL,
                    sha256 TEXT NOT NULL, PRIMARY KEY(job_id, stage));
                CREATE TABLE IF NOT EXISTS research_transition (
                    job_id TEXT PRIMARY KEY, catalog_id TEXT NOT NULL,
                    before_json TEXT NOT NULL, after_json TEXT NOT NULL,
                    before_sha256 TEXT NOT NULL, after_sha256 TEXT NOT NULL,
                    outcome TEXT NOT NULL, created_at TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS research_control (
                    id INTEGER PRIMARY KEY CHECK(id=1), stop_requested INTEGER NOT NULL);
                INSERT OR IGNORE INTO research_control VALUES (1, 0);
            """)

    @contextmanager
    def _db(self) -> Iterator[sqlite3.Connection]:
        db = sqlite3.connect(self.path, timeout=5)
        db.row_factory = sqlite3.Row
        try:
            with db:
                yield db
        finally:
            db.close()

    def create_catalog(self, catalog_id: str, claims: list[ScopedClaim]) -> None:
        checked = validate_catalog(claims)
        encoded = canonical([c.model_dump(mode="json") for c in checked]).decode()
        with self._db() as db:
            old = db.execute(
                "SELECT sha256 FROM research_catalog WHERE id=?", (catalog_id,)
            ).fetchone()
            if old is not None:
                if old["sha256"] != catalog_hash(checked):
                    raise ValueError("Existing catalog differs; never reset history implicitly")
                return
            db.execute(
                "INSERT INTO research_catalog VALUES (?,?,?)",
                (catalog_id, encoded, catalog_hash(checked)),
            )

    def catalog(self, catalog_id: str) -> list[ScopedClaim]:
        with self._db() as db:
            row = db.execute(
                "SELECT claims,sha256 FROM research_catalog WHERE id=?", (catalog_id,)
            ).fetchone()
        if row is None:
            raise ValueError("Unknown research catalog")
        decoded: object = json.loads(row["claims"])
        if not isinstance(decoded, list):
            raise ValueError("Invalid catalog storage")
        claims = validate_catalog([ScopedClaim.model_validate(v) for v in decoded])
        if catalog_hash(claims) != row["sha256"]:
            raise ValueError("Catalog integrity failure")
        return claims

    def enqueue(
        self,
        packet: ResearchPacket,
        permit: ResearchPermit,
    ) -> str:
        packet = ResearchPacket.model_validate(packet)
        permit = ResearchPermit.model_validate(permit)
        if packet.material_kind == "REGISTERED_DEVELOPMENT":
            from saferev.research_admission import verify_development_packet

            verify_development_packet(packet)
        return self._enqueue_verified(packet, permit)

    def _enqueue_verified(
        self,
        packet: ResearchPacket,
        permit: ResearchPermit,
        *,
        workflow_admission: dict[str, object] | None = None,
    ) -> str:
        """Persist only after a caller's admission checks; bind any workflow atomically.

        Internal persistence primitive, not an alternative public admission API.
        Domain admission owns its proof verification before calling this method.
        """
        packet = ResearchPacket.model_validate(packet)
        permit = ResearchPermit.model_validate(permit)
        job_id = job_identity(packet, permit, workflow_admission)
        if permit.packet_sha256 != digest(packet.model_dump(mode="json")):
            raise ValueError("Permit/packet mismatch")
        with self._db() as db:
            db.execute("BEGIN IMMEDIATE")
            if db.execute("SELECT 1 FROM research_job WHERE id=?", (job_id,)).fetchone():
                if workflow_admission is not None:
                    saved = db.execute(
                        "SELECT payload,sha256 FROM research_artifact WHERE job_id=? AND stage=?",
                        (job_id, "workflow-admission"),
                    ).fetchone()
                    if (
                        saved is None
                        or saved[0] != canonical(workflow_admission).decode()
                        or (saved[1] != digest(workflow_admission))
                    ):
                        raise ValueError("Existing workflow admission differs or is missing")
                return job_id
            row = db.execute(
                "SELECT claims,sha256 FROM research_catalog WHERE id=?", (permit.catalog_id,)
            ).fetchone()
            if row is None:
                raise ValueError("Unknown research catalog")
            state = validate_catalog([ScopedClaim.model_validate(v) for v in json.loads(row[0])])
            if catalog_hash(state) != row[1]:
                raise ValueError("Catalog integrity failure")
            if permit.expected_state_sha256 != catalog_hash(state):
                raise ValueError("Permit is stale at admission")
            if catalog_hash(packet.prior_claims) != catalog_hash(state):
                raise ValueError("Packet does not bind complete saved prior state")
            db.execute(
                "INSERT OR IGNORE INTO research_job "
                "(id,catalog_id,packet,permit,method,status,created_at,updated_at) "
                "VALUES (?,?,?,?,?,'PENDING',?,?)",
                (
                    job_id,
                    permit.catalog_id,
                    packet.model_dump_json(),
                    permit.model_dump_json(),
                    permit.method,
                    _now(),
                    _now(),
                ),
            )
            if workflow_admission is not None:
                db.execute(
                    "INSERT INTO research_artifact VALUES (?,?,?,?)",
                    (
                        job_id,
                        "workflow-admission",
                        canonical(workflow_admission).decode(),
                        digest(workflow_admission),
                    ),
                )
        return job_id

    def job(self, job_id: str) -> Job:
        with self._db() as db:
            row = db.execute("SELECT * FROM research_job WHERE id=?", (job_id,)).fetchone()
        if row is None:
            raise ValueError("Unknown research job")
        return Job.model_validate(
            dict(
                job_id=row["id"],
                catalog_id=row["catalog_id"],
                packet=ResearchPacket.model_validate_json(row["packet"]),
                permit=ResearchPermit.model_validate_json(row["permit"]),
                method=row["method"],
                status=row["status"],
                outcome=_object(row["outcome"]),
            )
        )

    def jobs(self, limit: int = 50) -> list[Job]:
        if not 1 <= limit <= 500:
            raise ValueError("Job listing limit must be 1..500")
        with self._db() as db:
            ids = [
                str(r[0])
                for r in db.execute(
                    "SELECT id FROM research_job ORDER BY created_at DESC,id LIMIT ?", (limit,)
                )
            ]
        return [self.job(job_id) for job_id in ids]

    def claim_next(self, *, workflow_job_id: str | None = None) -> Job | None:
        with self._db() as db:
            db.execute("BEGIN IMMEDIATE")
            if db.execute("SELECT stop_requested FROM research_control").fetchone()[0]:
                return None
            if workflow_job_id is None:
                row = db.execute(
                    "SELECT id FROM research_job AS job WHERE status='PENDING' AND NOT EXISTS "
                    "(SELECT 1 FROM research_artifact WHERE job_id=job.id "
                    "AND stage='workflow-admission') ORDER BY created_at,id LIMIT 1"
                ).fetchone()
            else:
                row = db.execute(
                    "SELECT id FROM research_job AS job WHERE status='PENDING' AND id=? "
                    "AND EXISTS (SELECT 1 FROM research_artifact WHERE job_id=job.id "
                    "AND stage='workflow-admission')",
                    (workflow_job_id,),
                ).fetchone()
            if row is None:
                return None
            job_id = str(row[0])
            db.execute(
                "UPDATE research_job SET status='RUNNING',updated_at=? WHERE id=?", (_now(), job_id)
            )
        return self.job(job_id)

    def artifact(self, job_id: str, stage: str) -> dict[str, object] | None:
        with self._db() as db:
            row = db.execute(
                "SELECT payload,sha256 FROM research_artifact WHERE job_id=? AND stage=?",
                (job_id, stage),
            ).fetchone()
        if row is None:
            return None
        value = _object(row["payload"])
        if digest(value) != row["sha256"]:
            raise ValueError("Research artifact integrity failure")
        return value

    def save_artifact(self, job_id: str, stage: str, value: dict[str, object]) -> None:
        with self._db() as db:
            old = db.execute(
                "SELECT sha256 FROM research_artifact WHERE job_id=? AND stage=?", (job_id, stage)
            ).fetchone()
            if old is not None:
                if old[0] != digest(value):
                    raise ValueError("Cannot replace a different retained stage artifact")
                return
            db.execute(
                "INSERT INTO research_artifact VALUES (?,?,?,?)",
                (job_id, stage, canonical(value).decode(), digest(value)),
            )

    def start_attempt(self, job_id: str, stage: str, request: dict[str, object]) -> str:
        attempt_id = str(uuid4())
        with self._db() as db:
            db.execute(
                "INSERT INTO research_attempt "
                "(id,job_id,stage,request,status,started_at) VALUES (?,?,?,?,?,?)",
                (attempt_id, job_id, stage, canonical(request).decode(), "STARTED", _now()),
            )
        return attempt_id

    def append_raw(self, attempt_id: str, data: bytes) -> None:
        with self._db() as db:
            count, size = db.execute(
                "SELECT count(*),coalesce(sum(length(bytes)),0) FROM research_chunk "
                "WHERE attempt_id=?",
                (attempt_id,),
            ).fetchone()
            if size + len(data) > 1_000_000:
                raise ValueError("Raw model response exceeds 1 MB; retained prefix preserved")
            db.execute("INSERT INTO research_chunk VALUES (?,?,?)", (attempt_id, count, data))

    def raw(self, attempt_id: str) -> bytes:
        with self._db() as db:
            return b"".join(
                bytes(r[0])
                for r in db.execute(
                    "SELECT bytes FROM research_chunk WHERE attempt_id=? ORDER BY seq",
                    (attempt_id,),
                )
            )

    def end_attempt(
        self,
        attempt_id: str,
        status: str,
        *,
        response_status: int | None = None,
        failure: str | None = None,
    ) -> None:
        with self._db() as db:
            db.execute(
                "UPDATE research_attempt SET status=?,response_status=?,failure=?,ended_at=? "
                "WHERE id=?",
                (status, response_status, failure, _now(), attempt_id),
            )

    def attempts(self, job_id: str) -> list[dict[str, object]]:
        with self._db() as db:
            return [
                dict(r)
                for r in db.execute(
                    "SELECT id,stage,request,status,response_status,failure,started_at,ended_at "
                    "FROM research_attempt WHERE job_id=? ORDER BY started_at,id",
                    (job_id,),
                )
            ]

    def finish(
        self,
        job: Job,
        status: Status,
        outcome: dict[str, object],
        after: list[ScopedClaim] | None = None,
    ) -> None:
        """The state CAS, transition and terminal job status commit or roll back together."""
        with self._db() as db:
            db.execute("BEGIN IMMEDIATE")
            saved = db.execute(
                "SELECT status FROM research_job WHERE id=?", (job.job_id,)
            ).fetchone()
            if saved is None or saved[0] != "RUNNING":
                raise ValueError("Only the claimed job can finish once")
            before = self.catalog(job.catalog_id)
            if after is not None:
                checked = validate_catalog(after)
                changed = db.execute(
                    "UPDATE research_catalog SET claims=?,sha256=? WHERE id=? AND sha256=?",
                    (
                        canonical([c.model_dump(mode="json") for c in checked]).decode(),
                        catalog_hash(checked),
                        job.catalog_id,
                        job.permit.expected_state_sha256,
                    ),
                ).rowcount
                if changed != 1:
                    raise ValueError("Concurrent/stale research state; atomic commit rejected")
            else:
                checked = before
            before_json = canonical([c.model_dump(mode="json") for c in before]).decode()
            after_json = canonical([c.model_dump(mode="json") for c in checked]).decode()
            db.execute(
                "INSERT INTO research_transition VALUES (?,?,?,?,?,?,?,?)",
                (
                    job.job_id,
                    job.catalog_id,
                    before_json,
                    after_json,
                    catalog_hash(before),
                    catalog_hash(checked),
                    canonical(outcome).decode(),
                    _now(),
                ),
            )
            db.execute(
                "UPDATE research_job SET status=?,outcome=?,updated_at=? WHERE id=?",
                (status, canonical(outcome).decode(), _now(), job.job_id),
            )

    def transition(self, job_id: str) -> dict[str, object] | None:
        with self._db() as db:
            row = db.execute(
                "SELECT * FROM research_transition WHERE job_id=?", (job_id,)
            ).fetchone()
        return None if row is None else dict(row)

    def recover(self) -> None:
        """Caller holds exclusive worker lock; do not resample interrupted model calls."""
        with self._db() as db:
            db.execute("BEGIN IMMEDIATE")
            attempts = db.execute(
                "SELECT id,job_id,stage FROM research_attempt WHERE status='STARTED'"
            ).fetchall()
            for attempt in attempts:
                artifact = db.execute(
                    "SELECT payload,sha256 FROM research_artifact WHERE job_id=? AND stage=?",
                    (attempt["job_id"], attempt["stage"]),
                ).fetchone()
                if (
                    artifact is not None
                    and digest(_object(artifact["payload"])) == artifact["sha256"]
                ):
                    db.execute(
                        "UPDATE research_attempt SET status='VALIDATED',ended_at=? WHERE id=?",
                        (_now(), attempt["id"]),
                    )
                    continue
                reason = canonical(
                    {
                        "reason": "Interrupted model call; no automatic resampling",
                        "raw_prefix_retained": True,
                    }
                ).decode()
                db.execute(
                    "UPDATE research_attempt SET status='INTERRUPTED',failure=?,ended_at=? "
                    "WHERE id=?",
                    (reason, _now(), attempt["id"]),
                )
                db.execute(
                    "UPDATE research_job SET status='INTERRUPTED',outcome=?,updated_at=? "
                    "WHERE id=? AND status='RUNNING'",
                    (reason, _now(), attempt["job_id"]),
                )
            db.execute("UPDATE research_job SET status='PENDING' WHERE status='RUNNING'")

    def request_stop(self, stop: bool) -> None:
        with self._db() as db:
            db.execute("UPDATE research_control SET stop_requested=? WHERE id=1", (int(stop),))
