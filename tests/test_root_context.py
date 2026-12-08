"""Actual local ledger and worker, authored guard proof; no live source requests."""

import hashlib
import json
import sqlite3
from datetime import UTC, datetime

import httpx
import pytest

from saferev.capture_worker import CaptureConfig, CaptureWorker, FeedConfig
from saferev.operations.campaign import campaign_sha, cycles, proposed_plan
from saferev.operations.campaign_store import CycleCompletion, LocalCampaignLedger
from saferev.operations.root_context import bind_root_context

NOW = datetime(2026, 12, 4, 12, tzinfo=UTC)
BODY = b'{"type":"FeatureCollection","features":[]}'


@pytest.fixture
def captured(tmp_path):
    plan = proposed_plan(
        "AUTHORED-ROOT-BINDING",
        NOW,
        hours=1,
        response_bytes=10000,
        transport_total=130000,
        decoded_total=130000,
    )
    ledger = LocalCampaignLedger.create(tmp_path / "ledger.sqlite", plan)
    root = tmp_path / "captures"
    cycle = cycles(plan)[0]
    folder = root / cycle.id / "capture"
    lease = ledger.claim(NOW, approval_sha256="a" * 64)
    assert lease is not None
    config = CaptureConfig(
        cohort_id=cycle.id,
        starts_at=cycle.due_at,
        ends_at=cycle.ends_at,
        feeds=[
            FeedConfig(
                family="GTFS_RT" if f.family == "GTFS" else f.family,
                publisher=f.family,
                stream_id=f.family,
                endpoint=f.endpoint,
                params=f.params,
                raw_format="pb" if f.family == "GTFS" else "json",
                spec_context="authored",
            )
            for f in plan.feeds
        ],
        live_enabled=True,
        max_requests=4,
        max_response_bytes=10000,
    )
    worker = CaptureWorker(config, folder)
    with httpx.Client(
        transport=httpx.MockTransport(lambda _: httpx.Response(200, content=BODY))
    ) as client:
        outcomes = worker.cycle(client, clock=lambda: NOW)
    # Explicitly synthetic guard result: the current bounded guard cannot import
    # in this environment. The real ledger and raw receipt binding are exercised.
    proof = json.dumps(
        dict(
            status="BOUNDED_CAPTURE_CYCLE_RETURNED",
            outcomes=outcomes,
            dispatch_attempts=4,
            transport_bytes_retained=4 * len(BODY),
            model_calls=0,
            transport_decoding="BOUNDED_V2",
        )
    ).encode()
    (folder / "guard_result.json").write_bytes(proof)
    result = ledger.finish(
        lease,
        CycleCompletion(
            status="CAPTURED",
            dispatch_attempts=4,
            transport_bytes=4 * len(BODY),
            decoded_bytes=4 * len(BODY),
            proof_sha256=hashlib.sha256(proof).hexdigest(),
        ),
        NOW,
    )
    assert result.status == "CAPTURED"
    pins = dict(
        cycle_id=cycle.id,
        expected_campaign_sha256=campaign_sha(plan),
        expected_config_sha256=hashlib.sha256((folder / "config.json").read_bytes()).hexdigest(),
        expected_carrier_sha256=hashlib.sha256(BODY).hexdigest(),
    )
    return ledger, root, folder, pins


def test_completed_root_binds_exact_bytes_read_only(captured):
    ledger, root, folder, pins = captured
    before = {p: p.read_bytes() for p in folder.rglob("*") if p.is_file()}
    context = bind_root_context(ledger, root, **pins)
    assert context.carrier == BODY and context.cycle_id == pins["cycle_id"]
    assert context.finished_at == NOW
    assert before == {p: p.read_bytes() for p in folder.rglob("*") if p.is_file()}


@pytest.mark.parametrize(
    "key",
    ["expected_campaign_sha256", "expected_config_sha256", "expected_carrier_sha256", "cycle_id"],
)
def test_mismatched_external_pin(captured, key):
    ledger, root, _, pins = captured
    with pytest.raises(ValueError):
        bind_root_context(ledger, root, **(pins | {key: "0" * 64}))


@pytest.mark.parametrize("status", ["PENDING", "RUNNING", "FAILED", "INTERRUPTED", "EXPIRED"])
def test_noncompleted_cycle_rejected(captured, status):
    ledger, root, _, pins = captured
    with sqlite3.connect(ledger.path) as db:
        db.execute("UPDATE op_collection_cycle SET status=? WHERE id=?", (status, pins["cycle_id"]))
    with pytest.raises(ValueError, match="Completed root"):
        bind_root_context(ledger, root, **pins)


def test_changed_guard_proof_rejected(captured):
    ledger, root, folder, pins = captured
    proof = folder / "guard_result.json"
    proof.write_bytes(proof.read_bytes() + b" ")
    with pytest.raises(ValueError, match="differs from its pin"):
        bind_root_context(ledger, root, **pins)


def test_retained_failure_rejected(captured):
    ledger, root, folder, pins = captured
    (folder / "guard_failure.json").write_text("{}")
    with pytest.raises(ValueError, match="guard failure"):
        bind_root_context(ledger, root, **pins)


def test_raw_mutation_rejected(captured):
    ledger, root, folder, pins = captured
    (folder / "raw" / pins["expected_carrier_sha256"]).write_bytes(b"{}")
    with pytest.raises(ValueError, match="exact carrier"):
        bind_root_context(ledger, root, **pins)
