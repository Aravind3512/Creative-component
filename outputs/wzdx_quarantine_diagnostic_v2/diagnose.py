"""Inspect fixed quarantine codes only; no source-body access or eligibility change."""

import hashlib
import json
import re
from collections import Counter
from pathlib import Path

from saferev.group_registry import Access, GroupRegistry

OUT = Path("outputs/wzdx_quarantine_diagnostic_v2")
LEDGER = Path("data/collection_registry_v1/events.jsonl")
COVERAGE = Path("outputs/real_wzdx_five_capture_v1/coverage_checkpoint.json")
PAIRS = COVERAGE.with_name("group_bound_pair_rows.json")
SESSION = "current-chat-wzdx-quarantine-codes-20261016-v2"


def digest(path: Path) -> str:
    if path.is_symlink():
        raise ValueError("Symlink proof refused")
    h = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def save(name: str, value: object) -> None:
    with (OUT / name).open("x") as handle:
        json.dump(value, handle, indent=2, sort_keys=True)
        handle.write("\n")


def fixed(value: str) -> str:
    return value if re.fullmatch(r"[A-Z][A-Z0-9_]*", value) else "DETAIL_RETAINED_WITHOUT_DELIVERY"


def main() -> None:
    save("started.json", {"session": SESSION})
    pins: dict[str, str] = json.loads((OUT / "proof_pins.json").read_bytes())
    if any(digest(Path(p)) != pin for p, pin in pins.items()):
        raise ValueError("Pinned metadata changed")
    coverage = json.loads(COVERAGE.read_bytes())
    if digest(LEDGER) != coverage["registry_snapshot_sha256"]:
        raise ValueError("Current registry differs from verified five-observation inventory")
    registry = GroupRegistry(LEDGER)
    head = registry.record_access(
        Access(
            record_ids=[],
            material_paths_hashes={**pins, str(Path(__file__)): digest(Path(__file__))},
            kind="STRUCTURAL",
            purpose="Fixed metadata quarantine codes; no source text/promotion",
            allowed_split="STRUCTURAL_ONLY",
            decision="ALLOWED",
        ),
        actor="CURRENT_CHAT_SERIES",
        role="quarantine_metadata_diagnostic",
        session=SESSION,
        expected_registry_sha256=coverage["registry_snapshot_sha256"],
    )
    components = {c.membership_sha256: c for c in registry.components()}
    pairs = json.loads(PAIRS.read_bytes())
    counts: Counter[str] = Counter()
    groups: set[str] = set()
    rows = []
    for pair in pairs:
        component = components[pair["component"]]
        if (
            component.status != pair["component_status"]
            or pair["parent_record_id"] not in component.record_ids
            or pair["child_record_id"] not in component.record_ids
        ):
            raise ValueError("Saved pair component differs from current metadata")
        if pair["eligible_current_group_bound_pair"]:
            if component.status not in ("reserved", "development") or component.reasons:
                raise ValueError("Previously accepted pair no longer has an eligible component")
            continue
        reasons = sorted({fixed(reason) for reason in component.reasons})
        groups.add(component.membership_sha256)
        counts.update(reasons)
        rows.append(
            {
                "pair_id": pair["pair_id"],
                "component": pair["component"],
                "component_status": component.status,
                "component_reason_codes": reasons,
                "original_pair_exclusion_codes": [fixed(r) for r in pair["exclusions"]],
            }
        )
    if len(rows) != coverage["quarantined_local_pairs"] or len(pairs) != 71:
        raise ValueError("Quarantine cardinality differs from verified coverage")
    if digest(LEDGER) != head or any(digest(Path(p)) != pin for p, pin in pins.items()):
        raise ValueError("Concurrent mutation invalidates metadata diagnostic")
    save("pair_component_codes.json", rows)
    save(
        "summary.json",
        {
            "status": "FIXED_METADATA_QUARANTINE_CODES_VERIFIED",
            "local_pairs": len(pairs),
            "quarantined_pairs": len(rows),
            "quarantined_contributing_components": len(groups),
            "pair_occurrences_by_component_reason_code": dict(counts),
            "registry_sha256": head,
            "eligibility_or_membership_changes": 0,
            "source_body_or_reference_delivery": False,
            "limits": "Counts are code occurrences per pair, not distinct failures "
            "or independent trials. No reason is discharged by this diagnostic.",
        },
    )
    print("PASS: fixed metadata reasons for", len(rows), "quarantined pairs.")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        save("failure.json", {"type": type(exc).__name__, "detail": str(exc)})
        raise
