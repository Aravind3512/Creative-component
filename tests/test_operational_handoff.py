"""Offline handoff boundary failures; actual SQL integration lives in PG tests."""

import hashlib
import json
from datetime import UTC, datetime, timedelta
from uuid import uuid4

import httpx
import pytest

from saferev.operations.demo import authored_source
from saferev.operations.handoff import retain_source, transfer_source
from saferev.operations.intake import IntakeLease, binding_digest
from saferev.operations.vault import BlobRef

URL = "https://abcdefghijklmnopqrst.supabase.co"
KEY = "sb_secret_AUTHORED_TEST"
OBS, RAW = authored_source("GTFS", 1)
BLOB = BlobRef(sha256=OBS.raw_sha256, size=len(RAW))


def lease():
    return IntakeLease(
        id="a" * 64,
        observation=OBS,
        blob=BLOB,
        binding_sha256=binding_digest(OBS, BLOB),
        lease=uuid4(),
        expires_at=datetime.now(UTC) + timedelta(minutes=30),
    )


@pytest.mark.parametrize("corruption", ["bytes", "normalized", "family"])
def test_invalid_selected_source_is_rejected_before_any_storage_request(corruption):
    observation, raw = OBS, RAW
    if corruption == "bytes":
        raw += b"wrong"
    elif corruption == "normalized":
        observation = OBS.model_copy(update={"fields": {**OBS.fields, "effect": "UNBOUND"}})
    else:
        observation = OBS.model_copy(update={"family": "NWS"})

    def forbidden(request):
        raise AssertionError("No network call allowed")

    with (
        httpx.Client(transport=httpx.MockTransport(forbidden)) as client,
        pytest.raises(ValueError),
    ):
        retain_source(observation, raw, URL, KEY, client=client)


def test_lost_enqueue_ack_preserves_private_blob_without_repeating_a_write():
    blobs, calls = {}, []

    def handler(request):
        calls.append((request.method, request.url.path))
        if request.url.path.startswith("/storage/"):
            if request.method == "POST":
                blobs[BLOB.sha256] = request.content
                return httpx.Response(200, json={})
            return httpx.Response(200, content=blobs[BLOB.sha256]) if blobs else httpx.Response(404)
        assert request.url.path.endswith("saferev_enqueue_intake_v1")
        assert json.loads(request.content)["p_blob"] == BLOB.model_dump()
        raise httpx.ReadTimeout("AUTHORED lost intake acknowledgment", request=request)

    with (
        httpx.Client(transport=httpx.MockTransport(handler)) as client,
        pytest.raises(httpx.ReadTimeout),
    ):
        retain_source(OBS, RAW, URL, KEY, client=client)
    assert blobs == {BLOB.sha256: RAW}
    assert [method for method, _ in calls] == ["GET", "POST", "GET", "POST"]


@pytest.mark.parametrize("corruption", ["short", "different", "oversized"])
def test_bad_private_object_never_reaches_execution_ledger(corruption):
    raw = RAW[:-1] if corruption == "short" else b"x" * len(RAW)
    if corruption == "oversized":
        raw = RAW + b"x"
    assert hashlib.sha256(raw).hexdigest() != BLOB.sha256

    class Never:
        def ingest_intake(self, *args):
            raise AssertionError("No ledger mutation allowed")

    with (
        httpx.Client(
            transport=httpx.MockTransport(lambda _: httpx.Response(200, content=raw))
        ) as client,
        pytest.raises((ValueError, httpx.DecodingError)),
    ):
        transfer_source(lease(), Never(), URL, KEY, client=client)
