"""Clearly authored four-family operational walkthrough; no network, model or research data."""

import json
from datetime import UTC, datetime, timedelta
from pathlib import Path

from google.transit import gtfs_realtime_pb2

from saferev.cap import parse_cap_xml
from saferev.operations.contracts import FAMILIES, Family, Observation
from saferev.operations.domain import project_message
from saferev.operations.store import OperationalStore
from saferev.operations.worker import AuthoredControl, process_item
from saferev.sources import SOURCES, SourceBatch, _Feature, _wzdx_message
from saferev.transit import parse_transit


def authored_source(family: Family, version: int) -> tuple[Observation, bytes]:
    if version not in {1, 2}:
        raise ValueError("Authored walkthrough has two versions")
    base = datetime(2026, 11, 22, 12, tzinfo=UTC)
    sent = base + timedelta(hours=version)
    endpoint = next(source.endpoint for source in SOURCES if source.key == family)
    path = Path("AUTHORED_NOT_A_CAPTURE")
    if family in {"NWS", "IPAWS"}:
        reference = (
            ""
            if version == 1
            else (
                f"<references>AUTHORED-PROVIDER,AUTHORED-{family}-1,"
                f"{(base + timedelta(hours=1)).isoformat()}</references>"
            )
        )
        raw = (
            '<alert xmlns="urn:oasis:names:tc:emergency:cap:1.2">'
            f"<identifier>AUTHORED-{family}-{version}</identifier><sender>AUTHORED-PROVIDER</sender>"
            f"<sent>{sent.isoformat()}</sent><status>Actual</status>"
            f"<msgType>{'Alert' if version == 1 else 'Update'}</msgType><scope>Public</scope>"
            f"{reference}<info><language>en-US</language><category>Met</category>"
            f"<event>Authored warning</event><urgency>Immediate</urgency>"
            f"<severity>{'Severe' if version == 1 else 'Moderate'}</severity>"
            "<certainty>Observed</certainty>"
            "<effective>2026-11-22T12:00:00Z</effective><expires>2026-11-23T12:00:00Z</expires>"
            f"<headline>AUTHORED {family} example {version}</headline>"
            "<area><areaDesc>AUTHORED ZONE A</areaDesc></area></info></alert>"
        ).encode()
        message = parse_cap_xml(raw, path, source=family).model_copy(
            update={"source_url": endpoint, "archived": family == "IPAWS"},
        )
    elif family == "GTFS":
        feed = gtfs_realtime_pb2.FeedMessage()
        feed.header.gtfs_realtime_version = "2.0"
        feed.header.timestamp = int(sent.timestamp())
        entity = feed.entity.add()
        entity.id = "AUTHORED-SERVICE-1"
        entity.alert.informed_entity.add(route_id="AUTHORED-ROUTE", stop_id="AUTHORED-STOP")
        entity.alert.active_period.add(
            start=int(base.timestamp()), end=int((base + timedelta(days=1)).timestamp())
        )
        entity.alert.cause = gtfs_realtime_pb2.Alert.CONSTRUCTION
        entity.alert.effect = (
            gtfs_realtime_pb2.Alert.DETOUR
            if version == 1
            else gtfs_realtime_pb2.Alert.MODIFIED_SERVICE
        )
        entity.alert.header_text.translation.add(
            text=f"AUTHORED transit example {version}", language="en"
        )
        raw = feed.SerializeToString()
        message = parse_transit(raw, path, endpoint, 1)[0][0]
    else:
        feature: dict[str, object] = {
            "id": "AUTHORED-ROAD-1",
            "geometry": {"type": "LineString", "coordinates": [[-93.0, 42.0], [-93.1, 42.1]]},
            "properties": {
                "core_details": {
                    "event_type": "work-zone",
                    "road_names": ["AUTHORED ROAD"],
                    "direction": "eastbound",
                    "update_date": sent.isoformat(),
                },
                "vehicle_impact": "all-lanes-open",
                "event_status": "active",
                "start_date": base.isoformat(),
                "end_date": (base + timedelta(days=version)).isoformat(),
            },
        }
        raw = json.dumps({"features": [feature]}).encode()
        message = _wzdx_message(
            _Feature.model_validate(feature),
            SourceBatch(
                source="WZDX",
                fetched_at=sent,
                endpoint=endpoint,
                raw_path=path,
            ),
        )
    return project_message(message, raw, sent + timedelta(minutes=1), authored=True), raw


def authored_observation(family: Family, version: int) -> Observation:
    return authored_source(family, version)[0]


def run_demo(database: Path) -> OperationalStore:
    if database.exists():
        raise FileExistsError(
            "Demo requires a new database; retained evidence is never overwritten"
        )
    store = OperationalStore.create(database)
    for version in (1, 2):
        for family in FAMILIES:
            store.ingest(authored_observation(family, version))
        while item := store.claim(datetime.now(UTC)):
            process_item(store, item, AuthoredControl(), allow_apply=True)
    return store
