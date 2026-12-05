"""NWS endpoint expansion is proposed-only until separately authorized."""

import gzip
import hashlib
import json
from datetime import timedelta
from pathlib import Path

import httpx
import pytest
from test_fresh_intake import NOW, cohort

from saferev.nws_body import (
    NWS_BODY_DEPENDENCIES,
    IndexPin,
    capture_bodies,
    decode_transport,
    prepare_card,
    select_urls,
    validate_body_url,
)
from saferev.static_acceptance import FilePin


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def setup(tmp_path, approved=False, url_count=1):
    data = json.dumps(
        {
            "type": "FeatureCollection",
            "features": [
                {
                    "id": f"https://api.weather.gov/alerts/fixture{i}",
                    "properties": {"references": []},
                }
                for i in range(url_count)
            ],
        }
    ).encode()
    store, attempt, config_sha, registry = cohort(tmp_path / "parent", body=data)
    manifest = tmp_path / "manifest.json"
    manifest.write_text(
        json.dumps({"dependency_hashes": {p: sha(Path(p)) for p in NWS_BODY_DEPENDENCIES}})
    )
    proposed = prepare_card(
        IndexPin(
            store=str(store),
            attempt_id=attempt,
            config_sha256=config_sha,
            body_sha256=hashlib.sha256(data).hexdigest(),
        ),
        starts_at=NOW - timedelta(minutes=1),
        ends_at=NOW + timedelta(hours=1),
        card_id="fixture",
        collection_manifest=FilePin(path=str(manifest), sha256=sha(manifest)),
        registry=registry,
        actor="test",
        session="fixture",
        capture_store=tmp_path / "bodies",
    )
    value = proposed.model_dump(mode="json")
    if approved:
        # Simulate explicit authorization only in temporary fixtures.
        value.update(status="APPROVED", parent_proposal_sha256="a" * 64)
    path = tmp_path / "card.json"
    path.write_text(json.dumps(value))
    return path


def test_selection_is_advertised_only_deduplicated_bounded_with_provenance():
    a = "https://api.weather.gov/alerts/a"
    b = "https://api.weather.gov/alerts/b"
    data = json.dumps(
        {
            "type": "FeatureCollection",
            "features": [
                {
                    "id": b,
                    "properties": {
                        "references": [
                            {"@id": a},
                            {"@id": b},
                            {"@id": "https://evil.example/alerts/x"},
                        ]
                    },
                },
                {"id": a},
            ],
        }
    ).encode()
    selected, omitted, rejected = select_urls(data, 1)
    assert [x.url for x in selected] == [a] and [x.url for x in omitted] == [b]
    assert len(selected[0].provenance) == 2 and len(rejected) == 1
    for bad in (
        "http://api.weather.gov/alerts/a",
        "https://api.weather.gov.evil/alerts/a",
        "https://api.weather.gov/alerts/active",
        "https://api.weather.gov/alerts/%2fother",
        "https://api.weather.gov/alerts/a?extra=1",
        "https://api.weather.gov/alerts/a%0d%0a",
    ):
        with pytest.raises(ValueError):
            validate_body_url(bad)


def test_unapproved_proposal_never_dispatches(tmp_path):
    path = setup(tmp_path)
    with (
        httpx.Client(
            transport=httpx.MockTransport(lambda r: pytest.fail("unapproved request"))
        ) as client,
        pytest.raises(ValueError, match="not authorized"),
    ):
        capture_bodies(
            path,
            expected_card_sha256=sha(path),
            store=tmp_path / "raw",
            client=client,
            clock=lambda: NOW,
        )
    assert not (tmp_path / "raw").exists()


def test_approved_fixture_retains_wire_body_and_request_receipts(tmp_path):
    path = setup(tmp_path, approved=True)
    destination = tmp_path / "bodies"
    body = b"<synthetic/>"
    calls = []

    def response(request):
        calls.append(request)
        assert request.headers["accept"] == "application/cap+xml"
        return httpx.Response(
            200, headers={"content-type": "application/cap+xml"}, stream=httpx.ByteStream(body)
        )

    with httpx.Client(transport=httpx.MockTransport(response)) as client:
        result = capture_bodies(
            path,
            expected_card_sha256=sha(path),
            store=destination,
            client=client,
            clock=lambda: NOW,
        )
    assert len(calls) == result["requests_dispatched"] == 1
    receipt = json.loads(next((destination / "attempts").glob("*/result.json")).read_text())
    assert receipt["status"] == "CAPTURED" and Path(receipt["raw_path"]).read_bytes() == body
    assert Path(receipt["transport_path"]).read_bytes() == body
    assert receipt["benchmark_eligibility"] == "NOT_ASSESSED" and result["model_calls"] == 0


