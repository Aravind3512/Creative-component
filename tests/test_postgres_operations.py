"""Optional actual PostgreSQL-WASM contract checks, no network/cluster/cloud access."""

import base64
import json
import os
import shutil
import subprocess
from datetime import UTC, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace
from uuid import uuid4

import pytest

from saferev.operations.contracts import FAMILIES, FIELDS
from saferev.operations.demo import authored_source
from saferev.operations.domain import expected_partition, verify_raw_observation
from saferev.operations.intake import IntakeLease, binding_digest
from saferev.operations.postgres import PostgresStore
from saferev.operations.vault import BlobRef
from saferev.operations.worker import AuthoredControl, process_item

ROOT = Path(__file__).parents[1]


class BridgeError(RuntimeError):
    def __init__(self, value):
        super().__init__(value["error"])
        self.code = value.get("code")


class BridgeCursor:
    def __init__(self, value):
        self.description = [SimpleNamespace(name=x) for x in value["columns"]] or None
        self.rowcount = value["rowcount"]
        self.rows = [
            [
                base64.b64decode(v["__bytea_b64"])
                if isinstance(v, dict) and "__bytea_b64" in v
                else v
                for v in row
            ]
            for row in value["rows"]
        ]

    def fetchall(self):
        return self.rows

    def close(self):
        pass


class BridgeConnection:
    def __init__(self, bridge):
        self.bridge = bridge

    def execute(self, query, parameters=()):
        return self.bridge.execute(query, parameters)

    def close(self):
        pass


class Bridge:
    def __init__(self):
        self.process = subprocess.Popen(
            ["node", str(ROOT / "tests/operational_postgres_bridge.mjs")],
            cwd=ROOT,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1,
        )
        line = self.process.stdout.readline()
        assert line and json.loads(line) == {"ready": True}, self.process.stderr.read()
        self.fail_query = None
        self.fail_after_commit = False

    def execute(self, query, parameters=()):
        if self.fail_query and self.fail_query in query:
            self.fail_query = None
            raise RuntimeError("AUTHORED injected transaction failure")
        encoded = [
            {"__bytea_b64": base64.b64encode(p).decode()} if isinstance(p, bytes) else p
            for p in parameters
        ]
        self.process.stdin.write(json.dumps({"query": query, "parameters": encoded}) + "\n")
        self.process.stdin.flush()
        value = json.loads(self.process.stdout.readline())
        if "error" in value:
            raise BridgeError(value)
        if query == "COMMIT" and self.fail_after_commit:
            self.fail_after_commit = False
            raise ConnectionError("AUTHORED lost commit acknowledgment")
        return BridgeCursor(value)

    def close(self):
        self.process.stdin.write('{"stop":true}\n')
        self.process.stdin.flush()
        self.process.stdin.close()
        try:
            self.process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            self.process.terminate()
            self.process.wait(timeout=5)
            raise
        assert self.process.returncode == 0, self.process.stderr.read()


@pytest.fixture(scope="module")
def bridge():
    prefix = os.environ.get("SAFEREV_PGLITE_PREFIX", "")
    if not prefix or not shutil.which("node"):
        pytest.skip("Set SAFEREV_PGLITE_PREFIX for disposable PostgreSQL integration")
    instance = Bridge()
    yield instance
    instance.close()


@pytest.fixture
def pg(bridge):
    bridge.fail_query = None
    bridge.execute("RESET ROLE")
    bridge.execute(
        "TRUNCATE saferev_ops.op_intake_receipt,saferev_ops.op_attempt,saferev_ops.op_job,"
        "saferev_ops.op_catalog,saferev_ops.op_seen,saferev_ops.op_identity,"
        "saferev_ops.op_child_cycle,saferev_ops.op_child_policy,"
        "saferev_ops.op_collection_cycle,saferev_ops.op_collection_campaign,"
        "saferev_ops.intake_v1,storage.objects RESTART IDENTITY CASCADE"
    )
    return PostgresStore(lambda: BridgeConnection(bridge))


def scalar(bridge, query, parameters=()):
    return bridge.execute(query, parameters).rows[0][0]


