"""Real v2 root/child composition with authored bytes and exact mock transports."""

import gzip
import hashlib
import sqlite3
from contextlib import contextmanager
from datetime import UTC, datetime, timedelta

import httpx
import pytest

from saferev.operations.campaign import CampaignApproval, campaign_sha, cycles, proposed_plan
from saferev.operations.campaign_capture import run_due
from saferev.operations.campaign_store import LocalCampaignLedger
from saferev.operations.child_campaign import (
    ChildApproval,
    ChildLedger,
    ChildPolicy,
    child_implementation,
    child_policy_sha,
)
from saferev.operations.child_capture import (
    RootPins,
    acquire_children,
    plan_for_root,
    read_child_acquisition,
)
from saferev.operations.collection_demo import authored_batch
from saferev.operations.root_context import bind_root_context
from saferev.operations.root_prepare import prepare_root_family

NOW = datetime(2026, 12, 4, 12, tzinfo=UTC)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


@pytest.fixture
def context(tmp_path):
    root_plan = proposed_plan(
        "AUTHORED-CHILD-COMPOSITION",
        NOW,
        hours=1,
        response_bytes=10_000,
        transport_total=130_000,
        decoded_total=130_000,
    )
    parent = LocalCampaignLedger.create(tmp_path / "ledger.sqlite", root_plan)
    original = CampaignApproval(campaign_sha256=campaign_sha(root_plan), mode="AUTHORED_OFFLINE")
    root_approval = tmp_path / "root-approval.json"
    root_approval.write_text(original.model_dump_json())
    root = tmp_path / "root"
    batches = {f.family: authored_batch(f.family, 1) for f in root_plan.feeds}

    def respond(request):
        family = next(
            f.family
            for f in root_plan.feeds
            if request.url == httpx.URL(f.endpoint, params=f.params)
        )
        return httpx.Response(200, content=batches[family].carrier)

    result = run_due(
        parent,
        root_approval,
        expected_approval_sha256=sha(root_approval.read_bytes()),
        capture_root=root,
        transport=httpx.MockTransport(respond),
        clock=lambda: NOW,
    )
    assert result.status == "CAPTURED"
    cycle = cycles(root_plan)[0]
    pins = RootPins(
        cycle_id=cycle.id,
        expected_campaign_sha256=campaign_sha(root_plan),
        expected_config_sha256=sha((root / cycle.id / "capture/config.json").read_bytes()),
        expected_carrier_sha256=sha(batches["NWS"].carrier),
    )
    policy = ChildPolicy(
        identifier="AUTHORED-CHILD",
        root_campaign_sha256=campaign_sha(root_plan),
        starts_at=NOW,
        ends_at=root_plan.ends_at,
        selection_limit=2,
        max_requests=4,
        max_transport_response_bytes=5000,
        max_decoded_response_bytes=5000,
        max_transport_total_bytes=20000,
        max_decoded_total_bytes=20000,
        implementation=child_implementation(),
    )
    ledger = ChildLedger.prepare(parent, policy)
    approval = tmp_path / "child-approval.json"
    approval.write_text(
        ChildApproval(
            mode="AUTHORED_OFFLINE", policy_sha256=child_policy_sha(policy)
        ).model_dump_json()
    )
    return ledger, root, pins, approval, tmp_path / "children", batches["NWS"].bodies[0].raw


def acquire(context, handler=None, **kwargs):
    ledger, root, pins, approval, destination, body = context
    values = dict(
        expected_approval_sha256=sha(approval.read_bytes()),
        destination=destination,
        transport=httpx.MockTransport(handler or (lambda _: httpx.Response(200, content=body))),
        clock=lambda: NOW,
    )
    values.update(kwargs)
    return acquire_children(ledger, root, pins, approval, **values)


def test_actual_guard_root_child_and_preparation_compose(context):
    result = acquire(context)
    assert result.receipt.status == "CAPTURED"
    assert result.batch.manifest.rows[0].status == "PREPARED"
    assert result.batch.manifest.rows[0].observation.material == "AUTHORED"
    assert result.receipt.model_calls == result.receipt.storage_requests == 0
    loaded = read_child_acquisition(result.directory, expected_receipt_sha256=result.receipt_sha256)
    assert loaded.batch.manifest == result.batch.manifest
    ledger, *_ = context
    assert (
        ledger.inspect_cycle(result.receipt.root.cycle_id)["receipt_sha256"]
        == result.receipt_sha256
    )


