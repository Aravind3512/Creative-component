"""One explicitly approved bounded static-context acquisition; no realtime worker.

The original ZIP and pending/result receipts survive every failure. Metadata alone
cannot certify compatibility with historical or versionless realtime captures.
"""

import csv
import hashlib
import io
import json
import os
import signal
import stat
import time
import zipfile
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path, PurePosixPath
from typing import Literal

import httpx
from pydantic import AwareDatetime, BaseModel, ConfigDict, Field

from saferev.bounded_http import DecodedLimitError, response_chunks
from saferev.capture_worker import _process_lock, _save_content

STATIC_URL = "https://cdn.mbta.com/MBTA_GTFS.zip"
REALTIME_URL = "https://cdn.mbta.com/realtime/Alerts.pb"


@contextmanager
def _deadline(seconds: float) -> Iterator[None]:
    """Unix/main-thread wall deadline; refuse to override another active alarm."""
    if signal.getitimer(signal.ITIMER_REAL)[0] != 0:
        raise ValueError("Existing process alarm; acquisition must be isolated")
    previous = signal.getsignal(signal.SIGALRM)

    def exhausted(signum: int, frame: object) -> None:
        raise TimeoutError("Approved acquisition elapsed/window bound exhausted")

    signal.signal(signal.SIGALRM, exhausted)
    signal.setitimer(signal.ITIMER_REAL, max(0.001, seconds))
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous)


def _csv_rows(data: bytes) -> list[dict[str, str]]:
    reader = csv.DictReader(io.StringIO(data.decode("utf-8-sig")))
    names = reader.fieldnames
    if not names or len(names) != len(set(names)) or any(not name for name in names):
        raise ValueError("Metadata CSV headers missing/duplicated")
    rows = list(reader)
    if any(None in row or any(v is None for v in row.values()) for row in rows):
        raise ValueError("Metadata CSV row shape invalid")
    return rows


class Window(BaseModel):
    model_config = ConfigDict(extra="allow", strict=True)
    starts_at: AwareDatetime
    ends_at: AwareDatetime