def leased_intake(bridge, family="WZDX", version=1, source=None):
    observation, raw = source if source is not None else authored_source(family, version)
    blob = BlobRef(sha256=observation.raw_sha256, size=len(raw))
    binding = binding_digest(observation, blob)
    bridge.execute(
        "INSERT INTO storage.objects VALUES (%s,%s,%s::jsonb)",
        (
            blob.bucket,
            "sha256/" + blob.sha256[:2] + "/" + blob.sha256,
            json.dumps({"size": len(raw)}),
        ),
    )
    receipt = scalar(
        bridge,
        "SELECT public.saferev_enqueue_intake_v1(%s::jsonb,%s::jsonb,%s)",
        (observation.model_dump_json(), blob.model_dump_json(), binding),
    )
    claimed = scalar(bridge, "SELECT public.saferev_claim_intake_v1(1)")[0]
    assert claimed["id"] == receipt["id"]
    return IntakeLease.model_validate(claimed), raw


@pytest.mark.parametrize("family", FAMILIES)
def test_postgres_two_stage_guarded_revision_and_binary_retention(pg, bridge, family):
    for version in (1, 2):
        observation, _ = authored_source(family, version)
        pg.ingest(observation)
        item = pg.claim(datetime.now(UTC))
        process_item(pg, item, AuthoredControl(), allow_apply=True)
    result = pg.snapshot(datetime.now(UTC)).records[0]
    assert result.status == "APPLIED" and len(result.changed) == 1
    assert len(result.preserved) == len(FIELDS[family]) - 1 and not result.deferred
    assert scalar(bridge, "SELECT count(*)::int FROM saferev_ops.op_attempt") == 4
    assert scalar(bridge, "SELECT bool_and(octet_length(raw)>0) FROM saferev_ops.op_attempt")
    assert pg.claim(datetime.now(UTC)) is None


@pytest.mark.parametrize("family", FAMILIES)
def test_atomic_intake_transfer_exact_raw_and_idempotent_receipt(pg, bridge, family):
    lease, raw = leased_intake(bridge, family)
    receipt = pg.ingest_intake(lease, raw)
    assert receipt.job_id is not None
    assert scalar(bridge, "SELECT status FROM saferev_ops.intake_v1") == "TRANSFERRED"
    assert scalar(bridge, "SELECT public.saferev_claim_intake_v1(20)") == []
    assert pg.ingest_intake(lease, raw) == receipt
    assert scalar(bridge, "SELECT count(*)::int FROM saferev_ops.op_job") == 1
    process_item(pg, pg.claim(datetime.now(UTC)), AuthoredControl(), allow_apply=True)
    assert pg.snapshot(datetime.now(UTC)).records[0].status == "APPLIED"


def test_intake_failure_rolls_back_observation_job_and_receipt_together(pg, bridge):
    lease, raw = leased_intake(bridge)
    bridge.fail_query = "UPDATE intake_v1 SET status='TRANSFERRED'"
    with pytest.raises(RuntimeError, match="injected"):
        pg.ingest_intake(lease, raw)
    assert scalar(bridge, "SELECT count(*)::int FROM saferev_ops.op_job") == 0
    assert scalar(bridge, "SELECT count(*)::int FROM saferev_ops.op_seen") == 0
    assert scalar(bridge, "SELECT count(*)::int FROM saferev_ops.op_intake_receipt") == 0
    assert scalar(bridge, "SELECT status FROM saferev_ops.intake_v1") == "LEASED"
    assert pg.ingest_intake(lease, raw).job_id is not None


def test_forged_normalization_and_wrong_raw_cannot_transfer(pg, bridge):
    lease, raw = leased_intake(bridge)
    forged = lease.observation.model_copy(update={"headline": "UNBOUND headline"})
    forged = lease.model_copy(
        update={"observation": forged, "binding_sha256": binding_digest(forged, lease.blob)}
    )
    for candidate, body in [(lease, raw + b"wrong"), (forged, raw)]:
        with pytest.raises(ValueError):
            pg.ingest_intake(candidate, body)
    assert scalar(bridge, "SELECT count(*)::int FROM saferev_ops.op_job") == 0
    assert scalar(bridge, "SELECT status FROM saferev_ops.intake_v1") == "LEASED"


