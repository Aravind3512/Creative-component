"""Single-use byte/receipt audit of the approved four-root capture; no source parsing."""

import hashlib
import json
import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path

from saferev.bounded_http import decode_chunks
from saferev.capture_binding import bind_capture
from saferev.capture_guard import GuardCard
from saferev.capture_worker import CaptureConfig
from saferev.group_registry import Access, GroupRegistry

OUT = Path("outputs/collection_v5_execution_v1/cycle_03")
STORE = Path("data/collection_v2/seq3-intake-proposed-20261016T133000Z")
CARD = Path("outputs/collection_approved_v5/cycle_03/guard_card_approved.json")
CARD_SHA = "64e4fa4fd0911639af07b2e8b8b34fa6b63b3c0c7e4e64b36a70937e7a258cbe"
LEDGER = Path("data/collection_registry_v1/events.jsonl")
SESSION = "current-chat-approved-v5-cycle-3-byte-audit-20261016-v1"


def digest(path: Path) -> str:
    if path.is_symlink():
        raise ValueError("Evidence cannot be a symlink")
    result = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            result.update(chunk)
    return result.hexdigest()


def save(name: str, value: object) -> None:
    with (OUT / name).open("x") as handle:
        json.dump(value, handle, indent=2, sort_keys=True)
        handle.write("\n")


