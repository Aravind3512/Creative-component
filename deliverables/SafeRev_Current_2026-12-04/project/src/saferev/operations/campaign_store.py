"""Durable finite campaign reservations; no network or model authority."""

import os
import sqlite3
from abc import ABC, abstractmethod
from collections.abc import Iterator
from contextlib import AbstractContextManager, contextmanager
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Literal
from urllib.parse import urlparse
from uuid import uuid4

from pydantic import AwareDatetime, Field, StrictInt

from saferev.claim_contract import Checksum, ContractModel
from saferev.operations.campaign import CampaignPlan, Cycle, campaign_sha, cycles
from saferev.operations.database import Connection, Row
from saferev.operations.postgres import PostgresStore, server_clock

SCHEMA = """
CREATE TABLE op_collection_meta(key TEXT PRIMARY KEY,value TEXT NOT NULL);
INSERT INTO op_collection_meta VALUES('schema','1');
CREATE TABLE op_collection_campaign(
 id TEXT PRIMARY KEY,sha TEXT UNIQUE NOT NULL,plan TEXT NOT NULL,approval_sha TEXT,
 charged_requests INTEGER NOT NULL DEFAULT 0,charged_transport BIGINT NOT NULL DEFAULT 0,
 charged_decoded BIGINT NOT NULL DEFAULT 0,last_clock TEXT);
CREATE TABLE op_collection_cycle(
 id TEXT PRIMARY KEY,campaign TEXT NOT NULL REFERENCES op_collection_campaign(id),
 ordinal INTEGER NOT NULL,cycle TEXT NOT NULL,due_at TEXT NOT NULL,ends_at TEXT NOT NULL,
 status TEXT NOT NULL DEFAULT 'PENDING',lease TEXT,expires TEXT,completion TEXT,
 UNIQUE(campaign,ordinal));
"""


class CycleLease(ContractModel):
    campaign_sha256: Checksum
    cycle: Cycle
    lease: str = Field(min_length=1, max_length=100)
    expires_at: AwareDatetime


class CycleCompletion(ContractModel):
    status: Literal["CAPTURED", "PARTIAL", "FAILED", "INTERRUPTED", "EXPIRED"]
    dispatch_attempts: StrictInt = Field(ge=0, le=4)
    transport_bytes: StrictInt = Field(ge=0, le=80_000_000)
    decoded_bytes: StrictInt = Field(ge=0, le=80_000_000)
    error_type: str | None = Field(default=None, max_length=100)
    proof_sha256: Checksum | None = None


