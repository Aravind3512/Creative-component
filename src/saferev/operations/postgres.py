"""Private PostgreSQL execution ledger, sharing the local reference's business rules.

No migrations, deployments, source fetches or inference run here. Construction
verifies an existing reviewed schema. Public UI/export never imports this module.
"""

import os
import re
from collections.abc import Callable, Iterator, Sequence
from contextlib import contextmanager, suppress
from dataclasses import dataclass
from datetime import UTC, datetime
from importlib import import_module
from pathlib import Path
from typing import Any, Protocol, cast
from urllib.parse import urlparse

from saferev.claim_contract import Checksum, ContractModel
from saferev.operations.contracts import Annotation, Family, Observation, Verification, WorkItem
from saferev.operations.database import Connection, Row
from saferev.operations.domain import verify_raw_observation
from saferev.operations.intake import IntakeLease
from saferev.operations.store import OperationalLedger
from saferev.operations.vault import BlobRef
from saferev.research_contract import digest


class Column(Protocol):
    @property
    def name(self) -> str: ...


class RawCursor(Protocol):
    @property
    def description(self) -> Sequence[Column] | None: ...

    @property
    def rowcount(self) -> int: ...

    def fetchall(self) -> Sequence[Sequence[object]]: ...

    def close(self) -> None: ...


class RawConnection(Protocol):
    def execute(self, query: str, parameters: Sequence[object] = ()) -> RawCursor: ...

    def close(self) -> None: ...


class Driver(Protocol):
    def connect(self, conninfo: str, **kwargs: object) -> RawConnection: ...


@dataclass(frozen=True)
class ResultRow:
    columns: tuple[str, ...]
    values: Sequence[object]

    def __getitem__(self, key: int | str) -> Any:
        return self.values[self.columns.index(key) if isinstance(key, str) else key]


class Result:
    def __init__(self, rowcount: int, rows: list[Row]) -> None:
        self.rowcount = rowcount
        self._rows = rows
        self._position = 0

    def fetchone(self) -> Row | None:
        if self._position == len(self._rows):
            return None
        item = self._rows[self._position]
        self._position += 1
        return item

    def fetchall(self) -> list[Row]:
        rows = self._rows[self._position :]
        self._position = len(self._rows)
        return rows

    def __iter__(self) -> Iterator[Row]:
        while (row := self.fetchone()) is not None:
            yield row


class PostgresConnection:
    def __init__(self, raw: RawConnection) -> None:
        self.raw = raw

    def execute(self, query: str, parameters: Sequence[object] = ()) -> Result:
        # Only trusted ledger statements pass here. Values remain driver parameters;
        # the two differences are placeholder notation and SQLite's binary CAST name.
        query = query.replace("?", "%s").replace(" AS BLOB)", " AS BYTEA)")
        cursor = self.raw.execute(query, parameters)
        try:
            columns = tuple(column.name for column in cursor.description or ())
            rows: list[Row] = (
                [ResultRow(columns, values) for values in cursor.fetchall()] if columns else []
            )
            return Result(cursor.rowcount, rows)
        finally:
            cursor.close()


class TransferReceipt(ContractModel):
    intake_id: Checksum
    binding_sha256: Checksum
    seen_id: Checksum
    job_id: Checksum | None


def server_clock(db: Connection) -> datetime:
    row = db.execute("SELECT clock_timestamp()::text").fetchone()
    if row is None:
        raise RuntimeError("Database clock query returned no row")
    return datetime.fromisoformat(str(row[0])).astimezone(UTC)


