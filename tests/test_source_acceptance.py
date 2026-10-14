"""Source-to-policy integration; existing decoder tests cover low-level details."""

import json
from pathlib import Path

from test_fresh_intake import CAP, cohort, gtfs
from test_static_acceptance import setup, sha

from saferev.source_acceptance import assess_capture_policy
from saferev.static_acceptance import FilePin


def assess(c, context=None):
    store, attempt, digest, registry = c
    return assess_capture_policy(
        store,
        attempt,
        expected_config_sha256=digest,
        registry=registry,
        actor="test",
        session="fixture",
        static_context_card=context,
    )


def test_nws_index_and_raw_container_cannot_pass_source_checks(tmp_path):
    result = assess(cohort(tmp_path))
    assert not any(r.source_checks_passed for r in result.records)
    assert any("CAP_BODY_RECEIPTS_REQUIRED" in r.exclusions for r in result.records)
    assert result.eligible_real_pairs == 0 and not result.automatic_assignment


def test_ipaws_unknown_profile_context_cannot_be_promoted(tmp_path):
    body = json.dumps({"IpawsArchivedAlerts": [{"originalMessage": CAP.decode()}]}).encode()
    result = assess(cohort(tmp_path, "IPAWS", body))
    assert not any(r.source_checks_passed for r in result.records)
    assert "DECLARED_IPAWS_PROFILE_MISSING" in result.records[1].exclusions


def test_gtfs_missing_static_proof_remains_blocked(tmp_path):
    result = assess(cohort(tmp_path, "GTFS_RT", gtfs()))
    assert "STATIC_CONTEXT_UNKNOWN" in result.records[1].context_gaps
    assert not result.records[1].source_checks_passed


def test_gtfs_receipt_proof_and_policy_can_pass_without_membership_or_assignment(tmp_path):
    context, _, store, attempt, registry = setup(tmp_path)
    result = assess(
        (store, attempt, sha(store / "config.json"), registry),
        FilePin(path=str(context), sha256=sha(context)),
    )
    assert result.records[1].source_checks_passed
    assert result.static_scope is not None
    assert all(
        not n.version.source_policy_ready and n.version.unresolved_membership
        for n in result.intake.nodes
    )
    assert result.records[1].membership_status == "REQUIRE_COMPLETE_COHORT_SCREENING"
    assert not any(e.kind == "ASSIGNMENT" for e in registry.events())


def test_gtfs_versionless_header_not_resolved_by_source_assessment(tmp_path):
    context, _, store, attempt, registry = setup(tmp_path, version=None)
    result = assess(
        (store, attempt, sha(store / "config.json"), registry),
        FilePin(path=str(context), sha256=sha(context)),
    )
    assert not result.records[1].source_checks_passed
    assert "REALTIME_VERSION_PROOF_UNSATISFIED" in result.records[1].context_gaps


def road_fixture():
    # Original already-exposed bytes are a development fixture, never quota data.
    value = json.loads(next(Path("data/raw").glob("wzdx-*.json")).read_bytes())
    value["features"] = value["features"][:1]
    return value


def test_wzdx_official_schema_and_bound_policy_feed_acceptance(tmp_path):
    result = assess(cohort(tmp_path, "WZDX", json.dumps(road_fixture()).encode()))
    assert result.records[1].source_checks_passed
    assert not result.records[0].source_checks_passed
    assert result.eligible_real_pairs == 0 and not result.automatic_assignment


def test_wzdx_schema_error_cannot_be_hidden_by_decoder_success(tmp_path):
    value = road_fixture()
    value["road_event_feed_info"]["update_frequency"] = 0
    result = assess(cohort(tmp_path, "WZDX", json.dumps(value).encode()))
    assert not result.records[1].source_checks_passed
    assert "WZDX_SCHEMA_NOT_VALID" in result.records[1].exclusions


def test_failed_capture_never_gets_record_acceptance(tmp_path):
    result = assess(cohort(tmp_path, status=503))
    assert not result.records and result.intake.status == "CAPTURE_UNUSABLE"
