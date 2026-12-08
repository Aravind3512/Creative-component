"""Authored-only tests for the child proposal; no live source access."""

import hashlib
import json
from dataclasses import replace
from datetime import UTC, datetime, timedelta

import pytest

from saferev.operations.child_plan import child_plan_sha, propose_children, verify_child_plan

BASE = "https://api.weather.gov/alerts/"
NOW = datetime(2026, 12, 4, tzinfo=UTC)


def carrier(*ids: object) -> bytes:
    return json.dumps({"type": "FeatureCollection", "features": [
        {"id": value, "properties": {"references": [{"@id": BASE + "ancestor"}]}}
        for value in ids
    ]}).encode()


def propose(raw: bytes, **overrides):
    kwargs = dict(expected_parent_sha256=hashlib.sha256(raw).hexdigest(),
                  cycle_id="a" * 64, starts_at=NOW, ends_at=NOW + timedelta(minutes=15),
                  selection_limit=3, max_requests=3, max_response_bytes=100,
                  max_total_bytes=300)
    kwargs.update(overrides)
    return propose_children(raw, **kwargs)


def test_source_prefix_and_budget_are_bound():
    raw = carrier(BASE + "first", BASE + "second", BASE + "third", BASE + "fourth")
    plan = propose(raw, max_total_bytes=199)
    assert [row.url for row in plan.requests] == [BASE + "first"]
    assert plan.omitted == tuple(f"/features/{i}/id" for i in (1, 2, 3))
    assert plan.scope == "PROPOSAL_ONLY_NO_DISPATCH"
    assert plan.parent_sha256 == hashlib.sha256(raw).hexdigest()
    assert child_plan_sha(plan) == child_plan_sha(propose(raw, max_total_bytes=199))
    assert child_plan_sha(plan) != child_plan_sha(replace(plan, cycle_id="b" * 64))


def test_duplicate_outside_prefix_is_ambiguous():
    plan = propose(carrier(BASE + "repeat", BASE + "good", BASE + "repeat"),
                   selection_limit=2, max_requests=2)
    assert [row.url for row in plan.requests] == [BASE + "good"]
    assert plan.rejected == ("/features/0/id",)
    assert plan.omitted == ("/features/2/id",)


@pytest.mark.parametrize("bad", [None, 12, "http://api.weather.gov/alerts/a",
    BASE + "active", BASE + "..", BASE + "a?x=y", BASE + "a%2fb",
    BASE + "a#fragment", "https://api.weather.gov.evil.test/alerts/a",
    "https://api.weather.gov@evil.test/alerts/a", BASE + "a/b"])
def test_unapproved_urls_are_never_proposed(bad):
    plan = propose(carrier(bad, BASE + "urn:oid:2.49.0.1"))
    assert plan.rejected == ("/features/0/id",)
    assert [row.url for row in plan.requests] == [BASE + "urn:oid:2.49.0.1"]


@pytest.mark.parametrize("override", [
    {"expected_parent_sha256": "0" * 64}, {"cycle_id": "invalid"},
    {"max_requests": True}, {"selection_limit": 21}, {"max_total_bytes": 99},
    {"max_response_bytes": 0}, {"ends_at": NOW},
    {"ends_at": NOW + timedelta(minutes=16)}, {"starts_at": NOW.replace(tzinfo=None)},
])
def test_invalid_contract_fails_closed(override):
    with pytest.raises(ValueError):
        propose(carrier(BASE + "a"), **override)


@pytest.mark.parametrize("raw", [b"{}", b'{"type":"FeatureCollection","features":[],"features":[]}',
    b'{"type":"FeatureCollection","features":[NaN]}', carrier(*([None] * 1001))])
def test_invalid_envelope_fails_closed(raw):
    with pytest.raises(ValueError):
        propose(raw)


def test_empty_index_never_creates_a_request():
    assert propose(carrier()).requests == ()


def test_external_pin_and_exact_parent_rebuild():
    raw = carrier(BASE + "a", BASE + "b")
    plan = propose(raw)
    assert verify_child_plan(
        raw, plan, expected_parent_sha256=plan.parent_sha256,
        expected_plan_sha256=child_plan_sha(plan),
    ) == plan
    forged = replace(plan, requests=tuple(reversed(plan.requests)))
    with pytest.raises(ValueError, match="external pin"):
        verify_child_plan(raw, forged, expected_parent_sha256=plan.parent_sha256,
                          expected_plan_sha256=child_plan_sha(plan))
    with pytest.raises(ValueError, match="exact parent selection"):
        verify_child_plan(raw, forged, expected_parent_sha256=plan.parent_sha256,
                          expected_plan_sha256=child_plan_sha(forged))
    with pytest.raises(ValueError, match="parent and cycle"):
        verify_child_plan(carrier(BASE + "c"), plan, expected_parent_sha256=plan.parent_sha256,
                          expected_plan_sha256=child_plan_sha(plan))


def test_non_utf8_index_not_accepted():
    with pytest.raises(ValueError):
        propose(carrier(BASE + "a").decode().encode("utf-16"))
