"""One bounded four-source cycle with durable pre-decoding transport evidence.

Wraps the frozen worker without altering its receipt semantics or source parsing.
Interrupted/failed transport bytes are evidence, never eligible source versions.
"""

import argparse
import hashlib
import json
import os
import signal
import sqlite3
import time
from collections.abc import Callable, Iterator
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path
from typing import Literal

import httpx
from pydantic import BaseModel, ConfigDict, Field

from saferev import bounded_http
from saferev.cap_policy import Digest
from saferev.capture_worker import CaptureConfig, CaptureWorker, _process_lock
from saferev.fresh_intake import ENDPOINTS
from saferev.static_acceptance import FilePin


class GuardCard(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    version: Literal["guarded-four-source-cycle-v2"]
    capture_config: FilePin
    collection_manifest: FilePin
    implementation_sha256: Digest
    decoder_sha256: Digest
    max_wall_seconds: int = Field(ge=1, le=120)
    max_transport_response_bytes: int = Field(ge=1, le=20_000_000)
    max_transport_total_bytes: int = Field(ge=1, le=80_000_000)
    max_dispatch_attempts: Literal[4]
    retries: Literal[0]
    redirects: Literal[False]
    model_calls: Literal[0]


def _save(path: Path, data: object) -> None:
    with path.open("x") as handle:
        json.dump(data, handle, indent=2)
        handle.write("\n")
        handle.flush()
        os.fsync(handle.fileno())


def _pinned(pin: FilePin) -> bytes:
    path = Path(pin.path)
    if path.is_symlink() or path.stat().st_size > 100_000:
        raise ValueError("Guard card input is a symlink or exceeds bound")
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != pin.sha256:
        raise ValueError("Guard input digest mismatch")
    return data


class _Spool(httpx.SyncByteStream):
    def __init__(
        self,
        original: httpx.SyncByteStream,
        parent: "_Transport",
        folder: Path,
        metadata: dict[str, object],
    ) -> None:
        self.original, self.parent, self.folder, self.metadata = original, parent, folder, metadata
        self.handle = (folder / "transport.body").open("xb")
        self.hasher = hashlib.sha256()
        self.received = 0
        self.exhausted = False
        self.failure: str | None = None
        self.closed = False

    def __iter__(self) -> Iterator[bytes]:
        try:
            for chunk in self.original:
                if time.monotonic() >= self.parent.deadline:
                    raise httpx.ReadTimeout("Collection card wall deadline exhausted")
                remaining = min(
                    self.parent.card.max_transport_response_bytes - self.received,
                    self.parent.card.max_transport_total_bytes - self.parent.received,
                )
                retained = chunk[: max(0, remaining)]
                self.handle.write(retained)
                self.handle.flush()
                os.fsync(self.handle.fileno())
                self.hasher.update(retained)
                self.received += len(retained)
                self.parent.received += len(retained)
                if len(retained) != len(chunk):
                    self.metadata["over_bound_bytes_observed"] = len(chunk) - len(retained)
                    raise httpx.ReadError(
                        "Transport byte bound exhausted; bounded partial retained"
                    )
                yield chunk
            self.exhausted = True
        except BaseException as error:
            self.failure = f"{type(error).__name__}: {error}"
            raise
        finally:
            self.close()

    def close(self) -> None:
        if self.closed:
            return
        self.closed = True
        try:
            self.original.close()
        finally:
            self.handle.close()
            _save(
                self.folder / "result.json",
                {
                    **self.metadata,
                    "finished_at": datetime.now(UTC).isoformat(),
                    "received_bytes": self.received,
                    "sha256": self.hasher.hexdigest(),
                    "stream_exhausted": self.exhausted,
                    "error": self.failure
                    if self.failure
                    else (None if self.exhausted else "STREAM_NOT_EXHAUSTED"),
                    "byte_layer": "HTTPX_TRANSPORT_BODY_BEFORE_DECODING",
                    "capture_completeness": "UNKNOWN",
                },
            )


class _Decoded(httpx.SyncByteStream):
    def __init__(self, spool: _Spool, encoding: str, limit: int) -> None:
        self.spool, self.encoding, self.limit = spool, encoding, limit

    def __iter__(self) -> Iterator[bytes]:
        count = 0
        failure: str | None = None
        try:
            for chunk in bounded_http.decode_chunks(self.spool, self.encoding, self.limit):
                count += len(chunk)
                yield chunk
        except BaseException as error:
            failure = type(error).__name__
            if isinstance(error, httpx.DecodingError):
                # HTTPX may discard its iter_bytes buffer on decoder failure.
                # The frozen worker charges its full pending reservation for
                # TransportError, so do not return unobserved output to budget.
                raise httpx.ReadError("Bounded decoding failed; retain full byte charge") from error
            raise
        finally:
            self.close()
            _save(
                self.spool.folder / "decode_result.json",
                {
                    "encoding": self.encoding,
                    "decoded_bytes": count,
                    "output_limit": self.limit,
                    "status": "FAILED" if failure else "ENCODING_COMPLETE",
                    "error_type": failure,
                    "transport_headers_preserved_in": "result.json",
                },
            )

    def close(self) -> None:
        self.spool.close()


class _Transport(httpx.BaseTransport):
    def __init__(
        self, inner: httpx.BaseTransport, worker: CaptureWorker, card: GuardCard, deadline: float
    ) -> None:
        self.inner, self.worker, self.card, self.deadline = inner, worker, card, deadline
        self.received = 0
        self.dispatched = 0

    def handle_request(self, request: httpx.Request) -> httpx.Response:
        if time.monotonic() >= self.deadline:
            raise httpx.ReadTimeout("Card wall deadline exhausted; no network dispatch")
        if self.received >= self.card.max_transport_total_bytes:
            raise httpx.ReadError("Transport cohort byte budget exhausted; no network dispatch")
        if self.dispatched >= self.card.max_dispatch_attempts:
            raise httpx.ReadError("Dispatch budget exhausted")
        feed = next(
            (
                f
                for f in self.worker.config.feeds
                if request.url == httpx.URL(f.endpoint, params=f.params)
            ),
            None,
        )
        if request.method != "GET" or feed is None or feed.endpoint != ENDPOINTS[feed.family]:
            raise httpx.ReadError("Request outside pinned four-source stream/filter contract")
        with closing(sqlite3.connect(self.worker.db.as_uri() + "?mode=ro", uri=True)) as db:
            pending = db.execute(
                "SELECT id,charged FROM attempts WHERE stream=? AND status=?",
                (feed.stream_id, "PENDING"),
            ).fetchall()
        if len(pending) != 1:
            raise httpx.ReadError("Cannot uniquely bind transport to pending capture attempt")
        attempt_id = pending[0][0]
        folder = self.worker.folder / "transport" / attempt_id
        folder.mkdir(parents=True, exist_ok=False)
        metadata: dict[str, object] = {
            "attempt_id": attempt_id,
            "stream": feed.stream_id,
            "request_url": str(request.url),
            "started_at": datetime.now(UTC).isoformat(),
            "dispatch_attempted": True,
            "config_sha256": hashlib.sha256(
                (self.worker.folder / "config.json").read_bytes()
            ).hexdigest(),
        }
        _save(folder / "pending.json", metadata)
        self.dispatched += 1
        try:
            response = self.inner.handle_request(request)
        except BaseException as error:
            _save(
                folder / "result.json",
                {
                    **metadata,
                    "received_bytes": 0,
                    "error": f"{type(error).__name__}: {error}",
                    "stream_exhausted": False,
                    "capture_completeness": "UNKNOWN",
                },
            )
            raise
        metadata["http_status"] = response.status_code
        metadata["response_headers"] = {
            k: response.headers[k]
            for k in ("content-type", "content-encoding", "etag", "last-modified", "date")
            if k in response.headers
        }
        if not isinstance(response.stream, httpx.SyncByteStream):
            raise httpx.ReadError("Synchronous capture requires a synchronous transport stream")
        spool = _Spool(response.stream, self, folder, metadata)
        headers = response.headers.copy()
        encoding = headers.pop("content-encoding", "identity")
        headers.pop("content-length", None)
        return httpx.Response(
            response.status_code,
            headers=headers,
            stream=_Decoded(spool, encoding, int(pending[0][1])),
            extensions=response.extensions,
        )

    def close(self) -> None:
        self.inner.close()


def guarded_capture(
    card_path: Path,
    *,
    expected_card_sha256: str,
    store: Path,
    transport: httpx.BaseTransport | None = None,
    clock: Callable[[], datetime] = lambda: datetime.now(UTC),
) -> dict[str, object]:
    card = GuardCard.model_validate_json(
        _pinned(FilePin(path=str(card_path), sha256=expected_card_sha256))
    )
    if hashlib.sha256(Path(__file__).read_bytes()).hexdigest() != card.implementation_sha256:
        raise ValueError("Capture guard implementation differs from card")
    if hashlib.sha256(Path(bounded_http.__file__).read_bytes()).hexdigest() != card.decoder_sha256:
        raise ValueError("Bounded decoder implementation differs from card")
    config = CaptureConfig.model_validate_json(_pinned(card.capture_config))
    _pinned(card.collection_manifest)
    if (
        not config.live_enabled
        or config.max_requests != 4
        or any(f.endpoint != ENDPOINTS[f.family] for f in config.feeds)
    ):
        raise ValueError("Guard requires the live-enabled bounded four-source config")
    if not config.starts_at <= clock() < config.ends_at:
        raise ValueError("Outside explicit capture UTC window")
    if store.exists():
        raise ValueError("Guard is single use; retain existing store and receipts")
    if signal.getitimer(signal.ITIMER_REAL)[0] != 0:
        raise ValueError("Another process alarm is active; capture must be isolated")
    worker = CaptureWorker(config, store)
    seconds = min(card.max_wall_seconds, (config.ends_at - clock()).total_seconds())
    if seconds <= 0:
        raise ValueError("Card window ended before dispatch")
    guarded = _Transport(
        transport if transport is not None else httpx.HTTPTransport(retries=0, trust_env=False),
        worker,
        card,
        time.monotonic() + seconds,
    )
    previous = signal.getsignal(signal.SIGALRM)

    def exhausted(signum: int, frame: object) -> None:
        raise httpx.ReadTimeout("Collection card total wall deadline exhausted")

    _save(
        worker.folder / "guard_pending.json",
        {
            "card_path": str(card_path),
            "card_sha256": expected_card_sha256,
            "started_at": clock().isoformat(),
            "max_elapsed_seconds": seconds,
        },
    )
    signal.signal(signal.SIGALRM, exhausted)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        with httpx.Client(
            transport=guarded,
            trust_env=False,
            follow_redirects=False,
            headers={"Accept-Encoding": "gzip, deflate, identity"},
        ) as client:
            outcomes = worker.cycle(client, clock=clock)
        result: dict[str, object] = {
            "status": "BOUNDED_CAPTURE_CYCLE_RETURNED",
            "outcomes": outcomes,
            "dispatch_attempts": guarded.dispatched,
            "transport_bytes_retained": guarded.received,
            "model_calls": 0,
            "claim_changes": 0,
            "decoding": "SOURCE_NOT_PARSED",
            "transport_decoding": "BOUNDED_V2",
        }
        _save(worker.folder / "guard_result.json", result)
        return result
    except BaseException as error:
        _save(
            worker.folder / "guard_failure.json",
            {
                "status": "FAILED_OR_INTERRUPTED",
                "error_type": type(error).__name__,
                "error": str(error),
                "dispatch_attempts": guarded.dispatched,
                "transport_bytes_retained": guarded.received,
            },
        )
        raise
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous)
        with _process_lock(worker.folder / "worker.lock"), closing(worker._connect()) as db:
            db.execute(
                "UPDATE attempts SET status='INTERRUPTED', finished=?, error=? "
                "WHERE status='PENDING'",
                (
                    clock().isoformat(),
                    "Guard interrupted; transport partials retained by attempt ID",
                ),
            )
            db.commit()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--card", type=Path, required=True)
    parser.add_argument("--sha256", required=True)
    parser.add_argument("--store", type=Path, required=True)
    parser.add_argument("--live", action="store_true")
    args = parser.parse_args()
    if not args.live:
        parser.error("Explicit --live and a pinned bounded card are required")
    print(
        json.dumps(guarded_capture(args.card, expected_card_sha256=args.sha256, store=args.store))
    )


if __name__ == "__main__":
    main()