def test_stale_and_expired_intake_leases_cannot_transfer(pg, bridge):
    lease, raw = leased_intake(bridge)
    with pytest.raises(ValueError, match="lease"):
        pg.ingest_intake(lease.model_copy(update={"lease": uuid4()}), raw)
    bridge.execute("UPDATE saferev_ops.intake_v1 SET expires_at=now()-interval '1 minute'")
    with pytest.raises(ValueError, match="lease"):
        pg.ingest_intake(lease, raw)
    assert scalar(bridge, "SELECT count(*)::int FROM saferev_ops.op_seen") == 0


def test_finalization_failure_cannot_partially_update_catalog(pg, bridge):
    pg.ingest(authored_source("GTFS", 1)[0])
    item = pg.claim(datetime.now(UTC))
    bridge.fail_query = "result=%s,analyzed_at=%s"
    with pytest.raises(RuntimeError, match="injected"):
        process_item(pg, item, AuthoredControl(), allow_apply=True)
    assert scalar(bridge, "SELECT count(*)::int FROM saferev_ops.op_catalog") == 0
    assert scalar(bridge, "SELECT status FROM saferev_ops.op_job") == "FAILED"
    assert (
        scalar(bridge, "SELECT count(*)::int FROM saferev_ops.op_attempt WHERE status='VALIDATED'")
        == 2
    )


def test_server_clock_prevents_caller_from_expiring_running_job(pg, bridge):
    pg.ingest(authored_source("GTFS", 1)[0])
    first = pg.claim(datetime.now(UTC))
    assert pg.claim(datetime.now(UTC) + timedelta(days=1000)) is None
    process_item(pg, first, AuthoredControl(), allow_apply=True)


def test_successful_annotation_resumes_without_repeating_it(pg, bridge):
    pg.ingest(authored_source("GTFS", 1)[0])
    item = pg.claim(datetime.now(UTC))
    annotation = expected_partition(item)
    request = {
        "stage": "annotation",
        "payload": {"item": {**item.model_dump(mode="json"), "lease": "HOST_ONLY"}},
        "configuration": AuthoredControl().configuration(),
    }
    pg.reserve(item, "annotation", request)
    pg.append_raw(item, "annotation", annotation.model_dump_json().encode())
    pg.finish_stage(item, "annotation", annotation.model_dump(mode="json"), complete=True)
    bridge.execute("UPDATE saferev_ops.op_job SET expires='2000-01-01T00:00:00+00:00'")
    recovered = pg.claim(datetime.now(UTC))

    class NoRepeat(AuthoredControl):
        def generate(self, stage, payload, sink):
            assert stage == "verification"
            return super().generate(stage, payload, sink)

    process_item(pg, recovered, NoRepeat(), allow_apply=True)
    assert scalar(bridge, "SELECT count(*)::int FROM saferev_ops.op_attempt") == 2


def test_uncertain_completion_blocks_other_dispatch(pg, bridge):
    class Interrupted(AuthoredControl):
        def generate(self, stage, payload, sink):
            sink(b"PARTIAL\x00\xff")
            raise TimeoutError("AUTHORED interruption")

    pg.ingest(authored_source("GTFS", 1)[0])
    item = pg.claim(datetime.now(UTC))
    with pytest.raises(TimeoutError):
        process_item(pg, item, Interrupted(), allow_apply=True)
    pg.ingest(authored_source("WZDX", 1)[0])
    with pytest.raises(RuntimeError, match="Unresolved"):
        pg.claim(datetime.now(UTC))
    assert scalar(bridge, "SELECT raw FROM saferev_ops.op_attempt") == b"PARTIAL\x00\xff"


def test_expired_execution_lease_rejects_stage_reservation(pg, bridge):
    pg.ingest(authored_source("GTFS", 1)[0])
    item = pg.claim(datetime.now(UTC))
    bridge.execute("UPDATE saferev_ops.op_job SET expires='2000-01-01T00:00:00+00:00'")
    with pytest.raises(ValueError, match="expired"):
        pg.reserve(item, "annotation", {})


@pytest.mark.parametrize("role", ["anon", "authenticated"])
def test_private_execution_rows_and_functions_deny_public_roles(pg, bridge, role):
    bridge.execute("SET ROLE " + role)
    try:
        for query in [
            "SELECT * FROM saferev_ops.op_job",
            "SELECT saferev_ops.op_source_clock('2026-11-22T00:00:00Z')",
        ]:
            with pytest.raises(BridgeError) as failure:
                bridge.execute(query)
            assert failure.value.code == "42501"
    finally:
        bridge.execute("RESET ROLE")


