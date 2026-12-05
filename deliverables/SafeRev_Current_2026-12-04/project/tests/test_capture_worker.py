"""Capture-only worker boundary tests use controlled HTTP transports and temp stores."""

import sqlite3
from datetime import UTC, datetime, timedelta
from pathlib import Path

import httpx
import pytest
from pydantic import ValidationError

from saferev.capture_worker import CaptureConfig, CaptureWorker, FeedConfig, _process_lock

NOW = datetime(2026, 10, 13, tzinfo=UTC)


def config(**updates: object) -> CaptureConfig:
    initial = CaptureConfig(
        cohort_id="fixture",
        starts_at=NOW,
        ends_at=NOW + timedelta(days=1),
        live_enabled=True,
        feeds=[
            FeedConfig(
                family=family,
                publisher="fixture",
                stream_id=family,
                endpoint=f"https://example.org/{family}",
                raw_format="json",
                spec_context="fixture",
            )
            for family in ("NWS", "IPAWS", "GTFS_RT", "WZDX")
        ],
    )
    return CaptureConfig.model_validate(initial.model_dump() | updates)


def rows(worker: CaptureWorker) -> list[sqlite3.Row]:
    connection = sqlite3.connect(worker.db)
    connection.row_factory = sqlite3.Row
    try:
        return connection.execute("SELECT * FROM attempts ORDER BY rowid").fetchall()
    finally:
        connection.close()


def test_duplicate_content_keeps_each_capture_and_restart_schedule(tmp_path: Path) -> None:
    worker = CaptureWorker(config(), tmp_path)
    with httpx.Client(
        transport=httpx.MockTransport(lambda req: httpx.Response(200, content=b"same"))
    ) as c:
        assert len(worker.cycle(c, clock=lambda: NOW)) == 4
        restarted = CaptureWorker(config(), tmp_path)
        assert restarted.cycle(c, clock=lambda: NOW) == []
        assert len(restarted.cycle(c, clock=lambda: NOW + timedelta(seconds=900))) == 4
    saved = rows(worker)
    assert len(saved) == 8
    assert len(list((tmp_path / "raw").iterdir())) == 1
    assert all(r["status"] == "CAPTURED" and r["completeness"] == "UNKNOWN" for r in saved)
    assert all(r["exposure"] == "STRUCTURAL_RAW_INTAKE" for r in saved)


def test_oversize_retains_bounded_partial_and_error(tmp_path: Path) -> None:
    worker = CaptureWorker(config(max_response_bytes=3), tmp_path)
    with httpx.Client(
        transport=httpx.MockTransport(lambda req: httpx.Response(200, content=b"abcdef"))
    ) as c:
        worker.cycle(c, clock=lambda: NOW)
    saved = rows(worker)
    assert all(r["status"] == "FAILED" and r["received"] == 3 for r in saved)
    assert Path(saved[0]["raw_path"]).read_bytes() == b"abc"


def test_http_error_body_status_and_backoff_survive_restart(tmp_path: Path) -> None:
    worker = CaptureWorker(config(), tmp_path)
    with httpx.Client(
        transport=httpx.MockTransport(lambda req: httpx.Response(503, content=b"down"))
    ) as c:
        worker.cycle(c, clock=lambda: NOW)
        restarted = CaptureWorker(config(), tmp_path)
        assert restarted.cycle(c, clock=lambda: NOW + timedelta(seconds=900)) == []
        assert len(restarted.cycle(c, clock=lambda: NOW + timedelta(seconds=1800))) == 4
    assert all(r["http_status"] == 503 and r["status"] == "FAILED" for r in rows(worker))


def test_resource_limit_survives_restart(tmp_path: Path) -> None:
    worker = CaptureWorker(config(max_total_bytes=3), tmp_path)
    with httpx.Client(
        transport=httpx.MockTransport(lambda req: httpx.Response(200, content=b"abc"))
    ) as c:
        result = worker.cycle(c, clock=lambda: NOW)
        assert result[-1]["status"] == "RESOURCE_LIMIT"
        assert len(rows(worker)) == 1
        again = CaptureWorker(config(max_total_bytes=3), tmp_path)
        assert (
            again.cycle(c, clock=lambda: NOW + timedelta(seconds=900))[0]["status"]
            == "RESOURCE_LIMIT"
        )


