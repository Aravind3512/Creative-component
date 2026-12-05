"""Every public registry write, including denied access, has an exact snapshot."""

import hashlib
import json

import pytest
from test_group_registry import for_split

from saferev.checkpoint_registry import CheckpointRegistry
from saferev.group_registry import Access


def test_registry_commit_and_denied_access_are_both_snapshotted(tmp_path):
    registry = CheckpointRegistry(tmp_path / "events.jsonl")
    record = for_split("reserved")
    registry.ingest_with_receipt([record], [], actor="test", role="fixture", session="fixture")
    first = json.loads((tmp_path / "REGISTRY_SNAPSHOT.json").read_bytes())
    assert first["raw_sha256"] == hashlib.sha256(registry.path.read_bytes()).hexdigest()
    with pytest.raises(PermissionError):
        registry.record_access(
            Access(
                record_ids=[record.record_id],
                material_paths_hashes={"synthetic": record.fields.raw_sha256},
                kind="SEMANTIC",
                purpose="test denial",
                allowed_split="development",
                decision="ALLOWED",
            ),
            actor="test",
            role="fixture",
            session="fixture",
        )
    last = json.loads((tmp_path / "REGISTRY_SNAPSHOT.json").read_bytes())
    assert last["raw_sha256"] == hashlib.sha256(registry.path.read_bytes()).hexdigest()
    assert first["raw_sha256"] != last["raw_sha256"]
    assert (tmp_path / first["archive_file"]).exists()