@pytest.mark.parametrize("family", ["NWS", "IPAWS", "GTFS", "WZDX"])
def test_terminal_root_prepares_each_family_with_bound_material(context, family):
    ledger, root, pins, *_ = context
    pins = pins.model_copy(
        update={
            "expected_carrier_sha256": sha(authored_batch(family, 1).carrier),
        }
    )
    batch = prepare_root_family(ledger.parent, root, pins, family)
    assert batch.manifest.material == "AUTHORED"
    assert batch.manifest.rows[0].status == ("CONTEXT_REQUIRED" if family == "NWS" else "PREPARED")


def test_preparation_requires_terminal_child_receipt_from_same_ledger(context):
    result = acquire(context)
    ledger, root, pins, *_ = context
    args = dict(
        limit=2,
        child_ledger=ledger,
        child_directory=result.directory,
        expected_child_receipt_sha256=result.receipt_sha256,
    )
    assert prepare_root_family(ledger.parent, root, pins, "NWS", **args) == result.batch
    with pytest.raises(ValueError, match="selection"):
        prepare_root_family(ledger.parent, root, pins, "NWS", **{**args, "limit": 20})
    with pytest.raises(ValueError, match="ledger receipt"):
        prepare_root_family(
            ledger.parent, root, pins, "NWS", **{**args, "expected_child_receipt_sha256": "0" * 64}
        )


def test_pipeline_has_all_four_families_two_versions_and_no_duplicate_model_jobs(tmp_path):
    from saferev.operations.pipeline_demo import run_pipeline_demo
    from saferev.operations.publication import read_snapshot

    destination = tmp_path / "pipeline"
    report = run_pipeline_demo(destination)
    assert report["prepared_versions"] == 8
    assert report["simulated_source_requests"] == 10
    assert report["records"] == report["applied"] == 8  # Both versions stay in public history.
    assert report["actual_model_calls"] == report["actual_source_requests"] == 0
    snapshot = read_snapshot(destination / "public.json")
    assert {row.family for row in snapshot.records} == {"NWS", "IPAWS", "GTFS", "WZDX"}
    with sqlite3.connect(destination / "operational.sqlite") as db:
        assert db.execute("SELECT count(*) FROM op_job").fetchone()[0] == 8
        assert db.execute("SELECT count(*) FROM op_attempt").fetchone()[0] == 16


def test_terminal_child_is_not_replayed_after_restart(context):
    result = acquire(context)
    assert acquire(context, handler=lambda _: pytest.fail("terminal replay")) is None
    ledger, root, pins, approval, dest, _ = context
    restarted = ChildLedger(
        LocalCampaignLedger(ledger.parent.path, ledger.parent.identifier), ledger.identifier
    )
    assert (
        acquire_children(
            restarted,
            root,
            pins,
            approval,
            expected_approval_sha256=sha(approval.read_bytes()),
            destination=dest,
            transport=httpx.MockTransport(lambda _: pytest.fail("restart replay")),
            clock=lambda: NOW,
        )
        is None
    )
    assert result.receipt.requests[0].transport_bytes > 0


@pytest.mark.parametrize(
    "update",
    [
        {"allow_live": True},
        {"transport": None},
        {"clock": lambda: NOW + timedelta(minutes=16)},
        {"expected_approval_sha256": "0" * 64},
    ],
)
def test_invalid_admission_does_not_dispatch(context, update):
    with pytest.raises((ValueError, PermissionError)):
        acquire(context, handler=lambda _: pytest.fail("unadmitted dispatch"), **update)
    ledger = context[0]
    with sqlite3.connect(ledger.parent.path) as db:
        assert db.execute("SELECT requests FROM op_child_policy").fetchone()[0] == 0


def test_local_ledger_cannot_activate_real_transport(context, monkeypatch):
    ledger, _, _, approval, _, _ = context
    approval.write_text(
        ChildApproval(
            mode="EXPLICIT_FINITE_CHILD_CAPTURE", policy_sha256=child_policy_sha(ledger.policy)
        ).model_dump_json()
    )
    monkeypatch.setattr(httpx, "HTTPTransport", lambda **_: pytest.fail("actual transport"))
    with pytest.raises(PermissionError):
        acquire(context, allow_live=True, transport=None, clock=None)


def test_http_failure_retains_bytes_and_never_refunds_or_retries(context):
    result = acquire(context, handler=lambda _: httpx.Response(503, content=b"unavailable"))
    assert result.receipt.status == "FAILED"
    assert (result.directory / "body-00/transport.body").read_bytes() == b"unavailable"
    assert result.batch.manifest.rows[0].status == "CONTEXT_REQUIRED"
    assert acquire(context, handler=lambda _: pytest.fail("failure replay")) is None
    with sqlite3.connect(context[0].parent.path) as db:
        assert db.execute("SELECT requests,transport,decoded FROM op_child_policy").fetchone() == (
            1,
            5000,
            5000,
        )


