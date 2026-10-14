"""Receipt-to-metadata integration uses only mock HTTP and temporary stores."""

import hashlib
import json
import sqlite3
from datetime import UTC, datetime, timedelta
from pathlib import Path

import httpx
import pytest
from google.transit import gtfs_realtime_pb2 as g

import saferev.fresh_intake as intake
from saferev.capture_worker import CaptureConfig, CaptureWorker, FeedConfig, _process_lock
from saferev.group_registry import GroupRegistry
from saferev.mechanical_groups import _cap_node
from saferev.metadata_index import load_registered_index, screen_registered_intake

NOW = datetime(2026, 10, 14, 1, tzinfo=UTC)
CAP = (
    b'<alert xmlns="urn:oasis:names:tc:emergency:cap:1.2"><identifier>fixture</identifier>'
    b"<sender>issuer</sender><sent>2026-10-13T18:00:00-05:00</sent>"
    b"<status>Actual</status><msgType>Alert</msgType><scope>Public</scope>"
    b"<info><event>synthetic</event><area><areaDesc>fixture</areaDesc></area></info></alert>"
)


def gtfs():
    f = g.FeedMessage()
    f.header.gtfs_realtime_version = "2.0"
    f.header.timestamp = int(NOW.timestamp()) - 10
    e = f.entity.add(id="fixture")
    e.alert.header_text.translation.add(text="synthetic", language="en")
    e.alert.description_text.translation.add(text="fixture", language="en")
    e.alert.informed_entity.add(route_id="r", stop_id="s")
    return f.SerializeToString()


def wzdx():
    return json.dumps(
        {
            "type": "FeatureCollection",
            "road_event_feed_info": {
                "publisher": "Iowa DOT",
                "version": "4.0",
                "update_date": "2026-10-13T23:00:00Z",
                "data_sources": [{"data_source_id": "source", "organization_name": "fixture"}],
            },
            "features": [
                {
                    "type": "Feature",
                    "id": "event",
                    "geometry": {"type": "MultiPoint", "coordinates": [[0, 0], [1, 1]]},
                    "properties": {
                        "core_details": {
                            "event_type": "work-zone",
                            "data_source_id": "source",
                            "road_names": ["road"],
                            "direction": "eastbound",
                            "description": "fixture",
                            "update_date": "2026-10-13T22:00:00Z",
                        },
                        "start_date": "2026-10-14T00:00:00Z",
                        "end_date": "2026-10-15T00:00:00Z",
                        "start_date_accuracy": "estimated",
                        "end_date_accuracy": "estimated",
                        "beginning_accuracy": "estimated",
                        "ending_accuracy": "estimated",
                        "location_method": "unknown",
                        "vehicle_impact": "some-lanes-closed",
                        "lanes": [{"order": 1, "type": "general", "status": "closed"}],
                    },
                }
            ],
        }
    ).encode()


def cohort(tmp_path, family="NWS", body=None, status=200):
    if body is None:
        body = json.dumps(
            {
                "type": "FeatureCollection",
                "features": [{"id": "https://api.weather.gov/alerts/fixture"}],
            }
        ).encode()
    store = tmp_path / "capture"
    config = CaptureConfig(
        cohort_id="fresh-fixture",
        starts_at=NOW - timedelta(minutes=1),
        ends_at=NOW + timedelta(hours=1),
        live_enabled=True,
        feeds=[
            FeedConfig(
                family=f,
                publisher="Iowa DOT" if f == "WZDX" else "fixture",
                stream_id=f,
                endpoint=url,
                raw_format="pb" if f == "GTFS_RT" else "json",
                spec_context="source-declared; validate",
                static_feed_version="assertion-is-not-proof" if f == "GTFS_RT" else None,
            )
            for f, url in intake.ENDPOINTS.items()
        ],
    )
    worker = CaptureWorker(config, store)
    with httpx.Client(
        transport=httpx.MockTransport(lambda r: httpx.Response(status, content=body))
    ) as client:
        receipts = worker.cycle(client, clock=lambda: NOW)
    with sqlite3.connect(worker.db) as db:
        attempt = db.execute("SELECT id FROM attempts WHERE family=?", (family,)).fetchone()[0]
    assert len(receipts) == 4
    registry = GroupRegistry(tmp_path / "registry.jsonl")
    digest = hashlib.sha256((store / "config.json").read_bytes()).hexdigest()
    return store, attempt, digest, registry


def inspect(c):
    store, attempt, digest, registry = c
    return intake.inspect_fresh_capture(
        store,
        attempt,
        expected_config_sha256=digest,
        registry=registry,
        actor="test",
        session="synthetic-fixture",
    )


