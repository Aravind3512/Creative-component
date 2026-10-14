"""Offline tests of the separately approved, finite static context boundary."""

import hashlib
import io
import json
import signal
import time
import zipfile
from datetime import UTC, datetime
from pathlib import Path

import httpx
import pytest

from saferev.static_context import _metadata, acquire_static_context

NOW = datetime(2026, 10, 14, 1, 30, tzinfo=UTC)
CARD = Path("outputs/collection_context_v1/static_context_acquisition_card_approved.json")


def archive(
    *,
    version: str = "fixture-version",
    link: str = "https://cdn.mbta.com/realtime/Alerts.pb",
    extra: tuple[str, bytes] | None = None,
) -> bytes:
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w") as z:
        z.writestr(
            "feed_info.txt",
            "feed_id,feed_version,feed_start_date,feed_end_date,feed_publisher_name\n"
            f"fixture-id,{version},20261014,20261020,MBTA\n",
        )
        z.writestr("linked_datasets.txt", f"url,service_alerts,authentication_type\n{link},1,0\n")
        z.writestr("routes.txt", "route_id\nfixture-route\n")
        if extra:
            z.writestr(*extra)
    return output.getvalue()


def card(tmp_path: Path, **updates: object) -> tuple[Path, str]:
    data = json.loads(CARD.read_text())
    data.update(updates)
    path = tmp_path / "card.json"
    path.write_text(json.dumps(data))
    return path, hashlib.sha256(path.read_bytes()).hexdigest()


def run(tmp_path: Path, body: bytes, status: int = 200, **updates: object):
    path, digest = card(tmp_path, **updates)
    calls = []

    def respond(request):
        calls.append(request)
        return httpx.Response(status, content=body)

    with httpx.Client(transport=httpx.MockTransport(respond), trust_env=False) as client:
        result = acquire_static_context(
            path,
            expected_card_sha256=digest,
            store=tmp_path / "store",
            client=client,
            clock=lambda: NOW,
        )
    return result, calls


def test_context_success_is_not_historical_binding(tmp_path: Path) -> None:
    body = archive()
    result, calls = run(tmp_path, body)
    assert len(calls) == 1 and result["requests_dispatched"] == 1
    assert result["status"] == "CAPTURED_CONTEXT_PENDING"
    assert result["metadata"]["historical_compatibility"] == "NOT_ESTABLISHED"
    assert result["metadata"]["static_identity"]["feed_version"] == "fixture-version"
    assert Path(result["raw_path"]).read_bytes() == body
    assert (tmp_path / "store" / "pending.json").exists()
    assert (tmp_path / "store" / "partial.body").read_bytes() == body
    assert len(result["metadata_accesses"]) == 3
    assert all(
        x["metadata_only"] and x["raw_sha256"] == result["raw_sha256"]
        for x in result["metadata_accesses"]
    )
    assert signal.getitimer(signal.ITIMER_REAL)[0] == 0


def test_duplicate_attempt_and_pin_drift_never_dispatch(tmp_path: Path) -> None:
    result, _ = run(tmp_path, archive())
    path = tmp_path / "card.json"
    with httpx.Client(
        transport=httpx.MockTransport(lambda r: pytest.fail("unexpected request"))
    ) as c:
        with pytest.raises(ValueError, match="already retained"):
            acquire_static_context(
                path,
                expected_card_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                store=tmp_path / "store",
                client=c,
                clock=lambda: NOW,
            )
        with pytest.raises(ValueError, match="digest mismatch"):
            acquire_static_context(
                path,
                expected_card_sha256="0" * 64,
                store=tmp_path / "other",
                client=c,
                clock=lambda: NOW,
            )
    assert json.loads((tmp_path / "store" / "result.json").read_text()) == result


@pytest.mark.parametrize(
    "when",
    [
        datetime(2026, 10, 14, 0, tzinfo=UTC),
        datetime(2026, 10, 14, 3, tzinfo=UTC),
        datetime(2026, 10, 14, 1),
    ],
)
def test_window_gates_before_store_or_request(tmp_path: Path, when: datetime) -> None:
    path, digest = card(tmp_path)
    with httpx.Client(
        transport=httpx.MockTransport(lambda r: pytest.fail("unexpected request"))
    ) as c, pytest.raises(ValueError, match="Outside approved"):
        acquire_static_context(
            path,
            expected_card_sha256=digest,
            store=tmp_path / "store",
            client=c,
            clock=lambda: when,
        )
    assert not (tmp_path / "store").exists()


