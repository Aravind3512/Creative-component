"""Authored/offline batch projection; no real source bytes or network calls."""

import dataclasses
import hashlib
import json
from datetime import timedelta

import httpx
import pytest

from saferev.operations.collection import prepare_batch, validate_batch, write_bundle
from saferev.operations.collection_demo import authored_batch, run_collection_demo
from saferev.operations.contracts import FAMILIES
from saferev.operations.demo import authored_source
from saferev.operations.domain import verify_raw_observation


@pytest.mark.parametrize("family", FAMILIES)
def test_all_four_carriers_prepare_unique_exact_source_observations(family, tmp_path):
    batch = authored_batch(family, 1)
    row = batch.manifest.rows[0]
    assert row.status == "PREPARED" and row.observation.material == "AUTHORED"
    assert batch.manifest.candidate_records == 1 and not batch.manifest.omitted_records
    assert verify_raw_observation(row.observation, batch.objects[row.raw.sha256]) == row.observation
    validate_batch(batch)
    path = write_bundle(batch, tmp_path / "bundle")
    assert json.loads(path.read_text())["model_calls"] == 0
    assert (path.parent / "raw" / batch.manifest.carrier.sha256).read_bytes() == batch.carrier
    with pytest.raises(FileExistsError):
        write_bundle(batch, path.parent)


def test_nws_index_without_cap_retains_context_request_instead_of_synthesizing_fields():
    original = authored_batch("NWS", 1)
    batch = prepare_batch("NWS", original.carrier, original.manifest.collected_at, authored=True)
    row = batch.manifest.rows[0]
    assert row.status == "CONTEXT_REQUIRED" and row.observation is None
    assert row.source_url == original.bodies[0].url
    assert row.issue == "ADVERTISED_CAP_BODY_REQUIRED"


@pytest.mark.parametrize("corruption", ["id", "sender", "sent", "url", "clock", "xml"])
def test_nws_wrong_or_stale_advertised_body_is_not_prepared(corruption):
    original = authored_batch("NWS", 1)
    value = json.loads(original.carrier)
    body = original.bodies[0]
    if corruption in {"id", "sender", "sent"}:
        value["features"][0]["properties"][corruption] = "WRONG"
    elif corruption == "url":
        body = body.model_copy(update={"raw": authored_source("NWS", 2)[1]})
    elif corruption == "clock":
        body = body.model_copy(update={"collected_at": body.collected_at - timedelta(seconds=1)})
    else:
        body = body.model_copy(update={"raw": b"<broken>"})
    batch = prepare_batch(
        "NWS",
        json.dumps(value).encode(),
        original.manifest.collected_at,
        nws_bodies=(body,),
        authored=True,
    )
    assert batch.manifest.rows[0].status == "REJECTED"
    assert batch.manifest.rows[0].observation is None


def test_nws_unadvertised_extra_body_is_denied_without_any_request():
    original = authored_batch("NWS", 1)
    other = authored_batch("NWS", 2).bodies[0]
    with pytest.raises(ValueError, match="not advertised"):
        prepare_batch(
            "NWS",
            original.carrier,
            original.manifest.collected_at,
            nws_bodies=(other,),
            authored=True,
        )


def test_ipaws_bad_row_does_not_erase_next_good_row_or_original_carrier():
    original = authored_batch("IPAWS", 1)
    value = json.loads(original.carrier)
    value["IpawsArchivedAlerts"].insert(0, {"originalMessage": "<broken>"})
    raw = json.dumps(value).encode()
    batch = prepare_batch("IPAWS", raw, original.manifest.collected_at, authored=True)
    assert [row.status for row in batch.manifest.rows] == ["REJECTED", "PREPARED"]
    assert batch.objects[batch.manifest.carrier.sha256] == raw
    row = batch.manifest.rows[1]
    assert row.transform == "JSON_STRING_TO_UTF8" and row.observation.archived
    assert row.selector == "/IpawsArchivedAlerts/1/originalMessage"


def test_ipaws_declared_encoding_is_never_silently_rewritten():
    original = authored_batch("IPAWS", 1)
    value = json.loads(original.carrier)
    value["IpawsArchivedAlerts"][0]["originalMessage"] = (
        '<?xml version="1.0" encoding="ISO-8859-1"?>'
        + value["IpawsArchivedAlerts"][0]["originalMessage"]
    )
    batch = prepare_batch(
        "IPAWS", json.dumps(value).encode(), original.manifest.collected_at, authored=True
    )
    assert batch.manifest.rows[0].status == "REJECTED"
    assert any(b"ISO-8859-1" in value for value in batch.objects.values())


def test_wzdx_record_failure_and_omitted_prefix_are_accounted_without_retraction():
    original = authored_batch("WZDX", 1)
    value = json.loads(original.carrier)
    value["features"].insert(0, {"id": "AUTHORED_BAD", "properties": {}})
    value["features"].append({"id": "AUTHORED_OMITTED", "properties": {}})
    batch = prepare_batch(
        "WZDX", json.dumps(value).encode(), original.manifest.collected_at, limit=2, authored=True
    )
    assert [row.status for row in batch.manifest.rows] == ["REJECTED", "PREPARED"]
    assert batch.manifest.candidate_records == 3 and batch.manifest.omitted_records == 1
    assert batch.manifest.rows[1].raw == batch.manifest.carrier


