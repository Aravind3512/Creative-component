"""Early admission requires a separately pinned complete terminal-batch seal."""

import fcntl
import json
from datetime import timedelta
from pathlib import Path

import httpx
import pytest
from test_capture_guard import card, run, sha
from test_fresh_intake import NOW

from saferev.group_registry import GroupRegistry
from saferev.membership import DEPENDENCIES, ingest_closed_cohort
from saferev.sealed_membership import seal_capture_batch, verify_sealed_batch
from saferev.static_acceptance import FilePin


def captured(tmp_path):
    guard = card(tmp_path)
    store = tmp_path / "capture"
    run(guard, store, httpx.MockTransport(lambda r: httpx.Response(200, content=b"fixture")))
    pin = FilePin(path=str(guard), sha256=sha(guard))
    receipt = tmp_path / "seal.json"
    seal = seal_capture_batch(store, pin, receipt, now=NOW + timedelta(seconds=1))
    return store, receipt, seal


def test_terminal_single_use_batch_can_be_sealed_before_window_end(tmp_path):
    store, path, seal = captured(tmp_path)
    config = json.loads((store / "config.json").read_bytes())
    assert config["ends_at"] > seal.sealed_at
    verify_sealed_batch(
        FilePin(path=str(path), sha256=sha(path)),
        store,
        seal.config_sha256,
        seal.database_sha256,
        seal.all_attempt_ids,
    )
    assert len(seal.all_attempt_ids) == 4


@pytest.mark.parametrize("change", ["add", "raw", "database", "seal"])
def test_changes_to_any_sealed_inventory_or_receipt_are_rejected(tmp_path, change):
    store, path, seal = captured(tmp_path)
    pin = FilePin(path=str(path), sha256=sha(path))
    if change == "add":
        (store / "new-evidence").write_text("late data")
    elif change == "raw":
        next((store / "raw").iterdir()).write_bytes(b"altered")
    elif change == "database":
        with (store / "captures.sqlite").open("ab") as handle:
            handle.write(b"altered")
    else:
        path.write_text("{}")
    with pytest.raises(ValueError):
        verify_sealed_batch(
            pin, store, seal.config_sha256, seal.database_sha256, seal.all_attempt_ids
        )


def test_active_capture_cannot_be_sealed(tmp_path):
    store, _, seal = captured(tmp_path)
    with (store / "worker.lock").open("rb") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        with pytest.raises(RuntimeError, match="Active capture"):
            seal_capture_batch(store, seal.guard_card, tmp_path / "other.json")


def test_early_v2_membership_and_old_v1_window_behavior(tmp_path):
    store, seal_path, seal = captured(tmp_path)
    registry = GroupRegistry(tmp_path / "registry" / "events.jsonl")
    index = tmp_path / "index.jsonl"
    index.write_bytes(b"")
    data = {
        "version": "closed-cohort-membership-v1",
        "capture_store": str(store),
        "config_sha256": seal.config_sha256,
        "captures_db_sha256": seal.database_sha256,
        "all_attempt_ids": seal.all_attempt_ids,
        "registry_index": {"path": str(index), "sha256": sha(index)},
        "dependency_hashes": {p: sha(Path(p)) for p in DEPENDENCIES},
        "gtfs_identity_rule": "dataset_id,zip_sha256,entity_id,content_sha256",
    }
    card_path = tmp_path / "old_card.json"
    card_path.write_text(json.dumps(data))
    with pytest.raises(ValueError, match="window has not ended"):
        ingest_closed_cohort(
            card_path,
            expected_card_sha256=sha(card_path),
            registry=registry,
            run_folder=tmp_path / "old_run",
            actor="test",
            session="fixture",
            clock=lambda: NOW + timedelta(seconds=1),
        )
    # Old failure remains; additive v2 authority pins the complete seal separately.
    data.update(
        version="sealed-cohort-membership-v2",
        sealed_batch={"path": str(seal_path), "sha256": sha(seal_path)},
    )
    new_card = tmp_path / "new_card.json"
    new_card.write_text(json.dumps(data))
    result = ingest_closed_cohort(
        new_card,
        expected_card_sha256=sha(new_card),
        registry=registry,
        run_folder=tmp_path / "new_run",
        actor="test",
        session="fixture",
        clock=lambda: NOW + timedelta(seconds=1),
    )
    assert result["all_attempts"] == 4
    assert result["status"] == "MEMBERSHIP_COMMITTED_NO_SEMANTIC_ACCESS"
    assert (tmp_path / "old_run/failure.json").exists()


def test_seal_binds_approved_configuration_semantics_and_canonical_worker_bytes(tmp_path):
    guard_path = card(tmp_path)
    data = json.loads(guard_path.read_bytes())
    config_path = Path(data["capture_config"]["path"])
    # A pinned approval can include a newline; CaptureWorker saves its canonical encoding.
    config_path.write_text(config_path.read_text() + "\n")
    data["capture_config"]["sha256"] = sha(config_path)
    guard_path.write_text(json.dumps(data))
    store = tmp_path / "capture"
    run(guard_path, store, httpx.MockTransport(lambda r: httpx.Response(200, content=b"fixture")))
    assert sha(store / "config.json") != sha(config_path)
    seal = seal_capture_batch(
        store, FilePin(path=str(guard_path), sha256=sha(guard_path)), tmp_path / "seal.json"
    )
    assert len(seal.all_attempt_ids) == 4
