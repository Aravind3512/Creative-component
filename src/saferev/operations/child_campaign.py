"""Separate finite NWS child reservations; a root permit never grants child I/O."""

import hashlib
import re
from datetime import datetime, timedelta
from pathlib import Path
from typing import Literal, Self
from uuid import uuid4

from pydantic import AwareDatetime, Field, StrictInt, model_validator

from saferev.claim_contract import Checksum, ContractModel
from saferev.operations.campaign import campaign_sha
from saferev.operations.campaign_store import CampaignLedger, LocalCampaignLedger
from saferev.operations.child_plan import ChildPlan, child_plan_sha
from saferev.operations.database import Connection
from saferev.research_contract import digest

SCHEMA = """
CREATE TABLE op_child_meta(key TEXT PRIMARY KEY,value TEXT NOT NULL);
INSERT INTO op_child_meta VALUES('schema','1');
CREATE TABLE op_child_policy(
 id TEXT PRIMARY KEY,sha TEXT UNIQUE NOT NULL,policy TEXT NOT NULL,approval_sha TEXT,
 requests INTEGER NOT NULL DEFAULT 0,transport BIGINT NOT NULL DEFAULT 0,
 decoded BIGINT NOT NULL DEFAULT 0,last_clock TEXT);
CREATE TABLE op_child_cycle(
 policy TEXT NOT NULL REFERENCES op_child_policy(id),cycle TEXT NOT NULL,
 plan_sha TEXT NOT NULL,lease TEXT NOT NULL,status TEXT NOT NULL,receipt_sha TEXT,
 PRIMARY KEY(policy,cycle));
"""
PIN_FILES = (
    "child_campaign.py",
    "child_capture.py",
    "child_plan.py",
    "root_context.py",
    "collection.py",
    "../bounded_http.py",
)


def child_implementation() -> dict[str, str]:
    root = Path(__file__).parent
    return {name: hashlib.sha256((root / name).read_bytes()).hexdigest() for name in PIN_FILES}


class ChildPolicy(ContractModel):
    version: Literal["nws-child-campaign-v1"] = "nws-child-campaign-v1"
    identifier: str = Field(pattern=r"^[A-Za-z0-9_-]{1,64}$")
    root_campaign_sha256: Checksum
    starts_at: AwareDatetime
    ends_at: AwareDatetime
    selection_limit: StrictInt = Field(ge=1, le=20)
    max_requests: StrictInt = Field(ge=1, le=13440)
    max_transport_response_bytes: StrictInt = Field(ge=1, le=5_000_000)
    max_decoded_response_bytes: StrictInt = Field(ge=1, le=5_000_000)
    max_transport_total_bytes: StrictInt = Field(ge=1, le=100_000_000_000)
    max_decoded_total_bytes: StrictInt = Field(ge=1, le=100_000_000_000)
    timeout_seconds: StrictInt = Field(ge=1, le=20, default=10)
    max_wall_seconds: StrictInt = Field(ge=1, le=120, default=60)
    project_url: str | None = None
    destination: str | None = None
    implementation: dict[str, Checksum]
    selection: Literal["CURRENT_ADVERTISED_PREFIX_ONLY_NO_ANCESTOR"] = (
        "CURRENT_ADVERTISED_PREFIX_ONLY_NO_ANCESTOR"
    )
    retries: Literal[0] = 0
    model_calls: Literal[0] = 0
    storage_requests: Literal[0] = 0
    redirects: Literal[False] = False
    automatic_renewal: Literal[False] = False

    @model_validator(mode="after")
    def finite(self) -> Self:
        if (
            self.starts_at.utcoffset() != timedelta(0)
            or self.ends_at.utcoffset() != timedelta(0)
            or not timedelta(0) < self.ends_at - self.starts_at <= timedelta(days=7)
            or self.max_transport_response_bytes > self.max_transport_total_bytes
            or self.max_decoded_response_bytes > self.max_decoded_total_bytes
            or set(self.implementation) != set(PIN_FILES)
        ):
            raise ValueError("Finite UTC child bounds and complete implementation pins required")
        if self.project_url is not None and not re.fullmatch(
            r"https://[a-z0-9]{10,40}\.supabase\.co", self.project_url
        ):
            raise ValueError("Canonical child operator project required")
        if self.destination is not None and not Path(self.destination).is_absolute():
            raise ValueError("Explicit absolute private child destination required")
        return self


def child_policy_sha(policy: ChildPolicy) -> str:
    return digest(policy.model_dump(mode="json"))


