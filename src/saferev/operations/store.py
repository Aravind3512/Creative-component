"""Explicit, isolated local operational ledger; reference for the hosted adapter.

Construction is read-only. Only create() initializes a new database, and it refuses
existing non-operational databases. It never opens a historical research store.
"""

import sqlite3
from abc import ABC, abstractmethod
from collections.abc import Iterator
from contextlib import AbstractContextManager, contextmanager
from datetime import UTC, datetime, timedelta
from pathlib import Path
from uuid import uuid4

from saferev.operations.contracts import (
    Annotation,
    Family,
    Observation,
    PublicSnapshot,
    PublishedRecord,
    Status,
    Verification,
    WorkItem,
)
from saferev.operations.database import Connection
from saferev.operations.domain import check_annotation, verify_raw_observation
from saferev.research_contract import canonical, digest
from saferev.research_model import parse_json


def object_json(text: str) -> dict[str, str]:
    value = parse_json(text)
    if not isinstance(value, dict) or any(not isinstance(v, str) for v in value.values()):
        raise ValueError("Expected operational string map")
    return {str(k): str(v) for k, v in value.items()}


class OperationalLedger(ABC):
    """One ingestion/stage/finalization policy, with backend-owned transactions."""

    @abstractmethod
    def _db(self, *, write: bool = False) -> AbstractContextManager[Connection]: ...

    def seed_wzdx_prior(self, observation: Observation, raw: bytes) -> None:
        """Initialize one empty catalog from an older, byte-verified source view.

        This records a source-derived starting state for a bounded development pair;
        it is not a claim of complete older history or an LLM judgment.
        """
        observation = verify_raw_observation(observation, raw)
        if observation.family != "WZDX" or observation.material != "OPERATIONAL_CAPTURE":
            raise PermissionError("Only a real WZDx source can seed this demo baseline")
        if observation.blockers:
            raise ValueError("Blocked source cannot seed a known baseline")
        with self._db(write=True) as db:
            occupied = db.execute(
                "SELECT 1 FROM op_catalog WHERE entity=?", (observation.native_key,)
            ).fetchone()
            jobs = db.execute(
                "SELECT 1 FROM op_job WHERE entity=?", (observation.native_key,)
            ).fetchone()
            if occupied or jobs:
                raise ValueError("Demo baseline already exists or has queued history")
            db.execute(
                "INSERT INTO op_identity(native_key,entity) VALUES(?,?)",
                (observation.native_key, observation.native_key),
            )
            db.execute(
                "INSERT INTO op_catalog(entity,fields,scope,sha) VALUES(?,?,?,?)",
                (
                    observation.native_key,
                    canonical(observation.fields).decode(),
                    canonical(observation.scope).decode(),
                    digest(observation.fields),
                ),
            )

    def ingest(self, observation: Observation) -> str | None:
        observation = Observation.model_validate(observation)
        with self._db(write=True) as db:
            return self._ingest(db, observation)

    def _ingest(self, db: Connection, observation: Observation) -> str | None:
        observation = Observation.model_validate(observation)
        entity = observation.native_key
        blockers = list(observation.blockers)
        if observation.predecessors:
            parents = db.execute(
                "SELECT DISTINCT entity FROM op_identity WHERE native_key IN ("
                + ",".join("?" for _ in observation.predecessors)
                + ")",
                observation.predecessors,
            ).fetchall()
            if len(observation.predecessors) == len(parents) == 1:
                entity = parents[0][0]
                parent_job = db.execute(
                    "SELECT blockers FROM op_job "
                    "WHERE json_extract(observation,'$.native_key')=? "
                    "ORDER BY rowid DESC LIMIT 1",
                    (observation.predecessors[0],),
                ).fetchone()
                if parent_job is None or parse_json(parent_job[0]):
                    blockers.append("Retained predecessor has unresolved context")
            else:
                blockers.append("Missing or ambiguous retained predecessor")
        if observation.source_time > observation.collected_at + timedelta(minutes=5):
            blockers.append("Source clock is ahead of collection")
        previous = db.execute(
            "SELECT observation FROM op_seen WHERE entity=? "
            "ORDER BY op_source_clock(json_extract(observation,'$.source_time')) DESC, "
            "rowid DESC LIMIT 1",
            (entity,),
        ).fetchone()
        if previous:
            old = Observation.model_validate_json(previous[0])
            if observation.source_time < old.source_time:
                blockers.append("Out-of-order source clock")
            if old.source_time == observation.source_time and (
                old.content_sha256() != observation.content_sha256()
            ):
                blockers.append("Conflicting content at the same source clock")
        existing_identity = db.execute(
            "SELECT entity FROM op_identity WHERE native_key=?",
            (observation.native_key,),
        ).fetchone()
        if existing_identity is not None and existing_identity[0] != entity:
            raise ValueError("Conflicting native source identity")
        db.execute(
            "INSERT INTO op_identity(native_key,entity) VALUES(?,?) "
            "ON CONFLICT(native_key) DO NOTHING",
            (observation.native_key, entity),
        )
        observation_json = observation.model_dump_json()
        seen_id = digest(
            {
                "native": observation.native_key,
                "time": observation.source_time.isoformat(),
                "raw": observation.raw_sha256,
                "content": observation.content_sha256(),
            }
        )
        db.execute(
            "INSERT INTO op_seen(id,entity,observation) VALUES(?,?,?) ON CONFLICT(id) DO NOTHING",
            (seen_id, entity, observation_json),
        )
        if previous and not blockers and old.content_sha256() == observation.content_sha256():
            return None
        job = digest(
            {
                "entity": entity,
                "time": observation.source_time.isoformat(),
                "content": observation.content_sha256(),
            }
        )
        db.execute(
            "INSERT INTO op_job(id,entity,family,observation,blockers) "
            "VALUES(?,?,?,?,?) ON CONFLICT(id) DO NOTHING",
            (job, entity, observation.family, observation_json, canonical(blockers).decode()),
        )
        return job

    def claim(self, now: datetime, *, family: Family | None = None) -> WorkItem | None:
        if now.tzinfo is None:
            raise ValueError("Aware worker clock required")
        with self._db(write=True) as db:
            return self._claim(db, now, family=family)

    def _claim(self, db: Connection, now: datetime, *, family: Family | None) -> WorkItem | None:
        expired = db.execute(
            "SELECT id FROM op_job WHERE status='RUNNING' AND expires<=?",
            (now.astimezone(UTC).isoformat(),),
        ).fetchall()
        for expired_row in expired:
            incomplete = db.execute(
                "SELECT 1 FROM op_attempt WHERE job=? AND status!='VALIDATED'", (expired_row[0],)
            ).fetchone()
            db.execute(
                "UPDATE op_job SET status=?,lease=NULL WHERE id=?",
                ("FAILED" if incomplete else "PENDING", expired_row[0]),
            )
        if db.execute("SELECT 1 FROM op_attempt WHERE server_complete=0").fetchone():
            raise RuntimeError("Unresolved operational model attempt blocks further dispatch")
        if db.execute("SELECT 1 FROM op_job WHERE status='RUNNING'").fetchone():
            return None
        row = db.execute(
            "SELECT * FROM op_job WHERE status='PENDING' "
            "AND (CAST(? AS TEXT) IS NULL OR family=?) ORDER BY rowid LIMIT 1",
            (family, family),
        ).fetchone()
        if row is None:
            return None
        observation = Observation.model_validate_json(row["observation"])
        previous = db.execute(
            "SELECT * FROM op_catalog WHERE entity=?", (row["entity"],)
        ).fetchone()
        prior = object_json(previous["fields"]) if previous else {}
        blockers = parse_json(row["blockers"])
        if not isinstance(blockers, list) or any(not isinstance(b, str) for b in blockers):
            raise ValueError("Invalid operational context inventory")
        if previous and object_json(previous["scope"]) != observation.scope:
            blockers.append("Source geography/affected scope changed")
        if observation.predecessors:
            parent = db.execute(
                "SELECT status FROM op_job WHERE json_extract(observation,'$.native_key')=? "
                "ORDER BY rowid DESC LIMIT 1",
                (observation.predecessors[0],),
            ).fetchone()
            if parent is None or parent[0] not in {"APPLIED", "PRESERVED"}:
                blockers.append("Predecessor field state is not established")
        lease = str(uuid4())
        item = WorkItem(
            job_id=row["id"],
            entity_key=row["entity"],
            observation=observation,
            prior=prior,
            prior_sha256=digest(prior),
            prior_scope=object_json(previous["scope"]) if previous else {},
            blockers=blockers,
            lease=lease,
        )
        retained = WorkItem.model_validate_json(row["item"]) if row["item"] else None
        if retained and (
            retained.prior != prior
            or retained.blockers != blockers
            or retained.prior_scope != item.prior_scope
        ):
            raise ValueError("Interrupted job input became stale; explicit review required")
        db.execute(
            "UPDATE op_job SET status='RUNNING',lease=?,expires=?,item=? WHERE id=?",
            (
                lease,
                (now + timedelta(minutes=30)).astimezone(UTC).isoformat(),
                item.model_dump_json(),
                row["id"],
            ),
        )
        return item

    @staticmethod
    def _owned(db: Connection, item: WorkItem, now: datetime | None = None) -> None:
        if item.prior_scope is None:
            raise ValueError("Missing retained operational scope; legacy work requires review")
        row = db.execute(
            "SELECT status,lease,item,expires FROM op_job WHERE id=?", (item.job_id,)
        ).fetchone()
        if row is None or row["status"] != "RUNNING" or row["lease"] != item.lease:
            raise ValueError("Stale or terminal operational lease")
        if WorkItem.model_validate_json(row["item"]) != item:
            raise ValueError("Operational job input changed")
        if now is not None and (
            now.tzinfo is None or now >= datetime.fromisoformat(row["expires"])
        ):
            raise ValueError("Operational lease expired")

    def artifact(
        self, item: WorkItem, stage: str, request: dict[str, object]
    ) -> dict[str, object] | None:
        with self._db() as db:
            self._owned(db, item)
            row = db.execute(
                "SELECT status,result,request FROM op_attempt WHERE job=? AND stage=?",
                (item.job_id, stage),
            ).fetchone()
            if row is None:
                return None
            if parse_json(row["request"]) != request:
                raise ValueError("Retained model configuration/input differs")
            if row["status"] != "VALIDATED":
                raise ValueError("Failed or interrupted stage cannot be resampled")
            value = parse_json(row["result"])
            if not isinstance(value, dict):
                raise ValueError("Invalid saved stage result")
            return dict(value)

    def reserve(self, item: WorkItem, stage: str, request: dict[str, object]) -> None:
        if stage not in {"annotation", "verification"}:
            raise ValueError("Unknown operational model stage")
        with self._db(write=True) as db:
            self._owned(db, item)
            if db.execute("SELECT 1 FROM op_attempt WHERE server_complete=0").fetchone():
                raise RuntimeError("Previous model completion unresolved")
            if (
                stage == "verification"
                and not db.execute(
                    "SELECT 1 FROM op_attempt WHERE job=? "
                    "AND stage='annotation' AND status='VALIDATED'",
                    (item.job_id,),
                ).fetchone()
            ):
                raise ValueError("Verification requires a retained validated annotation")
            db.execute(
                "INSERT INTO op_attempt(job,stage,request) VALUES(?,?,?)",
                (item.job_id, stage, canonical(request).decode()),
            )

    def append_raw(self, item: WorkItem, stage: str, chunk: bytes) -> None:
        with self._db(write=True) as db:
            self._owned(db, item)
            row = db.execute(
                "SELECT raw,status FROM op_attempt WHERE job=? AND stage=?", (item.job_id, stage)
            ).fetchone()
            if row is None or row["status"] != "STARTED" or len(row["raw"]) + len(chunk) > 128_000:
                raise ValueError("Invalid or oversized operational raw response")
            db.execute(
                "UPDATE op_attempt SET raw=CAST(raw||? AS BLOB) WHERE job=? AND stage=?",
                (chunk, item.job_id, stage),
            )

    def finish_stage(
        self, item: WorkItem, stage: str, result: dict[str, object] | None, *, complete: bool
    ) -> None:
        if result is not None and not complete:
            raise ValueError("Validated result requires completed backend evidence")
        with self._db(write=True) as db:
            self._owned(db, item)
            changed = db.execute(
                "UPDATE op_attempt SET status=?,server_complete=?,result=? "
                "WHERE job=? AND stage=? AND status='STARTED'",
                (
                    "VALIDATED" if result is not None else "FAILED",
                    int(complete),
                    canonical(result).decode(),
                    item.job_id,
                    stage,
                ),
            ).rowcount
            if changed != 1:
                raise ValueError("Missing or terminal operational attempt")

    def fail(self, item: WorkItem) -> None:
        with self._db(write=True) as db:
            self._owned(db, item)
            db.execute("UPDATE op_job SET status='FAILED',lease=NULL WHERE id=?", (item.job_id,))

    def complete(
        self,
        item: WorkItem,
        annotation: Annotation,
        review: Verification,
        *,
        allow_apply: bool,
        now: datetime,
    ) -> None:
        with self._db(write=True) as db:
            self._complete(db, item, annotation, review, allow_apply=allow_apply, now=now)

    def _complete(
        self,
        db: Connection,
        item: WorkItem,
        annotation: Annotation,
        review: Verification,
        *,
        allow_apply: bool,
        now: datetime,
    ) -> None:
        check_annotation(item, annotation)
        review = Verification.model_validate(review)
        if review.annotation_sha256 != digest(annotation.model_dump(mode="json")):
            raise ValueError("Verification does not bind exact annotation")
        self._owned(db, item, now)
        for stage, result in (("annotation", annotation), ("verification", review)):
            row = db.execute(
                "SELECT status,result FROM op_attempt WHERE job=? AND stage=?",
                (item.job_id, stage),
            ).fetchone()
            if (
                row is None
                or row["status"] != "VALIDATED"
                or parse_json(row["result"]) != (result.model_dump(mode="json"))
            ):
                raise ValueError("Final result lacks retained validated stages")
        catalog = db.execute(
            "SELECT fields,scope FROM op_catalog WHERE entity=?", (item.entity_key,)
        ).fetchone()
        before = object_json(catalog[0]) if catalog else {}
        before_scope = object_json(catalog[1]) if catalog else {}
        if item.prior_scope is None or before_scope != item.prior_scope:
            raise ValueError("Stale or missing expected operational scope")
        if digest(before) != item.prior_sha256:
            raise ValueError("Stale expected operational state")
        after = dict(before)
        status: Status = "DEFERRED"
        if review.verdict != "SUPPORTED":
            status = "REJECTED" if review.verdict == "UNSUPPORTED" else "DEFERRED"
        elif annotation.changed and allow_apply:
            after.update({key: item.observation.fields[key] for key in annotation.changed})
            status = "APPLIED"
        elif annotation.changed:
            status = "REJECTED"
        elif annotation.preserved and not annotation.deferred:
            status = "PRESERVED"
        if status in {"APPLIED", "PRESERVED"}:
            db.execute(
                "INSERT INTO op_catalog VALUES(?,?,?,?) ON CONFLICT(entity) DO UPDATE "
                "SET fields=excluded.fields,scope=excluded.scope,sha=excluded.sha",
                (
                    item.entity_key,
                    canonical(after).decode(),
                    canonical(item.observation.scope).decode(),
                    digest(after),
                ),
            )
        published = PublishedRecord(
            job_id=item.job_id,
            entity_key=item.entity_key,
            family=item.observation.family,
            native_id=item.observation.native_id,
            lifecycle=item.observation.lifecycle,
            headline=item.observation.headline,
            source_url=item.observation.source_url,
            source_time=item.observation.source_time,
            collected_at=item.observation.collected_at,
            analyzed_at=now,
            archived=item.observation.archived,
            material=item.observation.material,
            status=status,
            scope=item.observation.scope,
            source_fields=item.observation.fields,
            prior=before,
            recorded=after,
            changed=annotation.changed,
            preserved=annotation.preserved,
            deferred=annotation.deferred,
            reason=annotation.reason,
            verification=review.verdict,
            verification_reason=review.reason,
        )
        db.execute(
            "UPDATE op_job SET status=?,lease=NULL,result=?,analyzed_at=? WHERE id=?",
            (status, published.model_dump_json(), now.astimezone(UTC).isoformat(), item.job_id),
        )

    def snapshot(self, now: datetime) -> PublicSnapshot:
        records: list[PublishedRecord] = []
        with self._db() as db:
            for row in db.execute("SELECT * FROM op_job ORDER BY rowid DESC LIMIT 1000"):
                if row["result"]:
                    records.append(PublishedRecord.model_validate_json(row["result"]))
                    continue
                observation = Observation.model_validate_json(row["observation"])
                item = WorkItem.model_validate_json(row["item"]) if row["item"] else None
                records.append(
                    PublishedRecord(
                        job_id=row["id"],
                        entity_key=row["entity"],
                        family=observation.family,
                        native_id=observation.native_id,
                        lifecycle=observation.lifecycle,
                        headline=observation.headline,
                        source_url=observation.source_url,
                        source_time=observation.source_time,
                        collected_at=observation.collected_at,
                        analyzed_at=None,
                        archived=observation.archived,
                        material=observation.material,
                        status=row["status"],
                        scope=observation.scope,
                        source_fields=observation.fields,
                        prior=item.prior if item else {},
                        recorded=item.prior if item else {},
                        changed=[],
                        preserved=[],
                        deferred=[],
                        verification=None,
                        verification_reason=None,
                        reason="Awaiting analysis"
                        if row["status"] == "PENDING"
                        else "Processing incomplete; no completed model result is published",
                    )
                )
            counter = db.execute("SELECT count(*) FROM op_job").fetchone()
            if counter is None:
                raise RuntimeError("Operational count query returned no row")
            total = counter[0]
        return PublicSnapshot(generated_at=now, records=records, total_records=total)


