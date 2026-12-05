"""Typed body provenance: authored temporary captures, no live or semantic review."""

import fcntl
import gzip
import hashlib
import json
from pathlib import Path

import httpx
import pytest
from test_fresh_intake import NOW
from test_nws_body import setup

from saferev.group_registry import GroupRegistry
from saferev.nws_body import capture_bodies
from saferev.nws_body_binding import bind_nws_body


def fixture(tmp_path, *, encoded=False, status=200, url_count=1):
    card = setup(tmp_path, approved=True, url_count=url_count)
    body = b"<authored>sealed content</authored>"
    wire = gzip.compress(body) if encoded else body
    headers = {"content-type": "application/cap+xml"}
    if encoded:
        headers["content-encoding"] = "gzip"
    store = tmp_path / "bodies"
    with httpx.Client(
        transport=httpx.MockTransport(
            lambda r: httpx.Response(status, headers=headers, stream=httpx.ByteStream(wire))
        )
    ) as client:
        summary = capture_bodies(
            card,
            expected_card_sha256=hashlib.sha256(card.read_bytes()).hexdigest(),
            store=store,
            client=client,
            clock=lambda: NOW,
        )
    return store, summary["attempts"][0]["id"], hashlib.sha256(card.read_bytes()).hexdigest(), body


def bind(f, tmp_path):
    return bind_nws_body(
        f[0],
        f[1],
        expected_card_sha256=f[2],
        registry=GroupRegistry(tmp_path / "binding_events.jsonl"),
        actor="test",
        session="fixture",
    )


@pytest.mark.parametrize("encoded", [True, False])
def test_body_wire_pending_controller_bind_readonly_without_delivery(tmp_path, encoded):
    f = fixture(tmp_path, encoded=encoded)
    before = {str(p): p.read_bytes() for p in f[0].rglob("*") if p.is_file()}
    result = bind(f, tmp_path)
    assert result.capture_usable and result.body == f[3]
    assert f[3].decode() not in result.model_dump_json()
    assert result.grouping == "ATTACHMENT_SCREENING_REQUIRED"
    assert result.benchmark_eligibility == "NOT_ASSESSED"
    assert {str(p): p.read_bytes() for p in f[0].rglob("*") if p.is_file()} == before
    assert any("partial.transport" in p for p in result.proof_paths_hashes)
    registry = GroupRegistry(tmp_path / "binding_events.jsonl")
    assert all(e.kind == "ACCESS" and e.data["kind"] == "STRUCTURAL" for e in registry.events())


@pytest.mark.parametrize("target", ["raw", "wire", "escaped_path", "wire_checksum"])
def test_body_content_corruption_retains_unusable_receipt(tmp_path, target):
    f = fixture(tmp_path, encoded=target == "wire_checksum")
    path = f[0] / "attempts" / f[1] / "result.json"
    receipt = json.loads(path.read_text())
    if target == "raw":
        Path(receipt["raw_path"]).write_bytes(b"different")
    elif target == "wire":
        Path(receipt["transport_path"]).write_bytes(b"different")
    elif target == "wire_checksum":
        wire = bytearray(Path(receipt["transport_path"]).read_bytes())
        wire[-8] ^= 1
        Path(receipt["transport_path"]).write_bytes(wire)
        receipt["transport_sha256"] = hashlib.sha256(wire).hexdigest()
        path.write_text(json.dumps(receipt))
    else:
        receipt["raw_path"] = str(tmp_path / "outside.xml")
        path.write_text(json.dumps(receipt))
    result = bind(f, tmp_path)
    assert not result.capture_usable and result.binding_issues
    assert result.body is None and result.receipt.status == "CAPTURED"


@pytest.mark.parametrize("target", ["summary_count", "pending", "unknown_attempt", "duplicate_key"])
def test_controller_or_request_tampering_fails_explicitly(tmp_path, target):
    f = fixture(tmp_path)
    if target == "summary_count":
        path = f[0] / "result.json"
        value = json.loads(path.read_text())
        value["requests_dispatched"] = 0
    elif target == "pending":
        path = f[0] / "attempts" / f[1] / "pending.json"
        value = json.loads(path.read_text())
        value["url"] = "https://api.weather.gov/alerts/other"
    elif target == "unknown_attempt":
        (f[0] / "attempts" / ("a" * 32)).mkdir()
        with pytest.raises(ValueError, match="inventory"):
            bind(f, tmp_path)
        return
    else:
        path = f[0] / "attempts" / f[1] / "result.json"
        path.write_text(
            path.read_text().replace(
                '"status": "CAPTURED",', '"status": "FAILED", "status": "CAPTURED",'
            )
        )
        with pytest.raises(ValueError, match="Duplicate"):
            bind(f, tmp_path)
        return
    path.write_text(json.dumps(value))
    with pytest.raises(ValueError):
        bind(f, tmp_path)


def test_failed_http_body_is_retained_but_not_usable(tmp_path):
    f = fixture(tmp_path, status=503)
    result = bind(f, tmp_path)
    assert not result.capture_usable and result.body == f[3]
    assert "FAILED_CAPTURE_RETAINED" in result.capture_issues


def test_active_capture_lock_prevents_reading(tmp_path):
    f = fixture(tmp_path)
    with (f[0] / "capture.lock").open("rb") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        with pytest.raises(RuntimeError, match="active"):
            bind(f, tmp_path)


def test_complete_two_attempt_accounting_and_attempt_id_validation(tmp_path):
    f = fixture(tmp_path, url_count=2)
    assert bind(f, tmp_path).capture_usable
    with pytest.raises(ValueError, match="attempt/store"):
        bind_nws_body(
            f[0],
            "../escape",
            expected_card_sha256=f[2],
            registry=GroupRegistry(tmp_path / "binding_events.jsonl"),
            actor="test",
            session="fixture",
        )