class CampaignLedger(ABC):
    project_url: str | None = None

    def __init__(self, identifier: str) -> None:
        self.identifier = identifier
        with self._db() as db:
            self._bound(db)

    @abstractmethod
    def _db(self, *, write: bool = False) -> AbstractContextManager[Connection]: ...

    def _clock(self, db: Connection, now: datetime) -> datetime:
        if now.tzinfo is None or now.utcoffset() is None:
            raise ValueError("Aware controller clock required")
        return now.astimezone(UTC)

    def _bound(self, db: Connection) -> CampaignPlan:
        marker = db.execute("SELECT value FROM op_collection_meta WHERE key='schema'").fetchone()
        row = db.execute(
            "SELECT sha,plan FROM op_collection_campaign WHERE id=?", (self.identifier,)
        ).fetchone()
        if marker is None or marker[0] != "1" or row is None:
            raise ValueError("Existing compatible campaign ledger required")
        plan = CampaignPlan.model_validate_json(row[1])
        if campaign_sha(plan) != row[0] or plan.campaign_id != self.identifier:
            raise ValueError("Retained campaign plan differs from binding")
        return plan

    @property
    def plan(self) -> CampaignPlan:
        with self._db() as db:
            return self._bound(db)

    @staticmethod
    def _initialize(db: Connection, plan: CampaignPlan) -> None:
        plan = CampaignPlan.model_validate(plan)
        previous = db.execute(
            "SELECT 1 FROM op_collection_campaign WHERE id=?", (plan.campaign_id,)
        ).fetchone()
        db.execute(
            "INSERT INTO op_collection_campaign(id,sha,plan) VALUES(?,?,?) ON "
            "CONFLICT(id) DO NOTHING",
            (plan.campaign_id, campaign_sha(plan), plan.model_dump_json()),
        )
        row = db.execute(
            "SELECT sha,plan FROM op_collection_campaign WHERE id=?", (plan.campaign_id,)
        ).fetchone()
        if (
            row is None
            or row[0] != campaign_sha(plan)
            or CampaignPlan.model_validate_json(row[1]) != plan
        ):
            raise ValueError("Campaign identity already binds a different plan")
        existing = db.execute(
            "SELECT count(*) FROM op_collection_cycle WHERE campaign=?", (plan.campaign_id,)
        ).fetchone()
        expected = cycles(plan)
        if existing is None:
            raise ValueError("Campaign cycle count missing")
        if previous is not None:
            saved = [
                Cycle.model_validate_json(r[0])
                for r in db.execute(
                    "SELECT cycle FROM op_collection_cycle WHERE campaign=? ORDER BY ordinal",
                    (plan.campaign_id,),
                )
            ]
            if saved != expected:
                raise ValueError("Existing campaign cycle inventory differs")
            return
        # New header and full schedule are inserted in the caller's one transaction.
        for cycle in expected:
            db.execute(
                "INSERT INTO "
                "op_collection_cycle(id,campaign,ordinal,cycle,due_at,ends_at) VALUES(?,?,?,?,?,?)",
                (
                    cycle.id,
                    plan.campaign_id,
                    cycle.index,
                    cycle.model_dump_json(),
                    cycle.due_at.isoformat(),
                    cycle.ends_at.isoformat(),
                ),
            )

    @staticmethod
    def _cycle(row: Row, plan: CampaignPlan) -> Cycle:
        expected = cycles(plan)
        ordinal = row["ordinal"]
        if not isinstance(ordinal, int) or not 0 <= ordinal < len(expected):
            raise ValueError("Retained cycle ordinal differs")
        cycle = expected[ordinal]
        if (
            row["id"] != cycle.id
            or Cycle.model_validate_json(row["cycle"]) != cycle
            or datetime.fromisoformat(row["due_at"]) != cycle.due_at
            or datetime.fromisoformat(row["ends_at"]) != cycle.ends_at
        ):
            raise ValueError("Retained cycle differs from finite plan")
        return cycle

    def claim(self, now: datetime, *, approval_sha256: str) -> CycleLease | None:
        if len(approval_sha256) != 64 or any(c not in "0123456789abcdef" for c in approval_sha256):
            raise ValueError("Externally pinned approval SHA required")
        with self._db(write=True) as db:
            plan = self._bound(db)
            now = self._clock(db, now)
            row = db.execute(
                "SELECT * FROM op_collection_campaign WHERE id=?", (self.identifier,)
            ).fetchone()
            if row is None:
                raise ValueError("Campaign missing")
            for key, maximum in (
                ("charged_requests", plan.max_requests),
                ("charged_transport", plan.max_transport_total_bytes),
                ("charged_decoded", plan.max_decoded_total_bytes),
            ):
                if type(row[key]) is not int or not 0 <= row[key] <= maximum:
                    raise ValueError("Retained campaign budget accounting is invalid")
            if row["approval_sha"] not in (None, approval_sha256):
                raise ValueError("Campaign already binds a different approval")
            if row["last_clock"] and now < datetime.fromisoformat(row["last_clock"]):
                raise ValueError("Controller clock moved backwards")
            running = db.execute(
                "SELECT expires FROM op_collection_cycle WHERE status='RUNNING'"
            ).fetchone()
            if running:
                if now >= datetime.fromisoformat(running[0]):
                    raise RuntimeError(
                        "Unresolved expired campaign cycle blocks dispatch; inspect retained "
                        "capture"
                    )
                return None
            db.execute(
                "UPDATE op_collection_campaign SET approval_sha=?,last_clock=? WHERE id=?",
                (approval_sha256, now.isoformat(), self.identifier),
            )
            db.execute(
                "UPDATE op_collection_cycle SET status='MISSED' WHERE campaign=? AND "
                "status='PENDING' AND ends_at<=?",
                (self.identifier, now.isoformat()),
            )
            pending = db.execute(
                "SELECT * FROM op_collection_cycle WHERE campaign=? AND status='PENDING' "
                "AND due_at<=? ORDER BY ordinal LIMIT 1",
                (self.identifier, now.isoformat()),
            ).fetchone()
            if pending is None:
                return None
            cycle = self._cycle(pending, plan)
            requests = len(cycle.families)
            transport = requests * plan.max_transport_response_bytes
            decoded = requests * plan.max_decoded_response_bytes
            if (
                row["charged_requests"] + requests > plan.max_requests
                or row["charged_transport"] + transport > plan.max_transport_total_bytes
                or row["charged_decoded"] + decoded > plan.max_decoded_total_bytes
            ):
                db.execute(
                    "UPDATE op_collection_cycle SET status='BUDGET_BLOCKED' WHERE "
                    "campaign=? AND status='PENDING'",
                    (self.identifier,),
                )
                return None
            # Reserve full worst-case bounds before dispatch. Never refund uncertain bytes/requests.
            db.execute(
                "UPDATE op_collection_campaign SET "
                "charged_requests=charged_requests+?,charged_transport=charged_transport+?,"
                "charged_decoded=charged_decoded+? WHERE id=?",
                (requests, transport, decoded, self.identifier),
            )
            lease = CycleLease(
                campaign_sha256=campaign_sha(plan),
                cycle=cycle,
                lease=str(uuid4()),
                expires_at=min(cycle.ends_at, now + timedelta(seconds=plan.max_wall_seconds)),
            )
            db.execute(
                "UPDATE op_collection_cycle SET status='RUNNING',lease=?,expires=? WHERE id=?",
                (lease.lease, lease.expires_at.isoformat(), cycle.id),
            )
            return lease

    def finish(
        self, item: CycleLease, completion: CycleCompletion, now: datetime
    ) -> CycleCompletion:
        item, completion = (
            CycleLease.model_validate(item),
            CycleCompletion.model_validate(completion),
        )
        with self._db(write=True) as db:
            plan = self._bound(db)
            now = self._clock(db, now)
            row = db.execute(
                "SELECT * FROM op_collection_cycle WHERE id=? AND campaign=?",
                (item.cycle.id, self.identifier),
            ).fetchone()
            if (
                item.campaign_sha256 != campaign_sha(plan)
                or row is None
                or row["status"] != "RUNNING"
                or row["lease"] != item.lease
                or self._cycle(row, plan) != item.cycle
                or datetime.fromisoformat(row["expires"]) != item.expires_at
            ):
                raise ValueError("Stale or changed campaign lease")
            header = db.execute(
                "SELECT last_clock FROM op_collection_campaign WHERE id=?", (self.identifier,)
            ).fetchone()
            if header is None or now < datetime.fromisoformat(header[0]):
                raise ValueError("Controller clock moved backwards")
            count = len(item.cycle.families)
            if completion.status == "CAPTURED" and (
                completion.dispatch_attempts != count or completion.proof_sha256 is None
            ):
                raise ValueError(
                    "Completed capture requires all reserved requests and retained proof"
                )
            if (
                completion.dispatch_attempts > count
                or completion.transport_bytes > count * plan.max_transport_response_bytes
                or completion.decoded_bytes > count * plan.max_decoded_response_bytes
            ):
                raise ValueError("Capture accounting exceeds reserved bounds")
            if now >= item.expires_at:
                completion = CycleCompletion.model_validate(
                    completion.model_dump() | {"status": "EXPIRED"}
                )
            db.execute(
                "UPDATE op_collection_cycle SET "
                "status=?,lease=NULL,expires=NULL,completion=? WHERE id=?",
                (completion.status, completion.model_dump_json(), item.cycle.id),
            )
            db.execute(
                "UPDATE op_collection_campaign SET last_clock=? WHERE id=?",
                (now.isoformat(), self.identifier),
            )
            return completion

    def inspect(self) -> dict[str, object]:
        with self._db() as db:
            plan = self._bound(db)
            row = db.execute(
                "SELECT charged_requests,charged_transport,charged_decoded FROM "
                "op_collection_campaign WHERE id=?",
                (self.identifier,),
            ).fetchone()
            if row is None:
                raise ValueError("Campaign missing")
            counts = {
                r[0]: r[1]
                for r in db.execute(
                    "SELECT status,count(*) FROM op_collection_cycle WHERE campaign=? "
                    "GROUP BY status",
                    (self.identifier,),
                )
            }
            return {
                "campaign_sha256": campaign_sha(plan),
                "charged_requests": row[0],
                "charged_transport_bytes": row[1],
                "charged_decoded_bytes": row[2],
                "cycles": counts,
            }


