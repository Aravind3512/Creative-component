"""Cross-source normalization and failure boundaries, without live network access."""

import json
from datetime import UTC, datetime
from pathlib import Path

import httpx
import pytest
from google.transit import gtfs_realtime_pb2

from saferev.cap import CapIngestError, parse_cap_xml
from saferev.http import read_response
from saferev.sources import SourceError, fetch_source
from saferev.transit import parse_transit

FIXTURE = Path(__file__).parents[1] / "data/fixtures/sample_cap.xml"


def client_for(body: bytes, status: int = 200) -> httpx.Client:
    return httpx.Client(
        transport=httpx.MockTransport(lambda r: httpx.Response(status, content=body))
    )


def test_fema_preserves_archive_and_raw_envelope(tmp_path: Path) -> None:
    payload = json.dumps(
        {"IpawsArchivedAlerts": [{"originalMessage": FIXTURE.read_text()}]}
    ).encode()
    with client_for(payload) as client:
        batch = fetch_source("IPAWS", tmp_path, client=client)
    assert batch.raw_path.read_bytes() == payload
    message = batch.messages[0]
    assert message.archived and message.source == "IPAWS"
    assert message.raw_path.read_text() == FIXTURE.read_text()
    assert message.event_type == "Flood Warning"


def road_payload() -> bytes:
    return json.dumps(
        {
            "features": [
                {
                    "id": "road-1",
                    "properties": {
                        "core_details": {
                            "event_type": "work-zone",
                            "road_names": ["Road A"],
                            "direction": "eastbound",
                            "description": "Eastbound lane closed.",
                            "update_date": "2026-09-20T12:00:00Z",
                        },
                        "start_date": "2026-10-01T12:00:00Z",
                        "end_date": "2026-10-02T12:00:00Z",
                        "lanes": [{"order": 1, "status": "closed"}, {"order": 2, "status": "open"}],
                    },
                }
            ]
        }
    ).encode()


def test_road_scope_and_lanes_are_preserved(tmp_path: Path) -> None:
    with client_for(road_payload()) as client:
        message = fetch_source("WZDX", tmp_path, client=client).messages[0]
    assert message.headline == "Road A · eastbound"
    assert message.structured_fields["lanes"] == [
        {"order": 1, "status": "closed"},
        {"order": 2, "status": "open"},
    ]
    assert message.effective_at == datetime(2026, 10, 1, 12, tzinfo=UTC)


def transit_payload() -> bytes:
    feed = gtfs_realtime_pb2.FeedMessage()
    feed.header.gtfs_realtime_version = "2.0"
    feed.header.timestamp = 1_790_000_000
    entity = feed.entity.add()
    entity.id = "service-1"
    translation = entity.alert.header_text.translation.add()
    translation.text = "Route 5 bypasses Stop A."
    translation.language = "en"
    affected = entity.alert.informed_entity.add()
    affected.route_id, affected.stop_id = "5", "A"
    entity.alert.active_period.add(start=1_790_000_000, end=1_790_000_600)
    entity.alert.active_period.add(start=1_790_086_400, end=1_790_087_000)
    return feed.SerializeToString()


def test_transit_keeps_disjoint_windows_and_entity_scope(tmp_path: Path) -> None:
    with client_for(transit_payload()) as client:
        message = fetch_source("GTFS", tmp_path, client=client).messages[0]
    assert message.headline == "Route 5 bypasses Stop A."
    assert message.effective_at is None and message.expires_at is None
    assert len(message.structured_fields["active_period"]) == 2
    assert message.structured_fields["informed_entity"] == [{"route_id": "5", "stop_id": "A"}]


def test_invalid_protobuf_becomes_displayable_failure(tmp_path: Path) -> None:
    with client_for(b"not a protobuf feed") as client, pytest.raises(SourceError):
        fetch_source("GTFS", tmp_path, client=client)


def test_differential_feed_is_not_misread_as_complete(tmp_path: Path) -> None:
    feed = gtfs_realtime_pb2.FeedMessage()
    feed.ParseFromString(transit_payload())
    feed.header.incrementality = gtfs_realtime_pb2.FeedHeader.DIFFERENTIAL
    with pytest.raises(ValueError, match="Differential"):
        parse_transit(feed.SerializeToString(), tmp_path / "feed.pb", "https://example.org", 5)


@pytest.mark.parametrize("source", ["NWS", "IPAWS", "GTFS", "WZDX"])
def test_all_sources_handle_http_failure(source: str, tmp_path: Path) -> None:
    with client_for(b"unavailable", 503) as client, pytest.raises(SourceError):
        fetch_source(source, tmp_path, client=client)


def test_invalid_url_does_not_make_request(tmp_path: Path) -> None:
    with pytest.raises(SourceError, match="HTTPS"):
        fetch_source("GTFS", tmp_path, endpoint="http://example.org/alerts")


def test_cap_preserves_all_areas_and_rejects_overflow(tmp_path: Path) -> None:
    xml = FIXTURE.read_bytes().replace(
        b"</area>", b"</area><area><areaDesc>Second County</areaDesc></area>"
    )
    assert parse_cap_xml(xml, tmp_path).area_description == "Demo County; Second County"
    xml = xml.replace(
        b"demo@weather.gov,NWS-DEMO-001,2026-09-20T11:00:00-05:00",
        b" ".join([b"sender,id,time"] * 101),
    )
    with pytest.raises(CapIngestError, match="validation"):
        parse_cap_xml(xml, tmp_path)


def test_http_response_limit_is_enforced() -> None:
    with client_for(b"123456789") as client, pytest.raises(ValueError, match="exceeds"):
        read_response(client, "GET", "https://example.org", max_bytes=4)


def test_raw_write_failure_is_wrapped(tmp_path: Path) -> None:
    invalid_folder = tmp_path / "file"
    invalid_folder.write_text("not a directory")
    with client_for(road_payload()) as client, pytest.raises(SourceError):
        fetch_source("WZDX", invalid_folder, client=client)
