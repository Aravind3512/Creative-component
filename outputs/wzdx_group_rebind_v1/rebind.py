"""Rebind four previously audited WZDx candidates to current metadata/groups only.

The local source-policy verdict is inherited from the pinned unchanged inventory;
no sealed source-field report or raw-body meaning is inspected. Run once.
"""

import hashlib
import json
import subprocess
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, TypeAdapter

from saferev.group_registry import Access, GroupRegistry
from saferev.mechanical_groups import MetadataNode
from saferev.metadata_index import MAX_INDEX_BYTES, load_registered_index

OUT = Path("outputs/wzdx_group_rebind_v1")
OLD = Path("outputs/real_wzdx_pair_audit_v1")
OLD_INDEX = Path("outputs/membership_runs/seq3-intake-20261014T223936Z/metadata_index.jsonl")
OLD_INDEX_SHA = "319f997eea25d3f769e4345c2f4204d11529aa135447fa0edbf0cc2934103786"
NEW_INDEX = Path("outputs/nws_cohort_runs/seq3-nws-conservative-import-20261015-v1")
NEW_INDEX = NEW_INDEX / "metadata_index.jsonl"
NEW_INDEX_SHA = "f521990ad49a672fd52f8a20c0d6450c7c798161a6ebe7759fd0df3a04b85bff"
LEDGER = Path("data/collection_registry_v1/events.jsonl")
BEFORE_SHA = "968650322ec2144a5460776fb9b2ab3b5016f8dc24a8c05ebc213939bd42924d"
SESSION = "current-chat-wzdx-current-group-rebind-20261015-v1"
RAW_FIRST = "2d99105949d12b3a1c08324b4cd4381dc87b51ecf8cabfd9cc4e71f10fe21cce"
RAW_SECOND = "af20702f5467970ca71878425a12480d9a807c3922683942554ad6fc00843a00"