@pytest.mark.parametrize("family", ["NWS", "WZDX"])
def test_duplicate_identity_outside_selected_prefix_cannot_be_prepared(family):
    original = authored_batch(family, 1)
    value = json.loads(original.carrier)
    value["features"].append(value["features"][0])
    batch = prepare_batch(
        family, json.dumps(value).encode(), original.manifest.collected_at, limit=1, authored=True
    )
    assert batch.manifest.rows[0].status == "REJECTED"
    assert batch.manifest.omitted_records == 1


@pytest.mark.parametrize("family", FAMILIES)
def test_bad_carrier_is_retained_with_explicit_batch_failure(family):
    at = authored_source(family, 1)[0].collected_at
    batch = prepare_batch(family, b"INVALID", at)
    assert not batch.manifest.rows and batch.manifest.issues
    assert batch.objects[hashlib.sha256(b"INVALID").hexdigest()] == b"INVALID"
    assert batch.manifest.material == "OPERATIONAL_CAPTURE"
    assert not batch.manifest.execution_authorized


@pytest.mark.parametrize(
    "family,key", [("NWS", "features"), ("IPAWS", "IpawsArchivedAlerts"), ("WZDX", "features")]
)
def test_empty_feeds_create_no_cancellation_or_model_work(family, key):
    at = authored_source(family, 1)[0].collected_at
    payload = {key: []}
    if family == "NWS":
        payload["type"] = "FeatureCollection"
    batch = prepare_batch(family, json.dumps(payload).encode(), at)
    assert not batch.manifest.rows and batch.manifest.candidate_records == 0
    assert not batch.manifest.issues and batch.manifest.model_calls == 0


@pytest.mark.parametrize("corruption", ["fields", "object", "extra"])
def test_modified_batch_cannot_be_saved_as_verified(corruption, tmp_path):
    batch = authored_batch("WZDX", 1)
    if corruption == "fields":
        batch.manifest.rows[0].observation.fields["event_status"] = "UNBOUND"
    elif corruption == "object":
        batch.objects[batch.manifest.carrier.sha256] = b"WRONG"
    else:
        batch = dataclasses.replace(batch, objects={**batch.objects, "a" * 64: b"EXTRA"})
    with pytest.raises(ValueError):
        write_bundle(batch, tmp_path / "bad")
    assert not (tmp_path / "bad").exists()


def test_complete_authored_collection_walkthrough_has_no_http_or_overwrite(monkeypatch, tmp_path):
    def forbidden(*args, **kwargs):
        raise AssertionError("No HTTP client allowed")

    monkeypatch.setattr(httpx.Client, "__init__", forbidden)
    path = tmp_path / "demo"
    report = run_collection_demo(path)
    assert report["versions"] == 8 and report["actual_model_calls"] == 0
    public = json.loads((path / "public.json").read_text())
    assert len(public["records"]) == 8 and all(
        r["material"] == "AUTHORED" for r in public["records"]
    )
    assert all(r["status"] == "APPLIED" for r in public["records"])
    with pytest.raises(FileExistsError):
        run_collection_demo(path)


@pytest.mark.parametrize("family", FAMILIES)
def test_saved_bundle_roundtrip_reparses_external_hash_bound_source(family, tmp_path):
    from saferev.operations.collection import read_bundle

    batch = authored_batch(family, 1)
    path = write_bundle(batch, tmp_path / "bundle")
    sha = hashlib.sha256(path.read_bytes()).hexdigest()
    assert read_bundle(path.parent, expected_manifest_sha256=sha) == batch
    with pytest.raises(ValueError, match="external manifest pin"):
        read_bundle(path.parent, expected_manifest_sha256="f" * 64)


@pytest.mark.parametrize("corruption", ["bytes", "missing", "extra", "symlink", "material"])
def test_saved_bundle_rejects_changed_or_unbound_source(corruption, tmp_path):
    from saferev.operations.collection import read_bundle

    batch = authored_batch("IPAWS", 1)
    path = write_bundle(batch, tmp_path / "bundle")
    sha = hashlib.sha256(path.read_bytes()).hexdigest()
    raw_dir = path.parent / "raw"
    raw = raw_dir / batch.manifest.rows[0].raw.sha256
    if corruption == "bytes":
        raw.write_bytes(b"WRONG")
    elif corruption == "missing":
        raw.unlink()
    elif corruption == "extra":
        (raw_dir / ("f" * 64)).write_bytes(b"EXTRA")
    elif corruption == "symlink":
        copy = tmp_path / "bytes"
        copy.write_bytes(raw.read_bytes())
        raw.unlink()
        raw.symlink_to(copy)
    else:
        value = json.loads(path.read_text())
        value["material"] = "OPERATIONAL_CAPTURE"
        path.write_text(json.dumps(value))
    with pytest.raises(ValueError):
        read_bundle(path.parent, expected_manifest_sha256=sha)


