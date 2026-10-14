"""Durable partials and bounds around the unchanged capture worker."""

import hashlib
import json
import sqlite3
import time
from pathlib import Path

import httpx
import pytest
from test_fresh_intake import NOW, cohort

import saferev.capture_guard as guard


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def card(tmp_path, **updates):
    seed, _, _, _ = cohort(tmp_path / "seed")
    from saferev.capture_worker import CaptureConfig

    original = CaptureConfig.model_validate_json((seed / "config.json").read_bytes())
    config = CaptureConfig.model_validate(original.model_dump() | {"max_requests": 4})
    config_path = tmp_path / "bounded_config.json"
    config_path.write_text(config.model_dump_json(indent=2))
    manifest = tmp_path / "manifest.json"
    manifest.write_text('{"purpose":"synthetic transport test only"}')
    data = {
        "version": "guarded-four-source-cycle-v1",
        "capture_config": {"path": str(config_path), "sha256": sha(config_path)},
        "collection_manifest": {"path": str(manifest), "sha256": sha(manifest)},
        "implementation_sha256": sha(Path(guard.__file__)),
        "max_wall_seconds": 20,
        "max_transport_response_bytes": 1000,
        "max_transport_total_bytes": 4000,
        "max_dispatch_attempts": 4,
        "retries": 0,
        "redirects": False,
        "model_calls": 0,
    } | updates
    path = tmp_path / "card.json"
    path.write_text(json.dumps(data))
    return path


def run(path, store, transport):
    return guard.guarded_capture(
        path, expected_card_sha256=sha(path), store=store, transport=transport, clock=lambda: NOW
    )


def test_single_cycle_binds_transport_and_worker_attempts_without_decoding(tmp_path):
    path = card(tmp_path)
    store = tmp_path / "capture"
    calls = []

    def respond(request):
        calls.append(str(request.url))
        return httpx.Response(200, content=b"fixture")

    result = run(path, store, httpx.MockTransport(respond))
    assert result["dispatch_attempts"] == 4 and len(calls) == 4
    assert result["decoding"] == "NOT_DECODED" and result["model_calls"] == 0
    with sqlite3.connect(store / "captures.sqlite") as db:
        ids = {r[0] for r in db.execute("SELECT id FROM attempts")}
    receipts = list((store / "transport").glob("*/result.json"))
    assert len(receipts) == 4
    assert {json.loads(p.read_text())["attempt_id"] for p in receipts} == ids
    assert all((p.parent / "transport.body").read_bytes() == b"fixture" for p in receipts)
    assert all(json.loads(p.read_text())["capture_completeness"] == "UNKNOWN" for p in receipts)


class Partial(httpx.SyncByteStream):
    def __init__(self, error):
        self.error = error

    def __iter__(self):
        yield b"first"
        raise self.error


def test_transport_failure_keeps_partial_and_failed_worker_receipt(tmp_path):
    path = card(tmp_path)
    store = tmp_path / "capture"
    result = run(
        path,
        store,
        httpx.MockTransport(
            lambda r: httpx.Response(200, stream=Partial(httpx.ReadError("fixture")))
        ),
    )
    assert all(r["status"] == "FAILED" for r in result["outcomes"])
    assert all(p.read_bytes() == b"first" for p in (store / "transport").glob("*/transport.body"))


def test_interrupt_keeps_partial_and_marks_pending_attempt_interrupted(tmp_path):
    path = card(tmp_path)
    store = tmp_path / "capture"
    with pytest.raises(KeyboardInterrupt):
        run(
            path,
            store,
            httpx.MockTransport(lambda r: httpx.Response(200, stream=Partial(KeyboardInterrupt()))),
        )
    assert (store / "guard_failure.json").exists()
    assert next((store / "transport").glob("*/transport.body")).read_bytes() == b"first"
    with sqlite3.connect(store / "captures.sqlite") as db:
        assert db.execute("SELECT status FROM attempts").fetchone()[0] == "INTERRUPTED"


def test_transport_byte_exhaustion_stops_further_dispatch(tmp_path):
    path = card(tmp_path, max_transport_response_bytes=3, max_transport_total_bytes=3)
    store = tmp_path / "capture"
    result = run(path, store, httpx.MockTransport(lambda r: httpx.Response(200, content=b"abcdef")))
    assert result["dispatch_attempts"] == 1 and result["transport_bytes_retained"] == 3
    assert next((store / "transport").glob("*/transport.body")).read_bytes() == b"abc"
    assert all(r["status"] == "FAILED" for r in result["outcomes"])


def test_wall_deadline_preserves_partial_and_stops_dispatch(tmp_path):
    class Slow(httpx.SyncByteStream):
        def __iter__(self):
            yield b"first"
            time.sleep(2)
            yield b"later"

    path = card(tmp_path, max_wall_seconds=1)
    store = tmp_path / "capture"
    result = run(path, store, httpx.MockTransport(lambda r: httpx.Response(200, stream=Slow())))
    assert result["dispatch_attempts"] == 1
    assert next((store / "transport").glob("*/transport.body")).read_bytes() == b"first"


def test_existing_store_and_bad_pin_cannot_repeat_requests(tmp_path):
    path = card(tmp_path)
    store = tmp_path / "capture"
    run(path, store, httpx.MockTransport(lambda r: httpx.Response(200, content=b"fixture")))
    with pytest.raises(ValueError, match="single use"):
        run(path, store, httpx.MockTransport(lambda r: pytest.fail("repeat dispatch")))
    with pytest.raises(ValueError, match="digest mismatch"):
        guard.guarded_capture(
            path,
            expected_card_sha256="0" * 64,
            store=tmp_path / "other",
            transport=httpx.MockTransport(lambda r: pytest.fail("bad pin dispatch")),
            clock=lambda: NOW,
        )
