"""Export only the standalone ISU code and instructions; never runtime/data/identity."""

from __future__ import annotations

import hashlib
import json
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "outputs/isu_inference_bundle_v1"
SOURCES = {
    "isu_bundle/__init__.py": "src/saferev/model_runtime/isu_bundle/__init__.py",
    "isu_bundle/server.py": "src/saferev/model_runtime/isu_bundle/server.py",
    "isu_bundle/selftest.py": "src/saferev/model_runtime/isu_bundle/selftest.py",
    "README.md": "docs/maintenance/ISU_ISOLATED_INFERENCE_README.md",
    "PLAN.md": "docs/project/ISU_ISOLATED_INFERENCE_PLAN_2026-10-22.md",
    "PROMPT.md": "docs/maintenance/ISU_ISOLATED_INFERENCE_PROMPT.md",
}


def main() -> None:
    content = {name: (ROOT / source).read_bytes() for name, source in SOURCES.items()}
    manifest = {
        "format": "saferev-isu-code-v1",
        "files": {
            name: {
                "source": SOURCES[name],
                "sha256": hashlib.sha256(data).hexdigest(),
                "bytes": len(data),
            }
            for name, data in content.items()
        },
        "contains_runtime_models_credentials_or_research_data": False,
    }
    content["CODE_MANIFEST.json"] = json.dumps(manifest, sort_keys=True, indent=2).encode() + b"\n"
    # Stable ZIP metadata makes an identical source export byte-identical.
    import io

    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, data in sorted(content.items()):
            info = zipfile.ZipInfo(name, date_time=(2026, 10, 22, 0, 0, 0))
            info.external_attr = 0o100600 << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, data)
    data = stream.getvalue()
    digest = hashlib.sha256(data).hexdigest()
    OUTPUT.mkdir(parents=True, exist_ok=True)
    path = OUTPUT / ("saferev-isu-" + digest[:16] + ".zip")
    for destination, payload in (
        (path, data),
        (path.with_suffix(".sha256"), (digest + "  " + path.name + "\n").encode()),
    ):
        if destination.exists():
            if destination.read_bytes() != payload:
                raise ValueError("Existing content-addressed export differs")
        else:
            with destination.open("xb") as handle:
                handle.write(payload)
    print(json.dumps({"archive": str(path), "sha256": digest, "bytes": len(data)}))


if __name__ == "__main__":
    main()
