"""Bounded non-promoting retained metadata/byte provenance for 21 mirror components."""

import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path

from saferev.group_registry import Access, GroupRegistry
from saferev.metadata_index import load_registered_index

OUT = Path("outputs/wzdx_mirror_provenance_v1")
LEDGER = Path("data/collection_registry_v1/events.jsonl")
DIAG = Path("outputs/wzdx_quarantine_diagnostic_v1")
COVERAGE = Path("outputs/real_wzdx_four_capture_v1/coverage_checkpoint.json")
SESSION = "current-chat-wzdx-21-mirror-components-provenance-20261015-v1"


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def save(name: str, value: object) -> None:
    with (OUT / name).open("x") as handle:
        json.dump(value, handle, indent=2, sort_keys=True)
        handle.write("\n")


def main() -> None:
    save("started.json", {"session": SESSION})
    pins: dict[str, str] = json.loads((OUT / "proof_pins.json").read_bytes())
    if any(digest(Path(p)) != v for p, v in pins.items()):
        raise ValueError("External metadata/source-code proof changed")
    diag = json.loads((DIAG / "summary.json").read_bytes())
    if digest(LEDGER) != diag["registry_sha256"]:
        raise ValueError("Registry changed since fixed-code diagnostic")
    coverage = json.loads(COVERAGE.read_bytes())
    index = coverage["registered_index"]
    registry = GroupRegistry(LEDGER)
    registry.record_access(
        Access(
            record_ids=[],
            material_paths_hashes={**pins, index["path"]: index["sha256"]},
            kind="STRUCTURAL",
            purpose="21 components: metadata identity clues/raw hashes only",
            allowed_split="STRUCTURAL_ONLY",
            decision="ALLOWED",
        ),
        actor="CURRENT_CHAT_SERIES",
        role="mirror_provenance",
        session=SESSION,
        expected_registry_sha256=diag["registry_sha256"],
    )
    nodes = load_registered_index(
        Path(index["path"]),
        expected_sha256=index["sha256"],
        registry=registry,
        actor="CURRENT_CHAT_SERIES",
        session=SESSION,
    )
    by_id = {n.version.record_id: n for n in nodes}
    targets = {
        r["component"] for r in json.loads((DIAG / "pair_component_codes.json").read_bytes())
    }
    if len(targets) != 21:
        raise ValueError("Diagnostic component scope differs")
    components = [c for c in registry.components() if c.membership_sha256 in targets]
    if len(components) != 21 or any(c.status != "quarantined" for c in components):
        raise ValueError("Target components changed")
    member_group = {r: c.membership_sha256 for c in components for r in c.record_ids}
    _, links, _, _ = registry._state()
    counts: Counter[str] = Counter()
    by_group: dict[str, Counter[str]] = defaultdict(Counter)
    selected_members: set[str] = set()
    for link in links:
        if link.kind != "POSSIBLE_MIRROR" or link.resolved or link.left not in member_group:
            continue
        if member_group.get(link.right) != member_group[link.left]:
            raise ValueError("Unresolved mirror edge crosses retained component")
        a, b = by_id[link.left], by_id[link.right]
        selected_members.update((link.left, link.right))
        codes = ["UNRESOLVED_MIRROR_EDGE"]
        if a.scope_key == b.scope_key == link.evidence and a.scope_key is not None:
            codes.append("EXACT_STRUCTURAL_SCOPE_CLUE")
        if link.evidence in a.native_version_keys and link.evidence in b.native_version_keys:
            codes.append("NATIVE_VERSION_KEY_CLUE")
        if link.evidence in a.possible_keys and link.evidence in b.possible_keys:
            codes.append("POSSIBLE_IDENTITY_KEY_CLUE")
        if set(a.copy_keys) & set(b.copy_keys):
            codes.append("SHARED_METADATA_COPY_KEY_PRESENT")
        if a.unknown_scope or b.unknown_scope:
            codes.append("AT_LEAST_ONE_UNKNOWN_SCOPE")
        fa, fb = a.version.fields, b.version.fields
        namespace_a = (fa.family, fa.publisher, fa.stream, fa.source_spec)
        namespace_b = (fb.family, fb.publisher, fb.stream, fb.source_spec)
        if all(namespace_a) and namespace_a == namespace_b:
            codes.append("SAME_COMPLETE_NAMESPACE_FIELDS")
        if fa.source_identity is not None and fb.source_identity is not None:
            codes.append("BOTH_NATIVE_IDENTITY_FIELDS_PRESENT")
        if link.blocks_reservation:
            codes.append("PROTECTED_IDENTITY_CLOCK_CONFLICT_EDGE")
        counts.update(codes)
        by_group[member_group[link.left]].update(codes)
    if len(selected_members) > 6000:
        raise ValueError("Bounded endpoint scope exceeded")
    raw_expected: dict[str, set[str]] = defaultdict(set)
    origins: Counter[str] = Counter()
    exposure: Counter[str] = Counter()
    for record in sorted(selected_members):
        version = by_id[record].version
        origins.update([version.origin])
        exposure.update([version.exposure])
        raw_expected[version.raw_path.split("#", 1)[0]].add(version.fields.raw_sha256)
    if len(raw_expected) > 64:
        raise ValueError("Raw proof file count bound exceeded")
    raw_pins = {p: next(iter(v)) for p, v in raw_expected.items() if len(v) == 1}
    registry.record_access(
        Access(
            record_ids=[],
            material_paths_hashes=raw_pins,
            kind="STRUCTURAL",
            purpose="Retained raw SHA presence only, no parsing/source text",
            allowed_split="STRUCTURAL_ONLY",
            decision="ALLOWED",
        ),
        actor="CURRENT_CHAT_SERIES",
        role="mirror_raw_hash_provenance",
        session=SESSION,
        expected_registry_sha256=digest(LEDGER),
    )
    head = digest(LEDGER)
    raw_counts: Counter[str] = Counter()
    total_bytes = 0
    for name, expected in raw_expected.items():
        path = Path(name)
        if len(expected) != 1:
            raw_counts.update(["METADATA_HASH_DISAGREEMENT"])
            continue
        if path.is_symlink() or not path.resolve().is_relative_to(Path.cwd()):
            raw_counts.update(["UNSAFE_PATH_NOT_OPENED"])
            continue
        if not path.is_file():
            raw_counts.update(["MISSING_RETAINED_RAW"])
            continue
        total_bytes += path.stat().st_size
        if total_bytes > 250_000_000:
            raise ValueError("Retained raw hash byte bound exceeded")
        raw_counts.update(
            ["EXACT_RETAINED_RAW_HASH" if digest(path) in expected else "RAW_HASH_MISMATCH"]
        )
    if digest(LEDGER) != head or any(digest(Path(p)) != v for p, v in pins.items()):
        raise ValueError("Concurrent mutation invalidates provenance inventory")
    save("component_evidence_codes.json", {k: dict(v) for k, v in sorted(by_group.items())})
    save(
        "summary.json",
        {
            "status": "BOUNDED_MIRROR_METADATA_AND_RAW_PRESENCE_VERIFIED",
            "target_components": 21,
            "endpoint_records": len(selected_members),
            "edge_evidence_code_occurrences": dict(counts),
            "endpoint_origin_counts": dict(origins),
            "endpoint_exposure_counts": dict(exposure),
            "raw_file_count": len(raw_expected),
            "raw_bytes_hashed": total_bytes,
            "raw_proof_counts": dict(raw_counts),
            "registry_sha256": head,
            "identity_resolutions_or_new_credit": 0,
            "source_semantics_delivered": False,
            "limits": "Metadata identity/scope/copy clues and raw presence are not a "
            "reviewed proof resolving mirrors or protected identity/clock disagreement.",
        },
    )
    print("PASS: bounded metadata/raw-hash provenance, zero identity resolutions.")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        save("failure.json", {"type": type(exc).__name__, "detail": str(exc)})
        raise