def test_gzip_uses_bounded_raw_decoder(context):
    body = context[-1]
    result = acquire(
        context,
        handler=lambda _: httpx.Response(
            200, headers={"content-encoding": "gzip"}, stream=httpx.ByteStream(gzip.compress(body))
        ),
    )
    assert result.receipt.status == "CAPTURED"
    assert result.receipt.requests[0].decoded_bytes == len(body)


def test_compression_bomb_retains_only_bounded_failed_prefix(context):
    result = acquire(
        context,
        handler=lambda _: httpx.Response(
            200,
            headers={"content-encoding": "gzip"},
            stream=httpx.ByteStream(gzip.compress(b"x" * 100000)),
        ),
    )
    assert result.receipt.status == "FAILED"
    assert result.receipt.requests[0].decoded_bytes == 5000
    assert (result.directory / "body-00/decoded.body").stat().st_size == 5000
    assert result.batch.manifest.rows[0].status == "CONTEXT_REQUIRED"


def test_wire_limit_keeps_prefix_without_a_successful_body(context):
    result = acquire(context, handler=lambda _: httpx.Response(200, content=b"x" * 6000))
    assert result.receipt.status == "FAILED"
    assert result.receipt.requests[0].transport_bytes == 5000
    assert (result.directory / "body-00/transport.body").stat().st_size == 5000


def test_admission_and_file_writes_consume_wall_window_before_any_dispatch(context, monkeypatch):
    import saferev.operations.child_capture as capture

    original_save, original_clock = capture._save, capture.time.monotonic
    offset = [0]

    def save(path, raw):
        result = original_save(path, raw)
        if path.name == "root.json":
            offset[0] = 200
        return result

    monkeypatch.setattr(capture, "_save", save)
    monkeypatch.setattr(capture.time, "monotonic", lambda: original_clock() + offset[0])
    with pytest.raises(httpx.ReadTimeout, match="admission exhausted"):
        acquire(context, handler=lambda _: pytest.fail("Expired admission dispatched"))
    assert context[0].inspect_cycle(context[2].cycle_id)["status"] == "INTERRUPTED"


@pytest.mark.parametrize(
    "name", ["root.json", "body-00/transport.body", "body-00/decoded.body", "plan.json"]
)
def test_raw_or_metadata_tampering_fails_exact_readback(context, name):
    result = acquire(context)
    (result.directory / name).write_bytes(b"changed")
    with pytest.raises(ValueError, match="artifact"):
        read_child_acquisition(result.directory, expected_receipt_sha256=result.receipt_sha256)


def test_extra_object_and_changed_receipt_are_rejected(context):
    result = acquire(context)
    (result.directory / "extra").write_bytes(b"changed")
    with pytest.raises(ValueError, match="inventory"):
        read_child_acquisition(result.directory, expected_receipt_sha256=result.receipt_sha256)
    with pytest.raises(ValueError, match="external pin"):
        read_child_acquisition(result.directory, expected_receipt_sha256="0" * 64)


def test_altered_parent_approval_blocks_child_before_reservation(context):
    ledger, root, pins, *_ = context
    (root / pins.cycle_id / "approval.json").write_text("{}")
    with pytest.raises(ValueError, match="parent approval"):
        acquire(context)
    assert ledger.inspect_cycle(pins.cycle_id) is None


def test_unknown_reservation_commit_is_charged_and_never_dispatched(context, monkeypatch):
    ledger = context[0]
    original = ledger.parent._db

    @contextmanager
    def lost_ack(*, write=False):
        with original(write=write) as db:
            yield db
        if write:
            raise ConnectionError("AUTHORED lost commit acknowledgment")

    monkeypatch.setattr(ledger.parent, "_db", lost_ack)
    with pytest.raises(ConnectionError):
        acquire(context, handler=lambda _: pytest.fail("unknown reservation dispatch"))
    monkeypatch.setattr(ledger.parent, "_db", original)
    assert ledger.inspect_cycle(context[2].cycle_id)["status"] == "RUNNING"
    with pytest.raises(RuntimeError, match="Unresolved"):
        acquire(context, handler=lambda _: pytest.fail("uncertain replay"))


def test_policy_mutation_and_unsafe_windows_are_revalidated(context):
    ledger = context[0]
    with pytest.raises(ValueError):
        ChildLedger.prepare(ledger.parent, ledger.policy.model_copy(update={"max_requests": True}))
    with pytest.raises(ValueError):
        ChildPolicy.model_validate(
            ledger.policy.model_dump() | {"ends_at": NOW + timedelta(days=8)}
        )
    root = bind_root_context(ledger.parent, context[1], **context[2].model_dump())
    plan = plan_for_root(ledger.policy, root)
    assert plan.scope == "PROPOSAL_ONLY_NO_DISPATCH" and len(plan.requests) == 1
