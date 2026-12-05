"""Carrier provenance and failure retention through the frozen worker, offline only."""

import hashlib
import json
from datetime import UTC, datetime, timedelta
from pathlib import Path

import httpx
import pytest

from saferev.cap_carrier import inspect_cap_carrier
from saferev.capture_worker import CaptureConfig, CaptureWorker

CAP = (
    '<alert xmlns="urn:oasis:names:tc:emergency:cap:1.2"><identifier>fixture</identifier>'
    "<sender>issuer</sender><sent>2026-10-13T00:00:00-00:00</sent><status>Actual</status>"
    "<msgType>Cancel</msgType><scope>Public</scope></alert>"
)


def capture(
    tmp_path: Path,
    body: bytes,
    family: str = "IPAWS",
    status: int = 200,
    max_response_bytes: int = 20_000_000,
) -> tuple[str, str]:
    now = datetime(2026, 10, 13, tzinfo=UTC)
    config = CaptureConfig.model_validate(
        {
            "cohort_id": "carrier-fixture",
            "starts_at": now,
            "ends_at": now + timedelta(days=1),
            "live_enabled": True,
            "max_response_bytes": max_response_bytes,
            "feeds": [
                {
                    "family": f,
                    "publisher": "fixture",
                    "stream_id": f,
                    "endpoint": f"https://example.org/{f}",
                    "raw_format": "json",
                    "spec_context": "unknown",
                }
                for f in ("NWS", "IPAWS", "GTFS_RT", "WZDX")
            ],
        }
    )
    worker = CaptureWorker(config, tmp_path)
    with httpx.Client(
        transport=httpx.MockTransport(lambda r: httpx.Response(status, content=body))
    ) as c:
        rows = worker.cycle(c, clock=lambda: now)
    index = ("NWS", "IPAWS", "GTFS_RT", "WZDX").index(family)
    return str(rows[index]["attempt"]), hashlib.sha256(
        (tmp_path / "config.json").read_bytes()
    ).hexdigest()


def inspect(tmp_path: Path, body: bytes, **kwargs: object):
    attempt, pin = capture(tmp_path, body, **kwargs)
    return inspect_cap_carrier(tmp_path, attempt, expected_config_sha256=pin)


def envelope(*records: object) -> bytes:
    return json.dumps(
        {"metadata": {"unknown": "retained"}, "IpawsArchivedAlerts": list(records)}
    ).encode()


def test_parent_and_derived_hashes_and_issuer_are_distinct(tmp_path: Path) -> None:
    body = envelope({"id": "archive-row-not-issuer", "originalMessage": CAP, "extra": [1, 2]})
    attempt, pin = capture(tmp_path, body)
    before = {p: p.read_bytes() for p in tmp_path.rglob("*") if p.is_file()}
    result = inspect_cap_carrier(tmp_path, attempt, expected_config_sha256=pin)
    assert not result.issues and len(result.embedded_caps) == 1
    item = result.embedded_caps[0]
    assert item.envelope_sha256 == hashlib.sha256(body).hexdigest()
    assert item.derived_sha256 == hashlib.sha256(CAP.encode()).hexdigest()
    assert item.envelope_sha256 != item.derived_sha256
    assert item.derived_bytes == CAP.encode() and item.transform == "JSON_STRING_TO_UTF8"
    assert item.field_path == "/IpawsArchivedAlerts/0/originalMessage"
    assert item.cap.record is not None and item.cap.record.sender == "issuer"
    assert item.cap.context.gaps() == []
    assert item.cap.context.raw_path.endswith("#" + item.field_path)
    assert result.envelope == json.loads(body)
    assert result.benchmark_eligibility == "NOT_ASSESSED"
    assert result.authentication == "NOT_AUTHENTICATED"
    assert {p: p.read_bytes() for p in tmp_path.rglob("*") if p.is_file()} == before


@pytest.mark.parametrize(
    "row",
    [
        None,
        42,
        {},
        {"originalMessage": None},
        {"originalMessage": 4},
        {"originalMessage": " "},
        {"nested": {"originalMessage": CAP}},
    ],
)
def test_bad_row_does_not_erase_next_row(tmp_path: Path, row: object) -> None:
    result = inspect(tmp_path, envelope(row, {"originalMessage": CAP}))
    assert result.issues[0].field_path == "/IpawsArchivedAlerts/0/originalMessage"
    assert result.envelope == json.loads(envelope(row, {"originalMessage": CAP}))
    assert result.embedded_caps[0].field_path == "/IpawsArchivedAlerts/1/originalMessage"


@pytest.mark.parametrize(
    "body",
    [
        b"[]",
        b"{}",
        b'{"IpawsArchivedAlerts":42}',
        b'{"IpawsArchivedAlerts":[],"IpawsArchivedAlerts":[]}',
        b'{"x":NaN}',
        b"\xff",
        b"{broken",
    ],
)
def test_invalid_envelope_retains_bound_raw(tmp_path: Path, body: bytes) -> None:
    result = inspect(tmp_path, body)
    assert result.binding.body == body
    assert result.issues and not result.embedded_caps


