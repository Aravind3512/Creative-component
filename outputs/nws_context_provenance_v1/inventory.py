"""Single-use, metadata-only inventory of the retained NWS acquisition chain.

No source-body decoding, network, readiness/assignment change or semantic access.
The previous pinned complete-index verdict is reused only while the exact ledger
prefix and index remain intact and this run adds structural ACCESS events only.
"""

import hashlib
import json
import sqlite3
import subprocess
from collections import Counter
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path

from pydantic import TypeAdapter

from saferev.capture_binding import CaptureReceipt
from saferev.capture_worker import CaptureConfig
from saferev.group_registry import Access, GroupRegistry
from saferev.nws_body import NwsBodyCard
from saferev.nws_body_binding import BodyReceipt

OUT = Path("outputs/nws_context_provenance_v1")
PRIOR = Path("outputs/nws_context_gap_audit_v1")
LEDGER = Path("data/collection_registry_v1/events.jsonl")
LEDGER_SHA = "2bd4e0b8b61f715ff1e8d289e590e4c41c14618f51aaee2ccfe1a4534d892096"
INDEX = Path("outputs/nws_cohort_runs/seq3-nws-conservative-import-20261015-v1")
INDEX = INDEX / "metadata_index.jsonl"
INDEX_SHA = "f521990ad49a672fd52f8a20c0d6450c7c798161a6ebe7759fd0df3a04b85bff"
BODY = Path("data/nws_body_v2/seq3-nws-cap-renewal-20261014-v2")
ROOTS = [
    Path("data/collection_v1/seq3-intake-20261014T051154Z"),
    Path("data/collection_v2/seq3-intake-20261014T223936Z"),
]
SESSION = "current-chat-retained-context-provenance-20261015-v1"
PROOF_KEYS = {
    "channels",
    "gubernatorial_must_carry",
    "expected_originator_same_code",
    "source_context_provenance",
    "related_unexpired_complete",
    "complete_source_inventory",
    "related_message_coverage",
}


def sha(path: Path) -> str:
    if path.is_symlink():
        raise ValueError(f"Symlink is not an acceptable evidence input: {path}")
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def save(name: str, value: object) -> None:
    with (OUT / name).open("x", encoding="utf-8") as handle:
        json.dump(value, handle, indent=2, sort_keys=True)
        handle.write("\n")


def read(path: Path, pin: str, bound: int = 200_000) -> bytes:
    if path.is_symlink():
        raise ValueError("Pinned JSON must not be a symlink")
    with path.open("rb") as handle:
        data = handle.read(bound + 1)
    if len(data) > bound or hashlib.sha256(data).hexdigest() != pin:
        raise ValueError("Pinned JSON exceeds bound or changed")
    return data


def keys(value: object) -> set[str]:
    if isinstance(value, dict):
        if not all(isinstance(key, str) for key in value):
            raise ValueError("JSON object key must be text")
        return set(value) | set().union(*(keys(item) for item in value.values()))
    if isinstance(value, list):
        return set().union(*(keys(item) for item in value))
    return set()


