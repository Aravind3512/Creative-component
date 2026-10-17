"""Replay original pinned pilot inputs separately from a growing runtime corpus."""

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

from saferev.pilot_protocol import CODE_FILES, FROZEN_FILES, PROTOCOL


def prepare_frozen_workspace(root: Path, destination: Path) -> dict[str, str]:
    """Copy exact declared inputs, never relabel new captures or rewrite a freeze."""
    root = root.resolve()
    packet = root / "outputs/development_packet.json"
    data = packet.read_bytes()
    if hashlib.sha256(data).hexdigest() != FROZEN_FILES["outputs/development_packet.json"]:
        raise ValueError("Original source-only packet differs from its frozen pin")
    decoded = json.loads(data)
    pins: dict[str, str] = decoded["input_sha256"]
    material: dict[str, str | None] = {**pins, **FROZEN_FILES, str(PROTOCOL): None}
    material.update({str(Path("src/saferev") / name): None for name in CODE_FILES})
    destination.mkdir(parents=True, exist_ok=False)
    actual: dict[str, str] = {}
    for name, expected in material.items():
        relative = Path(name)
        source = root / relative
        if relative.is_absolute() or ".." in relative.parts or source.is_symlink():
            raise ValueError("Frozen reproduction path must be a regular project input")
        if not source.resolve().is_relative_to(root) or source.stat().st_size > 20_000_000:
            raise ValueError("Frozen reproduction input outside project/bound")
        payload = source.read_bytes()
        observed = hashlib.sha256(payload).hexdigest()
        if expected is not None and expected != observed:
            raise ValueError(f"Frozen input differs from exact pin: {name}")
        target = destination / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as handle:
            handle.write(payload)
        actual[name] = observed
    return actual


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=False)
    root = Path.cwd()
    pins = prepare_frozen_workspace(root, args.output / "workspace")
    with (args.output / "input_pins.json").open("x") as handle:
        json.dump(pins, handle, indent=2)
    result = subprocess.run(
        [sys.executable, "-m", "saferev.pilot_protocol"],
        cwd=args.output / "workspace",
        capture_output=True,
        timeout=60,
        check=False,
    )
    (args.output / "stdout.raw").write_bytes(result.stdout)
    (args.output / "stderr.raw").write_bytes(result.stderr)
    print(
        json.dumps(
            {
                "returncode": result.returncode,
                "frozen_xml_inputs": sum(p.endswith(".xml") for p in pins),
                "meaning": "Original declared inputs only; new captures "
                "remain untouched and excluded from this historical reproduction",
            }
        )
    )
    raise SystemExit(result.returncode)


if __name__ == "__main__":
    main()
