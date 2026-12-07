"""Build the smallest private Nova transfer with exact allowlisted paths."""

import hashlib
import json
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FILES = {
    "saferev-0.2.0-py3-none-any.whl": (
        "outputs/presentation_release_2026-12-07/runtime/"
        "saferev-0.2.0-py3-none-any.whl"
    ),
    "certificate.json": "outputs/wzdx_pair_certificate_v1/certificate.json",
    "prepared_real.json": "outputs/wzdx_domain_packet_v1/prepared_real.json",
    "run_finite_presentation.py": "scripts/run_finite_presentation.py",
    "make_presentation_plan.py": "deploy/nova/make_presentation_plan.py",
    "presentation_stage.sbatch": "deploy/nova/presentation_stage.sbatch",
    "presentation_qualify.sbatch": "deploy/nova/presentation_qualify.sbatch",
    "presentation_real.sbatch": "deploy/nova/presentation_real.sbatch",
    "README.md": "deploy/nova/PRESENTATION_RELEASE.md",
}


def _sha(path: Path) -> str:
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def build(destination: Path) -> dict[str, object]:
    if destination.exists() or destination.is_symlink():
        raise FileExistsError("Nova transfer destination must be new")
    destination.mkdir(parents=True)
    staging = destination / "nova_bundle"
    staging.mkdir()
    (staging / "logs").mkdir()
    manifest: dict[str, dict[str, object]] = {}
    for name, relative in FILES.items():
        source = ROOT / relative
        if source.is_symlink() or not source.is_file():
            raise ValueError("Missing regular allowlisted Nova input: " + relative)
        target = staging / name
        shutil.copyfile(source, target)
        manifest[name] = {"sha256": _sha(target), "size": target.stat().st_size}
    with zipfile.ZipFile(staging / "saferev-0.2.0-py3-none-any.whl") as wheel:
        names = set(wheel.namelist())
    if not {"saferev/operations/finite_demo.py", "saferev/operations/finite_model.py"} <= names:
        raise ValueError("Nova wheel lacks finite presentation modules")
    (staging / "SHA256SUMS").write_text(
        "".join(f"{item['sha256']}  {name}\n" for name, item in sorted(manifest.items()))
    )
    with (staging / "manifest.json").open("x") as handle:
        json.dump(
            {"version": "saferev-nova-presentation-bundle-v1", "files": manifest}, handle, indent=2
        )
        handle.write("\n")
    archive = destination / "nova_bundle.zip"
    with zipfile.ZipFile(archive, "x", compression=zipfile.ZIP_DEFLATED) as output:
        for path in sorted(staging.iterdir()):
            if path.is_file():
                output.write(path, path.name)
        output.writestr("logs/", b"")
    with zipfile.ZipFile(archive) as checked:
        if {name for name in checked.namelist() if name != "logs/"} != {
            *FILES,
            "SHA256SUMS",
            "manifest.json",
        }:
            raise ValueError("Nova archive inventory differs from allowlist")
        for name, item in manifest.items():
            if hashlib.sha256(checked.read(name)).hexdigest() != item["sha256"]:
                raise ValueError("Nova archive changed an allowlisted input")
    receipt: dict[str, object] = {
        "archive": str(archive),
        "archive_sha256": _sha(archive),
        "files": len(manifest),
        "archive_bytes": archive.stat().st_size,
        "private_selected_source_views": True,
        "model_included": False,
        "credentials_included": False,
    }
    with (destination / "receipt.json").open("x") as handle:
        json.dump(receipt, handle, indent=2)
        handle.write("\n")
    return receipt


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: build_presentation_bundle.py NEW_DESTINATION")
    print(json.dumps(build(Path(sys.argv[1])), indent=2))