class ChildApproval(ContractModel):
    version: Literal["finite-child-approval-v1"] = "finite-child-approval-v1"
    mode: Literal["AUTHORED_OFFLINE", "EXPLICIT_FINITE_CHILD_CAPTURE"]
    policy_sha256: Checksum
    scope: Literal["NWS_CURRENT_ADVERTISED_CAP_ONLY"] = "NWS_CURRENT_ADVERTISED_CAP_ONLY"


class ChildReservation(ContractModel):
    policy_sha256: Checksum
    cycle_id: Checksum
    plan_sha256: Checksum
    lease: str = Field(min_length=1, max_length=100)
    reserved_at: AwareDatetime
    ends_at: AwareDatetime


class ChildLedger:
    """Shares the parent's transaction/clock, including PostgreSQL advisory locking."""

    def __init__(self, parent: CampaignLedger, identifier: str) -> None:
        self.parent, self.identifier = parent, identifier
        with parent._db() as db:
            self._bound(db)

    @classmethod
    def prepare(cls, parent: CampaignLedger, policy: ChildPolicy) -> "ChildLedger":
        # New immutable snapshot; unchecked copies/dicts cannot mutate during SQL I/O.
        policy = ChildPolicy.model_validate_json(policy.model_dump_json())
        plan = parent.plan
        if (
            policy.root_campaign_sha256 != campaign_sha(plan)
            or not plan.starts_at <= policy.starts_at < policy.ends_at <= plan.ends_at
            or policy.project_url != plan.project_url
        ):
            raise ValueError("Child policy differs from its finite parent/project")
        with parent._db(write=True) as db:
            if isinstance(parent, LocalCampaignLedger):
                exists = db.execute(
                    "SELECT name FROM sqlite_master WHERE type='table' AND name='op_child_meta'"
                ).fetchone()
                if exists is None:
                    for statement in SCHEMA.split(";"):
                        if statement.strip():
                            db.execute(statement)
            marker = db.execute("SELECT value FROM op_child_meta WHERE key='schema'").fetchone()
            if marker is None or marker[0] != "1":
                raise ValueError("Prepared compatible child schema required")
            db.execute(
                "INSERT INTO op_child_policy(id,sha,policy) VALUES(?,?,?) "
                "ON CONFLICT(id) DO NOTHING",
                (policy.identifier, child_policy_sha(policy), policy.model_dump_json()),
            )
            row = db.execute("SELECT sha FROM op_child_policy WHERE id=?", (policy.identifier,))
            saved = row.fetchone()
            if saved is None or saved[0] != child_policy_sha(policy):
                raise ValueError("Child identifier already binds a different policy")
        return cls(parent, policy.identifier)

    def _bound(self, db: Connection) -> ChildPolicy:
        marker = db.execute("SELECT value FROM op_child_meta WHERE key='schema'").fetchone()
        row = db.execute("SELECT sha,policy FROM op_child_policy WHERE id=?", (self.identifier,))
        saved = row.fetchone()
        if marker is None or marker[0] != "1" or saved is None:
            raise ValueError("Existing compatible child policy required")
        policy = ChildPolicy.model_validate_json(saved[1])
        if policy.identifier != self.identifier or child_policy_sha(policy) != saved[0]:
            raise ValueError("Retained child policy differs from binding")
        if policy.root_campaign_sha256 != campaign_sha(self.parent._bound(db)):
            raise ValueError("Child policy parent changed")
        return policy

    @property
    def policy(self) -> ChildPolicy:
        with self.parent._db() as db:
            return self._bound(db)

    def reserve(
        self, plan: ChildPlan, now: datetime, *, approval_sha256: str
    ) -> ChildReservation | None:
        if not re.fullmatch(r"[0-9a-f]{64}", approval_sha256):
            raise ValueError("External child approval SHA required")
        with self.parent._db(write=True) as db:
            policy = self._bound(db)
            now = self.parent._clock(db, now)
            if not policy.starts_at <= now < policy.ends_at:
                raise ValueError("Child policy expired or not yet active")
            start, end = (
                datetime.fromisoformat(plan.starts_at),
                datetime.fromisoformat(plan.ends_at),
            )
            if not policy.starts_at <= start <= now < end <= policy.ends_at:
                raise ValueError("Child request window differs from policy")
            root = db.execute(
                "SELECT status,campaign FROM op_collection_cycle WHERE id=?", (plan.cycle_id,)
            ).fetchone()
            if (
                root is None
                or root[0] not in {"CAPTURED", "PARTIAL"}
                or root[1] != self.parent.identifier
            ):
                raise ValueError("Terminal parent cycle required")
            row = db.execute(
                "SELECT * FROM op_child_policy WHERE id=?", (self.identifier,)
            ).fetchone()
            if row is None:
                raise ValueError("Child policy missing")
            if row["approval_sha"] not in (None, approval_sha256):
                raise ValueError("Child campaign already binds another approval")
            if row["last_clock"] and now < datetime.fromisoformat(row["last_clock"]):
                raise ValueError("Child clock moved backwards")
            if db.execute("SELECT 1 FROM op_child_cycle WHERE status='RUNNING'").fetchone():
                raise RuntimeError("Unresolved child acquisition blocks dispatch; inspect evidence")
            previous = db.execute(
                "SELECT plan_sha FROM op_child_cycle WHERE policy=? AND cycle=?",
                (self.identifier, plan.cycle_id),
            ).fetchone()
            if previous is not None:
                if previous[0] != child_plan_sha(plan):
                    raise ValueError("Child cycle already binds a different selection")
                return None
            count = len(plan.requests)
            lease = uuid4().hex
            bounds = (
                ("requests", count, policy.max_requests),
                (
                    "transport",
                    count * policy.max_transport_response_bytes,
                    policy.max_transport_total_bytes,
                ),
                (
                    "decoded",
                    count * policy.max_decoded_response_bytes,
                    policy.max_decoded_total_bytes,
                ),
            )
            for key, charge, maximum in bounds:
                if type(row[key]) is not int or not 0 <= row[key] <= maximum:
                    raise ValueError("Invalid retained child accounting")
                if row[key] + charge > maximum:
                    raise PermissionError("Finite child campaign budget exhausted")
            db.execute(
                "UPDATE op_child_policy SET approval_sha=?,last_clock=?,requests=requests+?,"
                "transport=transport+?,decoded=decoded+? WHERE id=?",
                (
                    approval_sha256,
                    now.isoformat(),
                    count,
                    count * policy.max_transport_response_bytes,
                    count * policy.max_decoded_response_bytes,
                    self.identifier,
                ),
            )
            db.execute(
                "INSERT INTO op_child_cycle(policy,cycle,plan_sha,lease,status) "
                "VALUES(?,?,?,?,'RUNNING')",
                (self.identifier, plan.cycle_id, child_plan_sha(plan), lease),
            )
            return ChildReservation(
                policy_sha256=child_policy_sha(policy),
                cycle_id=plan.cycle_id,
                plan_sha256=child_plan_sha(plan),
                lease=lease,
                reserved_at=now,
                ends_at=end,
            )

    def finish(self, item: ChildReservation, status: str, receipt_sha256: str | None) -> None:
        item = ChildReservation.model_validate_json(item.model_dump_json())
        if status not in {"CAPTURED", "PARTIAL", "FAILED", "INTERRUPTED"}:
            raise ValueError("Invalid child completion")
        if receipt_sha256 is not None and not re.fullmatch(r"[0-9a-f]{64}", receipt_sha256):
            raise ValueError("Invalid child receipt SHA")
        with self.parent._db(write=True) as db:
            policy = self._bound(db)
            if child_policy_sha(policy) != item.policy_sha256:
                raise ValueError("Child completion policy changed")
            changed = db.execute(
                "UPDATE op_child_cycle SET status=?,receipt_sha=? WHERE policy=? AND cycle=? "
                "AND plan_sha=? AND lease=? AND status='RUNNING'",
                (
                    status,
                    receipt_sha256,
                    self.identifier,
                    item.cycle_id,
                    item.plan_sha256,
                    item.lease,
                ),
            )
            if changed.rowcount != 1:
                raise ValueError("Stale or terminal child reservation")

    def inspect_cycle(self, cycle_id: str) -> dict[str, object] | None:
        if not re.fullmatch(r"[0-9a-f]{64}", cycle_id):
            raise ValueError("Exact child cycle identity required")
        with self.parent._db() as db:
            self._bound(db)
            row = db.execute(
                "SELECT plan_sha,status,receipt_sha FROM op_child_cycle WHERE policy=? AND cycle=?",
                (self.identifier, cycle_id),
            ).fetchone()
            if row is None:
                return None
            return {"plan_sha256": row[0], "status": row[1], "receipt_sha256": row[2]}
