"""Scoped outcome accounting exercises errors without models or execution authority."""

import copy
import sqlite3
import subprocess
import sys
from pathlib import Path

import pytest

from saferev.claim_contract import ScopedClaim
from saferev.revision.scorecard import (
    AuthoredCase,
    RecordedOutcome,
    build_scorecard_report,
    score_outcomes,
)
from saferev.revision.scorecard_demo import DEMO_PROFILES, demo_inputs, demo_scorecard


def only_changed():
    cases, outcomes = demo_inputs("WZDX", "Expected outcomes")
    return cases[0], outcomes[0]


def update_claim(claim, **changes):
    return ScopedClaim.model_validate({**claim.model_dump(), **changes})


@pytest.mark.parametrize("family", ["NWS", "IPAWS", "GTFS_RT", "WZDX"])
@pytest.mark.parametrize("profile", DEMO_PROFILES)
def test_four_family_examples_account_for_every_scheduled_case(family, profile):
    score = demo_scorecard(family, profile)
    assert score.case_count == 3 == sum(score.status_counts.values())
    assert score.evidence_kind == "AUTHORED_STRUCTURAL_AGREEMENT"
    assert score.model_calls == 0 and score.execution_authorized is False
    assert score.real_pair_quota_credit == 0
    if profile == "Expected outcomes":
        assert score.completed_joint_agreement.numerator == 3
        assert score.recorded.achieved_changes.numerator == 1
        assert score.recorded.preserved_claims.numerator == 5
        assert score.deferral_count == 1
    elif profile == "Preserve everything":
        assert score.recorded.preserved_claims.value == 1
        assert score.recorded.achieved_changes.numerator == 0
        assert score.recorded.achieved_changes.denominator == 1
        assert score.completed_joint_agreement.numerator == 1
        assert score.rows[0].recorded.missed_change_ids
    elif profile == "Change unaffected claim":
        assert score.recorded.achieved_changes.value == 1
        assert score.recorded.preserved_claims.numerator == 4
        assert score.recorded.unexpected_changes == 1
    else:
        assert score.status_counts == {"COMPLETED": 0, "REJECTED": 1, "FAILED": 1, "NOT_RUN": 1}
        assert score.completed_joint_agreement.numerator == 0
        assert score.intended.achieved_changes.value == 1
        assert score.recorded.achieved_changes.value == 0
        assert score.recorded.unaffected_claims_not_measured == 4
        assert score.recorded.available_cases.numerator == 1
        assert score.rows[1].recorded is None and score.rows[2].recorded is None


def test_wrong_final_value_is_both_missed_expected_change_and_unsupported_change():
    case, outcome = only_changed()
    data = outcome.model_dump()
    data["recorded_after"][0]["value"] = "PARTLY OPEN"
    score = score_outcomes("wrong", [case], [RecordedOutcome.model_validate(data)])
    row = score.rows[0].recorded
    assert row.missed_change_ids == [case.prior[0].claim_id]
    assert row.wrong_change_ids == row.unsupported_change_ids == row.missed_change_ids
    assert score.intended.exact_states.value == 1
    assert score.recorded.exact_states.value == 0


def test_provenance_refresh_is_not_a_content_revision_and_input_objects_stay_unchanged():
    cases, outcomes = demo_inputs("WZDX", "Expected outcomes")
    case = cases[1]
    changed = copy.deepcopy(outcomes[1].model_dump())
    for claim in changed["intended_after"] + changed["recorded_after"]:
        claim["source"]["version_id"] = "new-provenance"
        for citation in claim["citations"]:
            citation["source"]["version_id"] = "new-provenance"
    outcome = RecordedOutcome.model_validate(changed)
    before = (case.model_dump_json(), outcome.model_dump_json())
    result = score_outcomes("provenance", [case], [outcome])
    assert result.recorded.exact_states.value == 1
    assert result.recorded.unsupported_changes.denominator == 0
    assert before == (case.model_dump_json(), outcome.model_dump_json())


@pytest.mark.parametrize("field", ["geography", "affected_scope", "validity_periods", "active"])
def test_scope_time_and_activity_changes_are_measured(field):
    case, outcome = only_changed()
    data = copy.deepcopy(outcome.model_dump())
    target = data["recorded_after"][1]
    if field == "geography":
        target[field]["identifiers"][0]["identifier"] = "OTHER"
    elif field == "affected_scope":
        target[field] = {"status": "UNKNOWN", "identifiers": [], "reason": "Fixture unknown"}
    elif field == "validity_periods":
        target[field][0]["end"]["instant"] = "2026-10-19T00:00:00Z"
    else:
        target[field] = False
    score = score_outcomes(field, [case], [RecordedOutcome.model_validate(data)])
    assert score.recorded.exact_states.value == 0
    assert score.rows[0].recorded.altered_unaffected_ids == [case.prior[1].claim_id]
    assert score.recorded.unexpected_changes == 1


def test_new_missing_and_retracted_claims_keep_stable_id_correspondence():
    case, _ = only_changed()
    new = update_claim(case.prior[0], claim_id="new", entity="New authored entity")
    expected = [update_claim(case.prior[0], active=False), case.prior[1], new]
    case = AuthoredCase.model_validate({**case.model_dump(), "expected": expected})
    outcome = RecordedOutcome(
        case_id=case.case_id,
        status="COMPLETED",
        decision="APPLY",
        intended_after=expected,
        recorded_after=[expected[0], new],
        reason="Missing unaffected claim",
    )
    score = score_outcomes("add/retract/missing", [case], [outcome])
    assert score.recorded.achieved_changes.numerator == 2
    assert score.rows[0].recorded.altered_unaffected_ids == [case.prior[1].claim_id]
    renamed = [update_claim(expected[0], claim_id="renamed"), case.prior[1], new]
    outcome = RecordedOutcome.model_validate({**outcome.model_dump(), "recorded_after": renamed})
    score = score_outcomes("no inferred rematching", [case], [outcome])
    assert case.prior[0].claim_id in score.rows[0].recorded.missed_change_ids
    assert "renamed" in score.rows[0].recorded.unexpected_change_ids


