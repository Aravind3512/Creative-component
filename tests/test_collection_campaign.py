"""Finite controller contracts and restart/accounting checks; authored bytes only."""

import hashlib
import json
import sqlite3
from datetime import UTC, datetime, timedelta

import httpx
import pytest

from saferev.operations.campaign import (
    CampaignApproval,
    CampaignPlan,
    campaign_sha,
    cycles,
    proposed_plan,
)
from saferev.operations.campaign_capture import run_due
from saferev.operations.campaign_store import CycleCompletion, LocalCampaignLedger
from saferev.operations.collection_demo import authored_batch

NOW = datetime(2026, 11, 23, 12, tzinfo=UTC)


def plan(**updates):
    value = proposed_plan(
        "AUTHORED-CAMPAIGN",
        NOW,
        hours=24,
        response_bytes=10_000,
        transport_total=10_000_000,
        decoded_total=10_000_000,
    )
    return CampaignPlan.model_validate(value.model_dump() | updates)


def approval_file(tmp_path, p, mode="AUTHORED_OFFLINE"):
    approval = CampaignApproval(campaign_sha256=campaign_sha(p), mode=mode)
    path = tmp_path / "approval.json"
    path.write_text(approval.model_dump_json(indent=2))
    return path, hashlib.sha256(path.read_bytes()).hexdigest()


def completion(**updates):
    return CycleCompletion.model_validate(
        {
            "status": "CAPTURED",
            "dispatch_attempts": 4,
            "transport_bytes": 20,
            "decoded_bytes": 20,
            "proof_sha256": "a" * 64,
        }
        | updates
    )


def test_plan_exact_finite_cadences_and_no_new_requests_after_end():
    p = plan()
    windows = cycles(p)
    assert len(windows) == 96 and sum(len(c.families) for c in windows) == 292
    assert [c.index for c in windows if "IPAWS" in c.families] == [0, 24, 48, 72]
    assert windows[-1].ends_at == p.ends_at and len({c.id for c in windows}) == 96
    assert p.status == "PROPOSED" and p.model_calls == p.storage_requests == 0
    assert not p.automatic_renewal


@pytest.mark.parametrize(
    "update",
    [
        {"ends_at": NOW + timedelta(days=8)},
        {"starts_at": NOW + timedelta(seconds=1)},
        {"starts_at": NOW.replace(tzinfo=None)},
        {"max_requests": 293},
        {"max_requests": True},
        {"max_transport_response_bytes": 20_000_001},
        {"implementation": {}},
        {"project_url": "https://example.org"},
    ],
)
def test_invalid_campaign_windows_and_bounds_fail_before_execution(update):
    with pytest.raises(ValueError):
        plan(**update)


def test_two_workers_cannot_claim_same_cycle_or_reset_after_restart(tmp_path):
    p = plan()
    first = LocalCampaignLedger.create(tmp_path / "ledger", p)
    second = LocalCampaignLedger(first.path, p.campaign_id)
    item = first.claim(NOW, approval_sha256="a" * 64)
    assert item and second.claim(NOW, approval_sha256="a" * 64) is None
    first.finish(item, completion(), NOW + timedelta(seconds=1))
    assert second.claim(NOW + timedelta(seconds=1), approval_sha256="a" * 64) is None
    assert second.inspect()["charged_requests"] == 4
    assert second.inspect()["cycles"] == {"CAPTURED": 1, "PENDING": 95}
    with pytest.raises(FileExistsError):
        LocalCampaignLedger.create(first.path, p)


def test_missed_windows_are_not_replayed_or_charged(tmp_path):
    store = LocalCampaignLedger.create(tmp_path / "ledger", plan())
    item = store.claim(NOW + timedelta(minutes=31), approval_sha256="a" * 64)
    assert item.cycle.index == 2 and item.cycle.families == ["NWS", "GTFS", "WZDX"]
    assert store.inspect()["cycles"] == {"MISSED": 2, "RUNNING": 1, "PENDING": 93}
    assert store.inspect()["charged_requests"] == 3


