"""Explicit allowlist export for the read-only Streamlit host; never publishes it."""

import hashlib
import json
import shutil
from pathlib import Path

# Include only the public import closure. Existing contract/JSON helper modules
# retain their original paths and bytes; no research store or evidence is exported.
PUBLIC_FILES = (
    "__init__.py",
    "schemas.py",
    "claim_contract.py",
    "research_contract.py",
    "research_model.py",
    "bounded_http.py",
    "operations/__init__.py",
    "operations/contracts.py",
    "operations/publication.py",
    "ui/__init__.py",
    "ui/public.py",
)


def export_public(destination: Path) -> dict[str, str]:
    source = Path(__file__).resolve().parents[1]
    launcher = source.parents[1] / "legacy_public_app.py"
    if not launcher.is_file():
        raise ValueError("Build the public export from the source checkout")
    for name in PUBLIC_FILES:
        if (source / name).is_symlink() or not (source / name).is_file():
            raise ValueError("Missing or symlinked public source")
    destination.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(launcher, destination / "app.py")
    for name in PUBLIC_FILES:
        target = destination / "src" / "saferev" / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source / name, target)
    (destination / "requirements.txt").write_text("-e .\n")
    (destination / "pyproject.toml").write_text("""[build-system]
requires = ["setuptools>=75"]
build-backend = "setuptools.build_meta"

[project]
name = "saferev-public"
version = "0.1.0"
requires-python = ">=3.11"
dependencies = ["httpx==0.28.1", "pydantic==2.13.5", "streamlit==1.64.0"]

[tool.setuptools.packages.find]
where = ["src"]
""")
    config = destination / ".streamlit" / "config.toml"
    config.parent.mkdir()
    config.write_text("""[theme]
base = "light"
primaryColor = "#087f8c"
backgroundColor = "#f7f9fb"
secondaryBackgroundColor = "#edf3f6"
textColor = "#142638"
font = "sans serif"
[browser]
gatherUsageStats = false
""")
    (destination / "README.md").write_text("""# SafeRev public read-only runtime

Run `python -m pip install -r requirements.txt`, then `streamlit run app.py`.
When a reviewed `public.json` sits beside `app.py`, the app reads that exact file.
The initial presentation snapshot is empty and NOT_QUALIFIED. Replace it only
after validating the bounded Nova result and reviewing its public fields.
Supabase is optional and is not configured for this presentation release.
The public app refuses operator/service-role keys and has no worker controls.
Source package/entrypoint only; no private datasets, queue, raw attempts or
credentials. The retained research_model.py supplies a strict JSON helper;
public UI never instantiates its model client. Operator store/worker are excluded.
""")
    manifest = {
        str(path.relative_to(destination)): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in sorted(destination.rglob("*"))
        if path.is_file()
    }
    (destination / "EXPORT_MANIFEST.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return manifest
