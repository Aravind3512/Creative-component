"""Execute the exact documented extraction program against bounded temporary ZIPs."""

import ast
import hashlib
import re
import subprocess
import sys
import warnings
import zipfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
RUNBOOK = ROOT / "docs/maintenance/ISU_ISOLATED_INFERENCE_README.md"
NAMES = (
    "isu_bundle/__init__.py", "isu_bundle/server.py", "isu_bundle/selftest.py",
    "README.md", "PLAN.md", "PROMPT.md", "CODE_MANIFEST.json",
)


def program():
    text = RUNBOOK.read_text()
    code = re.search(r"<<'PY'\n(.*?)\nPY\n", text, flags=re.S).group(1)
    ast.parse(code, feature_version=(3, 9))
    assert "input(" not in code
    return code


def make_archive(tmp_path, duplicate=False):
    archive = tmp_path / "code.zip"
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)
        with zipfile.ZipFile(archive, "w") as bundle:
            for name in (*NAMES, *((NAMES[0],) if duplicate else ())):
                bundle.writestr(name, "fixture:" + name)
    return archive


def invoke(archive, destination, digest=None):
    expected = digest or hashlib.sha256(archive.read_bytes()).hexdigest()
    return subprocess.run(
        [sys.executable, "-B", "-", expected, str(archive), str(destination)],
        input=program().encode(), capture_output=True, timeout=10,
    )


def test_exact_runbook_extraction_preserves_bytes_and_private_modes(tmp_path):
    archive = make_archive(tmp_path)
    destination = tmp_path / "isolated"
    result = invoke(archive, destination)
    assert result.returncode == 0, result.stderr
    for name in NAMES:
        path = destination / name
        assert path.read_text() == "fixture:" + name
        assert path.stat().st_mode & 0o777 == 0o600
    assert destination.stat().st_mode & 0o777 == 0o700


@pytest.mark.parametrize("digest", ["0" * 64, "PASTE_FULL_SHA256_HERE"])
def test_wrong_or_missing_hash_creates_nothing(tmp_path, digest):
    archive = make_archive(tmp_path)
    destination = tmp_path / "isolated"
    result = invoke(archive, destination, digest)
    assert result.returncode != 0
    assert not destination.exists()


def test_duplicate_member_creates_nothing(tmp_path):
    archive = make_archive(tmp_path, duplicate=True)
    destination = tmp_path / "isolated"
    result = invoke(archive, destination)
    assert result.returncode != 0
    assert b"duplicate archive" in result.stderr
    assert not destination.exists()


def test_existing_destination_is_not_overwritten(tmp_path):
    archive = make_archive(tmp_path)
    destination = tmp_path / "isolated"
    destination.mkdir()
    (destination / "keep").write_bytes(b"existing")
    result = invoke(archive, destination)
    assert result.returncode != 0
    assert b"Destination exists" in result.stderr
    assert list(destination.iterdir()) == [destination / "keep"]
    assert (destination / "keep").read_bytes() == b"existing"
