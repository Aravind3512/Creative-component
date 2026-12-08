"""Verify a public export against a fresh allowlisted build from this checkout."""

import argparse
import hashlib
import json
import tempfile
from pathlib import Path

from saferev.operations.export import export_public


def verify_public_export(destination: Path) -> dict[str, str]:
    """Reject extra files/directories, symlinks, changed bytes and forged manifests.

    Run against a quiescent, private staging directory before hosting. This does
    not authenticate the source checkout, authorize deployment or test a host.
    """
    if destination.is_symlink() or not destination.is_dir():
        raise ValueError("A real public export directory is required")
    with tempfile.TemporaryDirectory() as temp:
        reference = Path(temp) / "expected"
        manifest = export_public(reference)
        expected = {
            path.relative_to(reference).as_posix(): path
            for path in reference.rglob("*")
        }
        actual = {
            path.relative_to(destination).as_posix(): path
            for path in destination.rglob("*")
        }
        if set(actual) != set(expected):
            raise ValueError("Public export path inventory differs from allowlist")
        for name, path in actual.items():
            original = expected[name]
            if path.is_symlink():
                raise ValueError(f"Symlink in public export: {name}")
            if original.is_dir():
                if not path.is_dir():
                    raise ValueError(f"Public export directory mismatch: {name}")
                continue
            if not path.is_file() or path.stat().st_size != original.stat().st_size:
                raise ValueError(f"Public export file mismatch: {name}")
            with path.open("rb") as handle:
                raw = handle.read(original.stat().st_size + 1)
            if raw != original.read_bytes():
                raise ValueError(f"Public export bytes mismatch: {name}")
        return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    manifest = verify_public_export(args.destination)
    print(json.dumps({
        "status": "VERIFIED_EXPORT_ONLY_NOT_DEPLOYED",
        "runtime_files": len(manifest),
        "manifest_sha256": hashlib.sha256(
            (args.destination / "EXPORT_MANIFEST.json").read_bytes()
        ).hexdigest(),
    }, indent=2))


if __name__ == "__main__":
    main()