def test_full_reservation_survives_failure_and_exhaustion_without_refunds(tmp_path):
    p = plan(max_transport_total_bytes=40_000, max_decoded_total_bytes=40_000)
    store = LocalCampaignLedger.create(tmp_path / "ledger", p)
    item = store.claim(NOW, approval_sha256="a" * 64)
    store.finish(
        item,
        completion(status="INTERRUPTED", dispatch_attempts=0, transport_bytes=0, decoded_bytes=0),
        NOW,
    )
    assert store.claim(NOW + timedelta(minutes=15), approval_sha256="a" * 64) is None
    state = store.inspect()
    assert state["charged_requests"] == 4 and state["charged_transport_bytes"] == 40_000
    assert state["cycles"] == {"BUDGET_BLOCKED": 95, "INTERRUPTED": 1}


def test_expired_unresolved_cycle_blocks_dispatch_and_never_reclaims_lease(tmp_path):
    store = LocalCampaignLedger.create(tmp_path / "ledger", plan())
    item = store.claim(NOW, approval_sha256="a" * 64)
    with pytest.raises(RuntimeError, match="Unresolved expired"):
        store.claim(NOW + timedelta(minutes=15), approval_sha256="a" * 64)
    assert store.inspect()["charged_requests"] == 4
    result = store.finish(item, completion(), NOW + timedelta(minutes=16))
    assert result.status == "EXPIRED"
    assert store.inspect()["cycles"]["EXPIRED"] == 1


def test_changed_approval_clock_and_lease_cannot_take_over(tmp_path):
    store = LocalCampaignLedger.create(tmp_path / "ledger", plan())
    item = store.claim(NOW, approval_sha256="a" * 64)
    with pytest.raises(ValueError, match="approval"):
        store.claim(NOW, approval_sha256="b" * 64)
    with pytest.raises(ValueError, match="backwards"):
        store.finish(item, completion(), NOW - timedelta(seconds=1))
    with pytest.raises(ValueError, match="lease"):
        store.finish(item.model_copy(update={"lease": "WRONG"}), completion(), NOW)
    assert store.inspect()["charged_requests"] == 4


def test_tampered_due_cycle_scope_fails_before_any_budget_charge(tmp_path):
    store = LocalCampaignLedger.create(tmp_path / "ledger", plan())
    with sqlite3.connect(store.path) as db:
        saved = json.loads(
            db.execute("SELECT cycle FROM op_collection_cycle WHERE ordinal=0").fetchone()[0]
        )
        saved["families"] = ["NWS", "GTFS", "WZDX"]
        db.execute("UPDATE op_collection_cycle SET cycle=? WHERE ordinal=0", (json.dumps(saved),))
    with pytest.raises(ValueError, match="cycle"):
        store.claim(NOW, approval_sha256="a" * 64)
    assert store.inspect()["charged_requests"] == 0


def responder(calls):
    def respond(request):
        calls.append(str(request.url))
        family = next(
            f
            for f in ("NWS", "IPAWS", "GTFS", "WZDX")
            if str(request.url).startswith(authored_batch(f, 1).manifest.endpoint)
        )
        return httpx.Response(200, content=authored_batch(family, 1).carrier)

    return respond


def test_full_and_fast_cycles_capture_only_due_roots_without_real_network(tmp_path):
    p = plan()
    store = LocalCampaignLedger.create(tmp_path / "ledger", p)
    approval, sha = approval_file(tmp_path, p)
    calls = []
    first = run_due(
        store,
        approval,
        expected_approval_sha256=sha,
        capture_root=tmp_path / "captures",
        transport=httpx.MockTransport(responder(calls)),
        clock=lambda: NOW,
    )
    assert first.status == "CAPTURED" and len(calls) == 4
    calls.clear()
    second = run_due(
        store,
        approval,
        expected_approval_sha256=sha,
        capture_root=tmp_path / "captures",
        transport=httpx.MockTransport(responder(calls)),
        clock=lambda: NOW + timedelta(minutes=15),
    )
    assert second.status == "CAPTURED" and len(calls) == 3
    assert not any("fema.gov" in url for url in calls)
    assert store.inspect()["charged_requests"] == 7
    assert (
        run_due(
            store,
            approval,
            expected_approval_sha256=sha,
            capture_root=tmp_path / "captures",
            transport=httpx.MockTransport(lambda _: pytest.fail("No duplicate HTTP")),
            clock=lambda: NOW + timedelta(minutes=15),
        )
        is None
    )