class Bounds(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    method: Literal["GET"]
    max_requests: Literal[1]
    retries: Literal[0]
    redirects: Literal[False]
    credentials: Literal[False]
    timeout_seconds: int = Field(ge=1, le=60)
    max_response_bytes: int = Field(ge=1, le=128_000_000)
    max_total_bytes: int = Field(ge=1, le=128_000_000)
    max_elapsed_seconds: int = Field(ge=1, le=180)


class StaticCard(BaseModel):
    model_config = ConfigDict(extra="allow", strict=True)
    card_id: str = Field(pattern=r"^[A-Za-z0-9_-]{1,64}$")
    status: Literal["APPROVED_NOT_EXECUTED"]
    live_enabled: Literal[True]
    static_endpoint: Literal["https://cdn.mbta.com/MBTA_GTFS.zip"]
    realtime_endpoint_context: Literal["https://cdn.mbta.com/realtime/Alerts.pb"]
    proposed_window_utc: Window
    requests: Bounds
    parent_proposal_sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    archive_bounds: dict[str, int | bool]


def _metadata(
    data: bytes, *, check_time: Callable[[], None], access_log: list[dict[str, object]]
) -> dict[str, object]:
    manifest: list[dict[str, object]] = []
    metadata: dict[str, bytes] = {}
    total = 0
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        members = archive.infolist()
        if len(members) > 256 or len({i.filename for i in members}) != len(members):
            raise ValueError("Archive member count/duplicate names invalid")
        if sum(i.file_size for i in members) > 512_000_000:
            raise ValueError("Archive declared expansion exceeds bound")
        for item in members:
            check_time()
            name = PurePosixPath(item.filename)
            if (
                name.is_absolute()
                or ".." in name.parts
                or "\\" in item.filename
                or ":" in item.filename
                or stat.S_ISLNK(item.external_attr >> 16)
                or item.flag_bits & 1
                or item.file_size > 256_000_000
            ):
                raise ValueError("Unsafe/encrypted/oversize archive member")
            if item.is_dir():
                continue
            digest = hashlib.sha256()
            observed = 0
            retained = bytearray()
            is_metadata = item.filename in ("feed_info.txt", "linked_datasets.txt")
            access_log.append(
                {
                    "member": item.filename,
                    "metadata_only": True,
                    "purpose": "byte hash/CRC and declared context fields"
                    if is_metadata
                    else "byte hash/CRC only; no row interpretation",
                }
            )
            with archive.open(item) as stream:
                while chunk := stream.read(65_536):
                    check_time()
                    observed += len(chunk)
                    total += len(chunk)
                    if observed > 256_000_000 or total > 512_000_000:
                        raise ValueError("Archive actual expansion exceeds bound")
                    digest.update(chunk)
                    if is_metadata:
                        if observed > 1_000_000:
                            raise ValueError("Metadata member exceeds reader bound")
                        retained.extend(chunk)
            if observed != item.file_size:
                raise ValueError("ZIP member length mismatch")
            manifest.append(
                {"path": item.filename, "bytes": observed, "sha256": digest.hexdigest()}
            )
            if is_metadata:
                metadata[item.filename] = bytes(retained)
    if set(metadata) != {"feed_info.txt", "linked_datasets.txt"}:
        raise ValueError("Static feed metadata/linkage missing")
    feed_rows = _csv_rows(metadata["feed_info.txt"])
    linked = _csv_rows(metadata["linked_datasets.txt"])
    if len(feed_rows) != 1:
        raise ValueError("Static feed identity ambiguous")
    feed = feed_rows[0]
    required = (
        "feed_id",
        "feed_version",
        "feed_start_date",
        "feed_end_date",
        "feed_publisher_name",
    )
    if any(not feed.get(k) for k in required):
        raise ValueError("Static feed identity/version/date context missing")
    start = datetime.strptime(feed["feed_start_date"], "%Y%m%d")
    end = datetime.strptime(feed["feed_end_date"], "%Y%m%d")
    if end < start:
        raise ValueError("Static feed date range reversed")
    if not any(
        r.get("url") == REALTIME_URL
        and r.get("service_alerts") == "1"
        and r.get("authentication_type") == "0"
        for r in linked
    ):
        raise ValueError("Publisher-declared public realtime linkage missing")
    return {
        "members": manifest,
        "static_identity": {k: feed[k] for k in required},
        "declared_realtime_url": REALTIME_URL,
        "context_status": "STATIC_METADATA_AVAILABLE_REALTIME_VERSION_BINDING_PENDING",
        "benchmark_eligibility": "NOT_ASSESSED",
        "historical_compatibility": "NOT_ESTABLISHED",
        "metadata_only": True,
        "accessed_fields": [
            "ZIP member byte hashes/CRC",
            *required,
            "linked_datasets public Alerts.pb linkage",
        ],
    }


def acquire_static_context(
    card_path: Path,
    *,
    expected_card_sha256: str,
    store: Path,
    client: httpx.Client,
    clock: Callable[[], datetime] = lambda: datetime.now(UTC),
    monotonic: Callable[[], float] = time.monotonic,
) -> dict[str, object]:
    card_bytes = card_path.read_bytes()
    if hashlib.sha256(card_bytes).hexdigest() != expected_card_sha256:
        raise ValueError("Approved card digest mismatch")
    card = StaticCard.model_validate_json(card_bytes)
    if (
        client.auth is not None
        or client.cookies
        or any(key in client.headers for key in ("authorization", "cookie", "proxy-authorization"))
    ):
        raise ValueError("Acquisition client must not carry credentials/cookies")
    window, bounds = card.proposed_window_utc, card.requests
    now = clock()
    if now.tzinfo is None or not window.starts_at <= now < window.ends_at:
        raise ValueError("Outside approved acquisition window")
    if (
        window.ends_at <= window.starts_at
        or (window.ends_at - window.starts_at).total_seconds() > 7200
    ):
        raise ValueError("Invalid approved acquisition window")
    expected_archive = {
        "max_members": 256,
        "max_member_uncompressed_bytes": 256_000_000,
        "max_total_uncompressed_bytes": 512_000_000,
        "extract_to_disk": False,
        "reject_duplicate_names": True,
        "reject_encrypted_members": True,
        "reject_absolute_parent_or_symlink_paths": True,
        "retain_original_zip_intact": True,
    }
    if card.archive_bounds != expected_archive:
        raise ValueError("Archive limits differ from implemented approved contract")
    if store.is_symlink() or store.resolve().is_relative_to(Path("data/raw").resolve()):
        raise ValueError("Static store must be separate from legacy raw data")
    store.mkdir(parents=True, exist_ok=True)
    for name in (
        "acquisition.lock",
        "pending.json",
        "result.json",
        "raw",
        "card.json",
        "partial.body",
    ):
        if (store / name).is_symlink():
            raise ValueError("Static store children must not be symlinks")
    started = monotonic()

    def check_time() -> None:
        if clock() >= window.ends_at or monotonic() - started >= bounds.max_elapsed_seconds:
            raise ValueError("Acquisition time/window exhausted")

    with _process_lock(store / "acquisition.lock"):
        if (store / "pending.json").exists() or (store / "result.json").exists():
            raise ValueError("Attempt already retained; no duplicate acquisition or retry")
        with (store / "card.json").open("xb") as card_handle:
            card_handle.write(card_bytes)
        pending = {
            "status": "PENDING",
            "started_at": now.isoformat(),
            "endpoint": STATIC_URL,
            "card_sha256": expected_card_sha256,
            "max_requests": 1,
        }
        with (store / "pending.json").open("x") as pending_handle:
            json.dump(pending, pending_handle, indent=2)
            pending_handle.flush()
            os.fsync(pending_handle.fileno())
        body = bytearray()
        result: dict[str, object] = dict(pending)
        result["status"] = "FAILED"
        result["requests_dispatched"] = 0
        access_log: list[dict[str, object]] = []
        result["metadata_accesses"] = access_log
        try:
            check_time()
            with _deadline(
                min(bounds.max_elapsed_seconds, (window.ends_at - clock()).total_seconds())
            ):
                result["requests_dispatched"] = 1
                with (
                    (store / "partial.body").open("xb") as partial_handle,
                    client.stream(
                        "GET",
                        STATIC_URL,
                        follow_redirects=False,
                        timeout=bounds.timeout_seconds,
                        headers={"Accept-Encoding": "gzip, deflate, identity"},
                    ) as response,
                ):
                    result["http_status"] = response.status_code
                    result["response_headers"] = {
                        k: response.headers[k]
                        for k in ("content-type", "content-length", "etag", "last-modified", "date")
                        if k in response.headers
                    }
                    for chunk in response_chunks(
                        response, min(bounds.max_response_bytes, bounds.max_total_bytes)
                    ):
                        check_time()
                        remaining = min(bounds.max_response_bytes, bounds.max_total_bytes) - len(
                            body
                        )
                        body.extend(chunk[:remaining])
                        partial_handle.write(chunk[:remaining])
                        partial_handle.flush()
                        os.fsync(partial_handle.fileno())
                        if len(chunk) > remaining:
                            result["truncated"] = True
                            raise ValueError("Static response exceeds approved byte bound")
                    response.raise_for_status()
                result["metadata"] = _metadata(
                    bytes(body), check_time=check_time, access_log=access_log
                )
            result["status"] = "CAPTURED_CONTEXT_PENDING"
        except (
            httpx.HTTPError,
            ValueError,
            csv.Error,
            zipfile.BadZipFile,
            OSError,
            RuntimeError,
        ) as error:
            if isinstance(error, DecodedLimitError):
                result["truncated"] = True
            result["error"] = f"{type(error).__name__}: {error}"
        except KeyboardInterrupt:
            result["status"] = "INTERRUPTED"
            result["error"] = "KeyboardInterrupt; partial bytes retained"
        finally:
            raw_path, digest = _save_content(store.resolve() / "raw", bytes(body))
            result.update(
                {
                    "raw_path": raw_path,
                    "raw_sha256": digest,
                    "received_bytes": len(body),
                    "finished_at": clock().isoformat(),
                    "elapsed_seconds": monotonic() - started,
                    "model_calls": 0,
                    "claim_changes": 0,
                }
            )
            for access in access_log:
                access.update(
                    {
                        "raw_sha256": digest,
                        "role": "static_context_metadata",
                        "logged_at": clock().isoformat(),
                        "card_sha256": expected_card_sha256,
                    }
                )
            with (store / "result.json").open("x") as result_handle:
                json.dump(result, result_handle, indent=2)
        return result
