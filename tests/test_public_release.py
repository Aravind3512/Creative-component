"""Offline release-boundary tests; require no Streamlit or external services."""

import hashlib
import json
import os
import runpy
from datetime import UTC, datetime
from pathlib import Path

import pytest

from saferev.operations.contracts import PublicSnapshot
from saferev.operations.export import export_public
from saferev.operations.public_release import verify_public_export
from saferev.operations.publication import write_snapshot


@pytest.fixture
def runtime(tmp_path: Path) -> Path:
    result = tmp_path / "runtime"
    export_public(result)
    return result


def test_clean_export(runtime: Path) -> None:
    manifest = verify_public_export(runtime)
    assert len(manifest) == 16
    assert manifest == json.loads((runtime / "EXPORT_MANIFEST.json").read_text())


def test_exported_launcher_reads_bundled_snapshot_without_cloud_secret(
    runtime: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    write_snapshot(PublicSnapshot(generated_at=datetime.now(UTC)), runtime / "public.json")
    monkeypatch.delenv("SAFEREV_PUBLIC_SNAPSHOT", raising=False)
    runpy.run_path(str(runtime / "app.py"), run_name="saferev_launch_test")
    assert os.environ["SAFEREV_PUBLIC_SNAPSHOT"] == str(runtime / "public.json")


@pytest.mark.parametrize("extra", ["data/raw.txt", ".streamlit/secrets.toml", "extra.py"])
def test_extra_file_rejected(runtime: Path, extra: str) -> None:
    path = runtime / extra
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("authored control")
    with pytest.raises(ValueError, match="inventory"):
        verify_public_export(runtime)


def test_extra_empty_directory_rejected(runtime: Path) -> None:
    (runtime / "private").mkdir()
    with pytest.raises(ValueError, match="inventory"):
        verify_public_export(runtime)


def test_missing_file_rejected(runtime: Path) -> None:
    (runtime / "app.py").unlink()
    with pytest.raises(ValueError, match="inventory"):
        verify_public_export(runtime)


def test_same_size_mutation_and_forged_manifest_rejected(runtime: Path) -> None:
    path = runtime / "app.py"
    raw = path.read_bytes()
    changed = bytes([raw[0] ^ 1]) + raw[1:]
    path.write_bytes(changed)
    manifest_path = runtime / "EXPORT_MANIFEST.json"
    manifest = json.loads(manifest_path.read_text())
    manifest["app.py"] = hashlib.sha256(changed).hexdigest()
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n")
    with pytest.raises(ValueError, match="bytes mismatch"):
        verify_public_export(runtime)


def test_manifest_only_mutation_rejected(runtime: Path) -> None:
    path = runtime / "EXPORT_MANIFEST.json"
    path.write_bytes(path.read_bytes().replace(b'"app.py"', b'"bad.py"'))
    with pytest.raises(ValueError, match="bytes mismatch"):
        verify_public_export(runtime)


def test_symlink_file_rejected(runtime: Path, tmp_path: Path) -> None:
    path = runtime / "app.py"
    copy = tmp_path / "copy.py"
    copy.write_bytes(path.read_bytes())
    path.unlink()
    path.symlink_to(copy)
    with pytest.raises(ValueError, match="Symlink"):
        verify_public_export(runtime)


def test_symlink_root_rejected(runtime: Path, tmp_path: Path) -> None:
    link = tmp_path / "link"
    link.symlink_to(runtime, target_is_directory=True)
    with pytest.raises(ValueError, match="real public export"):
        verify_public_export(link)


def test_directory_replaced_with_file_rejected(runtime: Path) -> None:
    path = runtime / ".streamlit"
    (path / "config.toml").unlink()
    path.rmdir()
    path.write_text("not a directory")
    with pytest.raises(ValueError, match="inventory"):
        verify_public_export(runtime)
