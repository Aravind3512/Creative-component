"""Private collection provenance/partial-journal checks using mock HTTP only."""

import hashlib
import json

import httpx
import pytest

from saferev.operations.collection_demo import authored_batch
from saferev.operations.contracts import FAMILIES
from saferev.operations.handoff import retain_prepared_batch
from saferev.research_contract import digest

URL = "https://abcdefghijklmnopqrst.supabase.co"
KEY = "sb_secret_AUTHORED_TEST"


def storage_handler(blobs, calls, rpc):
    def handler(request):
        calls.append(request)
        if request.url.path.startswith("/storage/"):
            sha = request.url.path.rsplit("/", 1)[-1]
            if request.method == "GET":
                return (
                    httpx.Response(200, content=blobs[sha]) if sha in blobs else httpx.Response(404)
                )
            assert request.method == "POST" and sha == hashlib.sha256(request.content).hexdigest()
            assert sha not in blobs and request.headers["x-upsert"] == "false"
            blobs[sha] = request.content
            return httpx.Response(200, json={})
        assert request.url.path.endswith("saferev_enqueue_intake_v1")
        return rpc(request)

    return handler


@pytest.mark.parametrize("family", FAMILIES)
def test_complete_batch_retains_raw_and_provenance_before_intake(family, tmp_path):
    batch = authored_batch(family, 1)
    blobs, calls = {}, []
    manifest = batch.manifest.model_dump_json(indent=2).encode()
    manifest_sha = hashlib.sha256(manifest).hexdigest()

    def rpc(request):
        assert blobs[manifest_sha] == manifest
        assert all(blobs[sha] == raw for sha, raw in batch.objects.items())
        value = json.loads(request.content)
        assert value["p_observation"]["family"] == family
        return httpx.Response(
            200,
            json={
                "id": digest(value),
                "binding_sha256": value["p_binding"],
                "duplicate": False,
                "status": "PENDING",
                "seen_count": 1,
                "last_collected_at": batch.manifest.collected_at.isoformat(),
            },
        )

    journal = tmp_path / "transfer.jsonl"
    with httpx.Client(transport=httpx.MockTransport(storage_handler(blobs, calls, rpc))) as client:
        receipt = retain_prepared_batch(batch, URL, KEY, journal=journal, client=client)
        with pytest.raises(FileExistsError):
            retain_prepared_batch(batch, URL, KEY, journal=journal, client=client)
    events = [json.loads(line) for line in journal.read_text().splitlines()]
    assert events[-1]["event"] == "COMPLETE"
    assert len(receipt.intakes) == 1 and receipt.manifest.blob.sha256 == manifest_sha
    assert len(receipt.objects) == len(batch.objects) and KEY not in journal.read_text()
    assert len(calls) == 3 * (len(batch.objects) + 1) + 1


def test_unusable_or_missing_context_rows_remain_retained_without_enqueue(tmp_path):
    from saferev.operations.collection import prepare_batch

    original = authored_batch("NWS", 1)
    batch = prepare_batch("NWS", original.carrier, original.manifest.collected_at, authored=True)
    blobs, calls = {}, []

    def rpc(request):
        raise AssertionError("Missing CAP body cannot enqueue a normalized observation")

    with httpx.Client(transport=httpx.MockTransport(storage_handler(blobs, calls, rpc))) as client:
        result = retain_prepared_batch(
            batch, URL, KEY, journal=tmp_path / "transfer", client=client
        )
    assert not result.intakes and len(blobs) == 2
    assert batch.manifest.rows[0].status == "CONTEXT_REQUIRED"


def test_lost_enqueue_ack_stops_once_preserves_partial_journal_and_all_objects(tmp_path):
    batch = authored_batch("IPAWS", 1)
    blobs, calls = {}, []

    def rpc(request):
        raise httpx.ReadTimeout(
            "AUTHORED uncertain acknowledgment; secret prose withheld", request=request
        )

    journal = tmp_path / "transfer"
    with (
        httpx.Client(transport=httpx.MockTransport(storage_handler(blobs, calls, rpc))) as client,
        pytest.raises(httpx.ReadTimeout),
    ):
        retain_prepared_batch(batch, URL, KEY, journal=journal, client=client)
    events = [json.loads(line) for line in journal.read_text().splitlines()]
    assert events[-1] == {"event": "INTERRUPTED", "error_type": "ReadTimeout"}
    assert events[-2]["event"] == "INTAKE_PENDING"
    assert len(blobs) == len(batch.objects) + 1
    assert sum("/rest/" in r.url.path for r in calls) == 1
    assert "secret prose" not in journal.read_text()


def test_forged_batch_cannot_create_a_transfer_journal_or_http_request(tmp_path):
    batch = authored_batch("WZDX", 1)
    batch.manifest.rows[0].observation.fields["end_date"] = "UNBOUND"

    def forbidden(request):
        raise AssertionError("No request allowed")

    journal = tmp_path / "transfer"
    with (
        httpx.Client(transport=httpx.MockTransport(forbidden)) as client,
        pytest.raises(ValueError),
    ):
        retain_prepared_batch(batch, URL, KEY, journal=journal, client=client)
    assert not journal.exists()


def test_lost_object_write_ack_stops_before_provenance_or_intake(tmp_path):
    batch = authored_batch("IPAWS", 1)
    calls, blobs = [], {}

    def handler(request):
        calls.append(request)
        assert request.url.path.startswith("/storage/")
        if request.method == "GET":
            return httpx.Response(404)
        blobs[request.url.path.rsplit("/", 1)[-1]] = request.content
        raise httpx.ReadTimeout("AUTHORED object was written but ack lost", request=request)

    journal = tmp_path / "transfer"
    with (
        httpx.Client(transport=httpx.MockTransport(handler)) as client,
        pytest.raises(httpx.ReadTimeout),
    ):
        retain_prepared_batch(batch, URL, KEY, journal=journal, client=client)
    events = [json.loads(line) for line in journal.read_text().splitlines()]
    assert events[-1]["event"] == "INTERRUPTED" and events[-2]["event"] == "OBJECT_PENDING"
    assert len(calls) == 2 and len(blobs) == 1


def test_transfer_uses_reparsed_private_snapshot_if_caller_mutates_its_batch(tmp_path):
    batch = authored_batch("WZDX", 1)
    expected = dict(batch.manifest.rows[0].observation.fields)
    blobs, calls = {}, []

    def rpc(request):
        value = json.loads(request.content)
        assert value["p_observation"]["fields"] == expected
        return httpx.Response(
            200,
            json={
                "id": digest(value),
                "binding_sha256": value["p_binding"],
                "duplicate": False,
                "status": "PENDING",
                "seen_count": 1,
                "last_collected_at": batch.manifest.collected_at.isoformat(),
            },
        )

    original = storage_handler(blobs, calls, rpc)

    def handler(request):
        batch.manifest.rows[0].observation.fields["event_status"] = "UNBOUND_CALLER_MUTATION"
        return original(request)

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        result = retain_prepared_batch(
            batch, URL, KEY, journal=tmp_path / "transfer", client=client
        )
    assert len(result.intakes) == 1
