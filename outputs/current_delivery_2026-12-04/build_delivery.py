"""Copy a curated current handoff; originals and research gates are unchanged."""

import ast
import gzip
import hashlib
import json
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WORK = Path(__file__).resolve().parent
DEST = ROOT / "deliverables/SafeRev_Current_2026-12-04"
BLUEPRINT = (
    "Research and Execution Blueprint_ Can Language Models Understand "
    "What an Update Actually Changes_.pdf"
)
SKIP_PARTS = {"__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache"}
OMIT_OUTPUT_DIRS = {
    "current_delivery_2026-12-04": "Packaging work files; prompt and results provided separately",
    "cloud_migration_v1": "Historical transfer copy; current source/data included directly",
    "runtime_github_transfer_v1": "Superseded runtime transfer",
    "design_v2": "Superseded design; Version 3 final content is included",
    "design_v3": "Final PDF/editable text selected separately; render/build intermediates omitted",
    "presentations": "Final presentation/notes selected separately",
    "project_summary_20261016": "Dated inventory superseded by current handoff inventory",
    "project_progress_2026-10-24": "Final report selected separately; intermediates omitted",
    "local_release_v1": "Superseded by verified local_release_v5",
    "local_release_v2": "Superseded by verified local_release_v5",
    "local_release_v3": "Superseded pre-fix release candidate",
    "local_release_v4": "Superseded by verified local_release_v5",
    "local_release_v5": "Current wheel/pins/receipt selected separately",
    "wheel_reproduction_v1": "Earlier package/install artifacts",
    "nws_cohort_runs": "Superseded derived cohort index; latest complete metadata index included",
    "restructure_r1_v1": "Superseded layout verification; final baseline remains included",
    "restructure_r1_ui_v2": "Superseded layout verification; final baseline remains included",
    "collection_campaign_v8_proposed": "Unapproved historical proposal",
    "collection_campaign_v9_proposed": "Unapproved historical proposal",
}
LARGE_DERIVED = {
    "outputs/group_registry_v1/legacy_exposure_events.jsonl",
    "outputs/group_registry_v1/legacy_metadata_index.jsonl",
    "outputs/source_decoding_v1/gtfs_report.json",
    "outputs/source_decoding_v1/wzdx_report.json",
    "outputs/source_decoding_v1/cap_field_report.json",
    "outputs/real_wzdx_pair_audit_v1/source_policy_inventory_sealed.json",
    "outputs/real_wzdx_three_capture_v1/source_policy_inventory_sealed.json",
    "outputs/real_wzdx_four_capture_v1/source_policy_inventory_sealed.json",
}


def sha(path: Path) -> str:
    result = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            result.update(block)
    return result.hexdigest()


def write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x") as handle:
        json.dump(value, handle, indent=2)
        handle.write("\n")


def excluded_reason(path: Path, marker: dict[str, object]) -> str | None:
    rel = path.relative_to(ROOT).as_posix()
    parts = path.relative_to(ROOT).parts
    if path.is_symlink():
        return "Symlink is not a portable data copy"
    if set(parts) & SKIP_PARTS or path.suffix in {".pyc", ".pyo"}:
        return "Disposable cache/bytecode"
    if any(part.endswith(".egg-info") for part in parts):
        return "Generated installation metadata"
    if path.name == ".DS_Store" or path.name.endswith((".lock", "-wal", "-shm")):
        return "Operating-system metadata or transient lock/database sidecar"
    if path.name.startswith(".env") or path.name == "secrets.toml":
        return "Local secret/configuration excluded"
    if rel.startswith("data/collection_registry_v1/"):
        keep = {
            "data/collection_registry_v1/REGISTRY_SNAPSHOT.json",
            "data/collection_registry_v1/REGISTRY_ORIGIN.json",
            "data/collection_registry_v1/" + str(marker["archive_file"]),
            "data/collection_registry_v1/registry_snapshots/" + str(marker["raw_sha256"]) + ".json",
        }
        if rel not in keep:
            return "Redundant registry copy; complete current archive included"
    if rel == "data/research_sources.zip":
        return "Duplicate archive of source objects; raw files and source manifest included"
    if rel == "data/static_context_v1/mbta-static-context-approved-v1/partial.body":
        retained = ROOT / (
            "data/static_context_v1/mbta-static-context-approved-v1/raw/"
            "0e3f94392f9611e5f0247c45b8d7db4268c4fd88ae421abedf3496b058b627cb"
        )
        if sha(path) != sha(retained):
            raise ValueError("Static transport/body no longer byte-identical")
        return "Completed transport duplicate; identical final raw context object retained"
    if rel.startswith("outputs/") and len(parts) > 1:
        if parts[1] in OMIT_OUTPUT_DIRS:
            return OMIT_OUTPUT_DIRS[parts[1]]
        if parts[1] == "membership_runs" and parts[2] != "seq3-intake-v7-sealed-v2":
            return "Earlier complete derived index; current sealed-v2 index included"
        if rel in LARGE_DERIVED:
            return "Superseded inventory; current registry/index and latest coverage retained"
        if "workspace" in parts or "install-target" in parts:
            return (
                "Duplicate source/runtime workspace retained only in the original research archive"
            )
        if path.suffix in {".png", ".jpg", ".jpeg"}:
            return (
                "Intermediate render; final documents and original input assets selected separately"
            )
        if path.suffix == ".docx":
            return "Submitted biweekly PDF originals selected separately"
    if rel.startswith("docs/maintenance/STATE_HISTORY_"):
        return "Superseded state snapshot; canonical state and full live worklog included"
    if path.name in {"CLEANUP_MANIFEST.json", "MIGRATION_MANIFEST.json"}:
        return "Historical organization inventory; current source map supplied in manifest"
    return None