def test_invalid_xml_is_retained_alongside_valid_xml(tmp_path: Path) -> None:
    result = inspect(tmp_path, envelope({"originalMessage": "<broken"}, {"originalMessage": CAP}))
    assert len(result.embedded_caps) == 2
    assert result.embedded_caps[0].derived_bytes == b"<broken"
    assert result.embedded_caps[0].cap.failures
    assert result.embedded_caps[1].cap.record is not None


def test_json_escapes_preserve_derived_unicode_and_newlines(tmp_path: Path) -> None:
    cap = CAP.replace("fixture", "fixture-é").replace("</alert>", "\r\n</alert>")
    result = inspect(tmp_path, envelope({"originalMessage": cap}))
    assert result.embedded_caps[0].derived_bytes == cap.encode("utf-8")


def test_surrogate_transform_failure_is_retained(tmp_path: Path) -> None:
    result = inspect(tmp_path, envelope({"originalMessage": "\ud800"}, {"originalMessage": CAP}))
    assert "INVALID_UTF8_TRANSFORM" in result.issues[0].reason
    assert len(result.embedded_caps) == 1


def test_identical_archive_rows_keep_each_provenance(tmp_path: Path) -> None:
    result = inspect(
        tmp_path, envelope({"id": 1, "originalMessage": CAP}, {"id": 2, "originalMessage": CAP})
    )
    assert len(result.embedded_caps) == 2
    assert result.embedded_caps[0].derived_sha256 == result.embedded_caps[1].derived_sha256
    assert result.embedded_caps[0].field_path != result.embedded_caps[1].field_path


def test_nws_feature_is_not_a_cap_body(tmp_path: Path) -> None:
    body = json.dumps(
        {
            "type": "FeatureCollection",
            "features": [{"id": "https://example.org/cap", "properties": {"originalMessage": CAP}}],
        }
    ).encode()
    result = inspect(tmp_path, body, family="NWS")
    assert not result.embedded_caps
    assert result.issues[0].reason == "CAP_BODY_RECEIPTS_REQUIRED"
    assert result.envelope == json.loads(body)


@pytest.mark.parametrize("family", ["GTFS_RT", "WZDX"])
def test_other_sources_cannot_be_relabelled_cap(tmp_path: Path, family: str) -> None:
    result = inspect(tmp_path, envelope({"originalMessage": CAP}), family=family)
    assert result.issues[0].reason == "UNSUPPORTED_CAP_CARRIER"
    assert not result.embedded_caps


@pytest.mark.parametrize("status,bound", [(500, 20_000_000), (200, 10)])
def test_failed_or_truncated_envelope_is_not_extracted(
    tmp_path: Path, status: int, bound: int
) -> None:
    result = inspect(
        tmp_path, envelope({"originalMessage": CAP}), status=status, max_response_bytes=bound
    )
    assert result.issues[0].reason == "CAPTURE_NOT_USABLE"
    assert not result.embedded_caps and result.binding.body is not None


def test_row_bound_preserves_envelope(tmp_path: Path) -> None:
    body = envelope(*([{}] * 1001))
    result = inspect(tmp_path, body)
    assert result.envelope == json.loads(body)
    assert result.issues[0].reason == "INVALID_OR_OVERSIZE_ROWS"
    assert not result.embedded_caps


@pytest.mark.parametrize("encoding", ["ISO-8859-1", "UTF-16", "ASCII"])
def test_encoding_conflict_keeps_derivative_without_repair(tmp_path: Path, encoding: str) -> None:
    cap = f'<?xml version="1.0" encoding="{encoding}"?>' + CAP.replace("fixture", "fixture-é")
    result = inspect(tmp_path, envelope({"originalMessage": cap}, {"originalMessage": CAP}))
    assert result.issues[0].reason == "DERIVED_ENCODING_CONFLICT"
    assert result.embedded_caps[0].derived_bytes == cap.encode("utf-8")
    assert result.embedded_caps[0].cap is None
    assert result.embedded_caps[1].cap is not None
    assert result.embedded_caps[1].cap.record is not None


def test_oversize_cap_preserves_parent_without_parsing(tmp_path: Path) -> None:
    cap = "x" * 5_000_001
    result = inspect(tmp_path, envelope({"originalMessage": cap}))
    assert result.issues[0].reason == "CAP_BODY_EXCEEDS_DECODER_BOUND"
    assert result.envelope is not None
    assert result.envelope["IpawsArchivedAlerts"][0]["originalMessage"] == cap
    assert not result.embedded_caps


def test_unknown_nws_shape_does_not_gain_body_context(tmp_path: Path) -> None:
    result = inspect(tmp_path, b'{"features":[]}', family="NWS")
    assert [i.reason for i in result.issues] == [
        "UNKNOWN_NWS_INDEX_SHAPE",
        "CAP_BODY_RECEIPTS_REQUIRED",
    ]
    assert not result.embedded_caps
