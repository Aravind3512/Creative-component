"""Complete authored root/child/preparation/revision walkthrough; zero live requests."""

import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path

import httpx

from saferev.operations.campaign import CampaignApproval, campaign_sha, cycles, proposed_plan
from saferev.operations.campaign_capture import run_due
from saferev.operations.campaign_demo import write_proposal
from saferev.operations.campaign_store import LocalCampaignLedger
from saferev.operations.child_campaign import (
    ChildApproval,
    ChildLedger,
    ChildPolicy,
    child_implementation,
    child_policy_sha,
)
from saferev.operations.child_capture import RootPins, acquire_children
from saferev.operations.collection import PreparedBatch, write_bundle
from saferev.operations.collection_demo import authored_batch
from saferev.operations.contracts import FAMILIES, Family
from saferev.operations.publication import write_snapshot
from saferev.operations.root_prepare import prepare_root_family
from saferev.operations.store import OperationalStore
from saferev.operations.worker import AuthoredControl, process_item


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run_pipeline_demo(destination: Path) -> dict[str, object]:
    """Exercise maintained controller/decoder/receipts/queue; never grants real admission.

    Two authored versions six hours apart exercise both archive windows. Intermediate
    expired windows are retained as MISSED, never replayed. Original fixtures carry
    their original authored source clocks; the demonstration clock is explicitly fixed.
    Hosted Storage and SQL are separate integration checks, not simulated deployment.
    """
    now = datetime(2026, 12, 4, 12, tzinfo=UTC)
    plan = proposed_plan(
        "AUTHORED-FINAL-PIPELINE",
        now,
        hours=7,
        response_bytes=10_000,
        transport_total=860_000,
        decoded_total=860_000,
    )
    write_proposal(plan, destination)
    parent = LocalCampaignLedger.create(destination / "campaign.sqlite", plan)
    approval = destination / "root-approval.json"
    approval.write_text(
        CampaignApproval(
            campaign_sha256=campaign_sha(plan),
            mode="AUTHORED_OFFLINE",
        ).model_dump_json()
    )
    policy = ChildPolicy(
        identifier="AUTHORED-FINAL-CHILD",
        root_campaign_sha256=campaign_sha(plan),
        starts_at=plan.starts_at,
        ends_at=plan.ends_at,
        selection_limit=20,
        max_requests=2,
        max_transport_response_bytes=5000,
        max_decoded_response_bytes=5000,
        max_transport_total_bytes=10_000,
        max_decoded_total_bytes=10_000,
        implementation=child_implementation(),
    )
    child = ChildLedger.prepare(parent, policy)
    child_approval = destination / "child-approval.json"
    child_approval.write_text(
        ChildApproval(
            policy_sha256=child_policy_sha(policy),
            mode="AUTHORED_OFFLINE",
        ).model_dump_json()
    )
    queue = OperationalStore.create(destination / "operational.sqlite")
    requests: list[str] = []
    manifest_hashes: dict[str, str] = {}
    for version, cycle in zip((1, 2), (cycles(plan)[0], cycles(plan)[24]), strict=True):
        batches = {family: authored_batch(family, version) for family in FAMILIES}

        def respond(
            request: httpx.Request, supplied: dict[Family, PreparedBatch] = batches
        ) -> httpx.Response:
            requests.append(str(request.url))
            for feed in plan.feeds:
                if request.url == httpx.URL(feed.endpoint, params=feed.params):
                    return httpx.Response(200, content=supplied[feed.family].carrier)
            for body in supplied["NWS"].bodies:
                if str(request.url) == body.url:
                    return httpx.Response(200, content=body.raw)
            raise ValueError("Unexpected authored URL")

        def clock(at: datetime = cycle.due_at) -> datetime:
            return at

        transport = httpx.MockTransport(respond)
        result = run_due(
            parent,
            approval,
            expected_approval_sha256=_sha(approval),
            capture_root=destination / "captures",
            transport=transport,
            clock=clock,
        )
        if result is None or result.status != "CAPTURED":
            raise ValueError("Authored root cycle failed")
        config_sha = _sha(destination / "captures" / cycle.id / "capture/config.json")
        nws_pins = RootPins(
            cycle_id=cycle.id,
            expected_campaign_sha256=campaign_sha(plan),
            expected_config_sha256=config_sha,
            expected_carrier_sha256=hashlib.sha256(batches["NWS"].carrier).hexdigest(),
        )
        acquired = acquire_children(
            child,
            destination / "captures",
            nws_pins,
            child_approval,
            expected_approval_sha256=_sha(child_approval),
            destination=destination / "children",
            transport=transport,
            clock=clock,
        )
        if acquired is None or acquired.receipt.status != "CAPTURED":
            raise ValueError("Authored child cycle failed")
        for family in FAMILIES:
            pins = nws_pins.model_copy(
                update={
                    "expected_carrier_sha256": hashlib.sha256(batches[family].carrier).hexdigest(),
                }
            )
            batch = prepare_root_family(
                parent,
                destination / "captures",
                pins,
                family,
                child_ledger=child if family == "NWS" else None,
                child_directory=acquired.directory if family == "NWS" else None,
                expected_child_receipt_sha256=acquired.receipt_sha256 if family == "NWS" else None,
            )
            manifest = write_bundle(batch, destination / "bundles" / f"{version}-{family}")
            manifest_hashes[f"{version}-{family}"] = _sha(manifest)
            for row in batch.manifest.rows:
                if row.status != "PREPARED" or row.observation is None:
                    raise ValueError("Authored source failed preparation")
                queue.ingest(row.observation)
                queue.ingest(row.observation)  # Exact duplicate must not create another model job.
        while item := queue.claim(datetime.now(UTC)):
            process_item(queue, item, AuthoredControl(), allow_apply=True)
    snapshot = queue.snapshot(cycles(plan)[24].due_at)
    write_snapshot(snapshot, destination / "public.json")
    report: dict[str, object] = {
        "status": "AUTHORED_OFFLINE_COMPLETE_PIPELINE",
        "simulated_source_requests": len(requests),
        "actual_source_requests": 0,
        "actual_model_calls": 0,
        "hosted_storage_requests": 0,
        "prepared_versions": len(manifest_hashes),
        "manifest_sha256": manifest_hashes,
        "records": len(snapshot.records),
        "applied": sum(row.status == "APPLIED" for row in snapshot.records),
        "families": list(FAMILIES),
        "ledger": parent.inspect(),
        "projection": "public.json",
        "semantic_accuracy": "NOT_MEASURED",
    }
    with (destination / "demo.json").open("x") as handle:
        json.dump(report, handle, indent=2)
        handle.write("\n")
    return report