def test_partial_transport_error_is_retained_without_retry(tmp_path):
    class Partial(httpx.SyncByteStream):
        def __iter__(self):
            yield b"partial"
            raise httpx.ReadError("fixture")

    path = setup(tmp_path, approved=True)
    destination = tmp_path / "bodies"
    with httpx.Client(
        transport=httpx.MockTransport(
            lambda r: httpx.Response(
                200, headers={"content-type": "application/cap+xml"}, stream=Partial()
            )
        )
    ) as client:
        result = capture_bodies(
            path,
            expected_card_sha256=sha(path),
            store=destination,
            client=client,
            clock=lambda: NOW,
        )
    assert result["requests_dispatched"] == 1
    receipt = json.loads(next((destination / "attempts").glob("*/result.json")).read_text())
    assert (
        receipt["status"] == "FAILED" and Path(receipt["transport_path"]).read_bytes() == b"partial"
    )


def test_compression_expansion_and_truncation_are_bounded():
    data = gzip.compress(b"x" * 100_000)
    with pytest.raises(ValueError, match="byte bound"):
        decode_transport(data, "gzip", 100)
    with pytest.raises(ValueError, match="incomplete"):
        decode_transport(data[:-5], "gzip", 100_000)
    with pytest.raises(ValueError, match="Unsupported"):
        decode_transport(data, "br", 100_000)
    assert decode_transport(data, "gzip", 100_000) == b"x" * 100_000


def test_changed_selection_cannot_add_requests(tmp_path):
    path = setup(tmp_path, approved=True)
    value = json.loads(path.read_text())
    value["selected"][0]["url"] = "https://api.weather.gov/alerts/other"
    path.write_text(json.dumps(value))
    with (
        httpx.Client(
            transport=httpx.MockTransport(lambda r: pytest.fail("changed selection request"))
        ) as client,
        pytest.raises(ValueError, match="selection differs"),
    ):
        capture_bodies(
            path,
            expected_card_sha256=sha(path),
            store=tmp_path / "bodies",
            client=client,
            clock=lambda: NOW,
        )


def test_uncertain_transport_failure_consumes_reserved_budget(tmp_path):
    path = setup(tmp_path, approved=True, url_count=2)
    value = json.loads(path.read_text())
    value["max_response_bytes"] = 3
    value["max_total_bytes"] = 3
    path.write_text(json.dumps(value))
    calls = []

    def fail(request):
        calls.append(request)
        raise httpx.ReadError("fixture unknown bytes")

    with httpx.Client(transport=httpx.MockTransport(fail)) as client:
        result = capture_bodies(
            path,
            expected_card_sha256=sha(path),
            store=tmp_path / "bodies",
            client=client,
            clock=lambda: NOW,
        )
    assert len(calls) == 1 and result["transport_charged_bytes"] == 3
    assert result["stop_reason"] == "BYTE_BUDGET_EXHAUSTED"


def test_interruption_retains_partial_and_cannot_restart_in_new_store(tmp_path):
    class Interrupted(httpx.SyncByteStream):
        def __iter__(self):
            yield b"partial"
            raise KeyboardInterrupt()

    path = setup(tmp_path, approved=True)
    destination = tmp_path / "bodies"
    with (
        httpx.Client(
            transport=httpx.MockTransport(lambda r: httpx.Response(200, stream=Interrupted()))
        ) as client,
        pytest.raises(KeyboardInterrupt),
    ):
        capture_bodies(
            path,
            expected_card_sha256=sha(path),
            store=destination,
            client=client,
            clock=lambda: NOW,
        )
    assert next((destination / "attempts").glob("*/partial.transport")).read_bytes() == b"partial"
    assert (destination / "interrupted.json").exists()
    with (
        httpx.Client(
            transport=httpx.MockTransport(lambda r: pytest.fail("alternate-store repeat"))
        ) as client,
        pytest.raises(ValueError, match="store differs"),
    ):
        capture_bodies(
            path,
            expected_card_sha256=sha(path),
            store=tmp_path / "other",
            client=client,
            clock=lambda: NOW,
        )