def test_captured_direct_ingest_requires_bound_transfer(pg):
    observation, _ = authored_source("GTFS", 1)
    with pytest.raises(PermissionError):
        pg.ingest(observation.model_copy(update={"material": "OPERATIONAL_CAPTURE"}))


@pytest.mark.parametrize("family", FAMILIES)
def test_raw_revalidation_preserves_authored_source_contract(family):
    observation, raw = authored_source(family, 1)
    assert verify_raw_observation(observation, raw) == observation
    with pytest.raises(ValueError):
        verify_raw_observation(observation.model_copy(update={"fields": {}}), raw)


def test_service_role_can_use_reviewed_private_schema_without_owner_privileges(pg, bridge):
    bridge.execute("SET ROLE service_role")
    try:
        store = PostgresStore(lambda: BridgeConnection(bridge))
        store.ingest(authored_source("WZDX", 1)[0])
        process_item(store, store.claim(datetime.now(UTC)), AuthoredControl(), allow_apply=True)
        assert store.snapshot(datetime.now(UTC)).records[0].status == "APPLIED"
    finally:
        bridge.execute("RESET ROLE")


@pytest.mark.parametrize("clock_step", [timedelta(minutes=20), timedelta(microseconds=100)])
def test_postgres_source_order_is_not_reset_by_late_arrivals(pg, clock_step):
    latest = authored_source("WZDX", 2)[0]
    latest = latest.model_copy(
        update={"source_time": latest.source_time + timedelta(microseconds=300)}
    )
    pg.ingest(latest)
    process_item(pg, pg.claim(datetime.now(UTC)), AuthoredControl(), allow_apply=True)
    for delta, status in [(2 * clock_step, "planned"), (clock_step, "closed")]:
        old = latest.model_copy(
            update={
                "source_time": latest.source_time - delta,
                "collected_at": latest.collected_at + timedelta(hours=2),
                "fields": {**latest.fields, "event_status": status},
            }
        )
        pg.ingest(old)
        item = pg.claim(datetime.now(UTC))
        assert "Out-of-order source clock" in item.blockers
        process_item(pg, item, AuthoredControl(), allow_apply=True)
        record = pg.snapshot(datetime.now(UTC)).records[0]
        assert record.status == "DEFERRED" and record.recorded == latest.fields


def test_postgres_stale_catalog_cannot_commit_validated_stages(pg, bridge):
    pg.ingest(authored_source("GTFS", 1)[0])
    item = pg.claim(datetime.now(UTC))

    class ConcurrentEdit(AuthoredControl):
        def generate(self, stage, payload, sink):
            result = super().generate(stage, payload, sink)
            if stage == "verification":
                bridge.execute(
                    "INSERT INTO saferev_ops.op_catalog VALUES (%s,%s,%s,%s)",
                    (item.entity_key, '{"cause":"CONCURRENT"}', "{}", "b" * 64),
                )
            return result

    with pytest.raises(ValueError, match="Stale expected"):
        process_item(pg, item, ConcurrentEdit(), allow_apply=True)
    assert scalar(bridge, "SELECT fields FROM saferev_ops.op_catalog") == '{"cause":"CONCURRENT"}'


def test_changed_catalog_scope_cannot_commit_against_old_claimed_scope(pg, bridge):
    first = authored_source("WZDX", 1)[0]
    pg.ingest(first)
    process_item(pg, pg.claim(datetime.now(UTC)), AuthoredControl(), allow_apply=True)
    pg.ingest(authored_source("WZDX", 2)[0])
    item = pg.claim(datetime.now(UTC))

    class ConcurrentScope(AuthoredControl):
        def generate(self, stage, payload, sink):
            result = super().generate(stage, payload, sink)
            if stage == "verification":
                bridge.execute(
                    "UPDATE saferev_ops.op_catalog SET scope=%s WHERE entity=%s",
                    ('{"road_names":"CONCURRENT_SCOPE"}', item.entity_key),
                )
            return result

    with pytest.raises(ValueError, match="scope"):
        process_item(pg, item, ConcurrentScope(), allow_apply=True)
    assert json.loads(scalar(bridge, "SELECT fields FROM saferev_ops.op_catalog")) == first.fields