def test_interrupted_attempt_keeps_reserved_charge(tmp_path: Path) -> None:
    worker = CaptureWorker(config(max_total_bytes=10, max_response_bytes=10), tmp_path)
    with sqlite3.connect(worker.db) as db:
        db.execute(
            "INSERT INTO attempts (id,stream,family,endpoint,params,started,status,"
            "charged,config_sha256) VALUES ('lost','NWS','NWS','https://example.org',"
            "'{}',?,'PENDING',10,'fixture')",
            (NOW.isoformat(),),
        )
    with httpx.Client(
        transport=httpx.MockTransport(lambda req: pytest.fail("No new request"))
    ) as c:
        assert worker.cycle(c, clock=lambda: NOW)[0]["status"] == "RESOURCE_LIMIT"
    saved = rows(worker)[0]
    assert saved["status"] == "INTERRUPTED" and saved["charged"] == 10
    assert saved["received"] is None


@pytest.mark.parametrize("when", [NOW - timedelta(seconds=1), NOW + timedelta(days=1)])
def test_window_blocks_network(tmp_path: Path, when: datetime) -> None:
    worker = CaptureWorker(config(), tmp_path)
    with (
        httpx.Client(transport=httpx.MockTransport(lambda req: pytest.fail("No request"))) as c,
        pytest.raises(ValueError, match="window"),
    ):
        worker.cycle(c, clock=lambda: when)
    assert rows(worker) == []


def test_disabled_card_blocks_network(tmp_path: Path) -> None:
    worker = CaptureWorker(config(live_enabled=False), tmp_path)
    with (
        httpx.Client(transport=httpx.MockTransport(lambda req: pytest.fail("No request"))) as c,
        pytest.raises(ValueError, match="enable live"),
    ):
        worker.cycle(c, clock=lambda: NOW)


def test_changed_config_or_binding_fails(tmp_path: Path) -> None:
    worker = CaptureWorker(config(), tmp_path)
    with pytest.raises(ValueError, match="Changed cohort"):
        CaptureWorker(config(max_requests=1), tmp_path)
    worker.config.max_requests = 1
    with (
        httpx.Client(transport=httpx.MockTransport(lambda req: pytest.fail("No request"))) as c,
        pytest.raises(ValueError, match="frozen cohort"),
    ):
        worker.cycle(c, clock=lambda: NOW)


def test_concurrent_cycle_is_rejected(tmp_path: Path) -> None:
    worker = CaptureWorker(config(), tmp_path)
    with (
        _process_lock(tmp_path / "worker.lock"),
        httpx.Client(transport=httpx.MockTransport(lambda req: pytest.fail("No request"))) as c,
        pytest.raises(RuntimeError, match="holds"),
    ):
        worker.cycle(c, clock=lambda: NOW)


def test_unchecked_config_and_credentials_rejected(tmp_path: Path) -> None:
    invalid = config().model_copy(update={"max_requests": -1})
    with pytest.raises(ValidationError):
        CaptureWorker(invalid, tmp_path)
    with pytest.raises(ValidationError):
        FeedConfig(
            family="NWS",
            publisher="fixture",
            stream_id="NWS",
            endpoint="https://user:password@example.org",
            raw_format="json",
            spec_context="fixture",
        )


def test_store_cannot_put_new_objects_into_legacy_raw() -> None:
    with pytest.raises(ValueError, match="legacy"):
        CaptureWorker(config(), Path("data"))


def test_symlinked_store_child_cannot_retarget_database(tmp_path: Path) -> None:
    target = tmp_path / "original.sqlite"
    target.write_bytes(b"protected")
    store = tmp_path / "store"
    store.mkdir()
    (store / "captures.sqlite").symlink_to(target)
    with pytest.raises(ValueError, match="symlinks"):
        CaptureWorker(config(), store)
    assert target.read_bytes() == b"protected"


