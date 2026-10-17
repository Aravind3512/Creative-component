"""Prepare one finite disabled campaign; no live requests or semantic delivery."""

import hashlib
import json
import sqlite3
from datetime import UTC, datetime, timedelta
from pathlib import Path

from saferev.capture_guard import GuardCard
from saferev.capture_worker import CaptureConfig
from saferev.checkpoint_registry import CheckpointRegistry
from saferev.nws_body import IndexPin, NwsBodyCard, prepare_card
from saferev.static_acceptance import FilePin

OUT = Path("outputs/collection_campaign_v8_proposed")
PARENT = Path("data/collection_v2/seq3-intake-proposed-20261016T152000Z")


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path: Path, value: object) -> FilePin:
    with path.open("x") as handle:
        json.dump(value, handle, indent=2)
        handle.write("\n")
    return FilePin(path=str(path), sha256=sha(path))


def main() -> None:
    base = CaptureConfig.model_validate_json((PARENT / "config.json").read_bytes())
    start = datetime(2026, 10, 17, tzinfo=UTC)
    manifest = save(
        OUT / "collection_manifest_proposed.json",
        {
            "status": "PROPOSED_DISABLED",
            "purpose": "Three finite roots plus a targeted NWS context batch",
            "starts_at": start.isoformat(),
            "ends_at": (start + timedelta(hours=48)).isoformat(),
            "max_requests": 28,
            "max_wall_seconds": 450,
            "max_transport_bytes": 256000000,
            "max_decoded_bytes": 256000000,
            "retries": 0,
            "model_calls": 0,
            "zip_downloads": 0,
            "preconditions": [
                "Explicit aggregate campaign approval",
                "Screen six newly arrived exploratory raw artifacts against the full registry",
                "Current scope/state/code/pin and single-use store checks",
            ],
            "limits": "No independent coverage promised; preserve failures and context/mirror gaps",
        },
    )
    parent_guard = GuardCard.model_validate_json(
        Path("outputs/collection_approved_v7/guard_card_approved.json").read_bytes()
    )
    children = []
    for index in range(3):
        values = base.model_dump()
        values.update(
            cohort_id=f"campaign-v8-roots-{index + 1:02}",
            starts_at=start + timedelta(hours=16 * index),
            ends_at=start + timedelta(hours=16 * (index + 1)),
            live_enabled=False,
            max_requests=4,
            max_response_bytes=20000000,
            max_total_bytes=80000000,
        )
        config = CaptureConfig.model_validate(values)
        pin = save(
            OUT / f"root_{index + 1:02}_config_proposed.json", config.model_dump(mode="json")
        )
        guard = GuardCard.model_validate(
            {**parent_guard.model_dump(), "capture_config": pin, "collection_manifest": manifest}
        )
        guard_pin = save(
            OUT / f"root_{index + 1:02}_guard_proposed.json", guard.model_dump(mode="json")
        )
        children.append(
            {
                "kind": "FOUR_ROOT_SINGLE_USE",
                "card": guard_pin.model_dump(),
                "store": f"data/collection_v2/{config.cohort_id}",
                "starts_at": config.starts_at.isoformat(),
                "ends_at": config.ends_at.isoformat(),
            }
        )
    with sqlite3.connect(
        (PARENT / "captures.sqlite").resolve().as_uri() + "?mode=ro", uri=True
    ) as db:
        row = db.execute("SELECT id,sha256 FROM attempts WHERE family='NWS'").fetchone()
    assert row is not None
    body = prepare_card(
        IndexPin(
            store=str(PARENT),
            attempt_id=row[0],
            config_sha256=sha(PARENT / "config.json"),
            body_sha256=row[1],
        ),
        starts_at=start,
        ends_at=start + timedelta(hours=6),
        card_id="campaign-v8-nws-context",
        collection_manifest=manifest,
        registry=CheckpointRegistry(Path("data/collection_registry_v1/events.jsonl")),
        actor="CURRENT_CHAT_SERIES",
        session="campaign-v8-proposal",
        max_requests=16,
        capture_store=Path("data/nws_body_v2/campaign-v8-nws-context"),
    )
    body = NwsBodyCard.model_validate(
        {**body.model_dump(), "max_total_bytes": 16000000, "max_wall_seconds": 90}
    )
    body_pin = save(OUT / "nws_body_card_proposed.json", body.model_dump(mode="json"))
    children.append(
        {
            "kind": "NWS_ADVERTISED_BODIES_SINGLE_USE",
            "card": body_pin.model_dump(),
            "store": body.capture_store,
            "starts_at": body.starts_at.isoformat(),
            "ends_at": body.ends_at.isoformat(),
            "selected_urls": len(body.selected),
        }
    )
    campaign = save(
        OUT / "campaign_proposed.json",
        {
            "version": "finite-collection-campaign-v1",
            "status": "PROPOSED_NOT_APPROVED",
            "collection_manifest": manifest.model_dump(),
            "children": children,
            "max_requests": 28,
            "max_wall_seconds": 450,
            "max_transport_bytes": 256000000,
            "max_decoded_bytes": 256000000,
            "approval_covers": "one use of each listed child only; no renewals",
            "source_endpoints": [{f.family: f.endpoint} for f in base.feeds],
            "extra_cap_endpoints": [u.url for u in body.selected],
            "model_calls": 0,
            "zip_downloads": 0,
            "retries": 0,
        },
    )
    save(OUT / "campaign_pin.json", campaign.model_dump())
    print(campaign.model_dump_json())


if __name__ == "__main__":
    main()
