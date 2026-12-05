"""Integrated schema/provenance/relationship gates do not create quotas or labels."""

import hashlib
from datetime import UTC, datetime

import pytest

from saferev.cap_policy import CapCaptureContext, CapSource
from saferev.policy_inventory import build_policy_inventory

INFO = (
    "<info><category>Met</category><event>fixture</event><urgency>Expected</urgency>"
    "<severity>Severe</severity><certainty>Likely</certainty>"
    "<eventCode><valueName>SAME</valueName><value>TOR</value></eventCode>"
    "<expires>2026-10-15T00:00:00-00:00</expires><area><areaDesc>fixture</areaDesc></area></info>"
)


def cap(
    identifier,
    sent,
    *,
    reference="",
    family="NWS",
    bound=True,
    kind="Alert",
    info=INFO,
    extra="",
    profile=True,
):
    xml = (
        f'<alert xmlns="urn:oasis:names:tc:emergency:cap:1.2"><identifier>{identifier}</identifier>'
        f"<sender>issuer</sender><sent>{sent}</sent><status>Actual</status><msgType>{kind}</msgType>"
        "<scope>Public</scope>"
        + ("<code>IPAWSv1.0</code>" if profile and family == "IPAWS" else "")
        + f"<references>{reference}</references>{info}{extra}</alert>"
    ).encode()
    return CapSource(
        data=xml,
        context=CapCaptureContext(
            family=family,
            carrier="fixture",
            stream_id=family,
            raw_path="fixture",
            raw_sha256=hashlib.sha256(xml).hexdigest(),
            capture_id="fixture",
            retrieved_at=datetime(2026, 10, 14, tzinfo=UTC),
            endpoint="https://example.org",
            response_status=200,
            truncated=False,
            stream_bound_to_capture=bound,
        ),
    )


def pair(**updates):
    return [
        cap("a", "2026-10-13T00:00:00-00:00", family=updates.get("family", "NWS")),
        cap(
            "b",
            "2026-10-13T01:00:00-00:00",
            reference="issuer,a,2026-10-13T00:00:00-00:00",
            kind="Update",
            **updates,
        ),
    ]


@pytest.mark.parametrize("family", ["NWS", "IPAWS"])
def test_valid_local_pair_does_not_become_real_or_reserved(family):
    r = build_policy_inventory(cap_sources=pair(family=family))
    assert r.pairs[0].policy_eligible_local_pair
    assert r.quota_counts == "REQUIRE_SEPARATE_REAL_CAPTURE_EXPOSURE_LEDGER"
    assert r.fresh_reserved_groups == 0 and not r.execution_enabled
    assert r.pairs[0].benchmark_eligibility == "NOT_ASSESSED"
    if family == "IPAWS":
        assert "IPAWS_DISSEMINATION_CONTEXT_REQUIRED" in r.pairs[0].semantic_context_gaps


def test_unbound_copy_never_qualifies():
    r = build_policy_inventory(cap_sources=pair(bound=False))
    assert not r.pairs[0].policy_eligible_local_pair
    assert "CAPTURE_PROVENANCE_INCOMPLETE" in r.pairs[0].issues


def test_signed_syntax_does_not_authenticate_or_block_valid_local_pair():
    signature = '<Signature xmlns="http://www.w3.org/2000/09/xmldsig#"><anything/></Signature>'
    r = build_policy_inventory(cap_sources=pair(extra=signature))
    assert r.pairs[0].policy_eligible_local_pair
    assert r.syntax_checks[1].authentication == "NOT_AUTHENTICATED"


def test_invalid_geometry_and_profile_field_are_gate_failures():
    r = build_policy_inventory(
        cap_sources=pair(info=INFO.replace("</area>", "<circle>0,0 -1</circle></area>"))
    )
    assert not r.pairs[0].policy_eligible_local_pair
    r = build_policy_inventory(cap_sources=pair(family="IPAWS", profile=False))
    assert "DECLARED_IPAWS_PROFILE_MISSING" in r.pairs[0].issues


def test_header_cancel_is_separate_lifecycle_not_revision_quota():
    sources = pair()
    sources[1] = cap(
        "b",
        "2026-10-13T01:00:00-00:00",
        reference="issuer,a,2026-10-13T00:00:00-00:00",
        kind="Cancel",
        info="",
    )
    r = build_policy_inventory(cap_sources=sources)
    assert not r.pairs[0].policy_eligible_local_pair
    assert "LIFECYCLE_ONLY_SEPARATE_TASK_INVENTORY" in r.pairs[0].issues