@pytest.mark.parametrize(
    "body,status,error",
    [
        (b"not zip", 200, "BadZipFile"),
        (b"failure", 500, "HTTPStatusError"),
        (archive(version=""), 200, "context missing"),
        (archive(link="https://example.org/other"), 200, "linkage missing"),
        (archive(extra=("../escape", b"x")), 200, "Unsafe"),
    ],
)
def test_failures_keep_body_and_receipt(
    tmp_path: Path, body: bytes, status: int, error: str
) -> None:
    result, calls = run(tmp_path, body, status=status)
    assert result["status"] == "FAILED" and error in result["error"]
    assert len(calls) == 1
    assert Path(result["raw_path"]).read_bytes() == body
    assert (tmp_path / "store" / "result.json").exists()


def test_response_bound_keeps_partial(tmp_path: Path) -> None:
    bounds = json.loads(CARD.read_text())["requests"] | {
        "max_response_bytes": 3,
        "max_total_bytes": 3,
    }
    result, calls = run(tmp_path, b"long body", requests=bounds)
    assert result["status"] == "FAILED" and result["truncated"]
    assert result["received_bytes"] == 3 and Path(result["raw_path"]).read_bytes() == b"lon"
    assert len(calls) == 1


def test_transport_failure_dispatch_count_is_retained(tmp_path: Path) -> None:
    path, digest = card(tmp_path)

    def failed(request):
        raise httpx.ConnectError("fixture outage", request=request)

    with httpx.Client(transport=httpx.MockTransport(failed)) as c:
        result = acquire_static_context(
            path, expected_card_sha256=digest, store=tmp_path / "store", client=c, clock=lambda: NOW
        )
    assert result["requests_dispatched"] == 1 and "ConnectError" in result["error"]
    assert Path(result["raw_path"]).read_bytes() == b""


def test_hard_elapsed_deadline_retains_failure(tmp_path: Path) -> None:
    path, digest = card(
        tmp_path, requests=json.loads(CARD.read_text())["requests"] | {"max_elapsed_seconds": 1}
    )

    def slow(request):
        time.sleep(5)
        pytest.fail("hard deadline did not interrupt transport")

    with httpx.Client(transport=httpx.MockTransport(slow)) as c:
        result = acquire_static_context(
            path, expected_card_sha256=digest, store=tmp_path / "store", client=c, clock=lambda: NOW
        )
    assert "TimeoutError" in result["error"] and result["elapsed_seconds"] < 3
    assert signal.getitimer(signal.ITIMER_REAL)[0] == 0


def test_csv_duplicate_fields_and_metadata_log_on_failure() -> None:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("feed_info.txt", "feed_version,feed_version\na,b\n")
        z.writestr("linked_datasets.txt", "url\nx\n")
    log = []
    with pytest.raises(ValueError, match="headers missing/duplicated"):
        _metadata(buf.getvalue(), check_time=lambda: None, access_log=log)
    assert len(log) == 2


def test_credentialled_client_rejected(tmp_path: Path) -> None:
    path, digest = card(tmp_path)
    with (
        httpx.Client(headers={"Authorization": "fixture"}) as c,
        pytest.raises(ValueError, match="credentials/cookies"),
    ):
        acquire_static_context(
            path,
            expected_card_sha256=digest,
            store=tmp_path / "store",
            client=c,
            clock=lambda: NOW,
        )
    assert not (tmp_path / "store").exists()


@pytest.mark.parametrize("complete", [True, False])
def test_static_context_checks_encoding_before_acceptance(tmp_path: Path, complete: bool) -> None:
    import gzip

    payload = archive()
    wire = gzip.compress(payload)
    if not complete:
        wire = wire[:-8]
    path, digest = card(tmp_path)
    with httpx.Client(
        transport=httpx.MockTransport(
            lambda r: httpx.Response(
                200, headers={"content-encoding": "gzip"}, stream=httpx.ByteStream(wire)
            )
        ),
        trust_env=False,
    ) as client:
        result = acquire_static_context(
            path,
            expected_card_sha256=digest,
            store=tmp_path / "store",
            client=client,
            clock=lambda: NOW,
        )
    assert result["status"] == ("CAPTURED_CONTEXT_PENDING" if complete else "FAILED")
    assert Path(result["raw_path"]).read_bytes() == payload
    if not complete:
        assert "metadata" not in result and "incomplete" in result["error"]
