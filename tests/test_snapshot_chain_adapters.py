"""Offline source-policy projections; authored capture receipts are not real evidence."""

import copy

import pytest
from test_gtfs_policy import feed
from test_gtfs_policy import source as gtfs_source
from test_wzdx_policy import envelope
from test_wzdx_policy import source as wzdx_source

from saferev.revision.snapshot_adapters import inspect_authored_gtfs, inspect_authored_wzdx


def gtfs(f, **kwargs):
    s = gtfs_source(f, **kwargs)
    s.context.stream_id = "AUTHORED-GTFS"
    return s


def wzdx(e, **kwargs):
    s = wzdx_source(e, **kwargs)
    s.context.stream_id = "AUTHORED-WZDX"
    return s


def test_gtfs_supported_change_uses_policy_namespace_and_retains_static_context():
    result = inspect_authored_gtfs([gtfs(feed(10, "closed")), gtfs(feed(20, "restricted"))])
    assert len(result.chain.links) == 1
    assert result.chain.contexts[1].older_context_status == "UNKNOWN"
    assert result.policy.snapshots[0].context.static.feed_version == "fixture-v1"
    assert result.namespaces[result.chain.links[0].child.provider_id]
    assert result.real_sequence_quota_credit == 0 and result.execution_authorized is False


@pytest.mark.parametrize("kind", ["repeat", "conflict", "missing_static", "disappearance"])
def test_gtfs_ineligible_observations_never_become_update_links(kind):
    first = gtfs(feed(10, "closed"))
    next_feed = feed(
        10 if kind == "conflict" else 20, "closed" if kind == "repeat" else "restricted"
    )
    if kind == "disappearance":
        next_feed.ClearField("entity")
    second = gtfs(next_feed, static=kind != "missing_static")
    result = inspect_authored_gtfs([first, second])
    assert result.chain is None
    assert len(result.policy.snapshots) == 2
    if kind == "disappearance":
        assert result.policy.candidates[0].kind == "ABSENT_FROM_BOUND_FEED"
        assert result.policy.candidates[0].removal_reason == "UNKNOWN"


def test_wzdx_supported_change_and_whole_capture_hash_binding():
    first = wzdx(envelope())
    second = wzdx(envelope("2026-10-13T01:00:00Z", "changed description"))
    result = inspect_authored_wzdx([first, second])
    assert len(result.chain.links) == 1
    link = result.chain.links[0]
    assert link.parent.raw_sha256 == first.context.raw_sha256
    assert link.child.raw_sha256 == second.context.raw_sha256
    assert result.policy.snapshots[0].features[0].raw_feature["geometry"]
    assert result.execution_authorized is False


@pytest.mark.parametrize(
    "kind", ["clock_only", "conflict", "scope_drift", "missing_context", "gap"]
)
def test_wzdx_noneligible_or_gapped_observation_stays_in_policy_report(kind):
    first = wzdx(envelope())
    later = envelope(
        "2026-10-13T00:00:00Z" if kind == "conflict" else "2026-10-13T01:00:00Z",
        "fixture" if kind == "clock_only" else "changed description",
    )
    if kind == "scope_drift":
        later["features"][0]["properties"]["core_details"]["direction"] = "westbound"
    sources = [first]
    if kind == "gap":
        empty = copy.deepcopy(envelope())
        empty["features"] = []
        sources.append(wzdx(empty))
    sources.append(wzdx(later, bound=kind != "missing_context"))
    result = inspect_authored_wzdx(sources)
    assert result.chain is None
    assert len(result.policy.snapshots) == len(sources)
    if kind == "gap":
        assert "OBSERVATION_GAP_PRESENT_NO_REMOVAL_INFERENCE" in (
            result.policy.candidates[0].issues
        )


def test_unlabelled_source_never_enters_authored_adapter():
    with pytest.raises(ValueError, match="AUTHORED"):
        inspect_authored_gtfs([gtfs_source(feed())])
    with pytest.raises(ValueError, match="AUTHORED"):
        inspect_authored_wzdx([wzdx_source(envelope())])


def test_batch_count_bound_applies_before_input_projection():
    with pytest.raises(ValueError, match="input bound"):
        inspect_authored_gtfs([gtfs(feed())] * 501)
    with pytest.raises(ValueError, match="input bound"):
        inspect_authored_wzdx([wzdx(envelope())] * 501)


def test_same_entity_across_distinct_publishers_or_origins_is_not_linked():
    g = inspect_authored_gtfs(
        [
            gtfs(feed(10), publisher="publisher-a"),
            gtfs(feed(20, "changed"), publisher="publisher-b"),
        ]
    )
    assert g.chain is None
    other = envelope("2026-10-13T01:00:00Z", "changed")
    other["road_event_feed_info"]["data_sources"][0]["organization_name"] = "other origin"
    w = inspect_authored_wzdx([wzdx(envelope()), wzdx(other)])
    assert w.chain is None


def test_bad_raw_hash_survives_in_policy_failure_without_a_link():
    s = gtfs(feed())
    s.context.raw_sha256 = "f" * 64
    g = inspect_authored_gtfs([s])
    assert g.chain is None and "RAW_HASH_MISMATCH" in g.policy.snapshots[0].issues
