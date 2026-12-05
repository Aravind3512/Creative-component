"""Check copied bytes, critical resources and portable top-level navigation."""

import argparse
import hashlib
import json
import re
from pathlib import Path
from zipfile import ZipFile


def sha(path: Path) -> str:
    result = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            result.update(block)
    return result.hexdigest()


def verify(root: Path) -> dict[str, object]:
    root = root.resolve()
    records = json.loads((root / "manifest/files.json").read_text())
    for row in records:
        relative = Path(row["destination"])
        if relative.is_absolute() or ".." in relative.parts:
            raise ValueError("Inventory path escapes delivery")
        path = root / relative
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"Missing/linked object: {relative}")
        if path.stat().st_size != row["bytes"] or sha(path) != row["sha256"]:
            raise ValueError(f"Changed object: {relative}")
    files = [p for p in root.rglob("*") if p.is_file()]
    if len({str(p.relative_to(root)).casefold() for p in files}) != len(files):
        raise ValueError("Case-insensitive collision")
    prohibited = []
    for path in root.rglob("*"):
        if path.is_symlink():
            prohibited.append(str(path.relative_to(root)))
        if path.name in {".git", ".venv", ".env", "secrets.toml", ".DS_Store", "__pycache__"}:
            prohibited.append(str(path.relative_to(root)))
    if prohibited:
        raise ValueError(f"Prohibited payload paths: {prohibited}")
    checksum_path = root / "manifest/checksums.sha256"
    if checksum_path.exists():
        listed = set()
        for line in checksum_path.read_text().splitlines():
            expected, separator, name = line.partition("  ")
            path = root / name
            if not separator or not path.resolve().is_relative_to(root):
                raise ValueError("Unsafe checksum record")
            if sha(path) != expected:
                raise ValueError(f"Checksum mismatch: {name}")
            listed.add(name)
        actual = {str(p.relative_to(root)) for p in files if p != checksum_path}
        if listed != actual:
            raise ValueError("Checksum inventory membership differs")
    links = re.findall(r"\]\(([^)]+)\)", (root / "START_HERE.md").read_text())
    for link in links:
        if not link.startswith(("https://", "http://")) and not (root / link).is_file():
            raise ValueError(f"Broken start-page link: {link}")
    resources = {}
    wheel = root / "install/saferev-0.2.0-py3-none-any.whl"
    with ZipFile(wheel) as archive:
        for name in archive.namelist():
            if name.startswith("saferev/") and not name.endswith("/"):
                path = root / "project/src" / name
                if not path.is_file() or path.read_bytes() != archive.read(name):
                    raise ValueError(f"Wheel/source mismatch: {name}")
                resources[name] = sha(path)
    if not resources:
        raise ValueError("No wheel resources checked")
    package_sources = {
        str(p.relative_to(root / "project/src"))
        for p in (root / "project/src/saferev").rglob("*") if p.is_file()
    }
    if package_sources != set(resources):
        raise ValueError("Wheel and source resource membership differ")
    return {
        "copied_files_exact": len(records),
        "total_files": len(files),
        "total_bytes": sum(p.stat().st_size for p in files),
        "start_page_local_links_verified": len(links),
        "wheel_resources_exact": len(resources),
        "prohibited_paths": prohibited,
        "full_checksum_inventory": "PASS" if checksum_path.exists() else "NOT_YET_SEALED",
        "status": "PASS",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    args = parser.parse_args()
    print(json.dumps(verify(args.root), indent=2))


if __name__ == "__main__":
    main()