def test_timeout_is_durable_and_headers_are_retained(tmp_path: Path) -> None:
    def respond(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/NWS":
            raise httpx.ReadTimeout("fixture outage", request=request)
        return httpx.Response(200, content=b"{}", headers={"etag": "fixture"})

    worker = CaptureWorker(config(), tmp_path)
    with httpx.Client(transport=httpx.MockTransport(respond)) as client:
        worker.cycle(client, clock=lambda: NOW)
    result = rows(worker)
    assert result[0]["status"] == "FAILED" and "ReadTimeout" in result[0]["error"]
    assert result[1]["response_headers"] == '{"etag": "fixture"}'


def test_window_expiry_between_feeds_prevents_late_request(tmp_path: Path) -> None:
    clock = iter([NOW, NOW, NOW + timedelta(days=2), NOW + timedelta(days=2)])
    worker = CaptureWorker(config(), tmp_path)
    with httpx.Client(transport=httpx.MockTransport(lambda req: httpx.Response(200))) as client:
        result = worker.cycle(client, clock=lambda: next(clock))
    assert len(rows(worker)) == 1
    assert result[-1]["status"] == "WINDOW_ENDED"


def test_raw_save_failure_preserves_pending_attempt_for_recovery(
    tmp_path: Path, monkeypatch
) -> None:
    def fail(*args):
        raise OSError("fixture disk failure")

    worker = CaptureWorker(config(), tmp_path)
    monkeypatch.setattr("saferev.capture_worker._save_content", fail)
    with (
        httpx.Client(transport=httpx.MockTransport(lambda req: httpx.Response(200))) as client,
        pytest.raises(OSError, match="disk failure"),
    ):
        worker.cycle(client, clock=lambda: NOW)
    assert rows(worker)[0]["status"] == "PENDING"


def test_transport_failure_keeps_conservative_budget_charge(tmp_path: Path) -> None:
    def unavailable(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("offline", request=request)

    worker = CaptureWorker(config(max_total_bytes=10, max_response_bytes=10), tmp_path)
    with httpx.Client(transport=httpx.MockTransport(unavailable)) as client:
        result = worker.cycle(client, clock=lambda: NOW)
    assert result[-1]["status"] == "RESOURCE_LIMIT"
    attempt = rows(worker)[0]
    assert attempt["received"] == 0 and attempt["charged"] == 10


def test_redirect_is_not_followed(tmp_path: Path) -> None:
    seen = []

    def redirect(request: httpx.Request) -> httpx.Response:
        seen.append(request.url.host)
        return httpx.Response(302, headers={"location": "https://other.example.org"})

    worker = CaptureWorker(config(), tmp_path)
    with httpx.Client(transport=httpx.MockTransport(redirect)) as client:
        worker.cycle(client, clock=lambda: NOW)
    assert seen == ["example.org"] * 4
    assert all(row["status"] == "FAILED" and row["http_status"] == 302 for row in rows(worker))


def test_unbound_existing_database_is_not_adopted(tmp_path: Path) -> None:
    p = tmp_path / "captures.sqlite"
    p.write_bytes(b"original unrelated file")
    with pytest.raises(ValueError, match="Unbound"):
        CaptureWorker(config(), tmp_path)
    assert p.read_bytes() == b"original unrelated file"
    assert not (tmp_path / "config.json").exists()


def test_request_count_limit_survives_restart(tmp_path: Path) -> None:
    worker = CaptureWorker(config(max_requests=1), tmp_path)
    with httpx.Client(transport=httpx.MockTransport(lambda req: httpx.Response(200))) as client:
        assert worker.cycle(client, clock=lambda: NOW)[-1]["status"] == "RESOURCE_LIMIT"
        assert len(rows(worker)) == 1
        assert (
            worker.cycle(client, clock=lambda: NOW + timedelta(seconds=900))[0]["status"]
            == "RESOURCE_LIMIT"
        )
