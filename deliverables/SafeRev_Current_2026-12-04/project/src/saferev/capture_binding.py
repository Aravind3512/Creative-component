"""Read-only capture receipt binding, separate from frozen capture and source policy.

Binding proves local byte/request consistency, never authentication, complete-feed
coverage, semantic correctness or benchmark eligibility. No carrier is decoded here.
Callers must log any fresh intake access under the exposure/reservation protocol.
"""

import hashlib
import json
import re
import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Literal

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, StrictInt, StrictStr

from saferev.capture_worker import CaptureConfig


def _object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON key: {key}")
        result[key] = value
    return result


def _json(value: str) -> object:
    return json.loads(value, object_pairs_hook=_object)


class CaptureReceipt(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    id: StrictStr = Field(min_length=1)
    stream: StrictStr
    family: Literal["NWS", "IPAWS", "GTFS_RT", "WZDX"]
    endpoint: StrictStr
    params: StrictStr
    started: AwareDatetime
    finished: AwareDatetime | None
    status: Literal["PENDING", "CAPTURED", "FAILED", "INTERRUPTED"]
    http_status: StrictInt | None = Field(ge=100, le=599)
    received: StrictInt | None = Field(ge=0)
    charged: StrictInt = Field(ge=0)
    raw_path: StrictStr | None
    sha256: StrictStr | None = Field(pattern=r"^[0-9a-f]{64}$")
    error: StrictStr | None
    config_sha256: StrictStr = Field(pattern=r"^[0-9a-f]{64}$")
    response_headers: StrictStr
    truncated: StrictInt = Field(ge=0, le=1)
    completeness: Literal["UNKNOWN"]
    decoding: Literal["NOT_DECODED"]
    exposure: Literal["STRUCTURAL_RAW_INTAKE"]


class ReceiptBinding(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    retained_receipt: dict[str, object]
    receipt: CaptureReceipt | None = None
    body: bytes | None = None
    binding_issues: list[str] = Field(default_factory=list)
    capture_issues: list[str] = Field(default_factory=list)
    benchmark_eligibility: Literal["NOT_ASSESSED"] = "NOT_ASSESSED"

    @property
    def capture_usable(self) -> bool:
        return self.body is not None and not self.binding_issues and not self.capture_issues


def bind_capture(store: Path, attempt_id: str, *, expected_config_sha256: str) -> ReceiptBinding:
    """Verify one receipt against an externally pinned canonical configuration hash.

    Store-level corruption fails explicitly. Row-level failures retain the original
    database values and diagnostics. Failed/partial bodies may bind for audit, but
    are never marked usable. Neither the SQLite database nor raw objects are written.
    A shared nonblocking lock prevents reading during an active capture cycle.
    """
    import fcntl

    if store.is_symlink() or (store / "worker.lock").is_symlink():
        raise ValueError("Store and lock must not be symlinks")
    # A dispatched capture always has this file. Do not create/adopt an unbound store.
    with (store / "worker.lock").open("rb") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_SH | fcntl.LOCK_NB)
        except BlockingIOError as error:
            raise RuntimeError("Active capture cycle; defer receipt binding") from error
        try:
            return _bind_capture(store, attempt_id, expected_config_sha256)
        finally:
            fcntl.flock(lock, fcntl.LOCK_UN)


def _bind_capture(store: Path, attempt_id: str, expected_config_sha256: str) -> ReceiptBinding:
    if not re.fullmatch(r"[0-9a-f]{64}", expected_config_sha256):
        raise ValueError("Expected canonical configuration digest is required")
    if store.is_symlink():
        raise ValueError("Store must not be a symlink")
    folder = store.resolve(strict=True)
    for name in ("config.json", "captures.sqlite", "raw"):
        if (folder / name).is_symlink():
            raise ValueError("Store children must not be symlinks")
    with (folder / "config.json").open("rb") as handle:
        config_bytes = handle.read(100_001)
    if len(config_bytes) > 100_000:
        raise ValueError("Configuration exceeds binding reader bound")
    if hashlib.sha256(config_bytes).hexdigest() != expected_config_sha256:
        raise ValueError("Configuration differs from externally pinned digest")
    _json(config_bytes.decode())
    config = CaptureConfig.model_validate_json(config_bytes)
    if config.model_dump_json(indent=2).encode() != config_bytes:
        raise ValueError("Configuration is not the worker's canonical stored binding")
    database = (folder / "captures.sqlite").resolve(strict=True)
    with closing(sqlite3.connect(database.as_uri() + "?mode=ro", uri=True)) as connection:
        connection.row_factory = sqlite3.Row
        row = connection.execute("SELECT * FROM attempts WHERE id=?", (attempt_id,)).fetchone()
    if row is None:
        raise ValueError("Capture receipt does not exist")
    result = ReceiptBinding(retained_receipt=dict(row))
    try:
        receipt = CaptureReceipt.model_validate_json(json.dumps(dict(row)))
        result.receipt = receipt
        feed = next((f for f in config.feeds if f.stream_id == receipt.stream), None)
        if receipt.config_sha256 != expected_config_sha256:
            result.binding_issues.append("RECEIPT_CONFIG_MISMATCH")
        if receipt.charged > config.max_response_bytes:
            result.binding_issues.append("CHARGE_EXCEEDS_CARD_BOUND")
        if not config.live_enabled:
            result.binding_issues.append("CARD_DID_NOT_AUTHORIZE_CAPTURE")
        if feed is None or (receipt.family, receipt.endpoint, _json(receipt.params)) != (
            feed.family,
            feed.endpoint,
            feed.params,
        ):
            result.binding_issues.append("REQUEST_CONTEXT_MISMATCH")
        headers = _json(receipt.response_headers)
        if not isinstance(headers, dict) or any(
            not isinstance(k, str) or not isinstance(v, str) for k, v in headers.items()
        ):
            result.binding_issues.append("INVALID_RESPONSE_HEADERS")
        if not config.starts_at <= receipt.started < config.ends_at:
            result.binding_issues.append("START_OUTSIDE_CARD_WINDOW")
        if receipt.finished is None or receipt.finished < receipt.started:
            result.capture_issues.append("MISSING_OR_REVERSED_FINISH")
        if receipt.status != "CAPTURED":
            result.capture_issues.append(f"ATTEMPT_{receipt.status}")
        if receipt.http_status is None or not 200 <= receipt.http_status < 300:
            result.capture_issues.append("NON_SUCCESS_HTTP")
        if receipt.truncated:
            result.capture_issues.append("TRUNCATED_BODY")
        if receipt.error is not None:
            result.capture_issues.append("RETAINED_ERROR")
        if receipt.raw_path is None or receipt.sha256 is None or receipt.received is None:
            result.binding_issues.append("NO_CONTENT_BINDING")
        else:
            raw = Path(receipt.raw_path)
            expected = folder / "raw" / receipt.sha256
            if raw != expected or raw.is_symlink() or raw.resolve(strict=True) != expected:
                result.binding_issues.append("CONTENT_PATH_MISMATCH")
            elif raw.stat().st_size > config.max_response_bytes:
                result.binding_issues.append("CONTENT_EXCEEDS_CARD_BOUND")
            else:
                with raw.open("rb") as handle:
                    body = handle.read(config.max_response_bytes + 1)
                if (
                    len(body) != receipt.received
                    or hashlib.sha256(body).hexdigest() != receipt.sha256
                    or receipt.charged < receipt.received
                ):
                    result.binding_issues.append("CONTENT_HASH_SIZE_OR_CHARGE_MISMATCH")
                else:
                    result.body = body
    except (ValueError, OSError, TypeError) as error:
        result.binding_issues.append(f"INVALID_RECEIPT: {type(error).__name__}: {error}")
    return result
