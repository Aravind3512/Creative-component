"""Lossless GitHub storage for a large append-only ledger; active path stays local.

No event or source meaning is inspected. Immutable gzip artifacts preserve exact
bytes. A current marker prevents a fresh checkout silently creating an empty ledger.
"""

import argparse
import gzip
import hashlib
import os
import tempfile
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from saferev.cap_policy import Digest
from saferev.capture_worker import _process_lock

MARKER = "REGISTRY_SNAPSHOT.json"
MAX_BYTES = 2_000_000_000


class RegistrySnapshot(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    version: Literal["lossless-registry-gzip-v1"] = "lossless-registry-gzip-v1"
    runtime_file: Literal["events.jsonl"] = "events.jsonl"
    raw_sha256: Digest
    raw_bytes: int = Field(ge=0, le=MAX_BYTES)
    archive_file: str
    archive_sha256: Digest
    archive_bytes: int = Field(ge=1, le=MAX_BYTES)

    @model_validator(mode="after")
    def exact_archive_path(self) -> "RegistrySnapshot":
        if self.archive_file != f"registry_snapshots/{self.raw_sha256}.jsonl.gz":
            raise ValueError("Snapshot archive path must be the fixed content-addressed path")
        return self


def _hash(path: Path, length: int | None = None) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        remaining = length
        while remaining is None or remaining > 0:
            data = handle.read(65536 if remaining is None else min(65536, remaining))
            if not data:
                if remaining:
                    raise ValueError("Ledger is shorter than its retained snapshot")
                break
            digest.update(data)
            if remaining is not None:
                remaining -= len(data)
    return digest.hexdigest()


def _manifest(path: Path) -> RegistrySnapshot:
    if path.is_symlink():
        raise ValueError("Snapshot marker cannot be a symlink")
    with path.open("rb") as handle:
        data = handle.read(8193)
    if len(data) > 8192:
        raise ValueError("Snapshot marker exceeds bound")
    return RegistrySnapshot.model_validate_json(data)


def guard_registry_snapshot(path: Path) -> None:
    """Existing active bytes must retain the current published snapshot as a prefix."""
    if path.name != "events.jsonl":
        return
    marker = path.parent / MARKER
    if marker.is_symlink():
        raise ValueError("Snapshot marker cannot be a symlink")
    if not marker.exists():
        return
    snapshot = _manifest(marker)
    if path.is_symlink() or not path.is_file():
        raise ValueError("Restore the retained registry snapshot before opening this ledger")
    if _hash(path, snapshot.raw_bytes) != snapshot.raw_sha256:
        raise ValueError(
            "Ledger does not retain its published snapshot; restore/inspect before use"
        )


def _atomic_json(path: Path, value: RegistrySnapshot) -> None:
    with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as handle:
        temp = Path(handle.name)
        try:
            handle.write(value.model_dump_json(indent=2) + "\n")
            handle.flush()
            os.fsync(handle.fileno())
        except BaseException:
            temp.unlink(missing_ok=True)
            raise
    try:
        os.replace(temp, path)
    finally:
        temp.unlink(missing_ok=True)


def create_registry_snapshot(path: Path) -> RegistrySnapshot:
    """Lock, compress and hash every byte, then atomically publish its marker.

    Active source bytes are never changed. Prior archives/sidecars remain intact.
    Hashing/compression failure cannot replace the prior marker.
    """
    if path.name != "events.jsonl" or path.is_symlink():
        raise ValueError("Snapshot requires the regular active events.jsonl path")
    lock = path.with_suffix(path.suffix + ".lock")
    if lock.is_symlink():
        raise ValueError("Snapshot lock cannot be a symlink")
    with _process_lock(lock):
        guard_registry_snapshot(path)
        if path.stat().st_size > MAX_BYTES:
            raise ValueError("Registry snapshot exceeds local resource limit")
        folder = path.parent / "registry_snapshots"
        if folder.is_symlink():
            raise ValueError("Snapshot folder cannot be a symlink")
        folder.mkdir(exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=folder, delete=False) as output:
            temp = Path(output.name)
            try:
                raw_hash = hashlib.sha256()
                raw_bytes = 0
                with (
                    path.open("rb") as source,
                    gzip.GzipFile(
                        filename="",
                        mode="wb",
                        fileobj=output,
                        mtime=0,
                        compresslevel=6,
                    ) as encoded,
                ):
                    for data in iter(lambda: source.read(65536), b""):
                        raw_hash.update(data)
                        raw_bytes += len(data)
                        encoded.write(data)
                output.flush()
                os.fsync(output.fileno())
                digest = raw_hash.hexdigest()
                archive = folder / f"{digest}.jsonl.gz"
                packed_hash = _hash(temp)
                if archive.exists() or archive.is_symlink():
                    if archive.is_symlink() or _hash(archive) != packed_hash:
                        raise ValueError("Existing immutable snapshot differs; do not overwrite")
                else:
                    # Link publishes without overwriting an existing immutable artifact.
                    os.link(temp, archive)
                snapshot = RegistrySnapshot(
                    raw_sha256=digest,
                    raw_bytes=raw_bytes,
                    archive_file=f"registry_snapshots/{digest}.jsonl.gz",
                    archive_sha256=packed_hash,
                    archive_bytes=temp.stat().st_size,
                )
            finally:
                temp.unlink(missing_ok=True)
        sidecar = folder / f"{snapshot.raw_sha256}.json"
        if sidecar.exists():
            if _manifest(sidecar) != snapshot:
                raise ValueError("Existing immutable snapshot sidecar differs")
        else:
            with sidecar.open("x") as handle:
                handle.write(snapshot.model_dump_json(indent=2) + "\n")
                handle.flush()
                os.fsync(handle.fileno())
        _atomic_json(path.parent / MARKER, snapshot)
        return snapshot


def restore_registry_snapshot(marker: Path) -> RegistrySnapshot:
    """Restore only a missing ledger; never overwrite different or later active data."""
    snapshot = _manifest(marker)
    path = marker.parent / snapshot.runtime_file
    archive = marker.parent / snapshot.archive_file
    lock = path.with_suffix(path.suffix + ".lock")
    if lock.is_symlink() or archive.is_symlink() or archive.parent.is_symlink():
        raise ValueError("Snapshot restore paths cannot be symlinks")
    with _process_lock(lock):
        if path.exists() or path.is_symlink():
            if (
                not path.is_symlink()
                and path.is_file()
                and path.stat().st_size == snapshot.raw_bytes
                and _hash(path) == snapshot.raw_sha256
            ):
                return snapshot
            raise ValueError("Existing ledger differs; refusing to overwrite retained work")
        if (
            archive.stat().st_size != snapshot.archive_bytes
            or _hash(archive) != snapshot.archive_sha256
        ):
            raise ValueError("Compressed snapshot hash/size differs")
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as target:
            temp = Path(target.name)
            try:
                observed = hashlib.sha256()
                count = 0
                with gzip.open(archive, "rb") as encoded:
                    while True:
                        chunk = encoded.read(min(65536, snapshot.raw_bytes - count + 1))
                        if not chunk:
                            break
                        count += len(chunk)
                        if count > snapshot.raw_bytes:
                            raise ValueError("Decoded snapshot exceeds declared size")
                        target.write(chunk)
                        observed.update(chunk)
                if count != snapshot.raw_bytes or observed.hexdigest() != snapshot.raw_sha256:
                    raise ValueError("Decoded snapshot hash/size differs")
                target.flush()
                os.fsync(target.fileno())
                os.link(temp, path)
            finally:
                temp.unlink(missing_ok=True)
    return snapshot


def main() -> None:
    parser = argparse.ArgumentParser(description="Lossless large-ledger checkpoint/restore")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--snapshot", type=Path)
    group.add_argument("--restore", type=Path)
    args = parser.parse_args()
    result = (
        create_registry_snapshot(args.snapshot)
        if args.snapshot is not None
        else restore_registry_snapshot(args.restore)
    )
    print(result.model_dump_json(indent=2))


if __name__ == "__main__":
    main()
