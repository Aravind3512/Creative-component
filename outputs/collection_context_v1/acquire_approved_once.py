"""Finite runner for the approved October 14 UTC static-context card only."""

import hashlib
import json
import os
import time
from datetime import UTC, datetime
from pathlib import Path

import httpx

from saferev.static_context import StaticCard, acquire_static_context

CARD = Path("outputs/collection_context_v1/static_context_acquisition_card_approved.json")
PIN = "8c6249557f131fbcde3c720dd51b2fc60a60a6a542b02368d6439ce0d0c1663c"
STORE = Path("data/static_context_v1/mbta-static-context-approved-v1")


def main() -> None:
    data = CARD.read_bytes()
    if hashlib.sha256(data).hexdigest() != PIN:
        raise ValueError("Approved card changed; no acquisition")
    config = StaticCard.model_validate_json(data)
    window = config.proposed_window_utc
    now = datetime.now(UTC)
    wait = (window.starts_at - now).total_seconds()
    if wait > 3600 or now >= window.ends_at:
        raise ValueError("Approved window unavailable; no request or extension")
    waiting = CARD.parent / "waiting_receipt.json"
    with waiting.open("x") as handle:
        json.dump(
            {
                "status": "WAITING_FOR_APPROVED_WINDOW",
                "pid": os.getpid(),
                "card_sha256": PIN,
                "started_at": now.isoformat(),
                "starts_at": window.starts_at.isoformat(),
                "max_wait_seconds": 3600,
                "max_requests": 1,
            },
            handle,
            indent=2,
        )
    started = time.monotonic()
    print("Waiting for approved window; no request dispatched.", flush=True)
    while datetime.now(UTC) < window.starts_at:
        if time.monotonic() - started >= 3600:
            raise TimeoutError("Finite wait exhausted; no request")
        remaining = (window.starts_at - datetime.now(UTC)).total_seconds()
        time.sleep(max(0.01, min(30, remaining)))
    with httpx.Client(trust_env=False) as client:
        result = acquire_static_context(CARD, expected_card_sha256=PIN, store=STORE, client=client)
    print(
        json.dumps(
            {
                key: result.get(key)
                for key in (
                    "status",
                    "error",
                    "received_bytes",
                    "raw_sha256",
                    "requests_dispatched",
                    "elapsed_seconds",
                )
            },
            indent=2,
        ),
        flush=True,
    )


if __name__ == "__main__":
    main()
