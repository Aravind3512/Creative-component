"""Source-specific snapshot diagnostics and conservative GTFS ordering, offline."""

import hashlib
from datetime import UTC, datetime

import pytest
from google.transit import gtfs_realtime_pb2 as g

from saferev.gtfs_policy import GtfsContext, GtfsSource, StaticScope, decode_gtfs, inspect_gtfs


def feed(timestamp: int = 10, text: str = "fixture", entity_id: str = "a"):
    f = g.FeedMessage()
    f.header.gtfs_realtime_version = "2.0"
    f.header.timestamp = timestamp
    f.header.feed_version = "fixture-v1"
    e = f.entity.add(id=entity_id)
    e.alert.header_text.translation.add(text=text, language="en")
    e.alert.description_text.translation.add(text="fixture description", language="en")
    e.alert.informed_entity.add(agency_id="agency", route_id="route", stop_id="stop")
    return f


def source(
    f, *, static: bool = True, bound: bool = True, publisher: str = "fixture", arrival: int = 100
):
    data = f.SerializeToString()
    scope = (
        StaticScope(
            dataset_id="fixture",
            feed_version="fixture-v1",
            zip_sha256="0" * 64,
            context_receipt_sha256="1" * 64,
            realtime_endpoint="https://example.org/feed",
            valid_from=datetime.fromtimestamp(0, UTC),
            valid_until=datetime.fromtimestamp(1000, UTC),
            proof="REALTIME_VERSION_MATCH",
        )
        if static
        else None
    )
    return GtfsSource(
        data=data,
        context=GtfsContext(
            publisher=publisher,
            stream_id="fixture",
            endpoint="https://example.org/feed",
            raw_path="fixture.pb",
            raw_sha256=hashlib.sha256(data).hexdigest(),
            capture_id="fixture",
            retrieved_at=datetime.fromtimestamp(arrival, UTC),
            receipt_bound=bound,
            truncated=False,
            response_status=200,
            static=scope,
        ),
    )


def test_all_selectors_and_periods_preserved() -> None:
    f = feed()
    f.entity[0].alert.informed_entity.add(
        agency_id="agency", route_id="other", stop_id="other-stop"
    )
    f.entity[0].alert.active_period.add(start=0, end=3)
    f.entity[0].alert.active_period.add(start=8)
    result = decode_gtfs(source(f))
    assert result.complete_bound_feed
    e = result.entities[0]
    assert len(e.alert["informed_entity"]) == 2
    assert e.alert["active_period"] == [{"start": "0", "end": "3"}, {"start": "8"}]
    assert e.selector_semantics == "OR_OF_COMPLETE_CONJUNCTIONS"
    assert e.period_basis == "DISPLAY_ONLY" and e.service_restored == "NOT_ASSESSED"


def test_new_periods_ignore_deprecated_active_without_erasing_it() -> None:
    f = feed()
    a = f.entity[0].alert
    a.active_period.add(start=5, end=2)
    a.communication_period.add(start=0, end=10)
    a.impact_period.add(start=2, end=4)
    r = decode_gtfs(source(f))
    e = r.entities[0]
    assert r.complete_bound_feed and e.period_basis == "COMMUNICATION_IMPACT"
    assert e.ignored_display_period_issues and "active_period" in e.alert


@pytest.mark.parametrize("start,end", [(0, 11), (None, 4), (2, None)])
def test_impact_containment_failure(start, end) -> None:
    f = feed()
    a = f.entity[0].alert
    a.communication_period.add(start=0, end=10)
    p = a.impact_period.add()
    if start is not None:
        p.start = start
    if end is not None:
        p.end = end
    r = decode_gtfs(source(f))
    assert "IMPACT_OUTSIDE_COMMUNICATION_PERIOD" in r.entities[0].issues
    assert not r.complete_bound_feed


def test_empty_and_reversed_periods_and_direction() -> None:
    f = feed()
    a = f.entity[0].alert
    a.active_period.add()
    a.active_period.add(start=4, end=2)
    a.informed_entity.add(direction_id=1)
    r = decode_gtfs(source(f))
    assert len(r.entities[0].issues) == 3


@pytest.mark.parametrize(
    "mutation,issue",
    [
        (
            lambda f: setattr(f.header, "incrementality", g.FeedHeader.DIFFERENTIAL),
            "DIFFERENTIAL_UNSUPPORTED",
        ),
        (lambda f: f.header.ClearField("timestamp"), "SOURCE_TIMESTAMP_MISSING"),
        (lambda f: setattr(f.header, "gtfs_realtime_version", "1.0"), "UNSUPPORTED_SPEC_VERSION"),
        (lambda f: f.entity.add().CopyFrom(f.entity[0]), "DUPLICATE_ENTITY_IDS"),
    ],
)
def test_header_and_duplicate_failures(mutation, issue) -> None:
    f = feed()
    mutation(f)
    r = decode_gtfs(source(f))
    assert issue in r.issues and not r.complete_bound_feed