def test_expected_removal_and_empty_after_snapshot_are_measurable():
    case, _ = only_changed()
    case = AuthoredCase.model_validate({**case.model_dump(), "expected": []})
    outcome = RecordedOutcome(
        case_id=case.case_id,
        status="COMPLETED",
        decision="APPLY",
        intended_after=[],
        recorded_after=[],
        reason="Authored declared removal of both claims",
    )
    score = score_outcomes("empty catalog", [case], [outcome])
    assert score.recorded.available_cases.numerator == 1
    assert score.recorded.achieved_changes.numerator == 2
    assert score.recorded.preserved_claims.value is None


def test_empty_batch_and_unknown_outcomes_never_imply_perfect_agreement():
    score = score_outcomes("empty", [], [])
    assert score.completed_joint_agreement.value is None
    assert score.recorded.exact_states.value is None
    case, outcome = only_changed()
    missing = score_outcomes("missing", [case], [])
    assert missing.status_counts["NOT_RUN"] == 1
    assert missing.recorded.expected_changes_not_measured == 1
    assert missing.recorded.achieved_changes.value is None
    assert missing.completed_joint_agreement.value == 0
    for cases, outcomes in (
        ([case, case], [outcome]),
        ([case], [outcome, outcome]),
        ([], [outcome]),
    ):
        with pytest.raises(ValueError, match="uplicate|unscheduled"):
            score_outcomes("bad", cases, outcomes)


@pytest.mark.parametrize("tamper", ["duplicate", "invalid", "nonfixture", "unrun", "authorization"])
def test_unchecked_models_and_invalid_snapshots_are_revalidated(tamper):
    case, outcome = only_changed()
    if tamper == "duplicate":
        case = case.model_copy(update={"prior": [case.prior[0], case.prior[0]]})
    elif tamper == "invalid":
        outcome.recorded_after[0].active = "false"
    elif tamper == "nonfixture":
        outcome.recorded_after[0].source.provider_id = "REAL-PROVIDER"
        for citation in outcome.recorded_after[0].citations:
            citation.source.provider_id = "REAL-PROVIDER"
    elif tamper == "unrun":
        outcome = outcome.model_copy(update={"status": "NOT_RUN"})
    else:
        case = case.model_copy(update={"material_kind": "REGISTERED_DEVELOPMENT"})
    with pytest.raises(ValueError):
        score_outcomes("bad", [case], [outcome])


def test_rejected_matching_unchanged_state_does_not_count_as_completed_success():
    cases, outcomes = demo_inputs("WZDX", "Expected outcomes")
    case, outcome = cases[1], outcomes[1]
    rejected = RecordedOutcome.model_validate({**outcome.model_dump(), "status": "REJECTED"})
    score = score_outcomes("rejected", [case], [rejected])
    assert score.recorded.exact_states.value == 1
    assert score.completed_joint_agreement.value == 0
    changed = rejected.model_copy(update={"recorded_after": [case.prior[0]]})
    with pytest.raises(ValueError, match="exact prior"):
        score_outcomes("bad rejection", [case], [changed])


def test_deferral_cannot_hide_changes_or_a_failure_invent_a_recorded_state():
    case, outcome = only_changed()
    for decision in ("PRESERVE", "DEFER"):
        altered = outcome.model_copy(update={"decision": decision})
        with pytest.raises(ValueError, match="cannot carry changed"):
            score_outcomes("bad decision", [case], [altered])
    failed = outcome.model_copy(update={"status": "FAILED"})
    with pytest.raises(ValueError, match="cannot invent"):
        score_outcomes("failed", [case], [failed])


def test_markdown_is_literal_deterministic_and_reports_undefined_rates():
    cases, outcomes = demo_inputs("WZDX", "Preserve everything")
    method = "<script>x</script> [link](https://evil.example) | next\n# header"
    result = score_outcomes(method, cases, outcomes)
    report = build_scorecard_report(result)
    assert report == build_scorecard_report(result)
    assert "0/0 (undefined)" in report and "0/1 (0.0%)" in report
    assert "5/5 (100.0%)" in report
    assert "<script>" not in report and "[link](" not in report
    assert "\\| next<br>\\# header" in report
    assert "No study runtime/input/method freeze" in report


def test_scorer_and_demo_never_open_model_network_or_database(monkeypatch):
    import socket

    import saferev.research_demo as demo

    def forbidden(*args, **kwargs):
        raise AssertionError("No model/network/database/replay operation allowed")

    monkeypatch.setattr(socket, "create_connection", forbidden)
    monkeypatch.setattr(sqlite3, "connect", forbidden)
    monkeypatch.setattr(demo, "run_worker", forbidden)
    result = demo_scorecard("WZDX", "Expected outcomes")
    assert "Execution: not authorized" in build_scorecard_report(result)


def test_cli_creates_new_report_and_refuses_to_overwrite(tmp_path):
    output = tmp_path / "report.json"
    command = [
        sys.executable,
        "-B",
        "-m",
        "saferev.revision.scorecard_demo",
        "--format",
        "json",
        "--output",
        str(output),
    ]
    root = Path(__file__).resolve().parents[1]
    first = subprocess.run(command, cwd=root, capture_output=True, timeout=20)
    assert first.returncode == 0, first.stderr
    before = output.read_bytes()
    second = subprocess.run(command, cwd=root, capture_output=True, timeout=20)
    assert second.returncode != 0
    assert output.read_bytes() == before
