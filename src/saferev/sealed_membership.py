"""Versioned terminal-batch sealing, separate from a capture authorization horizon."""

import fcntl
import hashlib
import json
import sqlite3
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from saferev.cap_policy import Digest
from saferev.capture_guard import GuardCard, _pinned
from saferev.capture_worker import CaptureConfig
from saferev.static_acceptance import FilePin


class SealedBatch(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    version: Literal["terminal-capture-batch-v1"] = "terminal-capture-batch-v1"
    store: str
    guard_card: FilePin
    config_sha256: Digest
    database_sha256: Digest
    all_attempt_ids: list[str] = Field(min_length=1, max_length=4)
    files: dict[str, Digest]
    sealed_at: str
    sealing_implementation_sha256: Digest


def sha(path: Path) -> str:
    if path.is_symlink():
        raise ValueError("Sealed capture material cannot be a symlink")
    hasher = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def inventory(store: Path) -> dict[str, str]:
    files = {}
    for path in sorted(store.rglob("*")):
        if path.is_symlink():
            raise ValueError("Sealed capture inventory contains symlink")
        if path.is_file() and path.name != "worker.lock":
            if path.name.endswith(("-journal", "-wal", "-shm")):
                raise ValueError("Capture has an active/transient SQLite sidecar")
            files[str(path.relative_to(store))] = sha(path)
    return files


def _terminal(store: Path, guard_pin: FilePin) -> tuple[CaptureConfig, list[str]]:
    if sha(Path(guard_pin.path)) != guard_pin.sha256:
        raise ValueError("Approved guard card differs from external pin")
    guard = GuardCard.model_validate_json(Path(guard_pin.path).read_bytes())
    config = CaptureConfig.model_validate_json((store / "config.json").read_bytes())
    approved = CaptureConfig.model_validate_json(_pinned(guard.capture_config))
    _pinned(guard.collection_manifest)
    canonical_sha = hashlib.sha256(approved.model_dump_json(indent=2).encode()).hexdigest()
    if sha(store / "config.json") != canonical_sha or config.max_requests != 4:
        raise ValueError("Seal is not bound to a single-use four-request guard configuration")
    pending = json.loads((store / "guard_pending.json").read_bytes())
    if pending["card_sha256"] != guard_pin.sha256 or (
        Path(pending["card_path"]).resolve() != Path(guard_pin.path).resolve()
    ):
        raise ValueError("Capture pending receipt differs from guard authority")
    result, failure = store / "guard_result.json", store / "guard_failure.json"
    if result.exists() == failure.exists():
        raise ValueError("Exactly one terminal guard result/failure must be present")
    with closing(
        sqlite3.connect((store / "captures.sqlite").resolve().as_uri() + "?mode=ro", uri=True)
    ) as db:
        rows = db.execute("SELECT id,status,finished FROM attempts ORDER BY id").fetchall()
    if not 1 <= len(rows) <= 4 or any(r[1] == "PENDING" or r[2] is None for r in rows):
        raise ValueError("Every attempted capture must be terminal before sealing")
    return config, [str(r[0]) for r in rows]


def seal_capture_batch(
    store: Path, guard_pin: FilePin, destination: Path, *, now: datetime | None = None
) -> SealedBatch:
    if store.is_symlink() or (store / "worker.lock").is_symlink():
        raise ValueError("Capture store/lock cannot be a symlink")
    with (store / "worker.lock").open("rb") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as error:
            raise RuntimeError("Active capture cannot be sealed") from error
        _, attempts = _terminal(store, guard_pin)
        receipt = SealedBatch(
            store=str(store.resolve()),
            guard_card=guard_pin,
            config_sha256=sha(store / "config.json"),
            database_sha256=sha(store / "captures.sqlite"),
            all_attempt_ids=attempts,
            files=inventory(store),
            sealed_at=(now or datetime.now(UTC)).isoformat(),
            sealing_implementation_sha256=sha(Path(__file__)),
        )
        with destination.open("x") as handle:
            handle.write(receipt.model_dump_json(indent=2) + "\n")
    return receipt


def verify_sealed_batch(
    pin: FilePin, store: Path, config_sha: str, db_sha: str, attempt_ids: list[str]
) -> None:
    """Caller retains the existing cohort lock throughout intake and final recheck."""
    if sha(Path(pin.path)) != pin.sha256:
        raise ValueError("Sealed batch receipt differs from external pin")
    receipt = SealedBatch.model_validate_json(Path(pin.path).read_bytes())
    if receipt.sealing_implementation_sha256 != sha(Path(__file__)):
        raise ValueError("Sealing implementation differs from receipt")
    if (
        receipt.store != str(store.resolve())
        or receipt.config_sha256 != config_sha
        or receipt.database_sha256 != db_sha
        or receipt.all_attempt_ids != attempt_ids
    ):
        raise ValueError("Sealed batch differs from membership card")
    _terminal(store, receipt.guard_card)
    if inventory(store) != receipt.files:
        raise ValueError("Sealed inventory changed, including retained failed/partial material")