def test_missing_parent_retained_not_repaired():
    r = build_policy_inventory(cap_sources=[pair()[1]])
    assert not r.pairs[0].policy_eligible_local_pair
    assert r.pairs[0].relationship == "MISSING_PARENT"


def test_empty_inventory_is_unassessed_not_complete_step_two():
    r = build_policy_inventory()
    assert not r.pairs and not r.execution_enabled and r.fresh_reserved_groups == 0


def test_gtfs_known_context_changes_and_unknown_context_deferral():
    from google.transit import gtfs_realtime_pb2 as g

    from saferev.gtfs_policy import GtfsContext, GtfsSource, StaticScope

    sources = []
    for stamp, text in [(10, "A"), (11, "B")]:
        feed = g.FeedMessage()
        feed.header.gtfs_realtime_version = "2.0"
        feed.header.timestamp = stamp
        feed.header.feed_version = "fixture-version"
        alert = feed.entity.add(id="fixture").alert
        alert.header_text.translation.add(text=text, language="en")
        alert.description_text.translation.add(text="fixture description", language="en")
        alert.informed_entity.add(route_id="fixture-route")
        body = feed.SerializeToString()
        scope = StaticScope(
            dataset_id="fixture",
            feed_version="fixture-version",
            zip_sha256="0" * 64,
            context_receipt_sha256="1" * 64,
            realtime_endpoint="https://example.org/feed",
            valid_from=datetime.fromtimestamp(0, UTC),
            valid_until=datetime.fromtimestamp(1000, UTC),
            proof="REALTIME_VERSION_MATCH",
        )
        sources.append(
            GtfsSource(
                data=body,
                context=GtfsContext(
                    publisher="fixture",
                    stream_id="fixture",
                    endpoint="https://example.org/feed",
                    raw_path="fixture",
                    raw_sha256=hashlib.sha256(body).hexdigest(),
                    capture_id="fixture",
                    retrieved_at=datetime.fromtimestamp(100, UTC),
                    receipt_bound=True,
                    truncated=False,
                    response_status=200,
                    static=scope,
                ),
            )
        )
    r = build_policy_inventory(gtfs_sources=sources)
    assert r.pairs[0].policy_eligible_local_pair
    sources[1] = sources[1].model_copy(
        update={"context": sources[1].context.model_copy(update={"static": None})}
    )
    r = build_policy_inventory(gtfs_sources=sources)
    assert not r.pairs and "STATIC_CONTEXT_UNKNOWN" in r.gtfs.snapshots[1].context_gaps


def test_wzdx_formal_schema_failure_blocks_an_otherwise_ordered_local_pair():
    import copy
    import json
    from pathlib import Path

    from saferev.wzdx_policy import WzdxContext, WzdxSource

    raw = json.loads(next(Path("data/raw").glob("wzdx-*.json")).read_text())
    raw["features"] = [raw["features"][0]]
    # Authored fixture derived from exposed source; no real capture/quota assertion.
    raw["road_event_feed_info"]["update_date"] = "2026-10-13T03:00:00Z"
    sources = []
    for stamp, text in [("2026-10-13T00:00:00Z", "A"), ("2026-10-13T01:00:00Z", "B")]:
        data = copy.deepcopy(raw)
        core = data["features"][0]["properties"]["core_details"]
        core["update_date"] = stamp
        core["description"] = text
        if text == "B":
            data["bbox"] = [0]
        body = json.dumps(data).encode()
        sources.append(
            WzdxSource(
                data=body,
                context=WzdxContext(
                    publisher="Iowa DOT",
                    stream_id="fixture",
                    endpoint="https://example.org/feed",
                    raw_path="authored fixture",
                    raw_sha256=hashlib.sha256(body).hexdigest(),
                    capture_id="fixture",
                    retrieved_at=datetime(2026, 10, 14, tzinfo=UTC),
                    receipt_bound=True,
                    truncated=False,
                    response_status=200,
                ),
            )
        )
    r = build_policy_inventory(wzdx_sources=sources)
    assert r.wzdx.candidates[0].source_order_eligible
    assert not r.pairs[0].policy_eligible_local_pair
    assert "ENDPOINT_SCHEMA_UNAVAILABLE_OR_INVALID" in r.pairs[0].issues