def main() -> None:
    save("audit_started.json", {"session": SESSION, "card_sha256": CARD_SHA})
    if digest(CARD) != CARD_SHA:
        raise ValueError("Approved guard card changed")
    card = GuardCard.model_validate_json(CARD.read_bytes())
    config = CaptureConfig.model_validate_json(Path(card.capture_config.path).read_bytes())
    canonical_config = hashlib.sha256(config.model_dump_json(indent=2).encode()).hexdigest()
    if digest(STORE / "config.json") != canonical_config:
        raise ValueError("Worker configuration differs from approved canonical binding")
    materials = {str(p): digest(p) for p in STORE.rglob("*") if p.is_file() and p.suffix != ".lock"}
    save("store_hashes_before_audit.json", materials)
    before_hash, before_size = digest(LEDGER), LEDGER.stat().st_size
    registry = GroupRegistry(LEDGER)
    head = registry.record_access(
        Access(
            record_ids=[],
            material_paths_hashes=materials,
            kind="STRUCTURAL",
            purpose="Verify approved capture receipt/transport/decoded hashes only; no source text",
            allowed_split="STRUCTURAL_ONLY",
            decision="ALLOWED",
        ),
        actor="CURRENT_CHAT_SERIES",
        role="capture_byte_audit",
        session=SESSION,
        expected_registry_sha256=before_hash,
    )
    with closing(
        sqlite3.connect(
            (STORE / "captures.sqlite").resolve().as_uri() + "?mode=ro&immutable=1", uri=True
        )
    ) as con:
        attempt_ids = [row[0] for row in con.execute("SELECT id FROM attempts ORDER BY id")]
    if len(attempt_ids) != 4 or len(set(attempt_ids)) != 4:
        raise ValueError("Unexpected capture attempt inventory")
    rows: list[dict[str, object]] = []
    spans: list[tuple[datetime, datetime]] = []
    seen_families: set[str] = set()
    total_transport = total_decoded = 0
    for attempt in attempt_ids:
        bound = bind_capture(STORE, attempt, expected_config_sha256=canonical_config)
        receipt = bound.receipt
        if not bound.capture_usable or receipt is None or bound.body is None:
            save(
                f"binding_failure_{attempt}.json",
                {
                    "binding_issues": bound.binding_issues,
                    "capture_issues": bound.capture_issues,
                },
            )
            raise ValueError("Capture not usable; retain failure without retry")
        folder = STORE / "transport" / attempt
        transport = json.loads((folder / "result.json").read_bytes())
        decoded = json.loads((folder / "decode_result.json").read_bytes())
        raw = (folder / "transport.body").read_bytes()
        if (
            len(raw) != transport["received_bytes"]
            or hashlib.sha256(raw).hexdigest() != transport["sha256"]
            or transport["config_sha256"] != canonical_config
            or transport["http_status"] != receipt.http_status
            or transport["stream"] != receipt.stream
            or transport["attempt_id"] != attempt
            or not transport["stream_exhausted"]
            or transport["error"] is not None
            or len(raw) > card.max_transport_response_bytes
        ):
            raise ValueError("Transport proof differs from bound receipt")
        encoding = transport["response_headers"].get("content-encoding", "identity")
        h = hashlib.sha256()
        count = 0
        for chunk in decode_chunks([raw], encoding, config.max_response_bytes):
            h.update(chunk)
            count += len(chunk)
        if (
            h.hexdigest() != receipt.sha256
            or count != receipt.received
            or count != decoded["decoded_bytes"]
            or decoded["status"] != "ENCODING_COMPLETE"
            or decoded["error_type"] is not None
            or decoded["encoding"] != encoding
        ):
            raise ValueError("Bounded transport redecoding differs from original raw bytes")
        if receipt.family in seen_families or receipt.finished is None:
            raise ValueError("Duplicate family or incomplete receipt")
        seen_families.add(receipt.family)
        if not config.starts_at <= receipt.started <= receipt.finished < config.ends_at:
            raise ValueError("Request occurred outside approved window")
        spans.append((receipt.started, receipt.finished))
        rows.append(
            {
                "attempt_id": attempt,
                "family": receipt.family,
                "http_status": receipt.http_status,
                "status": receipt.status,
                "started": receipt.started.isoformat(),
                "finished": receipt.finished.isoformat(),
                "decoded_bytes": count,
                "transport_bytes": len(raw),
                "encoding": encoding,
                "raw_sha256": receipt.sha256,
                "transport_sha256": transport["sha256"],
                "capture_completeness": receipt.completeness,
                "semantic_inspection": False,
            }
        )
        total_transport += len(raw)
        total_decoded += count
    if seen_families != {"NWS", "IPAWS", "GTFS_RT", "WZDX"}:
        raise ValueError("Missing approved root")
    elapsed = (max(end for _, end in spans) - min(start for start, _ in spans)).total_seconds()
    if elapsed > card.max_wall_seconds or any(
        (end - start).total_seconds() > config.timeout_seconds for start, end in spans
    ):
        raise ValueError("Actual recorded request/cycle elapsed time exceeds the approved bounds")
    if total_transport > card.max_transport_total_bytes or total_decoded > config.max_total_bytes:
        raise ValueError("Aggregate capture budget exceeded")
    if any(digest(Path(path)) != pin for path, pin in materials.items()):
        raise ValueError("Capture evidence changed during read-only audit")
    if digest(LEDGER) != head:
        raise ValueError("Concurrent registry writer invalidates audit")
    registry.events()
    with LEDGER.open("rb") as handle:
        prefix = hashlib.sha256(handle.read(before_size)).hexdigest()
        tail = [json.loads(line)["event"] for line in handle]
    if (
        prefix != before_hash
        or len(tail) != 1
        or any(
            e["kind"] != "ACCESS" or e["session"] != SESSION or e["data"]["kind"] != "STRUCTURAL"
            for e in tail
        )
    ):
        raise ValueError("Unexpected mutation or incomplete retained prefix")
    baseline = json.loads((OUT / "protected_before.json").read_bytes())
    changed = [p for p, pin in baseline.items() if digest(Path(p)) != pin]
    if set(changed) - {"docs/project/STATE.md", "docs/PROJECT_WORKLOG.md"}:
        raise ValueError("Unexpected preexisting file change during capture")
    save(
        "transport_integrity.json",
        {
            "status": "APPROVED_CAPTURE_BYTES_AND_RECEIPTS_VERIFIED",
            "rows": rows,
            "config_canonical_sha256": canonical_config,
            "transport_bytes": total_transport,
            "decoded_bytes": total_decoded,
        "actual_cycle_receipt_elapsed_seconds": elapsed,
            "capture_files_preserved": len(materials),
            "registry_before_sha256": before_hash,
            "registry_after_sha256": head,
            "new_structural_access_events": 1,
            "membership_committed": False,
            "new_pair_credit": 0,
            "source_meaning_inspected": False,
            "old_tracked_files_changed": changed,
        },
    )
    print(f"PASS: four receipts, {total_transport} transport/{total_decoded} decoded bytes.")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        save("audit_failure.json", {"type": type(exc).__name__, "detail": str(exc)})
        raise