class HistoricalPair(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    pair_id: str
    parent_record_id: str
    child_record_id: str
    relationship: Literal["CHANGED_OBSERVATION"]
    policy_eligible_local_pair: Literal[True]
    component: str
    component_status: Literal["quarantined", "reserved", "development"]
    component_blockers: list[str]
    exclusions: list[str]
    eligible_for_current_grouped_pair_coverage: bool


def sha(path: Path) -> str:
    if path.is_symlink():
        raise ValueError("Evidence cannot be a symlink")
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
    save("started.json", {"session": SESSION, "started_utc": datetime.now(UTC).isoformat()})
    if sha(LEDGER) != BEFORE_SHA:
        raise ValueError("Registry changed; this bounded rebind requires a new checkpoint")
    size = LEDGER.stat().st_size
    protected = {
        p.decode(): sha(Path(p.decode()))
        for p in subprocess.check_output(["git", "ls-files", "-z"]).split(b"\0")
        if p
    }
    save("protected_before.json", protected)
    pins = {
        str(
            OLD / "group_gate_audit.json"
        ): "378103587561229a4a58526e5b87bd24e8d3a8353a167ba1c2bfba1ce8ca711c",
        str(
            OLD / "source_policy_inventory_sealed.json"
        ): "d84c2ebb7a59d2e8eda69d33f44a93c1aa6e39ae39e496e545703ae9ad02b2c6",
        str(OLD_INDEX): OLD_INDEX_SHA,
        str(NEW_INDEX): NEW_INDEX_SHA,
        f"data/collection_v1/seq3-intake-20261014T051154Z/raw/{RAW_FIRST}": RAW_FIRST,
        f"data/collection_v2/seq3-intake-20261014T223936Z/raw/{RAW_SECOND}": RAW_SECOND,
    }
    registry = GroupRegistry(LEDGER)
    registry.record_access(
        Access(
            record_ids=[],
            material_paths_hashes=pins,
            kind="STRUCTURAL",
            purpose="Rebind saved WZDx candidate IDs to current groups; source reports hash-only",
            allowed_split="STRUCTURAL_ONLY",
            decision="ALLOWED",
        ),
        actor="CURRENT_CHAT_SERIES",
        role="wzdx_group_rebind",
        session=SESSION,
        expected_registry_sha256=BEFORE_SHA,
    )
    if any(sha(Path(path)) != pin for path, pin in pins.items()):
        raise ValueError("Pinned candidate/index/source byte changed")
    rows = TypeAdapter(list[HistoricalPair]).validate_python(
        json.loads((OLD / "group_gate_audit.json").read_bytes())["rows"], strict=True
    )
    if len(rows) != 4 or len({row.pair_id for row in rows}) != 4:
        raise ValueError("Candidate identity/count mismatch")
    nodes = load_registered_index(
        NEW_INDEX,
        expected_sha256=NEW_INDEX_SHA,
        registry=registry,
        actor="CURRENT_CHAT_SERIES",
        session=SESSION,
    )
    head = sha(LEDGER)
    if len(nodes) != 19768:
        raise ValueError("Unexpected current registry size")
    if OLD_INDEX.stat().st_size > MAX_INDEX_BYTES:
        raise ValueError("Historical index exceeds bound")
    old_nodes = [
        MetadataNode.model_validate_json(line) for line in OLD_INDEX.read_bytes().splitlines()
    ]
    previous = {n.version.record_id: n for n in old_nodes}
    current = {n.version.record_id: n for n in nodes}
    components = registry.components()
    component_by_id = {record: c for c in components for record in c.record_ids}
    result_rows: list[dict[str, object]] = []
    groups: dict[str, set[str]] = {"development": set(), "reserved": set()}
    pair_keys: set[tuple[str, str]] = set()
    for row in rows:
        a, b = row.parent_record_id, row.child_record_id
        if a == b or (a, b) in pair_keys:
            raise ValueError("Duplicate or self pair")
        pair_keys.add((a, b))
        for record in (a, b):
            node = current[record]
            if node != previous[record]:
                raise ValueError("Previously bound endpoint metadata changed")
            v = node.version
            if (
                v.fields.family != "WZDX"
                or v.origin != "REAL_PUBLIC_CAPTURE"
                or v.exposure != "STRUCTURAL"
                or not v.source_policy_ready
                or v.unresolved_membership
                or v.reasons
            ):
                raise ValueError("Endpoint is no longer structurally eligible")
        component = component_by_id[a]
        if component_by_id[b] != component:
            raise ValueError("Pair endpoints no longer share a conservative component")
        eligible = component.status in ("development", "reserved") and not component.reasons
        if eligible:
            groups[component.status].add(component.membership_sha256)
        result_rows.append(
            {
                "pair_id": row.pair_id,
                "parent_record_id": a,
                "child_record_id": b,
                "local_policy_verdict": "INHERITED_UNCHANGED_PINNED_REPORT_NOT_RERUN",
                "previous_component": row.component,
                "previous_status": row.component_status,
                "current_component": component.membership_sha256,
                "current_status": component.status,
                "current_blockers": component.reasons,
                "current_group_gate_eligible": eligible,
                "changed_from_previous": eligible != row.eligible_for_current_grouped_pair_coverage,
            }
        )
    registry.events()
    with LEDGER.open("rb") as handle:
        prefix = hashlib.sha256(handle.read(size)).hexdigest()
        tail = [json.loads(line)["event"] for line in handle]
    if (
        prefix != BEFORE_SHA
        or len(tail) != 2
        or any(
            e["kind"] != "ACCESS"
            or e["session"] != SESSION
            or e["data"]["kind"] != "STRUCTURAL"
            or e["data"]["decision"] != "ALLOWED"
            for e in tail
        )
    ):
        raise ValueError("Unexpected mutation or concurrent writer")
    if sha(LEDGER) != head or any(sha(Path(path)) != pin for path, pin in protected.items()):
        raise ValueError("Registry or preexisting file changed during rebind")
    save("proof_pins.json", pins)
    save("pair_group_rows.json", result_rows)
    count = sum(bool(row["current_group_gate_eligible"]) for row in result_rows)
    save(
        "summary.json",
        {
            "status": "SAVED_WZDX_CANDIDATES_REBOUND_TO_CURRENT_INDEX_NO_NEW_PAIR_CREDIT",
            "local_candidates": 4,
            "current_group_bound_pairs": count,
            "development_contributing_groups": len(groups["development"]),
            "reserved_contributing_groups": len(groups["reserved"]),
            "qualifying_sequences_from_these_two_observations": 0,
            "pair_gate_status_changes": sum(bool(r["changed_from_previous"]) for r in result_rows),
            "component_status_counts": dict(Counter(r["current_status"] for r in result_rows)),
            "current_index_records": len(nodes),
            "current_index_sha256": NEW_INDEX_SHA,
            "registry_before_sha256": BEFORE_SHA,
            "registry_after_sha256": head,
            "registry_preserved_prefix_bytes": size,
            "new_structural_access_events": len(tail),
            "preexisting_tracked_files_unchanged": len(protected),
            "new_real_pairs": 0,
            "new_context_or_readiness_promotions": 0,
            "source_body_or_sealed_report_semantics_inspected": False,
            "source_policy_verdict_reproduced_this_run": False,
            "global_equivalence_or_benchmark_closure": "NOT_ESTABLISHED",
        },
    )
    print(f"PASS: {count} previously known pair(s) remain current group-bound; zero new pairs.")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        save("failure.json", {"type": type(exc).__name__, "detail": str(exc)})
        raise
