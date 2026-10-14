"""One-shot exposed-legacy registry bootstrap; refuses overwrite, no network."""

import hashlib
import json
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path

from saferev.group_registry import Access, GroupRegistry
from saferev.mechanical_groups import build_legacy_nodes, screen_links

ROOT = Path("outputs/group_registry_v1")
LOG = ROOT / "legacy_exposure_events.jsonl"
REPORT = ROOT / "legacy_exposure_bootstrap.json"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    if LOG.exists() or REPORT.exists():
        raise SystemExit("Existing evidence retained: one-shot bootstrap refuses overwrite")
    raw_hashes = {
        str(p): digest(p)
        for p in sorted(Path("data/raw").iterdir())
        if p.is_file() and p.name != ".gitkeep"
    }
    # Freeze a hash-only index of old source/label/history artifacts before decoding.
    exposed_artifacts = {
        str(p): digest(p)
        for root in ("outputs", "docs")
        for p in sorted(Path(root).rglob("*"))
        if p.is_file()
        and not p.is_symlink()
        and "__pycache__" not in p.parts
        and ROOT not in p.parents
    }
    registry = GroupRegistry(LOG)
    registry.record_access(
        Access(
            record_ids=[],
            material_paths_hashes=raw_hashes,
            kind="STRUCTURAL",
            purpose=(
                "Prescribed legacy identity/hash/scope linkage; "
                "globally exposed by evaluation protocol section 3"
            ),
            allowed_split="legacy development only",
            decision="ALLOWED",
        ),
        actor="SEQ3",
        role="metadata_bootstrap",
        session="step2.4-legacy-v1",
    )
    nodes, actual_hashes, failures = build_legacy_nodes()
    if actual_hashes != raw_hashes:
        raise ValueError("Raw files changed during bootstrap")
    links = screen_links(nodes)
    components = registry.ingest(
        [n.version for n in nodes],
        links,
        actor="SEQ3",
        role="metadata_bootstrap",
        session="step2.4-legacy-v1",
    )
    if any(c.assignment_keys or c.status in ("reserved", "unassigned") for c in components):
        raise ValueError("Legacy material assigned fresh status")
    report = {
        "generated_at": datetime.now(UTC).isoformat(),
        "status": "LEGACY_EXPOSURE_BOOTSTRAPPED_NOT_FRESH_ELIGIBILITY",
        "raw_files": len(raw_hashes),
        "raw_hashes": raw_hashes,
        "hash_only_exposed_artifacts": exposed_artifacts,
        "metadata_nodes": len(nodes),
        "links": len(links),
        "link_kinds": dict(Counter(e.kind for e in links)),
        "components": len(components),
        "component_status": dict(Counter(c.status for c in components)),
        "quarantine_reasons": dict(Counter(reason for c in components for reason in c.reasons)),
        "failures": failures,
        "registry_sha256": digest(LOG),
        "fresh_assignments": 0,
        "eligible_real_pairs": 0,
        "reserved_groups": 0,
        "limits": [
            "Legacy source context is not repaired",
            "Possible mirrors are correlated, not confirmed equivalences",
            "Structural equality cannot prove complete mirror detection",
            (
                "Hash chain detects changes relative to retained digest; "
                "no external authentication or enforced role isolation"
            ),
        ],
    }
    with REPORT.open("x") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print(
        json.dumps(
            {
                k: v
                for k, v in report.items()
                if k not in ("raw_hashes", "hash_only_exposed_artifacts", "failures", "limits")
            }
        )
    )


if __name__ == "__main__":
    main()