def main() -> None:
    if DEST.exists():
        raise FileExistsError(f"Refusing to overwrite delivery: {DEST}")
    marker_path = ROOT / "data/collection_registry_v1/REGISTRY_SNAPSHOT.json"
    marker = json.loads(marker_path.read_text())
    plan: dict[str, tuple[Path, str]] = {}
    excluded: list[dict[str, str | int]] = []

    def add(source: Path, destination: str, reason: str) -> None:
        if source.is_symlink() or not source.is_file():
            raise ValueError(f"Not a regular source: {source}")
        relative = Path(destination)
        if relative.is_absolute() or ".." in relative.parts:
            raise ValueError("Unsafe destination")
        if destination in plan:
            raise ValueError(f"Duplicate destination: {destination}")
        plan[destination] = (source, reason)

    roots = ["src", "tests", "scripts", "deploy", "docs", "data", "outputs"]
    for name in roots:
        for path in sorted((ROOT / name).rglob("*")):
            if not path.is_file():
                continue
            rel = path.relative_to(ROOT).as_posix()
            reason = excluded_reason(path, marker)
            if reason:
                excluded.append({"source": rel, "bytes": path.stat().st_size, "reason": reason})
            else:
                add(
                    path,
                    "project/" + rel,
                    "Current source, data, documentation or retained regression evidence",
                )
    for name in [
        "AGENTS.md",
        "README.md",
        ".gitignore",
        "app.py",
        "public_app.py",
        "pyproject.toml",
        "requirements-cloud.txt",
    ]:
        add(ROOT / name, "project/" + name, "Current project entry point/configuration")

    documents = {
        "../LLMUPEQT3.pdf": ("kickoff/LLMUPEQT3.pdf", "Original client kickoff specification"),
        "../" + BLUEPRINT: (
            "research/" + BLUEPRINT,
            "Distinct research background; historical planning, not current implementation status",
        ),
        "../Biweekly/Biweekly_Project_Progress_Week6.pdf": (
            "biweekly/Biweekly_Project_Progress_Week6.pdf",
            "Submitted Week 6 report; unchanged",
        ),
        "../Biweekly/SC_CC_1_biweekly_update_8.pdf": (
            "biweekly/SC_CC_1_biweekly_update_8.pdf",
            "Submitted Week 8 report; unchanged",
        ),
        "../Biweekly/Biweekly_Project_Progress_Update_Template.docx": (
            "biweekly/Biweekly_Project_Progress_Update_Template.docx",
            "Current blank editable submission template",
        ),
        "../SC_CC_1_demo1_slides.pdf": (
            "presentation/SC_CC_1_demo1_slides.pdf",
            "Distinct final Demo 1 presentation",
        ),
        "output/pdf/Design_SC_CC_1_v2.pdf": (
            "design/Design_SC_CC_1_v2.pdf",
            "Current design content Version 3; original delivered filename retained",
        ),
        "outputs/design_v3/Requirements_Design_Draft_V3.md": (
            "design/Requirements_Design_Draft_V3.md",
            "Editable current design text",
        ),
        "output/pdf/SafeRev_Demo1_to_Current_Progress_2026-10-24.pdf": (
            "progress/SafeRev_Demo1_to_Current_Progress_2026-10-24.pdf",
            "Distinct final dated progress report",
        ),
        "outputs/presentations/final/SC_CC_1_demo2_slides.pptx": (
            "presentation/SC_CC_1_demo2_slides.pptx",
            "Final editable Demo 2 presentation",
        ),
        "outputs/presentations/final/SC_CC_1_demo2_slides.pdf": (
            "presentation/SC_CC_1_demo2_slides.pdf",
            "Final Demo 2 presentation PDF",
        ),
        "outputs/presentations/final/SC_CC_1_demo2_speaker_notes.md": (
            "presentation/SC_CC_1_demo2_speaker_notes.md",
            "Final speaker notes",
        ),
    }
    for source_name, (destination, reason) in documents.items():
        add(ROOT / source_name, "documents/" + destination, reason)
    for path in sorted(ROOT.parent.iterdir()):
        if path.is_file() and "../" + path.name not in documents:
            excluded.append(
                {
                    "source": "../" + path.name,
                    "bytes": path.stat().st_size,
                    "reason": "Superseded workflow/deck, old checkout archive or OS metadata",
                }
            )
    for folder in ["Design doc", "Biweekly"]:
        for path in sorted((ROOT.parent / folder).iterdir()):
            if path.is_file() and "../" + str(path.relative_to(ROOT.parent)) not in documents:
                excluded.append(
                    {
                        "source": "../" + str(path.relative_to(ROOT.parent)),
                        "bytes": path.stat().st_size,
                        "reason": "Superseded design or duplicate PDF template",
                    }
                )
    for name in [
        "saferev-0.2.0-py3-none-any.whl",
        "runtime-pins.txt",
        "source_manifest.json",
        "verification.json",
    ]:
        add(ROOT / "outputs/local_release_v5" / name, "install/" + name, "Latest verified package")
    for source, destination in [
        (WORK / "PACKAGING_PROMPT.md", "PACKAGING_PROMPT.md"),
        (WORK / "START_HERE.md", "START_HERE.md"),
        (
            WORK / "Week_15_Progress_Update_DRAFT.md",
            "documents/biweekly/Week_15_Progress_Update_DRAFT.md",
        ),
    ]:
        add(source, destination, "New authored delivery guidance or unsubmitted report draft")

    names = list(plan)
    if len({n.casefold() for n in names}) != len(names):
        raise ValueError("Case-insensitive collision")
    for source, _ in plan.values():
        if not source.resolve().is_relative_to(ROOT.parent):
            raise ValueError(f"Source outside project collection: {source}")
        if any(p.is_symlink() for p in source.parents):
            raise ValueError(f"Symlinked parent: {source}")
    records: list[dict[str, str | int]] = []
    for destination, (source, reason) in sorted(plan.items()):
        records.append(
            {
                "source": str(source.relative_to(ROOT))
                if source.is_relative_to(ROOT)
                else "../" + str(source.relative_to(ROOT.parent)),
                "destination": destination,
                "bytes": source.stat().st_size,
                "sha256": sha(source),
                "reason": reason,
            }
        )
    write_json(WORK / "copy_plan.json", records)
    write_json(WORK / "exclusions.json", excluded)
    DEST.mkdir(parents=True, exist_ok=False)
    for record in records:
        source = ROOT / str(record["source"])
        target = DEST / str(record["destination"])
        target.parent.mkdir(parents=True, exist_ok=True)
        with source.open("rb") as incoming, target.open("xb") as outgoing:
            shutil.copyfileobj(incoming, outgoing, 1024 * 1024)
        if sha(source) != record["sha256"] or sha(target) != record["sha256"]:
            raise ValueError(f"Source changed or copy failed: {source}")

    # Archive integrity only: do not deserialize or inspect registry events.
    archive = DEST / "project/data/collection_registry_v1" / marker["archive_file"]
    if (
        sha(archive) != marker["archive_sha256"]
        or archive.stat().st_size != marker["archive_bytes"]
    ):
        raise ValueError("Registry archive mismatch")
    raw_sha, raw_bytes = hashlib.sha256(), 0
    with gzip.open(archive, "rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            raw_sha.update(block)
            raw_bytes += len(block)
    if raw_sha.hexdigest() != marker["raw_sha256"] or raw_bytes != marker["raw_bytes"]:
        raise ValueError("Registry decoded bytes mismatch")

    # Literal dependency hints catch omissions without opening protected data.
    missing = []
    for area in ["src", "tests", "scripts"]:
        for path in (ROOT / area).rglob("*.py"):
            for node in ast.walk(ast.parse(path.read_text())):
                if isinstance(node, ast.Constant) and isinstance(node.value, str):
                    value = node.value
                    if value.startswith(("outputs/", "data/", "docs/")) and "\n" not in value:
                        dependency = Path(value.split("#", 1)[0])
                        if (ROOT / dependency).is_file() and not (
                            DEST / "project" / dependency
                        ).is_file():
                            missing.append(
                                {"caller": str(path.relative_to(ROOT)), "path": str(dependency)}
                            )
    write_json(DEST / "manifest/files.json", records)
    write_json(DEST / "manifest/exclusions.json", excluded)
    write_json(
        DEST / "manifest/provenance.json",
        {
            "date": "2026-12-04",
            "timezone": "America/Chicago",
            "mode": "series",
            "source_root": str(ROOT),
            "source_head": subprocess.check_output(
                ["git", "rev-parse", "HEAD"], cwd=ROOT, text=True
            ).strip(),
            "source_status_before_packaging": (WORK / "source_status_before.txt").read_text(),
            "copied_files": len(records),
            "copied_bytes": sum(int(r["bytes"]) for r in records),
            "registry_integrity": "PASS_EXACT_COMPRESSED_AND_DECOMPRESSED_BYTES",
            "missing_literal_file_dependencies": missing,
            "protected_material": "Opaque byte copy; no semantic inspection or new admission",
            "not_a_full_forensic_archive": True,
            "excluded_top_level_groups": [
                ".git",
                ".venv",
                "caches",
                "CODE_REVIEW symlinks",
                "chart candidate workspaces",
                "old collection ZIPs",
            ],
        },
    )
    print(
        json.dumps(
            {
                "folder": str(DEST),
                "files": len(records),
                "bytes": sum(int(r["bytes"]) for r in records),
                "missing_literal_dependencies": missing,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