def main() -> None:
    save("started.json", {"session": SESSION, "started_utc": datetime.now(UTC).isoformat()})
    if sha(LEDGER) != LEDGER_SHA or sha(INDEX) != INDEX_SHA:
        raise ValueError("Current ledger/index differs from the saved context-gap audit")
    boundary = LEDGER.stat().st_size
    tracked = [
        Path(p.decode())
        for p in subprocess.check_output(["git", "ls-files", "-z"]).split(b"\0")
        if p
    ]
    before = {str(path): sha(path) for path in tracked}
    save("protected_before.json", before)
    registry = GroupRegistry(LEDGER)
    manifest_path = PRIOR / "protected_before.json"
    head = registry.record_access(
        Access(
            record_ids=[],
            material_paths_hashes={str(manifest_path): sha(manifest_path)},
            kind="STRUCTURAL",
            purpose="Read saved path/hash inventory for bounded metadata pins",
            allowed_split="STRUCTURAL_ONLY",
            decision="ALLOWED",
        ),
        actor="CURRENT_CHAT_SERIES",
        role="nws_context_provenance",
        session=SESSION,
        expected_registry_sha256=LEDGER_SHA,
    )
    original = TypeAdapter(dict[str, str]).validate_json(
        read(manifest_path, before[str(manifest_path)], 2_000_000), strict=True
    )
    candidates = [BODY / "card.json", BODY / "result.json"]
    candidates.extend(sorted(BODY.glob("attempts/*/result.json")))
    for root in ROOTS:
        candidates.extend([root / "config.json", root / "captures.sqlite"])
    candidates.extend(
        [
            Path("outputs/nws_body_capture_v2/collection_manifest_approved.json"),
            Path("outputs/collection_v1/seq3-intake-20261014T051154Z/collection_manifest.json"),
            Path("outputs/collection_v2/seq3-intake-20261014T223936Z/collection_manifest.json"),
        ]
    )
    if len(candidates) != 73 or len(set(candidates)) != len(candidates):
        raise ValueError("Metadata inventory differs from its fixed 73-file scope")
    pins = {str(path): original[str(path)] for path in candidates}
    if any(sha(Path(path)) != pin for path, pin in pins.items()):
        raise ValueError("Acquisition metadata changed from prior pinned inventory")
    head = registry.record_access(
        Access(
            record_ids=[],
            material_paths_hashes=pins,
            kind="STRUCTURAL",
            purpose="Inventory capture bounds and context-proof keys; no alert text or promotion",
            allowed_split="STRUCTURAL_ONLY",
            decision="ALLOWED",
        ),
        actor="CURRENT_CHAT_SERIES",
        role="nws_context_provenance",
        session=SESSION,
        expected_registry_sha256=head,
    )
    card = NwsBodyCard.model_validate_json(read(BODY / "card.json", pins[str(BODY / "card.json")]))
    receipts = [
        BodyReceipt.model_validate_json(read(path, pins[str(path)]))
        for path in sorted(BODY.glob("attempts/*/result.json"))
    ]
    if len(receipts) != 64 or {r.url for r in receipts} != {r.url for r in card.selected}:
        raise ValueError("Body attempts do not exactly cover the selected URL plan")
    if any(r.card_sha256 != pins[str(BODY / "card.json")] for r in receipts):
        raise ValueError("Body receipt belongs to another acquisition card")
    if any(r.status != "CAPTURED" or r.http_status != 200 for r in receipts):
        raise ValueError("Retain unexpected source failure; do not overwrite it with success")
    if any(r.capture_completeness != "UNKNOWN" for r in receipts):
        raise ValueError("Unexpected completeness change")
    json_rows: list[dict[str, object]] = []
    for path in candidates:
        if path.suffix == ".json":
            value: object = json.loads(read(path, pins[str(path)]))
            found = keys(value) & PROOF_KEYS
            json_rows.append(
                {
                    "path": str(path),
                    "sha256": pins[str(path)],
                    "explicit_context_proof_key_matches": sorted(found),
                }
            )
    root_rows: list[dict[str, object]] = []
    for root in ROOTS:
        config = CaptureConfig.model_validate_json(
            read(root / "config.json", pins[str(root / "config.json")])
        )
        db = root / "captures.sqlite"
        with closing(
            sqlite3.connect(db.resolve().as_uri() + "?mode=ro&immutable=1", uri=True)
        ) as con:
            con.row_factory = sqlite3.Row
            rows = con.execute(
                "SELECT * FROM attempts WHERE family IN ('NWS','IPAWS') ORDER BY id"
            ).fetchmany(101)
        if len(rows) != 2:
            raise ValueError("Expected one retained NWS and one IPAWS root receipt")
        checked = [CaptureReceipt.model_validate_json(json.dumps(dict(row))) for row in rows]
        if any(r.config_sha256 != pins[str(root / "config.json")] for r in checked):
            raise ValueError("Root receipt/config mismatch")
        root_rows.append(
            {
                "store": str(root),
                "config_sha256": pins[str(root / "config.json")],
                "starts_at": config.starts_at.isoformat(),
                "ends_at": config.ends_at.isoformat(),
                "source_definitions": [
                    f.model_dump(mode="json") for f in config.feeds if f.family in ("NWS", "IPAWS")
                ],
                "receipt_metadata": [
                    {
                        "family": r.family,
                        "status": r.status,
                        "http_status": r.http_status,
                        "completeness": r.completeness,
                    }
                    for r in checked
                ],
            }
        )
    # The index is unchanged; the previous full verdict is reused, not rerun.
    registry.events()
    with LEDGER.open("rb") as handle:
        prefix = hashlib.sha256(handle.read(boundary))
        tail = [json.loads(line)["event"] for line in handle]
    if (
        prefix.hexdigest() != LEDGER_SHA
        or len(tail) != 2
        or any(
            e["kind"] != "ACCESS"
            or e["session"] != SESSION
            or e["data"]["kind"] != "STRUCTURAL"
            or e["data"]["decision"] != "ALLOWED"
            for e in tail
        )
    ):
        raise ValueError("Unexpected ledger tail; current-index verdict cannot be inherited")
    if sha(LEDGER) != head or sha(INDEX) != INDEX_SHA:
        raise ValueError("Concurrent writer or changed index; refuse publication")
    if any(sha(Path(path)) != pin for path, pin in before.items()):
        raise ValueError("Preexisting tracked file changed during inventory")
    save("proof_pins.json", pins)
    save("metadata_key_inventory.json", json_rows)
    save("root_capture_bounds.json", root_rows)
    save(
        "summary.json",
        {
            "status": "RETAINED_ACQUISITION_METADATA_INVENTORIED_NO_CONTEXT_PROOF_ESTABLISHED",
            "pinned_candidate_files": len(candidates),
            "json_metadata_files": len(json_rows),
            "root_capture_databases_read_only": 2,
            "selected_body_urls": len(card.selected),
            "omitted_advertised_body_urls": len(card.omitted),
            "request_cap": card.max_requests,
            "selection_rule": card.selection_rule,
            "body_capture_completeness": dict(Counter(r.capture_completeness for r in receipts)),
            "explicit_context_key_matches": sum(
                bool(r["explicit_context_proof_key_matches"]) for r in json_rows
            ),
            "registry_before_sha256": LEDGER_SHA,
            "registry_after_sha256": head,
            "registry_prefix_bytes": boundary,
            "structural_access_events": len(tail),
            "protected_tracked_files_unchanged": len(before),
            "current_index_sha256": INDEX_SHA,
            "current_index_records": 19768,
            "index_verdict": "Previous full verification inherited only after exact "
            "prefix/index checks",
            "new_context_resolutions": 0,
            "new_quota_credit": 0,
            "new_live_model_calls": 0,
            "fresh_source_body_decoding": False,
            "limit": "Only the named 73 acquisition metadata files, not all repository content; "
            "key absence is not universal proof absence; headers are not channel evidence",
        },
    )
    print("PASS: retained acquisition scope inventoried; no context or eligibility granted.")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        save("failure.json", {"type": type(exc).__name__, "detail": str(exc)})
        raise
