"""Tests for offline CAP normalization and bounded NWS ingestion."""

from pathlib import Path

import httpx
import pytest

from saferev.cap import CapIngestError, fetch_live_cap, parse_cap_xml, save_raw_cap
from saferev.chains import inspect_references

FIXTURE = Path("data/fixtures/sample_cap.xml")


def header_only_cap(message_type: str = "Cancel") -> bytes:
    return (
        '<alert xmlns="urn:oasis:names:tc:emergency:cap:1.2">'
        '<identifier>cancel-001</identifier><sender>demo@weather.gov</sender>'
        '<sent>2026-09-20T13:00:00-05:00</sent><status>Actual</status>'
        f'<msgType>{message_type}</msgType><scope>Public</scope>'
        '<references>demo@weather.gov,NWS-DEMO-002,2026-09-20T12:00:00-05:00</references>'
        '</alert>'
    ).encode()


def test_header_only_cancel_preserves_reference_without_inventing_alert_text() -> None:
    previous = parse_cap_xml(FIXTURE.read_bytes(), FIXTURE)
    cancel = parse_cap_xml(header_only_cap(), Path("cancel.xml"))

    assert cancel.message_type == "Cancel"
    assert cancel.structured_fields["info_present"] is False
    assert cancel.headline is None and cancel.description is None
    assert cancel.event_type == "CAP cancellation"
    assert cancel.references == [
        "demo@weather.gov,NWS-DEMO-002,2026-09-20T12:00:00-05:00"
    ]
    inspection = inspect_references([previous, cancel])
    assert len(inspection.messages) == 2
    assert len(inspection.links) == 1
    assert all("cancel-001" not in issue for issue in inspection.issues)


def test_header_only_non_cancel_still_requires_info_block() -> None:
    with pytest.raises(CapIngestError, match="no info block"):
        parse_cap_xml(header_only_cap("Alert"), Path("alert.xml"))


def test_cap_fixture_normalizes_required_fields_without_mutation() -> None:
    xml_bytes = FIXTURE.read_bytes()

    normalized = parse_cap_xml(xml_bytes, FIXTURE)

    assert normalized.message_id == "NWS-DEMO-002"
    assert normalized.message_type == "Update"
    assert normalized.references == ["demo@weather.gov,NWS-DEMO-001,2026-09-20T11:00:00-05:00"]
    assert normalized.severity == "Severe"
    assert normalized.area_description == "Demo County"
    assert normalized.description == "Flood waters are affecting low-lying roads."
    assert FIXTURE.read_bytes() == xml_bytes


@pytest.mark.parametrize(
    "xml_bytes",
    [
        b"<not-xml",
        b'<alert xmlns="urn:example:wrong"><identifier>x</identifier></alert>',
        b'<alert xmlns="urn:oasis:names:tc:emergency:cap:1.2"></alert>',
    ],
)
def test_invalid_cap_fails_closed(xml_bytes: bytes) -> None:
    with pytest.raises(CapIngestError):
        parse_cap_xml(xml_bytes, Path("unused.xml"))


def test_raw_cap_storage_is_content_addressed_and_immutable(tmp_path: Path) -> None:
    xml_bytes = FIXTURE.read_bytes()

    first_path, first_checksum = save_raw_cap(xml_bytes, tmp_path, "unsafe/id")
    second_path, second_checksum = save_raw_cap(xml_bytes, tmp_path, "unsafe/id")

    assert first_path == second_path
    assert first_checksum == second_checksum
    assert first_path.read_bytes() == xml_bytes
    assert first_path.name.startswith("unsafe-id-")


def test_fetch_live_cap_uses_index_then_preserves_exact_xml(tmp_path: Path) -> None:
    xml_bytes = FIXTURE.read_bytes()
    alert_url = "https://api.weather.gov/alerts/alert-123"
    requests: list[httpx.Request] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        if str(request.url).startswith("https://api.weather.gov/alerts/active"):
            return httpx.Response(200, json={"features": [{"id": alert_url}]})
        return httpx.Response(
            200,
            content=xml_bytes,
            headers={"content-type": "application/cap+xml"},
        )

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        raw, normalized = fetch_live_cap(tmp_path, "tx", client=client)

    assert len(requests) == 2
    assert requests[0].url.params["area"] == "TX"
    assert requests[1].headers["accept"] == "application/cap+xml"
    assert raw.source_message_id == "alert-123"
    assert raw.raw_path.read_bytes() == xml_bytes
    assert normalized.raw_path == raw.raw_path


def test_fetch_rejects_invalid_state_without_request(tmp_path: Path) -> None:
    with pytest.raises(CapIngestError, match="two letters"):
        fetch_live_cap(tmp_path, "Texas")
