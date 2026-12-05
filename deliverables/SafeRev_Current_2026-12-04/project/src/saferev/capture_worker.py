"""Bounded capture-only worker; immutable content and durable attempt receipts.

No decoding, grouping, inference or claim execution is performed. Legacy raw data,
application history and frozen modules remain untouched. Manual CLI is finite.
"""

import argparse
import hashlib
import json
import os
import sqlite3
import tempfile
import time
from collections.abc import Callable, Iterator
from contextlib import closing, contextmanager
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Literal
from urllib.parse import urlparse
from uuid import uuid4

import httpx
from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, field_validator, model_validator


class FeedConfig(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    family: Literal["NWS", "IPAWS", "GTFS_RT", "WZDX"]
    publisher: str = Field(min_length=1)
    stream_id: str = Field(min_length=1)
    endpoint: str
    params: dict[str, str] = Field(default_factory=dict)
    raw_format: Literal["json", "pb"]
    spec_context: str = Field(min_length=1)
    static_feed_version: str | None = None

    @field_validator("endpoint")
    @classmethod
    def https_only(cls, value: str) -> str:
        uri = urlparse(value)
        if (
            uri.scheme != "https"
            or not uri.hostname
            or uri.username
            or uri.password
            or uri.fragment
        ):
            raise ValueError("Endpoint must be explicit HTTPS without credentials/fragment")
        return value


class CaptureConfig(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    config_version: Literal["capture-worker-v1"] = "capture-worker-v1"
    cohort_id: str = Field(pattern=r"^[a-zA-Z0-9_-]{1,64}$")
    starts_at: AwareDatetime
    ends_at: AwareDatetime
    feeds: list[FeedConfig] = Field(min_length=4, max_length=4)
    poll_seconds: int = Field(default=900, ge=60, le=86400)
    max_backoff_seconds: int = Field(default=3600, ge=60, le=86400)
    timeout_seconds: int = Field(default=20, ge=1, le=120)
    max_response_bytes: int = Field(default=20_000_000, ge=1, le=20_000_000)
    max_total_bytes: int = Field(default=4_000_000_000, ge=1, le=4_000_000_000)
    max_requests: int = Field(default=5000, ge=1, le=5000)
    live_enabled: bool = False

    @model_validator(mode="after")
    def coherent(self) -> "CaptureConfig":
        if self.ends_at <= self.starts_at or self.ends_at - self.starts_at > timedelta(days=7):
            raise ValueError("Collection window must be positive and at most seven days")
        if {f.family for f in self.feeds} != {"NWS", "IPAWS", "GTFS_RT", "WZDX"}:
            raise ValueError("Exactly one configuration per required source family")
        if len({f.stream_id for f in self.feeds}) != 4:
            raise ValueError("Stream IDs must be distinct")
        if self.max_backoff_seconds < self.poll_seconds:
            raise ValueError("Backoff ceiling must be at least the polling interval")
        return self


def _utc(now: datetime) -> datetime:
    if now.tzinfo is None or now.utcoffset() is None:
        raise ValueError("Worker clock must be timezone-aware")
    return now.astimezone(UTC)


def _save_content(folder: Path, data: bytes) -> tuple[str, str]:
    digest = hashlib.sha256(data).hexdigest()
    destination = folder / digest
    folder.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=folder, prefix=".partial-", delete=False) as handle:
        handle.write(data)
        handle.flush()
        os.fsync(handle.fileno())
        temporary = Path(handle.name)
    try:
        try:
            os.link(temporary, destination)
        except FileExistsError:
            if destination.is_symlink() or destination.read_bytes() != data:
                raise ValueError("Existing content object conflicts with expected hash") from None
    finally:
        temporary.unlink()
    return str(destination), digest


@contextmanager
def _process_lock(path: Path) -> Iterator[None]:
    # Unix flock releases automatically on process death; no stale PID deletion.
    import fcntl

    with path.open("a") as handle:
        try:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as error:
            raise RuntimeError("Another capture cycle holds this cohort lock") from error
        try:
            yield
        finally:
            fcntl.flock(handle, fcntl.LOCK_UN)


class CaptureWorker:
    def __init__(self, config: CaptureConfig, folder: Path) -> None:
        self.config = CaptureConfig.model_validate(config.model_dump())
        self.folder = folder.resolve()
        legacy = Path("data/raw").resolve()
        if self.folder.is_relative_to(legacy) or (self.folder / "raw").resolve().is_relative_to(
            legacy
        ):
            raise ValueError("Fresh capture store must not be inside legacy raw data")
        self.folder.mkdir(parents=True, exist_ok=True)
        for name in ("config.json", "captures.sqlite", "worker.lock", "raw"):
            if (self.folder / name).is_symlink():
                raise ValueError("Capture store children must not be symlinks")
        binding = self.folder / "config.json"
        if (self.folder / "captures.sqlite").exists() and not binding.exists():
            raise ValueError("Unbound database exists; refusing to adopt its store")
        data = self.config.model_dump_json(indent=2).encode()
        try:
            with binding.open("xb") as handle:
                handle.write(data)
        except FileExistsError:
            if binding.read_bytes() != data:
                raise ValueError("Changed cohort configuration; use a new cohort") from None
        self.db = self.folder / "captures.sqlite"
        with closing(self._connect()) as connection:
            connection.executescript("""
                CREATE TABLE IF NOT EXISTS attempts (
                    id TEXT PRIMARY KEY, stream TEXT NOT NULL, family TEXT NOT NULL,
                    endpoint TEXT NOT NULL, params TEXT NOT NULL, started TEXT NOT NULL,
                    finished TEXT, status TEXT NOT NULL, http_status INTEGER,
                    received INTEGER, charged INTEGER NOT NULL, raw_path TEXT, sha256 TEXT,
                    error TEXT, config_sha256 TEXT NOT NULL,
                    response_headers TEXT NOT NULL DEFAULT '{}',
                    truncated INTEGER NOT NULL DEFAULT 0,
                    completeness TEXT NOT NULL DEFAULT 'UNKNOWN',
                    decoding TEXT NOT NULL DEFAULT 'NOT_DECODED',
                    exposure TEXT NOT NULL DEFAULT 'STRUCTURAL_RAW_INTAKE'
                );
                CREATE TABLE IF NOT EXISTS scheduling (
                    stream TEXT PRIMARY KEY, next_due TEXT NOT NULL, failures INTEGER NOT NULL
                );
            """)

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.db, timeout=1)
        connection.row_factory = sqlite3.Row
        return connection

    def cycle(
        self,
        client: httpx.Client,
        *,
        clock: Callable[[], datetime] = lambda: datetime.now(UTC),
    ) -> list[dict[str, object]]:
        config = CaptureConfig.model_validate(self.config.model_dump())
        for name in ("config.json", "captures.sqlite", "worker.lock", "raw"):
            if (self.folder / name).is_symlink():
                raise ValueError("Capture store children must not be symlinks")
        if not config.live_enabled:
            raise ValueError("Collection card does not enable live requests")
        binding_bytes = (self.folder / "config.json").read_bytes()
        if binding_bytes != config.model_dump_json(indent=2).encode():
            raise ValueError("Worker configuration differs from frozen cohort binding")
        now = _utc(clock())
        results: list[dict[str, object]] = []
        with _process_lock(self.folder / "worker.lock"), closing(self._connect()) as connection:
            # Interrupted attempts retain their full reserved-byte charge conservatively.
            connection.execute(
                "UPDATE attempts SET status='INTERRUPTED', finished=?, error=? "
                "WHERE status='PENDING'",
                (
                    now.isoformat(),
                    "Previous process ended before durable result",
                ),
            )
            connection.commit()
            if not config.starts_at <= now < config.ends_at:
                raise ValueError("Outside frozen collection window")
            for feed in config.feeds:
                now = _utc(clock())
                if not config.starts_at <= now < config.ends_at:
                    results.append({"stream": feed.stream_id, "status": "WINDOW_ENDED"})
                    break
                row = connection.execute(
                    "SELECT * FROM scheduling WHERE stream=?",
                    (feed.stream_id,),
                ).fetchone()
                if row is not None and now < datetime.fromisoformat(row["next_due"]):
                    continue
                budget = connection.execute(
                    "SELECT COUNT(*), COALESCE(SUM(charged),0) FROM attempts",
                ).fetchone()
                assert budget is not None
                available = config.max_total_bytes - int(budget[1])
                if int(budget[0]) >= config.max_requests or available <= 0:
                    results.append({"stream": feed.stream_id, "status": "RESOURCE_LIMIT"})
                    break
                reservation = min(config.max_response_bytes, available)
                attempt = uuid4().hex
                binding = hashlib.sha256((self.folder / "config.json").read_bytes()).hexdigest()
                connection.execute(
                    "INSERT INTO attempts (id,stream,family,endpoint,params,started,status,"
                    "charged,config_sha256) VALUES (?,?,?,?,?,?,'PENDING',?,?)",
                    (
                        attempt,
                        feed.stream_id,
                        feed.family,
                        feed.endpoint,
                        json.dumps(feed.params, sort_keys=True),
                        now.isoformat(),
                        reservation,
                        binding,
                    ),
                )
                connection.commit()
                body = bytearray()
                status, error, http_status = "CAPTURED", None, None
                response_headers: dict[str, str] = {}
                truncated = False
                unobserved_transport_bytes = False
                try:
                    with client.stream(
                        "GET",
                        feed.endpoint,
                        params=feed.params,
                        timeout=config.timeout_seconds,
                        follow_redirects=False,
                        headers={"User-Agent": "SafeRev/0.2 capture-only research"},
                    ) as response:
                        http_status = response.status_code
                        response_headers = {
                            key: response.headers[key]
                            for key in (
                                "content-type",
                                "content-encoding",
                                "etag",
                                "last-modified",
                                "date",
                                "cache-control",
                            )
                            if key in response.headers
                        }
                        for chunk in response.iter_bytes(chunk_size=65536):
                            remaining = reservation - len(body)
                            body.extend(chunk[:remaining])
                            if len(chunk) > remaining:
                                truncated = True
                                raise ValueError("Response exceeds remaining capture byte bound")
                        response.raise_for_status()
                except (httpx.HTTPError, ValueError) as failure:
                    unobserved_transport_bytes = isinstance(failure, httpx.TransportError)
                    status, error = "FAILED", f"{type(failure).__name__}: {failure}"
                raw_path, digest = _save_content(self.folder / "raw", bytes(body))
                finished = _utc(clock())
                failures = (int(row["failures"]) if row is not None else 0) + 1
                if status == "CAPTURED":
                    failures = 0
                delay = min(
                    config.poll_seconds * (2 ** min(failures, 12)), config.max_backoff_seconds
                )
                connection.execute(
                    "UPDATE attempts SET finished=?,status=?,http_status=?,received=?,charged=?,"
                    "raw_path=?,sha256=?,error=?,response_headers=?,truncated=? WHERE id=?",
                    (
                        finished.isoformat(),
                        status,
                        http_status,
                        len(body),
                        reservation if unobserved_transport_bytes else len(body),
                        raw_path,
                        digest,
                        error,
                        json.dumps(response_headers, sort_keys=True),
                        int(truncated),
                        attempt,
                    ),
                )
                connection.execute(
                    "INSERT INTO scheduling VALUES (?,?,?) ON CONFLICT(stream) DO UPDATE SET "
                    "next_due=excluded.next_due,failures=excluded.failures",
                    (feed.stream_id, (finished + timedelta(seconds=delay)).isoformat(), failures),
                )
                connection.commit()
                results.append(
                    {
                        "attempt": attempt,
                        "stream": feed.stream_id,
                        "status": status,
                        "received_bytes": len(body),
                        "http_status": http_status,
                    }
                )
        return results


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--store", type=Path, required=True)
    parser.add_argument("--cycles", type=int, default=1)
    parser.add_argument("--live", action="store_true")
    args = parser.parse_args()
    config = CaptureConfig.model_validate_json(args.config.read_bytes())
    if not args.live or not config.live_enabled:
        parser.error("Live requests require --live and an additive live-enabled collection card")
    if not 1 <= args.cycles <= 100:
        parser.error("Cycles must be between 1 and 100; no hidden unlimited daemon")
    worker = CaptureWorker(config, args.store)
    with httpx.Client() as client:
        for index in range(args.cycles):
            outcome = worker.cycle(client)
            print(json.dumps(outcome), flush=True)
            if any(result["status"] in {"RESOURCE_LIMIT", "WINDOW_ENDED"} for result in outcome):
                break
            if index + 1 < args.cycles:
                time.sleep(config.poll_seconds)


if __name__ == "__main__":
    main()
