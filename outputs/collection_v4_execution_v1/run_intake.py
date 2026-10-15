"""Execute the pinned closed-window cohort once; retain every interrupted/failed attempt."""

import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path

from saferev.capture_worker import CaptureConfig
from saferev.group_registry import GroupRegistry
from saferev.membership import ingest_closed_cohort

OUT = Path("outputs/collection_v4_execution_v1")
STORE = Path("data/collection_v2/seq3-intake-proposed-20261015T173000Z")
RUN = Path("outputs/membership_runs/seq3-intake-proposed-20261015T173000Z")
CARD = OUT / "membership_card.json"
CARD_SHA = "32bcd80c2822b0b7d4c0959dff48759c174f05c53e8e538c3820db78fe199597"


def main() -> None:
    if RUN.exists():
        raise ValueError("Single-use intake run exists; inspect retained evidence, never retry")
    config = CaptureConfig.model_validate_json((STORE / "config.json").read_bytes())
    if datetime.now(UTC) < config.ends_at:
        raise ValueError("Capture window is not closed; do not create an intake attempt yet")
    pins = json.loads((OUT / "store_hashes_before_audit.json").read_bytes())
    if any(
        hashlib.sha256(Path(path).read_bytes()).hexdigest() != pin for path, pin in pins.items()
    ):
        raise ValueError("Original capture evidence changed before intake")
    with (OUT / "intake_controller_start.json").open("x") as handle:
        json.dump(
            {
                "started_at_utc": datetime.now(UTC).isoformat(),
                "card_sha256": CARD_SHA,
                "run_folder": str(RUN),
            },
            handle,
            indent=2,
        )
        handle.write("\n")
    result = ingest_closed_cohort(
        CARD,
        expected_card_sha256=CARD_SHA,
        registry=GroupRegistry(Path("data/collection_registry_v1/events.jsonl")),
        run_folder=RUN,
        actor="CURRENT_CHAT_SERIES",
        session="current-chat-fourth-cohort-intake-20261015-v1",
    )
    summary = {
        key: result[key]
        for key in (
            "status",
            "all_attempts",
            "incoming_records",
            "new_assignment_keys",
            "new_link_events",
            "registry_sha256",
            "next_metadata_index",
            "eligible_real_pairs",
        )
    }
    with (OUT / "actual_intake_summary.json").open("x") as handle:
        json.dump(summary, handle, indent=2)
        handle.write("\n")
    print(json.dumps(summary), flush=True)


if __name__ == "__main__":
    main()
