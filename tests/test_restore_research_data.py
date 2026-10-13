"""Migration-only source-bundle trust-boundary checks."""

import hashlib
import importlib.util
import json
import sys
from pathlib import Path
from zipfile import ZipFile

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/restore_research_data.py"
SPEC = importlib.util.spec_from_file_location("restore_research_data", SCRIPT)
assert SPEC is not None and SPEC.loader is not None
MODULE = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = MODULE
SPEC.loader.exec_module(MODULE)


def make_bundle(root: Path, names: list[str]) -> None:
    data = root / "data"
    data.mkdir()
    archive = data / "research_sources.zip"
    payload = b"controlled capture"
    with ZipFile(archive, "w") as z:
        for name in names:
            z.writestr(name, payload)
    rows = [
        {"path": n, "bytes": len(payload), "sha256": hashlib.sha256(payload).hexdigest()}
        for n in names
    ]
    (data / "research_sources_manifest.json").write_text(
        json.dumps(
            {
                "archive_sha256": hashlib.sha256(archive.read_bytes()).hexdigest(),
                "files": rows,
                "file_count": len(rows),
                "uncompressed_bytes": len(payload) * len(rows),
            }
        )
    )


def test_restore_is_idempotent(tmp_path: Path) -> None:
    make_bundle(tmp_path, ["raw/one.xml"])
    assert MODULE.restore(tmp_path) == 1
    assert MODULE.restore(tmp_path) == 0


@pytest.mark.parametrize("name", ["../escape.xml", "raw/../escape.xml", "/raw/escape.xml"])
def test_unsafe_member_rejected(tmp_path: Path, name: str) -> None:
    make_bundle(tmp_path, [name])
    with pytest.raises(ValueError):
        MODULE.restore(tmp_path)
    assert not (tmp_path / "data/raw").exists()


def test_hash_mismatch_rejected_before_writes(tmp_path: Path) -> None:
    make_bundle(tmp_path, ["raw/one.xml"])
    p = tmp_path / "data/research_sources_manifest.json"
    d = json.loads(p.read_text())
    d["files"][0]["sha256"] = "0" * 64
    p.write_text(json.dumps(d))
    with pytest.raises(ValueError, match="hash mismatch"):
        MODULE.restore(tmp_path)
    assert not (tmp_path / "data/raw").exists()


def test_existing_conflict_prevents_all_writes(tmp_path: Path) -> None:
    make_bundle(tmp_path, ["raw/one.xml", "raw/two.xml"])
    raw = tmp_path / "data/raw"
    raw.mkdir()
    (raw / "two.xml").write_bytes(b"original")
    with pytest.raises(ValueError, match="conflicting existing"):
        MODULE.restore(tmp_path)
    assert not (raw / "one.xml").exists()
    assert (raw / "two.xml").read_bytes() == b"original"


def test_destination_symlink_rejected(tmp_path: Path) -> None:
    make_bundle(tmp_path, ["raw/one.xml"])
    outside = tmp_path / "outside"
    outside.mkdir()
    (tmp_path / "data/raw").symlink_to(outside, target_is_directory=True)
    with pytest.raises(ValueError, match="escapes"):
        MODULE.restore(tmp_path)
    assert not list(outside.iterdir())