def test_lost_transfer_commit_ack_replays_retained_receipt_without_new_job(pg, bridge):
    lease, raw = leased_intake(bridge)
    bridge.fail_after_commit = True
    with pytest.raises(ConnectionError, match="lost commit"):
        pg.ingest_intake(lease, raw)
    receipt = pg.ingest_intake(lease, raw)
    assert receipt.intake_id == lease.id and receipt.job_id is not None
    assert scalar(bridge, "SELECT count(*)::int FROM saferev_ops.op_job") == 1
    assert scalar(bridge, "SELECT count(*)::int FROM saferev_ops.op_intake_receipt") == 1
    assert scalar(bridge, "SELECT status FROM saferev_ops.intake_v1") == "TRANSFERRED"


def test_clock_only_source_transfer_is_retained_without_new_model_job(pg, bridge):
    from google.transit import gtfs_realtime_pb2

    from saferev.operations.domain import project_message
    from saferev.transit import parse_transit

    lease, raw = leased_intake(bridge, "GTFS")
    pg.ingest_intake(lease, raw)
    process_item(pg, pg.claim(datetime.now(UTC)), AuthoredControl(), allow_apply=True)
    feed = gtfs_realtime_pb2.FeedMessage()
    feed.ParseFromString(raw)
    feed.header.timestamp += 300
    updated_raw = feed.SerializeToString()
    message = parse_transit(updated_raw, Path("AUTHORED_RAW"), lease.observation.source_url, 10)[0][
        0
    ]
    observation = project_message(
        message, updated_raw, lease.observation.collected_at + timedelta(minutes=5), authored=True
    )
    second, updated_raw = leased_intake(bridge, source=(observation, updated_raw))
    receipt = pg.ingest_intake(second, updated_raw)
    assert receipt.job_id is None and pg.claim(datetime.now(UTC)) is None
    assert scalar(bridge, "SELECT count(*)::int FROM saferev_ops.op_seen") == 2
    assert scalar(bridge, "SELECT count(*)::int FROM saferev_ops.op_attempt") == 2


def test_captured_material_transfer_never_admits_authored_inference(pg, bridge):
    observation, raw = authored_source("GTFS", 1)
    # Authored bytes exercise the OPERATIONAL_CAPTURE type boundary only; no real data.
    observation = observation.model_copy(update={"material": "OPERATIONAL_CAPTURE"})
    lease, raw = leased_intake(bridge, source=(observation, raw))
    pg.ingest_intake(lease, raw)
    item = pg.claim(datetime.now(UTC))
    with pytest.raises(PermissionError, match="qualified"):
        process_item(pg, item, AuthoredControl(), allow_apply=True)
    assert scalar(bridge, "SELECT count(*)::int FROM saferev_ops.op_attempt") == 0