class OperationalStore(OperationalLedger):
    def __init__(self, path: Path) -> None:
        if path.is_symlink() or not path.is_file():
            raise ValueError("Existing operational database required; use explicit init")
        self.path = path
        with self._db() as db:
            schema = db.execute("SELECT value FROM op_meta WHERE key='schema'").fetchone()
            if schema is None or schema[0] != "1":
                raise ValueError("Incompatible operational schema")

    @classmethod
    def create(cls, path: Path) -> "OperationalStore":
        if path.is_symlink():
            raise ValueError("Operational database cannot be a symlink")
        path.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(path) as db:
            tables = {
                row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table'")
            }
            expected_tables = {
                "op_meta",
                "op_identity",
                "op_seen",
                "op_catalog",
                "op_job",
                "op_attempt",
            }
            if tables and ("op_meta" not in tables or tables - expected_tables):
                raise ValueError("Refusing to initialize a research or foreign database")
            if tables:
                schema = db.execute("SELECT value FROM op_meta WHERE key='schema'").fetchone()
                if schema is None or schema[0] != "1":
                    raise ValueError("Incompatible operational schema")
            db.executescript("""
                CREATE TABLE IF NOT EXISTS op_meta(key TEXT PRIMARY KEY,value TEXT NOT NULL);
                INSERT OR IGNORE INTO op_meta VALUES('schema','1');
                CREATE TABLE IF NOT EXISTS op_identity(
                    native_key TEXT PRIMARY KEY,entity TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS op_seen(id TEXT PRIMARY KEY,entity TEXT NOT NULL,
                    observation TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS op_catalog(entity TEXT PRIMARY KEY,fields TEXT NOT NULL,
                    scope TEXT NOT NULL,sha TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS op_job(id TEXT PRIMARY KEY,entity TEXT NOT NULL,
                    family TEXT NOT NULL,observation TEXT NOT NULL,blockers TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'PENDING',lease TEXT,expires TEXT,
                    item TEXT,result TEXT,analyzed_at TEXT);
                CREATE TABLE IF NOT EXISTS op_attempt(job TEXT NOT NULL,stage TEXT NOT NULL,
                    request TEXT NOT NULL,status TEXT NOT NULL DEFAULT 'STARTED',
                    server_complete INTEGER NOT NULL DEFAULT 0,raw BLOB NOT NULL DEFAULT X'',
                    result TEXT,PRIMARY KEY(job,stage));
            """)
        return cls(path)

    @contextmanager
    def _db(self, *, write: bool = False) -> Iterator[Connection]:
        mode = "rw" if write else "ro"
        with_context = sqlite3.connect(
            self.path.resolve().as_uri() + "?mode=" + mode, uri=True, timeout=5
        )
        with_context.row_factory = sqlite3.Row
        # SQLite's julianday truncates sub-millisecond source clocks. Normalize
        # to fixed-width UTC text in Python to preserve exact datetime ordering.
        with_context.create_function(
            "op_source_clock",
            1,
            lambda value: (
                datetime.fromisoformat(value).astimezone(UTC).isoformat(timespec="microseconds")
            ),
            deterministic=True,
        )
        try:
            with with_context:
                with_context.execute("BEGIN IMMEDIATE" if write else "BEGIN")
                yield with_context
        finally:
            with_context.close()
