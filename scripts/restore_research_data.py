"""Restore the reviewed source bundle without overwriting conflicting local captures."""

import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
from zipfile import ZipFile

from pydantic import BaseModel, ConfigDict, Field, model_validator


class Capture(BaseModel):
    model_config = ConfigDict(extra="forbid")
    path: str
    bytes: int = Field(ge=0, le=5_000_000)
    sha256: str = Field(pattern=r"^[0-9a-f]{64}$")

    @model_validator(mode="after")
    def check_path(self) -> "Capture":
        path = PurePosixPath(self.path)
        if (
            path.is_absolute()
            or len(path.parts) != 2
            or path.parts[0] != "raw"
            or path.parts[1] in {".", ".."}
            or str(path) != self.path
            or "\\" in self.path
        ):
            raise ValueError("capture path must be raw/<filename>")
        return self


class Bundle(BaseModel):
    model_config = ConfigDict(extra="forbid")
    archive_sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    files: list[Capture] = Field(max_length=500)
    file_count: int = Field(ge=0)
    uncompressed_bytes: int = Field(ge=0, le=64_000_000)

    @model_validator(mode="after")
    def check_counts(self) -> "Bundle":
        if len(self.files) != self.file_count or len({x.path for x in self.files}) != len(
            self.files
        ):
            raise ValueError("duplicate or inconsistent capture count")
        if sum(x.bytes for x in self.files) != self.uncompressed_bytes:
            raise ValueError("inconsistent uncompressed byte count")
        return self


def restore(root: Path) -> int:
    """Validate all content and collisions before writing any new capture."""
    root = root.resolve()
    data = root / "data"
    if data.is_symlink() or (data / "raw").is_symlink():
        raise ValueError("source destination escapes through a symlink")
    archive_path = data / "research_sources.zip"
    if archive_path.is_symlink():
        raise ValueError("archive symlink is not allowed")
    manifest = Bundle.model_validate_json((data / "research_sources_manifest.json").read_bytes())
    payload = archive_path.read_bytes()
    if hashlib.sha256(payload).hexdigest() != manifest.archive_sha256:
        raise ValueError("source bundle hash mismatch")
    prepared: list[tuple[Path, bytes]] = []
    with ZipFile(archive_path) as archive:
        names = archive.namelist()
        if len(names) != len(set(names)) or set(names) != {x.path for x in manifest.files}:
            raise ValueError("source bundle inventory mismatch")
        for capture in manifest.files:
            info = archive.getinfo(capture.path)
            if info.file_size != capture.bytes or (info.external_attr >> 16) & 0o170000 == 0o120000:
                raise ValueError("capture size or file type mismatch")
            content = archive.read(info)
            if (
                len(content) != capture.bytes
                or hashlib.sha256(content).hexdigest() != capture.sha256
            ):
                raise ValueError("capture hash mismatch")
            destination = data / capture.path
            if destination.is_symlink() or not destination.resolve().is_relative_to(data.resolve()):
                raise ValueError("capture destination escapes data directory")
            if destination.exists():
                if not destination.is_file() or destination.read_bytes() != content:
                    raise ValueError(f"conflicting existing capture: {capture.path}")
            else:
                prepared.append((destination, content))
    for destination, content in prepared:
        destination.parent.mkdir(parents=True, exist_ok=True)
        with destination.open("xb") as handle:
            handle.write(content)
    return len(prepared)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    print(json.dumps({"status": "PASS", "new_captures": restore(args.root)}))


if __name__ == "__main__":
    main()