@pytest.mark.parametrize("family", FAMILIES)
@pytest.mark.parametrize("mode", ["selected_source", "collected_batch"])
def test_private_handoff_to_public_projection_across_two_versions(
    pg, bridge, family, mode, tmp_path
):
    import httpx

    from saferev.operations.collection_demo import authored_batch
    from saferev.operations.handoff import retain_prepared_batch, retain_source, transfer_source
    from saferev.operations.intake import HostedIntake
    from saferev.operations.publication import read_snapshot, write_snapshot

    url = "https://abcdefghijklmnopqrst.supabase.co"
    key = "sb_secret_AUTHORED_TEST"
    blobs, calls = {}, []

    def handler(request):
        calls.append((request.method, request.url.path))
        assert request.url.host == "abcdefghijklmnopqrst.supabase.co"
        if request.url.path.startswith("/storage/v1/object/"):
            name = request.url.path.removeprefix("/storage/v1/object/saferev-raw-v1/")
            if request.method == "POST":
                assert name not in blobs and request.headers["x-upsert"] == "false"
                blobs[name] = request.content
                bridge.execute(
                    "INSERT INTO storage.objects VALUES (%s,%s,%s::jsonb)",
                    ("saferev-raw-v1", name, json.dumps({"size": len(request.content)})),
                )
                return httpx.Response(200, json={})
            assert request.method == "GET"
            return (
                httpx.Response(200, content=blobs[name]) if name in blobs else httpx.Response(404)
            )
        assert request.method == "POST"
        payload = json.loads(request.content)
        if request.url.path.endswith("saferev_enqueue_intake_v1"):
            value = scalar(
                bridge,
                "SELECT public.saferev_enqueue_intake_v1(%s::jsonb,%s::jsonb,%s)",
                (
                    json.dumps(payload["p_observation"]),
                    json.dumps(payload["p_blob"]),
                    payload["p_binding"],
                ),
            )
        else:
            assert request.url.path.endswith("saferev_claim_intake_v1")
            value = scalar(
                bridge, "SELECT public.saferev_claim_intake_v1(%s)", (payload["p_limit"],)
            )
        return httpx.Response(200, json=value)

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        intake = HostedIntake(url, key, client=client)
        for version in (1, 2):
            if mode == "selected_source":
                observation, raw = authored_source(family, version)
                retained = retain_source(observation, raw, url, key, client=client).intake
                repeated = retain_source(observation, raw, url, key, client=client).intake
            else:
                batch = authored_batch(family, version)
                result = retain_prepared_batch(
                    batch, url, key, journal=tmp_path / f"transfer-{version}", client=client
                )
                repeated_result = retain_prepared_batch(
                    batch, url, key, journal=tmp_path / f"repeat-{version}", client=client
                )
                retained, repeated = result.intakes[0].receipt, repeated_result.intakes[0].receipt
            assert repeated.duplicate and repeated.id == retained.id
            claimed = intake.claim(limit=1)[0]
            receipt = transfer_source(claimed, pg, url, key, client=client)
            assert receipt.intake_id == retained.id
            process_item(pg, pg.claim(datetime.now(UTC)), AuthoredControl(), allow_apply=True)
        assert intake.claim(limit=1) == []
    assert sum(method == "POST" and path.startswith("/storage/") for method, path in calls) == len(
        blobs
    )
    assert scalar(bridge, "SELECT count(*)::int FROM saferev_ops.op_attempt") == 4
    assert scalar(bridge, "SELECT count(*)::int FROM saferev_ops.op_intake_receipt") == 2
    snapshot = pg.snapshot(datetime.now(UTC))
    output = tmp_path / "public.json"
    write_snapshot(snapshot, output)
    public = read_snapshot(output)
    assert public == snapshot
    assert public.records[0].status == "APPLIED" and len(public.records[0].changed) == 1
    for forbidden in [key, "server_complete", "lease", "sb_secret_", "raw_sha256"]:
        assert forbidden not in output.read_text()


