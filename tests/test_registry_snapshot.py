"""Lossless checkpoint safety uses temporary authored bytes and no network."""

import hashlib
import json
from pathlib import Path

import pytest

from saferev.group_registry import Access, GroupRegistry
from saferev.registry_snapshot import (
    MARKER,
    RegistrySnapshot,
    create_registry_snapshot,
    guard_registry_snapshot,
    restore_registry_snapshot,
)


def fixture(tmp_path):
    path = tmp_path / "events.jsonl"
    registry = GroupRegistry(path)
    registry.record_access(
        Access(
            record_ids=[],
            material_paths_hashes={"authored": "a" * 64},
            kind="STRUCTURAL",
            purpose="authored",
            allowed_split="structural",
            decision="ALLOWED",
        ),
        actor="test",
        role="fixture",
        session="fixture",
    )
    return path, registry


def test_lossless_fresh_clone_restore_guard_and_existing_instance(tmp_path):
    path, registry = fixture(tmp_path)
    original = path.read_bytes()
    snapshot = create_registry_snapshot(path)
    assert path.read_bytes() == original
    archive = path.parent / snapshot.archive_file
    assert hashlib.sha256(archive.read_bytes()).hexdigest() == snapshot.archive_sha256
    path.unlink()
    with pytest.raises(ValueError, match="Restore"):
        GroupRegistry(path)
    with pytest.raises(ValueError, match="Restore"):
        registry.events()
    restore_registry_snapshot(path.parent / MARKER)
    assert path.read_bytes() == original and len(GroupRegistry(path).events()) == 1
    assert restore_registry_snapshot(path.parent / MARKER) == snapshot


def test_new_append_retains_prefix_and_all_prior_snapshots(tmp_path):
    path, registry = fixture(tmp_path)
    first = create_registry_snapshot(path)
    files = {str(p): p.read_bytes() for p in (tmp_path / "registry_snapshots").iterdir()}
    registry.record_access(
        Access(
            record_ids=[],
            material_paths_hashes={"authored": "b" * 64},
            kind="STRUCTURAL",
            purpose="second append",
            allowed_split="structural",
            decision="ALLOWED",
        ),
        actor="test",
        role="fixture",
        session="second",
    )
    guard_registry_snapshot(path)
    second = create_registry_snapshot(path)
    assert second.raw_bytes > first.raw_bytes and second.raw_sha256 != first.raw_sha256
    assert all(Path(p).read_bytes() == data for p, data in files.items())
    assert create_registry_snapshot(path) == second


@pytest.mark.parametrize("change", ["different", "later"])
def test_restore_never_overwrites_existing_work(tmp_path, change):
    path, _ = fixture(tmp_path)
    create_registry_snapshot(path)
    if change == "different":
        path.write_bytes(b"other existing bytes")
    else:
        with path.open("ab") as handle:
            handle.write(b"future work")
    before = path.read_bytes()
    with pytest.raises(ValueError, match="refusing to overwrite"):
        restore_registry_snapshot(tmp_path / MARKER)
    assert path.read_bytes() == before


@pytest.mark.parametrize("change", ["compressed_hash", "decoded_bound", "truncated"])
def test_corrupt_archive_never_publishes_partial_runtime_file(tmp_path, change):
    path, _ = fixture(tmp_path)
    snap = create_registry_snapshot(path)
    path.unlink()
    archive = tmp_path / snap.archive_file
    marker = tmp_path / MARKER
    value = json.loads(marker.read_text())
    if change == "compressed_hash":
        archive.write_bytes(b"changed")
    elif change == "decoded_bound":
        value["raw_bytes"] = 1
    else:
        archive.write_bytes(archive.read_bytes()[:-5])
        value["archive_bytes"] = archive.stat().st_size
        value["archive_sha256"] = hashlib.sha256(archive.read_bytes()).hexdigest()
    marker.write_text(json.dumps(value))
    with pytest.raises((ValueError, EOFError)):
        restore_registry_snapshot(marker)
    assert not path.exists()


def test_changed_or_truncated_active_prefix_is_rejected(tmp_path):
    path, registry = fixture(tmp_path)
    create_registry_snapshot(path)
    path.write_bytes(b"changed")
    with pytest.raises(ValueError):
        registry.events()


def test_manifest_rejects_archive_path_escape():
    with pytest.raises(ValueError, match="fixed content-addressed"):
        RegistrySnapshot(
            raw_sha256="a" * 64,
            raw_bytes=1,
            archive_file="../secret.gz",
            archive_sha256="b" * 64,
            archive_bytes=1,
        )