@pytest.mark.parametrize(
    "mode,live",
    [
        ("AUTHORED_OFFLINE", False),
        ("AUTHORED_OFFLINE", True),
        ("USER_APPROVED_FINITE_CAPTURE", False),
        ("USER_APPROVED_FINITE_CAPTURE", True),
    ],
)
def test_no_default_live_fallback_or_local_live_campaign(mode, live, tmp_path):
    p = plan()
    store = LocalCampaignLedger.create(tmp_path / "ledger", p)
    approval, sha = approval_file(tmp_path, p, mode)
    with pytest.raises(PermissionError):
        run_due(
            store,
            approval,
            expected_approval_sha256=sha,
            capture_root=tmp_path / "captures",
            allow_live=live,
        )
    assert store.inspect()["charged_requests"] == 0


def test_guard_failure_keeps_cycle_and_bytes_without_repeating_calls(tmp_path):
    p = plan()
    store = LocalCampaignLedger.create(tmp_path / "ledger", p)
    approval, sha = approval_file(tmp_path, p)
    calls = []

    def fail(request):
        calls.append(request)
        raise httpx.ConnectError("AUTHORED DNS failure")

    result = run_due(
        store,
        approval,
        expected_approval_sha256=sha,
        capture_root=tmp_path / "captures",
        transport=httpx.MockTransport(fail),
        clock=lambda: NOW,
    )
    assert result.status == "FAILED" and len(calls) == 4
    assert store.inspect()["charged_requests"] == 4
    assert len(list((tmp_path / "captures").glob("*/capture/transport/*/result.json"))) == 4


def test_fast_compression_failure_reports_decoder_prefix_even_if_client_discards_it(tmp_path):
    import gzip

    p = plan(max_decoded_response_bytes=100)
    store = LocalCampaignLedger.create(tmp_path / "ledger", p)
    approval, sha = approval_file(tmp_path, p)
    calls = []

    def bomb(request):
        calls.append(request)
        return httpx.Response(
            200,
            headers={"Content-Encoding": "gzip"},
            stream=httpx.ByteStream(gzip.compress(b"x" * 10_000)),
        )

    result = run_due(
        store,
        approval,
        expected_approval_sha256=sha,
        capture_root=tmp_path / "captures",
        transport=httpx.MockTransport(bomb),
        clock=lambda: NOW + timedelta(minutes=15),
    )
    assert result.status == "FAILED" and len(calls) == 3
    assert result.decoded_bytes == 300
    assert store.inspect()["charged_decoded_bytes"] == 300
    assert len(list((tmp_path / "captures").glob("*/capture/transport/*/transport.body"))) == 3


def test_interruption_retains_partial_cycle_without_automatic_repeat(tmp_path):
    p = plan()
    store = LocalCampaignLedger.create(tmp_path / "ledger", p)
    approval, sha = approval_file(tmp_path, p)
    calls = []

    def interrupted(request):
        calls.append(request)
        raise KeyboardInterrupt("AUTHORED stop")

    with pytest.raises(KeyboardInterrupt):
        run_due(
            store,
            approval,
            expected_approval_sha256=sha,
            capture_root=tmp_path / "captures",
            transport=httpx.MockTransport(interrupted),
            clock=lambda: NOW,
        )
    assert len(calls) == 1 and store.inspect()["charged_requests"] == 4
    assert store.inspect()["cycles"]["INTERRUPTED"] == 1
    assert (
        run_due(
            store,
            approval,
            expected_approval_sha256=sha,
            capture_root=tmp_path / "captures",
            transport=httpx.MockTransport(lambda _: pytest.fail("No repeat")),
            clock=lambda: NOW,
        )
        is None
    )


