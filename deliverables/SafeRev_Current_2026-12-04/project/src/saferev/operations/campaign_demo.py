"""Reviewable campaign files and authored controller-to-queue demo; no live CLI."""

import hashlib
import json
from datetime import UTC, datetime, timedelta
from pathlib import Path

import httpx

from saferev.capture_binding import bind_capture
from saferev.operations.campaign import CampaignApproval, CampaignPlan, campaign_sha, cycles
from saferev.operations.campaign import proposed_plan as make_plan
from saferev.operations.campaign_capture import run_due
from saferev.operations.campaign_store import LocalCampaignLedger
from saferev.operations.collection import prepare_batch, write_bundle
from saferev.operations.collection_demo import authored_batch
from saferev.operations.contracts import Family
from saferev.operations.publication import write_snapshot
from saferev.operations.store import OperationalStore


def write_proposal(plan: CampaignPlan, destination: Path) -> dict[str, object]:
    plan = CampaignPlan.model_validate(plan)
    windows = cycles(plan)
    destination.mkdir(parents=True, exist_ok=False)
    body = plan.model_dump_json(indent=2).encode()
    calendar = json.dumps([window.model_dump(mode="json") for window in windows], indent=2).encode()
    for name, raw in (("plan.json", body), ("windows.json", calendar)):
        with (destination / name).open("xb") as handle:
            handle.write(raw)
    report: dict[str, object] = {
        "status": "PROPOSED_NOT_APPROVED_OR_SCHEDULED",
        "campaign_sha256": campaign_sha(plan),
        "windows_sha256": hashlib.sha256(calendar).hexdigest(),
        "cycles": len(windows),
        "planned_root_requests": sum(len(window.families) for window in windows),
        "worst_case_transport_bytes": sum(len(window.families) for window in windows)
        * plan.max_transport_response_bytes,
        "worst_case_decoded_bytes": sum(len(window.families) for window in windows)
        * plan.max_decoded_response_bytes,
        "actual_source_requests": 0,
        "actual_model_calls": 0,
        "approval_file_created": False,
    }
    with (destination / "summary.json").open("x") as handle:
        json.dump(report, handle, indent=2)
        handle.write("\n")
    return report


def run_demo(destination: Path) -> dict[str, object]:
    now = datetime(2026, 11, 23, 12, tzinfo=UTC)  # Fixed authored clock, never a live window.
    plan = make_plan(
        "AUTHORED-CONTROLLER-DEMO",
        now,
        hours=1,
        response_bytes=10_000,
        transport_total=130_000,
        decoded_total=130_000,
    )
    write_proposal(plan, destination)
    approval = CampaignApproval(campaign_sha256=campaign_sha(plan), mode="AUTHORED_OFFLINE")
    approval_path = destination / "authored-approval.json"
    raw = approval.model_dump_json(indent=2).encode()
    approval_path.write_bytes(raw)
    approval_sha = hashlib.sha256(raw).hexdigest()
    ledger = LocalCampaignLedger.create(destination / "campaign.sqlite", plan)
    queue = OperationalStore.create(destination / "operational.sqlite")
    calls: list[str] = []
    prepared = 0
    context_required = 0

    def respond(request: httpx.Request) -> httpx.Response:
        calls.append(str(request.url))
        feed = next(
            feed
            for feed in plan.feeds
            if request.url.copy_with(query=None) == httpx.URL(feed.endpoint)
        )
        return httpx.Response(200, content=authored_batch(feed.family, 1).carrier)

    for offset, cycle in enumerate(cycles(plan)[:2]):
        clock = now + timedelta(minutes=15 * offset)

        def authored_clock(at: datetime = clock) -> datetime:
            return at

        result = run_due(
            ledger,
            approval_path,
            expected_approval_sha256=approval_sha,
            capture_root=destination / "captures",
            transport=httpx.MockTransport(respond),
            clock=authored_clock,
        )
        if result is None or result.status != "CAPTURED":
            raise ValueError("Authored controller cycle failed")
        store = destination / "captures" / cycle.id / "capture"
        config_sha = hashlib.sha256((store / "config.json").read_bytes()).hexdigest()
        import sqlite3
        from contextlib import closing

        with closing(sqlite3.connect(store / "captures.sqlite")) as db:
            attempts = db.execute("SELECT id,stream FROM attempts ORDER BY rowid").fetchall()
        for identifier, stream in attempts:
            binding = bind_capture(store, identifier, expected_config_sha256=config_sha)
            if (
                not binding.capture_usable
                or binding.body is None
                or stream not in {"NWS", "IPAWS", "GTFS", "WZDX"}
            ):
                raise ValueError("Authored receipt failed exact raw binding")
            family: Family = stream
            batch = prepare_batch(family, binding.body, clock, authored=True)
            write_bundle(batch, destination / "bundles" / f"{offset}-{stream.lower()}")
            for row in batch.manifest.rows:
                if row.status == "PREPARED" and row.observation is not None:
                    queue.ingest(row.observation)
                    prepared += 1
                elif row.status == "CONTEXT_REQUIRED":
                    context_required += 1
    snapshot = queue.snapshot(now + timedelta(minutes=15))
    write_snapshot(snapshot, destination / "public.json")
    report: dict[str, object] = {
        "status": "AUTHORED_OFFLINE_CONTROLLER_TO_QUEUE",
        "simulated_root_requests": len(calls),
        "prepared_observations": prepared,
        "missing_nws_cap_bodies": context_required,
        "queued_unique_versions": len(snapshot.records),
        "analysis": "NOT_RUN",
        "actual_source_requests": 0,
        "actual_model_calls": 0,
        "ledger": ledger.inspect(),
        "public_projection": "public.json",
    }
    with (destination / "demo.json").open("x") as handle:
        json.dump(report, handle, indent=2)
        handle.write("\n")
    return report
