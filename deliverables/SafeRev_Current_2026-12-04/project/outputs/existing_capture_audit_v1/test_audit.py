"""Controlled boundary checks; fixtures do not contribute to real-data coverage."""

import json
from pathlib import Path

import pytest
from audit import Snapshot, compare_snapshots, decode_snapshot
from google.transit import gtfs_realtime_pb2
from pydantic import ValidationError


def test_tied_feed_clock_retains_conflict_without_eligible_order() -> None:
    report = compare_snapshots([
        Snapshot(path="a", family="GTFS_RT", clock=1, content={"id": "old"}),
        Snapshot(path="b", family="GTFS_RT", clock=1, content={"id": "new"}),
    ])
    row = report["adjacent_observation_comparisons"][0]
    assert row["changed_records"] == 1
    assert row["feed_clock_strictly_increases"] is False
    assert row["quota_eligibility"] == "NOT_ASSESSED"


def test_absence_and_repeated_content_are_not_changes_or_resolution() -> None:
    report = compare_snapshots([
        Snapshot(path="a", family="GTFS_RT", clock=1, content={"x": "same", "y": "old"}),
        Snapshot(path="b", family="GTFS_RT", clock=2, content={"x": "same"}),
    ])
    row = report["adjacent_observation_comparisons"][0]
    assert row["changed_records"] == 0
    assert row["absent_from_next_observation"] == 1
    assert row["incident_resolution"] == "NOT_ASSESSED"


@pytest.mark.parametrize("later,field", [
    ("2026-01-01T00:00:00Z", "changed_with_tied_event_clock"),
    ("2025-01-01T00:00:00Z", "changed_with_regressed_event_clock"),
    ("bad", "changed_with_unknown_event_clock"),
])
def test_feed_order_does_not_repair_event_clock(later: str, field: str) -> None:
    report = compare_snapshots([
        Snapshot(path="a", family="WZDX", clock=1, content={"id": "old"},
                 event_clocks={"id": "2026-01-01T00:00:00Z"}),
        Snapshot(path="b", family="WZDX", clock=2, content={"id": "new"},
                 event_clocks={"id": later}),
    ])
    assert report["adjacent_observation_comparisons"][0][field] == 1


def test_unknown_gtfs_static_version_stays_unknown(tmp_path: Path) -> None:
    feed = gtfs_realtime_pb2.FeedMessage()
    feed.header.gtfs_realtime_version = "2.0"
    feed.header.timestamp = 1
    p = tmp_path / "feed.pb"
    p.write_bytes(feed.SerializeToString())
    assert decode_snapshot(p).metadata["static_feed_version"] is None


def test_duplicate_gtfs_id_is_not_silently_overwritten(tmp_path: Path) -> None:
    feed = gtfs_realtime_pb2.FeedMessage()
    feed.header.gtfs_realtime_version = "2.0"
    feed.header.timestamp = 1
    for _ in range(2):
        item = feed.entity.add()
        item.id = "same"
        item.alert.cause = 1
    p = tmp_path / "feed.pb"
    p.write_bytes(feed.SerializeToString())
    with pytest.raises(ValueError, match="duplicate"):
        decode_snapshot(p)


def test_wzdx_naive_source_clock_fails(tmp_path: Path) -> None:
    p = tmp_path / "feed.json"
    p.write_text(json.dumps({"road_event_feed_info": {
        "publisher": "author", "update_date": "2026-01-01T00:00:00"}, "features": []}))
    with pytest.raises(ValueError, match="offset"):
        decode_snapshot(p)


def test_unchecked_snapshot_copy_is_revalidated() -> None:
    invalid = Snapshot(path="a", family="GTFS_RT", clock=1, content={}).model_copy(
        update={"content": []}
    )
    with (
        pytest.warns(UserWarning, match="Pydantic serializer warnings"),
        pytest.raises(ValidationError),
    ):
        compare_snapshots([invalid])