def test_nws_metadata_retains_body_gate_and_never_assigns(tmp_path):
    c = cohort(tmp_path)
    report = inspect(c)
    assert len(report.nodes) == 2 and report.status == "BOUND_STRUCTURAL_ONLY"
    assert report.nodes[1].possible_keys and report.nodes[1].version.fields.source_identity is None
    assert any(i.reason == "CAP_BODY_RECEIPTS_REQUIRED" for i in report.issues)
    assert all(
        not n.version.source_policy_ready and n.version.unresolved_membership for n in report.nodes
    )
    assert not report.automatic_assignment and report.benchmark_eligibility == "NOT_ASSESSED"
    assert all(e.kind == "ACCESS" for e in c[3].events())


def test_capture_store_unchanged_by_inspection(tmp_path):
    c = cohort(tmp_path)
    before = {p: p.read_bytes() for p in c[0].rglob("*") if p.is_file()}
    inspect(c)
    assert before == {p: p.read_bytes() for p in c[0].rglob("*") if p.is_file()}


def test_access_precedes_binding_and_decode(tmp_path, monkeypatch):
    c = cohort(tmp_path)
    bind = intake.bind_capture
    carrier = intake.inspect_cap_carrier

    def observed_bind(*args, **kwargs):
        assert c[3].events()[-1].kind == "ACCESS"
        return bind(*args, **kwargs)

    def observed_carrier(*args, **kwargs):
        materials = c[3].events()[-1].data["material_paths_hashes"]
        assert any("/raw/" in path for path in materials)
        return carrier(*args, **kwargs)

    monkeypatch.setattr(intake, "bind_capture", observed_bind)
    monkeypatch.setattr(intake, "inspect_cap_carrier", observed_carrier)
    inspect(c)


def test_ipaws_utf8_parent_field_and_body_hash_retained(tmp_path):
    c = cohort(
        tmp_path,
        "IPAWS",
        json.dumps({"IpawsArchivedAlerts": [{"originalMessage": CAP.decode()}]}).encode(),
    )
    r = inspect(c)
    n = r.nodes[1]
    assert n.version.fields.raw_sha256 == hashlib.sha256(CAP).hexdigest()
    assert n.version.raw_path.endswith("#/IpawsArchivedAlerts/0/originalMessage")
    assert n.version.fields.source_identity == ("issuer", "fixture", "2026-10-13T18:00:00-05:00")
    assert n.version.origin == "REAL_PUBLIC_CAPTURE" and n.version.exposure == "STRUCTURAL"
    assert n.copy_keys and len(r.material_hashes) == 2


def test_bad_ipaws_row_kept_and_later_row_survives(tmp_path):
    body = json.dumps(
        {"IpawsArchivedAlerts": [{"originalMessage": "\ud800"}, {"originalMessage": CAP.decode()}]}
    ).encode()
    r = inspect(cohort(tmp_path, "IPAWS", body))
    assert len(r.nodes) == 2 and r.issues
    assert "/1/" in r.nodes[1].version.raw_path


@pytest.mark.parametrize(
    "body", [b"{", b'{"features":[],"features":[]}', b"[]", b'{"features":null}']
)
def test_malformed_nws_keeps_carrier_failure_and_raw_container(tmp_path, body):
    r = inspect(cohort(tmp_path, body=body))
    assert r.status == "BOUND_STRUCTURAL_ONLY" and len(r.nodes) == 1 and r.issues


def test_gtfs_declared_config_static_version_is_not_context_proof(tmp_path):
    r = inspect(cohort(tmp_path, "GTFS_RT", gtfs()))
    assert any(i.reason == "STATIC_CONTEXT_UNKNOWN" for i in r.issues)
    n = r.nodes[1]
    assert n.version.fields.static_feed_version is None
    assert n.version.fields.source_spec == "2.0" and n.possible_keys and n.scope_key
    assert not n.version.source_policy_ready


def test_wzdx_distinct_clock_metadata_keys_and_scope(tmp_path):
    r = inspect(cohort(tmp_path, "WZDX", wzdx()))
    n = r.nodes[1]
    assert n.version.fields.source_spec == "4.0"
    assert n.version.fields.source_identity[:3] == ("fixture", "source", "event")
    assert n.native_version_keys and n.series_keys and n.scope_key
    assert not n.version.source_policy_ready