def test_transit_selector_uses_original_protobuf_entity_position():
    from google.transit import gtfs_realtime_pb2

    original = authored_batch("GTFS", 1)
    feed = gtfs_realtime_pb2.FeedMessage()
    feed.ParseFromString(original.carrier)
    original_alert = feed.entity[0].SerializeToString()
    feed.ClearField("entity")
    feed.entity.add(id="AUTHORED_NON_ALERT").trip_update.trip.trip_id = "AUTHORED_TRIP"
    feed.entity.add().ParseFromString(original_alert)
    batch = prepare_batch(
        "GTFS", feed.SerializeToString(), original.manifest.collected_at, authored=True
    )
    assert batch.manifest.envelope_records == 2 and batch.manifest.candidate_records == 1
    assert batch.manifest.rows[0].selector == "/entity/1/alert"


@pytest.mark.parametrize("mutation", ["differential", "duplicate", "empty"])
def test_transit_full_snapshot_boundary_and_duplicate_identity(mutation):
    from google.transit import gtfs_realtime_pb2

    original = authored_batch("GTFS", 1)
    feed = gtfs_realtime_pb2.FeedMessage()
    feed.ParseFromString(original.carrier)
    if mutation == "differential":
        feed.header.incrementality = feed.header.DIFFERENTIAL
    elif mutation == "duplicate":
        feed.entity.add().CopyFrom(feed.entity[0])
    else:
        feed.ClearField("entity")
    batch = prepare_batch(
        "GTFS", feed.SerializeToString(), original.manifest.collected_at, authored=True
    )
    if mutation == "differential":
        assert batch.manifest.issues and not batch.manifest.rows
    elif mutation == "duplicate":
        assert all(row.status == "REJECTED" for row in batch.manifest.rows)
    else:
        assert not batch.manifest.rows and not batch.manifest.issues


@pytest.mark.parametrize("limit", [0, 21, True, "1"])
def test_invalid_selection_limit_is_rejected_before_projection(limit):
    batch = authored_batch("WZDX", 1)
    with pytest.raises(ValueError, match="one to twenty"):
        prepare_batch("WZDX", batch.carrier, batch.manifest.collected_at, limit=limit)


@pytest.mark.parametrize(
    "family,payload",
    [
        ("NWS", b'{"type":"FeatureCollection","features":[],"features":[]}'),
        ("IPAWS", b'{"IpawsArchivedAlerts":[],"extra":NaN}'),
        ("WZDX", b"[]"),
    ],
)
def test_invalid_json_shapes_and_duplicate_keys_are_retained_as_failed_envelopes(family, payload):
    at = authored_source(family, 1)[0].collected_at
    batch = prepare_batch(family, payload, at)
    assert batch.manifest.issues and not batch.manifest.rows
    assert payload in batch.objects.values()


@pytest.mark.parametrize(
    "family,key,rows",
    [
        ("NWS", "features", 1001),
        ("IPAWS", "IpawsArchivedAlerts", 1001),
        ("WZDX", "features", 10001),
    ],
)
def test_whole_envelope_bounds_are_checked_before_any_selected_record(family, key, rows):
    at = authored_source(family, 1)[0].collected_at
    payload = {key: [{}] * rows, "type": "FeatureCollection"}
    batch = prepare_batch(family, json.dumps(payload).encode(), at, limit=1)
    assert batch.manifest.issues and not batch.manifest.rows


def test_oversized_root_and_attachment_inputs_fail_before_parsing():
    batch = authored_batch("NWS", 1)
    with pytest.raises(ValueError, match="oversized carrier"):
        prepare_batch("NWS", b"x" * 20_000_001, batch.manifest.collected_at)
    body = batch.bodies[0]
    with pytest.raises(ValueError):
        prepare_batch(
            "NWS",
            batch.carrier,
            batch.manifest.collected_at,
            nws_bodies=(body.model_copy(update={"raw": b"x" * 5_000_001}),),
        )
    with pytest.raises(ValueError, match="Aware"):
        prepare_batch("NWS", batch.carrier, batch.manifest.collected_at.replace(tzinfo=None))


def test_empty_feed_leaves_existing_authored_catalog_and_history_unchanged(tmp_path):
    from datetime import UTC, datetime

    from saferev.operations.store import OperationalStore
    from saferev.operations.worker import AuthoredControl, process_item

    batch = authored_batch("WZDX", 1)
    store = OperationalStore.create(tmp_path / "operational.sqlite")
    store.ingest(batch.manifest.rows[0].observation)
    process_item(store, store.claim(datetime.now(UTC)), AuthoredControl(), allow_apply=True)
    before = store.path.read_bytes()
    empty = prepare_batch("WZDX", b'{"features":[]}', batch.manifest.collected_at, authored=True)
    for row in empty.manifest.rows:
        if row.observation:
            store.ingest(row.observation)
    assert store.path.read_bytes() == before
    assert store.snapshot(datetime.now(UTC)).records[0].status == "APPLIED"
