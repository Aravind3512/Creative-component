"""WZDx version, provenance, independent clocks and conservative continuity."""

import copy
import hashlib
import json
from datetime import UTC, datetime

import pytest

from saferev.wzdx_policy import WzdxContext, WzdxSource, decode_wzdx, inspect_wzdx


def envelope(update="2026-10-13T00:00:00Z", description="fixture"):
    return {
        "type": "FeatureCollection",
        "road_event_feed_info": {
            "publisher": "fixture publisher",
            "version": "4.0",
            "update_date": "2026-10-13T03:00:00Z",
            "data_sources": [
                {"data_source_id": "source", "organization_name": "fixture organization"}
            ],
        },
        "features": [
            {
                "id": "event",
                "type": "Feature",
                "geometry": {"type": "MultiPoint", "coordinates": [[0, 0], [1, 1]]},
                "properties": {
                    "core_details": {
                        "event_type": "work-zone",
                        "data_source_id": "source",
                        "road_names": ["road"],
                        "direction": "eastbound",
                        "description": description,
                        "update_date": update,
                        "relationship": {"parents": ["related-not-predecessor"]},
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


def source(data, bound=True, publisher="fixture publisher"):
    body = json.dumps(data).encode()
    return WzdxSource(
        data=body,
        context=WzdxContext(
            publisher=publisher,
            stream_id="fixture stream",
            endpoint="https://example.org/feed",
            raw_path="fixture.json",
            raw_sha256=hashlib.sha256(body).hexdigest(),
            capture_id="fixture capture",
            retrieved_at=datetime(2026, 10, 13, 4, tzinfo=UTC),
            receipt_bound=bound,
            response_status=200,
            truncated=False,
        ),
    )


def test_fields_and_distinct_clocks_retained():
    e = envelope()
    e["features"][0]["extra"] = {"future": "retained"}
    r = decode_wzdx(source(e))
    f = r.features[0]
    assert not r.issues and not r.context_gaps and not f.issues
    assert f.raw_feature == e["features"][0] and f.event_end > f.event_start > f.event_update
    assert f.lifecycle == "NOT_ASSESSED" and f.lane_coverage == "NOT_INDEPENDENTLY_VERIFIED"


@pytest.mark.parametrize("version", ["4.2", "3.1", None])
def test_unknown_versions_not_converted(version):
    e = envelope()
    e["road_event_feed_info"]["version"] = version
    r = decode_wzdx(source(e))
    assert "UNSUPPORTED_WZDX_VERSION" in r.issues and r.raw_envelope == e and not r.features


@pytest.mark.parametrize(
    "mutation,issue",
    [
        (
            lambda e: e["features"][0]["properties"]["core_details"].update(data_source_id="other"),
            "SOURCE_ID_NOT_IN_SAME_ENVELOPE",
        ),
        (
            lambda e: e["features"][0]["geometry"].update(type="Polygon"),
            "GEOMETRY_TYPE_UNSUPPORTED_4_0",
        ),
        (
            lambda e: e["features"][0]["geometry"].update(coordinates=[[200, 0], [0, 0]]),
            "INVALID_WGS84_LONGITUDE_LATITUDE",
        ),
        (
            lambda e: e["features"][0]["properties"]["lanes"].append(
                {"order": 1, "type": "general", "status": "open"}
            ),
            "LANE_ORDER_NOT_CONTIGUOUS_UNIQUE",
        ),
        (
            lambda e: e["features"][0]["properties"].update(start_date="2026-10-16T00:00:00Z"),
            "EVENT_INTERVAL_REVERSED",
        ),
        (
            lambda e: e["features"][0]["properties"]["core_details"].update(
                update_date="2026-10-13T05:00:00Z"
            ),
            "EVENT_UPDATE_AFTER_FEED_GENERATION",
        ),
        (
            lambda e: e["features"][0]["properties"]["lanes"][0].update(status="invented"),
            "LANE_STATUS_ENUM_INVALID",
        ),
        (
            lambda e: e["features"][0]["properties"]["core_details"].update(direction="unknown"),
            "DIRECTION_UNSUPPORTED",
        ),
    ],
)
def test_retained_field_failures(mutation, issue):
    e = envelope()
    mutation(e)
    r = decode_wzdx(source(e))
    assert issue in r.features[0].issues and r.raw_envelope == e


def test_missing_event_clock_does_not_use_feed_clock():
    e = envelope()
    del e["features"][0]["properties"]["core_details"]["update_date"]
    r = decode_wzdx(source(e))
    f = r.features[0]
    assert f.event_update is None and any("INVALID_OR_MISSING_UTC_CLOCK" in i for i in f.issues)
    assert r.feed_generated is not None


def test_unknown_capture_and_publisher_block_order():
    r = decode_wzdx(source(envelope(), bound=False, publisher="other"))
    assert set(r.context_gaps) == {"CAPTURE_RECEIPT_UNBOUND", "PUBLISHER_BINDING_MISMATCH"}
    assert not inspect_wzdx(
        [source(envelope(), bound=False), source(envelope(description="new"))]
    ).candidates


def test_feed_clock_cannot_repair_tied_event_clock():
    a = envelope()
    b = envelope(description="changed")
    b["road_event_feed_info"]["update_date"] = "2026-10-13T03:30:00Z"
    r = inspect_wzdx([source(a), source(b)])
    assert (
        r.candidates[0].disposition == "CLOCK_CONTENT_CONFLICT"
        and not r.candidates[0].source_order_eligible
    )
    b["features"][0]["properties"]["core_details"]["update_date"] = "2026-10-13T01:00:00Z"
    assert inspect_wzdx([source(a), source(b)]).candidates[0].source_order_eligible


def test_repeat_confirmation_and_stale_are_not_new_pairs():
    a = envelope()
    b = envelope("2026-10-13T01:00:00Z")
    r = inspect_wzdx(
        [
            source(a),
            source(copy.deepcopy(a)),
            source(b),
            source(envelope("2026-10-12T00:00:00Z", "stale")),
        ]
    )
    assert [c.disposition for c in r.candidates] == [
        "REPEAT",
        "CLOCK_ONLY_OBSERVATION",
        "REGRESSED_CLOCK",
    ]
    assert not any(c.source_order_eligible for c in r.candidates)


def test_tie_conflict_retroactively_blocks_prior_edge():
    r = inspect_wzdx(
        [
            source(envelope("2026-10-12T00:00:00Z", "old")),
            source(envelope(description="A")),
            source(envelope(description="B")),
            source(envelope("2026-10-13T02:00:00Z", "new")),
        ]
    )
    assert len(r.candidates) == 1 and r.candidates[0].disposition == "CLOCK_CONTENT_CONFLICT"
    assert not r.candidates[0].source_order_eligible
    assert "TIED_EVENT_CLOCK_DIFFERENT_CONTENT" in r.snapshots[1].features[0].issues


def test_absence_and_reappearance_disclose_gap():
    empty = envelope()
    empty["features"] = []
    r = inspect_wzdx(
        [source(envelope()), source(empty), source(envelope("2026-10-13T02:00:00Z", "new"))]
    )
    assert len(r.candidates) == 1 and r.candidates[0].issues == [
        "OBSERVATION_GAP_PRESENT_NO_REMOVAL_INFERENCE"
    ]
    assert r.candidates[0].semantic_status == "NOT_ASSESSED"


def test_direction_drift_and_changed_ids_do_not_supply_lineage():
    a = envelope()
    b = envelope("2026-10-13T01:00:00Z", "new")
    b["features"][0]["properties"]["core_details"]["direction"] = "westbound"
    r = inspect_wzdx([source(a), source(b)])
    assert (
        r.candidates[0].disposition == "SCOPE_DRIFT" and not r.candidates[0].source_order_eligible
    )
    b["features"][0]["id"] = "another-event"
    assert not inspect_wzdx([source(a), source(b)]).candidates


def test_duplicate_ids_and_unchecked_hash_change_fail():
    e = envelope()
    e["features"].append(copy.deepcopy(e["features"][0]))
    assert "DUPLICATE_EVENT_IDS" in decode_wzdx(source(e)).issues
    assert decode_wzdx(source(envelope()).model_copy(update={"data": b"changed"})).issues == [
        "RAW_HASH_MISMATCH"
    ]


def test_non_json_constants_and_duplicate_keys_fail():
    for body in (b'{"x":NaN}', b'{"type":"FeatureCollection","type":"other"}'):
        s = source(envelope())
        s = s.model_copy(
            update={
                "data": body,
                "context": s.context.model_copy(
                    update={"raw_sha256": hashlib.sha256(body).hexdigest()}
                ),
            }
        )
        assert decode_wzdx(s).issues


def test_malformed_feature_does_not_erase_next_valid_feature():
    e = envelope()
    e["features"].append(copy.deepcopy(e["features"][0]))
    e["features"][1]["id"] = "valid-other"
    e["features"][0]["properties"]["core_details"]["direction"] = ["invalid"]
    r = decode_wzdx(source(e))
    assert len(r.features) == 2 and r.features[0].issues
    assert not r.features[1].issues