def test_static_and_receipt_context_cannot_be_fabricated_by_default() -> None:
    r = decode_gtfs(source(feed(), static=False, bound=False))
    assert set(r.context_gaps) == {"STATIC_CONTEXT_UNKNOWN", "CAPTURE_RECEIPT_UNBOUND"}
    f = feed()
    f.header.feed_version = "different"
    assert "STATIC_VERSION_MISMATCH" in decode_gtfs(source(f)).context_gaps
    f = feed()
    f.header.ClearField("feed_version")
    assert "REALTIME_VERSION_PROOF_UNSATISFIED" in decode_gtfs(source(f)).context_gaps


def test_adjacent_changed_content_collapses_repeats_not_captures() -> None:
    r = inspect_gtfs(
        [source(feed(10, "A")), source(feed(11, "A")), source(feed(12, "B")), source(feed(13, "C"))]
    )
    assert len(r.snapshots) == 4
    assert [c.kind for c in r.candidates] == [
        "REPEAT",
        "CHANGED_OBSERVATION",
        "CHANGED_OBSERVATION",
    ]
    assert sum(c.source_order_eligible for c in r.candidates) == 2
    assert all(not c.authenticated_lineage for c in r.candidates)


def test_selector_order_only_is_repeat() -> None:
    f = feed(10)
    f.entity[0].alert.informed_entity.add(route_id="other")
    b = feed(11)
    b.entity[0].alert.informed_entity.clear()
    for sel in reversed(f.entity[0].alert.informed_entity):
        b.entity[0].alert.informed_entity.add().CopyFrom(sel)
    r = inspect_gtfs([source(f), source(b)])
    assert r.candidates[0].kind == "REPEAT" and not r.candidates[0].source_order_eligible


def test_tied_conflicts_and_stale_arrivals_never_set_precedence() -> None:
    r = inspect_gtfs([source(feed(10, "A")), source(feed(10, "B")), source(feed(11, "C"))])
    assert [c.kind for c in r.candidates] == ["CLOCK_CONFLICT", "CLOCK_CONFLICT"]
    r = inspect_gtfs([source(feed(10, "A")), source(feed(9, "B")), source(feed(11, "C"))])
    assert r.candidates[0].kind == "STALE_OBSERVATION"
    assert (
        r.candidates[1].parent_content
        == decode_gtfs(source(feed(10, "A"))).entities[0].content_sha256
    )


def test_absence_and_reappearance_are_not_restoration_or_bridged_revision() -> None:
    empty = feed(11)
    empty.entity.clear()
    r = inspect_gtfs([source(feed(10)), source(empty), source(feed(12, "new"))])
    assert len(r.candidates) == 1 and r.candidates[0].kind == "ABSENT_FROM_BOUND_FEED"
    assert r.candidates[0].removal_reason == "UNKNOWN" and not r.candidates[0].source_order_eligible


def test_bad_snapshot_and_changed_namespace_break_relationships() -> None:
    bad = source(feed(11))
    bad = bad.model_copy(update={"context": bad.context.model_copy(update={"truncated": True})})
    r = inspect_gtfs([source(feed(10)), bad, source(feed(12, "new"))])
    assert not r.candidates
    r = inspect_gtfs([source(feed(10)), source(feed(11, "new"), publisher="another")])
    assert not r.candidates


def test_raw_hash_and_future_clock_failures_retained() -> None:
    s = source(feed())
    s = s.model_copy(update={"data": b"corrupt"})
    assert decode_gtfs(s).issues == ["RAW_HASH_MISMATCH"]
    assert "SOURCE_CLOCK_AFTER_RETRIEVAL" in decode_gtfs(source(feed(101))).issues


def test_deletion_flag_and_selector_resource_bound_are_explicit() -> None:
    f = feed()
    f.entity[0].is_deleted = False
    assert "DELETION_FLAG_IN_FULL_DATASET" in decode_gtfs(source(f)).entities[0].issues
    f = feed()
    for _ in range(1000):
        f.entity[0].alert.informed_entity.add(route_id="fixture")
    assert decode_gtfs(source(f)).entities[0].issues == ["ENTITY_RESOURCE_BOUND_EXCEEDED"]


def test_unknown_wire_field_is_not_treated_as_absent() -> None:
    s = source(feed())
    data = s.data + b"\xa0\x06\x01"  # unknown top-level protobuf field 100
    s = s.model_copy(
        update={
            "data": data,
            "context": s.context.model_copy(
                update={"raw_sha256": hashlib.sha256(data).hexdigest()}
            ),
        }
    )
    r = decode_gtfs(s)
    assert "UNSUPPORTED_PROTOBUF_FIELDS_RETAINED_IN_RAW" in r.issues
    assert not r.complete_bound_feed