@pytest.mark.parametrize("family,body", [("GTFS_RT", b"invalid"), ("WZDX", b"{}")])
def test_bad_binary_or_road_body_is_retained_not_repaired(tmp_path, family, body):
    r = inspect(cohort(tmp_path, family, body))
    assert len(r.nodes) == 1 and r.issues


def test_non_success_capture_is_not_decoded(tmp_path):
    r = inspect(cohort(tmp_path, status=503))
    assert r.status == "CAPTURE_UNUSABLE" and not r.nodes
    assert r.retained_receipt["http_status"] == 503 and r.issues


def test_tampered_raw_cannot_produce_metadata(tmp_path):
    c = cohort(tmp_path)
    next((c[0] / "raw").iterdir()).write_bytes(b"tampered")
    r = inspect(c)
    assert r.status == "CAPTURE_UNUSABLE" and not r.nodes
    assert any("CONTENT_HASH" in i.reason for i in r.issues)


def test_wrong_pin_and_active_capture_fail_after_logging(tmp_path):
    c = cohort(tmp_path)
    with pytest.raises(ValueError, match="externally pinned"):
        intake.inspect_fresh_capture(
            c[0],
            c[1],
            expected_config_sha256="0" * 64,
            registry=c[3],
            actor="test",
            session="fixture",
        )
    assert c[3].events()
    with _process_lock(c[0] / "worker.lock"), pytest.raises(RuntimeError, match="Active capture"):
        inspect(c)


def test_legacy_folder_is_not_adopted_as_fresh(tmp_path):
    with pytest.raises(ValueError, match="exposed legacy"):
        intake.inspect_fresh_capture(
            Path("data/raw"),
            "fake",
            expected_config_sha256="0" * 64,
            registry=GroupRegistry(tmp_path / "registry"),
            actor="test",
            session="fixture",
        )


def test_receipt_bridge_screens_exposed_overlap_before_assignment(tmp_path):
    c = cohort(
        tmp_path,
        "IPAWS",
        json.dumps({"IpawsArchivedAlerts": [{"originalMessage": CAP.decode()}]}).encode(),
    )
    old = _cap_node(CAP, Path("exposed.xml"), "", "NWS")
    c[3].ingest([old.version], [], actor="test", role="fixture", session="temp")
    index = tmp_path / "index.jsonl"
    index.write_bytes(old.model_dump_json().encode() + b"\n")
    prior = load_registered_index(
        index,
        expected_sha256=hashlib.sha256(index.read_bytes()).hexdigest(),
        registry=c[3],
        actor="test",
        session="temp",
    )
    r = inspect(c)
    links = screen_registered_intake(prior, r.nodes, registry=c[3])
    assert any(e.kind == "EXACT_COPY" and old.version.record_id in (e.left, e.right) for e in links)
    components = c[3].ingest(
        [n.version for n in r.nodes], links, actor="test", role="fixture", session="temp"
    )
    assert all(component.status in ("development", "quarantined") for component in components)
    assert not any(e.kind == "ASSIGNMENT" for e in c[3].events())


def test_utf16_index_cannot_bypass_carrier_utf8_gate(tmp_path):
    body = json.dumps(
        {
            "type": "FeatureCollection",
            "features": [{"id": "https://api.weather.gov/alerts/fixture"}],
        }
    ).encode("utf-16")
    r = inspect(cohort(tmp_path, body=body))
    assert len(r.nodes) == 1 and r.issues


def test_tied_wzdx_event_clock_with_distinct_contents_is_blocked(tmp_path):
    first = inspect(cohort(tmp_path / "a", "WZDX", wzdx()))
    changed = json.loads(wzdx())
    changed["features"][0]["properties"]["core_details"]["description"] = "different fixture"
    second = inspect(cohort(tmp_path / "b", "WZDX", json.dumps(changed).encode()))
    registry = GroupRegistry(tmp_path / "combined.jsonl")
    nodes = [*first.nodes, *second.nodes]
    links = screen_registered_intake([], nodes, registry=registry)
    assert any(e.blocks_reservation for e in links)
    components = registry.ingest(
        [n.version for n in nodes], links, actor="test", role="fixture", session="temp"
    )
    assert all(c.status == "quarantined" for c in components)
    assert not any(e.kind == "ASSIGNMENT" for e in registry.events())


def test_unsupported_wzdx_version_is_not_labeled_four_zero(tmp_path):
    body = json.loads(wzdx())
    body["road_event_feed_info"]["version"] = "4.2"
    r = inspect(cohort(tmp_path, "WZDX", json.dumps(body).encode()))
    assert len(r.nodes) == 1
    assert any(i.reason == "UNSUPPORTED_WZDX_VERSION" for i in r.issues)