class PostgresStore(OperationalLedger):
    def __init__(self, connection_factory: Callable[[], RawConnection]) -> None:
        self._connect = connection_factory
        with self._db() as db:
            values = {
                str(row[0]): str(row[1]) for row in db.execute("SELECT key,value FROM op_meta")
            }
            if values.get("schema") != "1" or values.get("engine") != "postgres-v1":
                raise ValueError("Existing compatible private execution schema required")

    @classmethod
    def from_environment(cls) -> "PostgresStore":
        dsn = os.environ.get("SAFEREV_OPERATIONS_DATABASE_URL", "")
        certificate = Path(os.environ.get("SAFEREV_OPERATIONS_CA_FILE", ""))
        try:
            parsed = urlparse(dsn)
            valid = bool(
                parsed.scheme in {"postgresql", "postgres"} and parsed.username and parsed.password
            )
            host = parsed.hostname or ""
            valid = bool(
                valid
                and re.fullmatch(
                    r"db\.[a-z0-9]{10,40}\.supabase\.co|[a-z0-9.-]+\.pooler\.supabase\.com", host
                )
                and not parsed.query
                and not parsed.fragment
                and bool(parsed.path.strip("/"))
            )
            valid = valid and (parsed.port is None or 1 <= parsed.port <= 65535)
        except ValueError:
            valid = False
        if not valid or not certificate.is_file():
            raise ValueError("Explicit Supabase database URL and trusted CA file required")

        def connect() -> RawConnection:
            try:
                driver = cast(Driver, import_module("psycopg"))
            except ModuleNotFoundError:
                raise RuntimeError("Install the optional saferev[postgres] dependency") from None
            try:
                return driver.connect(
                    dsn,
                    autocommit=True,
                    connect_timeout=10,
                    sslmode="verify-full",
                    sslrootcert=str(certificate),
                    application_name="saferev-private-ledger",
                )
            except Exception:
                # Do not expose a credential-bearing DSN through provider error prose.
                raise ConnectionError("Private PostgreSQL connection failed") from None

        return cls(connect)

    @contextmanager
    def _db(self, *, write: bool = False) -> Iterator[Connection]:
        raw = self._connect()
        db = PostgresConnection(raw)
        try:
            db.execute("BEGIN" if write else "BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY")
            db.execute("SET LOCAL search_path TO pg_catalog,saferev_ops")
            db.execute("SET LOCAL TIME ZONE 'UTC'")
            db.execute("SET LOCAL statement_timeout='10s'")
            db.execute("SET LOCAL lock_timeout='5s'")
            db.execute("SET LOCAL idle_in_transaction_session_timeout='10s'")
            if write:
                db.execute("SELECT pg_advisory_xact_lock(637418207)")
            yield db
            db.execute("COMMIT")
        except BaseException:
            # Cleanup failure must not replace the original failure/unknown commit.
            with suppress(Exception):
                db.execute("ROLLBACK")
            raise
        finally:
            raw.close()

    def ingest(self, observation: Observation) -> str | None:
        observation = Observation.model_validate(observation)
        if observation.material != "AUTHORED":
            raise PermissionError("Captured sources require verified atomic intake transfer")
        return super().ingest(observation)

    def complete(
        self,
        item: WorkItem,
        annotation: Annotation,
        review: Verification,
        *,
        allow_apply: bool,
        now: datetime,
    ) -> None:
        if now.tzinfo is None:
            raise ValueError("Aware worker clock required")
        with self._db(write=True) as db:
            self._complete(
                db, item, annotation, review, allow_apply=allow_apply, now=server_clock(db)
            )

    def claim(self, now: datetime, *, family: Family | None = None) -> WorkItem | None:
        if now.tzinfo is None:
            raise ValueError("Aware worker clock required")
        with self._db(write=True) as db:
            return self._claim(db, server_clock(db), family=family)

    @staticmethod
    def _owned(db: Connection, item: WorkItem, now: datetime | None = None) -> None:
        # The hosted server clock owns lease expiry; caller clocks cannot extend it.
        OperationalLedger._owned(db, item, server_clock(db))

    def ingest_intake(self, item: IntakeLease, raw: bytes) -> TransferReceipt:
        item = IntakeLease.model_validate(item)
        if len(raw) != item.blob.size:
            raise ValueError("Intake raw object length differs")
        observation = verify_raw_observation(item.observation, raw)
        seen_id = digest(
            {
                "native": observation.native_key,
                "time": observation.source_time.isoformat(),
                "raw": observation.raw_sha256,
                "content": observation.content_sha256(),
            }
        )
        with self._db(write=True) as db:
            retained = db.execute(
                "SELECT intake_id,binding_sha256,seen_id,job_id "
                "FROM op_intake_receipt WHERE intake_id=?",
                (item.id,),
            ).fetchone()
            if retained is not None:
                receipt = TransferReceipt(
                    intake_id=retained[0],
                    binding_sha256=retained[1],
                    seen_id=retained[2],
                    job_id=retained[3],
                )
                if receipt.binding_sha256 != item.binding_sha256 or receipt.seen_id != seen_id:
                    raise ValueError("Retained transfer does not bind this source")
                return receipt
            row = db.execute(
                "SELECT observation::text,blob::text,binding_sha256,status,"
                "lease::text,expires_at::text "
                "FROM intake_v1 WHERE id=? FOR UPDATE",
                (item.id,),
            ).fetchone()
            if (
                row is None
                or row[3] != "LEASED"
                or row[4] != str(item.lease)
                or datetime.fromisoformat(row[5]) <= server_clock(db)
            ):
                raise ValueError("Stale, expired or unavailable intake lease")
            if (
                type(observation).model_validate_json(row[0]) != observation
                or BlobRef.model_validate_json(row[1]) != item.blob
                or row[2] != item.binding_sha256
            ):
                raise ValueError("Leased intake differs from selected source")
            job_id = self._ingest(db, observation)
            receipt = TransferReceipt(
                intake_id=item.id,
                binding_sha256=item.binding_sha256,
                seen_id=seen_id,
                job_id=job_id,
            )
            db.execute(
                "INSERT INTO op_intake_receipt VALUES(?,?,?,?)",
                (item.id, item.binding_sha256, seen_id, job_id),
            )
            db.execute(
                "UPDATE intake_v1 SET status='TRANSFERRED',lease=NULL,expires_at=NULL WHERE id=?",
                (item.id,),
            )
            return receipt