def test_external_approval_drift_before_start_cannot_spend_budget(tmp_path):
    p = plan()
    store = LocalCampaignLedger.create(tmp_path / "ledger", p)
    approval, sha = approval_file(tmp_path, p)
    approval.write_text("CHANGED")
    with pytest.raises(ValueError, match="approval pin"):
        run_due(
            store,
            approval,
            expected_approval_sha256=sha,
            capture_root=tmp_path / "captures",
            transport=httpx.MockTransport(lambda _: pytest.fail("No request")),
            clock=lambda: NOW,
        )
    assert store.inspect()["charged_requests"] == 0


def test_approval_copy_keeps_original_bytes_if_input_changes_during_dispatch(tmp_path):
    p = plan()
    store = LocalCampaignLedger.create(tmp_path / "ledger", p)
    approval, sha = approval_file(tmp_path, p)
    raw = approval.read_bytes()
    original = responder([])

    def respond(request):
        approval.write_text("CHANGED_AFTER_ADMISSION")
        return original(request)

    result = run_due(
        store,
        approval,
        expected_approval_sha256=sha,
        capture_root=tmp_path / "captures",
        transport=httpx.MockTransport(respond),
        clock=lambda: NOW,
    )
    assert result.status == "CAPTURED"
    copies = list((tmp_path / "captures").glob("*/approval.json"))
    assert len(copies) == 1 and copies[0].read_bytes() == raw


def test_authored_controller_demo_leaves_pending_work_without_analysis(tmp_path):
    from saferev.operations.campaign_demo import run_demo

    output = tmp_path / "demo"
    report = run_demo(output)
    assert report["simulated_root_requests"] == 7 and report["actual_source_requests"] == 0
    assert report["actual_model_calls"] == 0 and report["analysis"] == "NOT_RUN"
    assert report["missing_nws_cap_bodies"] == 2 and report["queued_unique_versions"] == 3
    public = json.loads((output / "public.json").read_text())
    assert len(public["records"]) == 3 and all(r["status"] == "PENDING" for r in public["records"])
    with sqlite3.connect(output / "operational.sqlite") as db:
        assert db.execute("SELECT count(*) FROM op_attempt").fetchone()[0] == 0
    with pytest.raises(FileExistsError):
        run_demo(output)


def test_operator_entry_cannot_connect_before_plan_approval_and_resources_pass(
    tmp_path, monkeypatch
):
    from saferev.operations.campaign_capture import run_approved_file
    from saferev.operations.campaign_demo import write_proposal
    from saferev.operations.campaign_store import PostgresCampaignLedger

    p = plan()
    root = tmp_path / "proposal"
    write_proposal(p, root)
    approval, sha = approval_file(tmp_path, p)

    def forbidden(*args, **kwargs):
        raise AssertionError("No database connection before complete actual admission")

    monkeypatch.setattr(PostgresCampaignLedger, "from_environment", forbidden)
    for live, plan_sha in [(False, campaign_sha(p)), (True, "f" * 64), (True, campaign_sha(p))]:
        with pytest.raises((PermissionError, ValueError)):
            run_approved_file(
                root / "plan.json",
                approval,
                expected_plan_sha256=plan_sha,
                expected_approval_sha256=sha,
                allow_live=live,
            )


def test_plan_proposal_creates_review_files_without_approval_or_schedule(tmp_path):
    from saferev.operations.campaign_demo import write_proposal

    p = plan()
    root = tmp_path / "proposal"
    report = write_proposal(p, root)
    assert report["status"] == "PROPOSED_NOT_APPROVED_OR_SCHEDULED"
    assert report["planned_root_requests"] == 292 and not report["approval_file_created"]
    assert hashlib.sha256((root / "plan.json").read_bytes()).hexdigest() == campaign_sha(p)
    assert len(json.loads((root / "windows.json").read_text())) == 96
    assert len(list(root.iterdir())) == 3
