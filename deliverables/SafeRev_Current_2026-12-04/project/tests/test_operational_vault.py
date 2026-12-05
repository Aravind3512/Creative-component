"""Offline transport tests only: no project, real key, source or model access."""

import base64
import gzip
import hashlib

import httpx
import pytest

from saferev.operations.operator import operator_headers
from saferev.operations.vault import MAX_RAW_BYTES, BlobRef, put_raw, read_raw

URL = "https://abcdefghijklmnopqrst.supabase.co"
KEY = "sb_secret_AUTHORED_TEST"
RAW = b"\x00AUTHORED source\r\n\xff"
REF = BlobRef(sha256=hashlib.sha256(RAW).hexdigest(), size=len(RAW))


def test_raw_create_is_read_back_byte_exact_never_upserts():
    calls = []
    blobs = {}

    def handler(request):
        calls.append(request)
        assert request.url.path == "/storage/v1/object/" + REF.object_path()
        assert request.headers["apikey"] == KEY
        if request.method == "GET":
            return httpx.Response(200, content=blobs[REF.sha256]) if blobs else httpx.Response(404)
        assert request.method == "POST" and request.headers["x-upsert"] == "false"
        assert request.content == RAW
        blobs[REF.sha256] = request.content
        return httpx.Response(200, json={"Key": "irrelevant; verified bytes decide"})

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        receipt = put_raw(RAW, URL, KEY, client=client)
        assert receipt.outcome == "CREATED_AND_VERIFIED" and receipt.blob == REF
        assert [r.method for r in calls] == ["GET", "POST", "GET"]
        assert read_raw(receipt.blob, URL, KEY, client=client) == RAW
        assert put_raw(RAW, URL, KEY, client=client).outcome == "EXISTING_VERIFIED"
    assert sum(r.method == "POST" for r in calls) == 1


@pytest.mark.parametrize("response", [b"WRONG BYTES", RAW[:-1], RAW + b"overflow"])
def test_corrupt_existing_object_is_never_overwritten(response):
    calls = []

    def handler(request):
        calls.append(request.method)
        return httpx.Response(200, content=response)

    with (
        httpx.Client(transport=httpx.MockTransport(handler)) as client,
        pytest.raises((ValueError, httpx.DecodingError)),
    ):
        put_raw(RAW, URL, KEY, client=client)
    assert calls == ["GET"]


@pytest.mark.parametrize(
    "status,body",
    [(409, {}), (400, {"error": "Duplicate"}), (400, {"code": "ResourceAlreadyExists"})],
)
def test_racing_creator_requires_exact_readback(status, body):
    calls = []

    def handler(request):
        calls.append(request.method)
        if len(calls) == 1:
            return httpx.Response(404)
        if request.method == "POST":
            return httpx.Response(status, json=body)
        return httpx.Response(200, content=RAW)

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        receipt = put_raw(RAW, URL, KEY, client=client)
    assert receipt.outcome == "CONFLICT_VERIFIED" and receipt.upload_status == status
    assert calls == ["GET", "POST", "GET"]


@pytest.mark.parametrize("status", [302, 401, 403, 500])
def test_read_failures_never_start_upload_or_follow_redirect(status):
    calls = []

    def handler(request):
        calls.append(str(request.url))
        return httpx.Response(status, headers={"Location": "https://example.org/collect"})

    with (
        httpx.Client(transport=httpx.MockTransport(handler), follow_redirects=True) as client,
        pytest.raises(httpx.HTTPError),
    ):
        put_raw(RAW, URL, KEY, client=client)
    assert len(calls) == 1 and calls[0].startswith(URL)


def test_lost_upload_ack_never_retries_write():
    calls = []

    def handler(request):
        calls.append(request.method)
        if request.method == "GET":
            return httpx.Response(404)
        raise httpx.ReadTimeout("Authored lost acknowledgment", request=request)

    with (
        httpx.Client(transport=httpx.MockTransport(handler)) as client,
        pytest.raises(httpx.ReadTimeout),
    ):
        put_raw(RAW, URL, KEY, client=client)
    assert calls == ["GET", "POST"]


def test_upload_success_without_exact_download_does_not_return_receipt():
    calls = []

    def handler(request):
        calls.append(request.method)
        if len(calls) == 1:
            return httpx.Response(404)
        if request.method == "POST":
            return httpx.Response(200, json={"Key": REF.object_path()})
        return httpx.Response(200, content=b"wrong")

    with httpx.Client(transport=httpx.MockTransport(handler)) as client, pytest.raises(ValueError):
        put_raw(RAW, URL, KEY, client=client)
    assert calls == ["GET", "POST", "GET"]


def test_public_keys_wrong_host_oversize_and_forged_ref_rejected_before_network():
    def forbidden(request):
        raise AssertionError("No request allowed")

    with httpx.Client(transport=httpx.MockTransport(forbidden)) as client:
        for key in ["sb_publishable_PUBLIC", "unknown"]:
            with pytest.raises(PermissionError):
                put_raw(RAW, URL, key, client=client)
        with pytest.raises(ValueError):
            put_raw(RAW, "https://example.org", KEY, client=client)
        with pytest.raises(ValueError):
            put_raw(b"x" * (MAX_RAW_BYTES + 1), URL, KEY, client=client)
        forged = REF.model_copy(update={"sha256": "../../unsafe"})
        with pytest.raises(ValueError):
            read_raw(forged, URL, KEY, client=client)


def test_legacy_service_key_gets_authorization_header_and_anon_is_rejected():
    encoded = base64.urlsafe_b64encode(b'{"role":"service_role"}').decode().rstrip("=")
    key = f"head.{encoded}.signature"
    assert operator_headers(URL, key)["Authorization"] == "Bearer " + key
    anon = base64.urlsafe_b64encode(b'{"role":"anon"}').decode().rstrip("=")
    with pytest.raises(PermissionError):
        operator_headers(URL, f"head.{anon}.signature")


def test_empty_object_is_still_hash_verified():
    empty = BlobRef(sha256=hashlib.sha256(b"").hexdigest(), size=0)
    with httpx.Client(
        transport=httpx.MockTransport(lambda _: httpx.Response(200, content=b""))
    ) as client:
        assert read_raw(empty, URL, KEY, client=client) == b""


def test_compression_bomb_is_bounded_by_declared_blob_size():
    class Stream(httpx.SyncByteStream):
        def __iter__(self):
            yield gzip.compress(b"x" * 1_000_000)

    with (
        httpx.Client(
            transport=httpx.MockTransport(
                lambda _: httpx.Response(200, stream=Stream(), headers={"Content-Encoding": "gzip"})
            )
        ) as client,
        pytest.raises(httpx.DecodingError),
    ):
        read_raw(REF, URL, KEY, client=client)
