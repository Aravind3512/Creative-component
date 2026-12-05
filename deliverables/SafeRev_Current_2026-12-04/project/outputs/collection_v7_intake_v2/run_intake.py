"""One additive sealed-v2 intake of the already-approved/consumed v7 capture."""

import json
from datetime import UTC, datetime
from pathlib import Path

from saferev.checkpoint_registry import CheckpointRegistry
from saferev.membership import DEPENDENCIES, MembershipCard, ingest_closed_cohort
from saferev.sealed_membership import seal_capture_batch, sha
from saferev.static_acceptance import FilePin

OUT = Path("outputs/collection_v7_intake_v2")
STORE = Path("data/collection_v2/seq3-intake-proposed-20261016T152000Z")
RUN = Path("outputs/membership_runs/seq3-intake-v7-sealed-v2")
LEDGER = Path("data/collection_registry_v1/events.jsonl")
INDEX = Path("outputs/membership_runs/seq3-intake-proposed-20261016T065500Z/metadata_index.jsonl")
SESSION = "current-chat-v7-sealed-cohort-intake-20261016-v2"


def save(name: str, value: object) -> None:
    with (OUT / name).open("x") as handle:
        json.dump(value, handle, indent=2)
        handle.write("\n")


def main() -> None:
    if RUN.exists() or (OUT / "membership_card.json").exists():
        raise ValueError("Single-use preparation/intake already exists; inspect retained state")
    original = json.loads(
        Path("outputs/collection_v7_execution_v1/store_hashes_before_audit.json").read_bytes()
    )
    if any(sha(Path(p)) != h for p, h in original.items()):
        raise ValueError("Original approved capture bytes changed")
    pending = json.loads((STORE / "guard_pending.json").read_bytes())
    guard = FilePin(path=pending["card_path"], sha256=pending["card_sha256"])
    seal = seal_capture_batch(STORE, guard, OUT / "seal.json")
    if sha(INDEX) != "505abab26f88cb712579fa589e4bd432d5565b2006f1a54ce5ec8190f4b522af":
        raise ValueError("Pinned current metadata index changed")
    card = MembershipCard.model_validate(
        {
            "version": "sealed-cohort-membership-v2",
            "capture_store": str(STORE),
            "config_sha256": seal.config_sha256,
            "captures_db_sha256": seal.database_sha256,
            "all_attempt_ids": seal.all_attempt_ids,
            "registry_index": {"path": str(INDEX), "sha256": sha(INDEX)},
            "sealed_batch": {"path": str(OUT / "seal.json"), "sha256": sha(OUT / "seal.json")},
            "dependency_hashes": {p: sha(Path(p)) for p in DEPENDENCIES},
            "gtfs_identity_rule": "dataset_id,zip_sha256,entity_id,content_sha256",
        }
    )
    save("membership_card.json", card.model_dump(mode="json"))
    save(
        "preflight.json",
        {
            "started_at": datetime.now(UTC).isoformat(),
            "card_sha256": sha(OUT / "membership_card.json"),
            "seal_sha256": sha(OUT / "seal.json"),
            "prior_registry_sha256": sha(LEDGER),
            "prior_registry_bytes": LEDGER.stat().st_size,
            "network_requests": 0,
            "model_calls": 0,
            "source_semantic_access": False,
            "controller_dependencies": {
                p: sha(Path(p))
                for p in [
                    __file__,
                    "src/saferev/checkpoint_registry.py",
                    "src/saferev/sealed_membership.py",
                ]
            },
        },
    )
    result = ingest_closed_cohort(
        OUT / "membership_card.json",
        expected_card_sha256=sha(OUT / "membership_card.json"),
        registry=CheckpointRegistry(LEDGER),
        run_folder=RUN,
        actor="CURRENT_CHAT_SERIES",
        session=SESSION,
    )
    save(
        "actual_intake_summary.json",
        {
            k: result[k]
            for k in [
                "status",
                "all_attempts",
                "incoming_records",
                "new_assignment_keys",
                "new_link_events",
                "registry_sha256",
                "next_metadata_index",
                "eligible_real_pairs",
            ]
        },
    )
    print(json.dumps(json.loads((OUT / "actual_intake_summary.json").read_bytes())), flush=True)


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        save("controller_failure.json", {"error_type": type(error).__name__, "reason": str(error)})
        raise