def test_postgres_campaign_atomic_reservation_server_clock_and_no_restart_reset(pg, bridge):
    from saferev.operations.campaign import proposed_plan
    from saferev.operations.campaign_store import PostgresCampaignLedger

    current = datetime.fromisoformat(scalar(bridge, "SELECT clock_timestamp()::text"))
    aligned = current.replace(minute=current.minute // 15 * 15, second=0, microsecond=0)
    url = "https://abcdefghijklmnopqrst.supabase.co"
    plan = proposed_plan(
        "AUTHORED-SQL-CAMPAIGN",
        aligned,
        hours=1,
        response_bytes=1000,
        transport_total=20_000,
        decoded_total=20_000,
        project_url=url,
    )
    ledger = PostgresCampaignLedger.prepare(pg, plan, url)
    bridge.fail_query = "SET status='RUNNING',lease="
    with pytest.raises(RuntimeError, match="injected"):
        ledger.claim(current, approval_sha256="a" * 64)
    assert ledger.inspect()["charged_requests"] == 0
    assert ledger.inspect()["cycles"] == {"PENDING": 4}
    item = ledger.claim(current + timedelta(days=2000), approval_sha256="a" * 64)
    assert item.cycle.index == 0  # Server time ignores the caller's future clock.
    reopened = PostgresCampaignLedger.prepare(pg, plan, url)
    assert reopened.claim(current, approval_sha256="a" * 64) is None
    assert reopened.inspect()["charged_requests"] == 4
    with pytest.raises(ValueError, match="different plan"):
        PostgresCampaignLedger.prepare(pg, plan.model_copy(update={"max_requests": 4}), url)
    assert ledger.inspect()["charged_requests"] == 4


@pytest.mark.parametrize("role", ["anon", "authenticated"])
def test_collection_campaign_private_tables_deny_public_roles(pg, bridge, role):
    bridge.execute("SET ROLE " + role)
    try:
        with pytest.raises(BridgeError) as error:
            bridge.execute("SELECT * FROM saferev_ops.op_collection_campaign")
        assert error.value.code == "42501"
    finally:
        bridge.execute("RESET ROLE")


def test_campaign_lost_reservation_commit_ack_never_repeats_or_refunds(pg, bridge):
    from saferev.operations.campaign import proposed_plan
    from saferev.operations.campaign_store import PostgresCampaignLedger

    current = datetime.fromisoformat(scalar(bridge, "SELECT clock_timestamp()::text"))
    aligned = current.replace(minute=current.minute // 15 * 15, second=0, microsecond=0)
    url = "https://abcdefghijklmnopqrst.supabase.co"
    plan = proposed_plan(
        "AUTHORED-UNKNOWN-COMMIT",
        aligned,
        hours=1,
        response_bytes=1000,
        transport_total=20_000,
        decoded_total=20_000,
        project_url=url,
    )
    ledger = PostgresCampaignLedger.prepare(pg, plan, url)
    bridge.fail_after_commit = True
    with pytest.raises(ConnectionError, match="lost commit"):
        ledger.claim(current, approval_sha256="a" * 64)
    assert ledger.inspect()["charged_requests"] == 4
    assert ledger.inspect()["cycles"]["RUNNING"] == 1
    assert ledger.claim(current, approval_sha256="a" * 64) is None


def test_existing_service_role_can_reserve_private_campaign_without_owner(pg, bridge):
    from saferev.operations.campaign import proposed_plan
    from saferev.operations.campaign_store import PostgresCampaignLedger

    current = datetime.fromisoformat(scalar(bridge, "SELECT clock_timestamp()::text"))
    aligned = current.replace(minute=current.minute // 15 * 15, second=0, microsecond=0)
    url = "https://abcdefghijklmnopqrst.supabase.co"
    plan = proposed_plan(
        "AUTHORED-SERVICE-ROLE",
        aligned,
        hours=1,
        response_bytes=1000,
        transport_total=20_000,
        decoded_total=20_000,
        project_url=url,
    )
    bridge.execute("SET ROLE service_role")
    try:
        ledger = PostgresCampaignLedger.prepare(pg, plan, url)
        assert ledger.claim(current, approval_sha256="a" * 64) is not None
        assert ledger.inspect()["charged_requests"] == 4
    finally:
        bridge.execute("RESET ROLE")


@pytest.fixture
def child_pg(pg, bridge):
    from saferev.operations.campaign import campaign_sha, proposed_plan
    from saferev.operations.campaign_store import CycleCompletion, PostgresCampaignLedger
    from saferev.operations.child_campaign import ChildLedger, ChildPolicy, child_implementation
    from saferev.operations.child_plan import propose_children
    from saferev.operations.collection_demo import authored_batch

    now = datetime.fromisoformat(scalar(bridge, "SELECT clock_timestamp()::text"))
    aligned = now.replace(minute=now.minute // 15 * 15, second=0, microsecond=0)
    url = "https://abcdefghijklmnopqrst.supabase.co"
    plan = proposed_plan(
        "AUTHORED-CHILD-SQL",
        aligned,
        hours=1,
        response_bytes=5000,
        transport_total=65000,
        decoded_total=65000,
        project_url=url,
    )
    parent = PostgresCampaignLedger.prepare(pg, plan, url)
    item = parent.claim(now, approval_sha256="a" * 64)
    parent.finish(
        item,
        CycleCompletion(
            status="CAPTURED",
            dispatch_attempts=4,
            transport_bytes=100,
            decoded_bytes=100,
            proof_sha256="b" * 64,
        ),
        now,
    )
    policy = ChildPolicy(
        identifier="AUTHORED-CHILD-SQL",
        root_campaign_sha256=campaign_sha(plan),
        starts_at=aligned,
        ends_at=plan.ends_at,
        selection_limit=20,
        max_requests=1,
        max_transport_response_bytes=5000,
        max_decoded_response_bytes=5000,
        max_transport_total_bytes=5000,
        max_decoded_total_bytes=5000,
        project_url=url,
        implementation=child_implementation(),
    )
    child = ChildLedger.prepare(parent, policy)
    raw = authored_batch("NWS", 1).carrier
    import hashlib

    selection = propose_children(
        raw,
        expected_parent_sha256=hashlib.sha256(raw).hexdigest(),
        cycle_id=item.cycle.id,
        starts_at=aligned,
        ends_at=item.cycle.ends_at,
        selection_limit=20,
        max_requests=1,
        max_response_bytes=5000,
        max_total_bytes=5000,
    )
    return child, selection, now


def test_postgres_child_reservation_atomic_server_clock_restart_and_lease(child_pg, bridge):
    from saferev.operations.child_campaign import ChildLedger

    child, plan, now = child_pg
    bridge.fail_query = "INSERT INTO op_child_cycle"
    with pytest.raises(RuntimeError, match="injected"):
        child.reserve(plan, now, approval_sha256="c" * 64)
    assert scalar(bridge, "SELECT requests FROM saferev_ops.op_child_policy") == 0
    reservation = child.reserve(plan, now + timedelta(days=1000), approval_sha256="c" * 64)
    assert reservation.reserved_at < now + timedelta(minutes=1)
    assert scalar(bridge, "SELECT requests FROM saferev_ops.op_child_policy") == 1
    with pytest.raises(ValueError, match="Stale"):
        child.finish(reservation.model_copy(update={"lease": "WRONG"}), "CAPTURED", "d" * 64)
    child.finish(reservation, "CAPTURED", "d" * 64)
    reopened = ChildLedger(child.parent, child.identifier)
    assert reopened.reserve(plan, now, approval_sha256="c" * 64) is None
    with pytest.raises(ValueError, match="Stale"):
        child.finish(reservation, "CAPTURED", "d" * 64)


def test_postgres_child_unknown_commit_is_charged_and_never_replayed(child_pg, bridge):
    child, plan, now = child_pg
    bridge.fail_after_commit = True
    with pytest.raises(ConnectionError, match="lost commit"):
        child.reserve(plan, now, approval_sha256="c" * 64)
    assert scalar(bridge, "SELECT requests FROM saferev_ops.op_child_policy") == 1
    assert child.inspect_cycle(plan.cycle_id)["status"] == "RUNNING"
    with pytest.raises(RuntimeError, match="Unresolved"):
        child.reserve(plan, now, approval_sha256="c" * 64)


@pytest.mark.parametrize("role", ["anon", "authenticated"])
def test_child_tables_deny_public_roles(child_pg, bridge, role):
    bridge.execute("SET ROLE " + role)
    try:
        with pytest.raises(BridgeError) as error:
            bridge.execute("SELECT * FROM saferev_ops.op_child_policy")
        assert error.value.code == "42501"
    finally:
        bridge.execute("RESET ROLE")


@pytest.mark.parametrize("role", ["anon", "authenticated"])
def test_public_projection_roles_can_read_but_not_write_or_publish(pg, bridge, role):
    bridge.execute("SET ROLE " + role)
    try:
        bridge.execute("SELECT revision FROM public.saferev_public")
        for query in (
            "DELETE FROM public.saferev_public",
            "UPDATE public.saferev_public SET revision=repeat('a',64)",
            "SELECT public.saferev_publish_projection('{}'::jsonb,repeat('a',64),NULL)",
        ):
            with pytest.raises(BridgeError) as error:
                bridge.execute(query)
            assert error.value.code == "42501"
    finally:
        bridge.execute("RESET ROLE")


def test_empty_public_bootstrap_and_stale_revision_are_atomic(pg, bridge):
    from saferev.operations.contracts import PublicSnapshot
    from saferev.research_contract import canonical

    bridge.execute("TRUNCATE public.saferev_public")
    payload = PublicSnapshot(generated_at=datetime.now(UTC))
    import hashlib

    revision = hashlib.sha256(canonical(payload.model_dump(mode="json"))).hexdigest()
    bridge.execute("SET ROLE service_role")
    try:
        receipt = scalar(
            bridge,
            "SELECT public.saferev_publish_projection(%s::jsonb,%s,NULL)",
            (payload.model_dump_json(), revision),
        )
        assert receipt["revision"] == revision
        with pytest.raises(BridgeError) as error:
            bridge.execute(
                "SELECT public.saferev_publish_projection(%s::jsonb,%s,NULL)",
                (payload.model_dump_json(), "b" * 64),
            )
        assert error.value.code == "40001"
        assert scalar(bridge, "SELECT revision FROM public.saferev_public") == revision
    finally:
        bridge.execute("RESET ROLE")