class LocalCampaignLedger(CampaignLedger):
    def __init__(self, path: Path, identifier: str) -> None:
        if path.is_symlink() or not path.is_file():
            raise ValueError("Existing isolated campaign database required")
        self.path = path
        super().__init__(identifier)

    @classmethod
    def create(cls, path: Path, plan: CampaignPlan) -> "LocalCampaignLedger":
        plan = CampaignPlan.model_validate(plan)
        path.parent.mkdir(parents=True, exist_ok=True)
        fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_RDWR, 0o600)
        os.close(fd)
        with sqlite3.connect(path) as db:
            db.executescript(SCHEMA)
            db.execute("BEGIN IMMEDIATE")
            cls._initialize(db, plan)
        return cls(path, plan.campaign_id)

    @contextmanager
    def _db(self, *, write: bool = False) -> Iterator[Connection]:
        db = sqlite3.connect(
            self.path.resolve().as_uri() + ("?mode=rw" if write else "?mode=ro"),
            uri=True,
            timeout=5,
        )
        db.row_factory = sqlite3.Row
        try:
            with db:
                db.execute("BEGIN IMMEDIATE" if write else "BEGIN")
                yield db
        finally:
            db.close()


class PostgresCampaignLedger(CampaignLedger):
    def __init__(self, store: PostgresStore, identifier: str, project_url: str) -> None:
        self.store, self.project_url = store, project_url
        super().__init__(identifier)

    def _db(self, *, write: bool = False) -> AbstractContextManager[Connection]:
        return self.store._db(write=write)

    def _clock(self, db: Connection, now: datetime) -> datetime:
        super()._clock(db, now)
        return server_clock(db)

    @classmethod
    def prepare(
        cls, store: PostgresStore, plan: CampaignPlan, project_url: str
    ) -> "PostgresCampaignLedger":
        if plan.project_url != project_url:
            raise ValueError("Campaign/operator project differs")
        with store._db(write=True) as db:
            marker = db.execute(
                "SELECT value FROM op_collection_meta WHERE key='schema'"
            ).fetchone()
            if marker is None or marker[0] != "1":
                raise ValueError("Compatible prepared campaign schema required")
            cls._initialize(db, plan)
        return cls(store, plan.campaign_id, project_url)

    @classmethod
    def from_environment(cls, plan: CampaignPlan) -> "PostgresCampaignLedger":
        parsed = urlparse(os.environ.get("SAFEREV_OPERATIONS_DATABASE_URL", ""))
        ref = (plan.project_url or "").removeprefix("https://").removesuffix(".supabase.co")
        host = parsed.hostname or ""
        if not ref or not (
            host == f"db.{ref}.supabase.co"
            or host.endswith(".pooler.supabase.com")
            and parsed.username == f"postgres.{ref}"
        ):
            raise ValueError("Campaign project does not match the explicit database destination")
        return cls.prepare(
            PostgresStore.from_environment(), plan, "https://" + ref + ".supabase.co"
        )
