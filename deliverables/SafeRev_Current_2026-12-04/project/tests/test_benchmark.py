"""Offline scoring tests check outcomes, not model or real-world performance."""

import pytest

from saferev.benchmark import controlled_cases, preserve_proposal, replay_case, score_baseline
from saferev.schemas import RevisionProposal


def test_example_replay_preserves_other_claim_and_does_not_mutate_fixture() -> None:
    case = controlled_cases()[0]
    before = case.model_dump_json()
    result = replay_case(case, case.example_proposal)
    assert result.accepted and result.state_correct and result.decision_correct
    assert result.after[0].value == "OPEN"
    assert result.after[1].value == "CLOSED"
    assert case.model_dump_json() == before


@pytest.mark.parametrize("index", range(6))
def test_each_controlled_example_matches_declared_state(index: int) -> None:
    case = controlled_cases()[index]
    result = replay_case(case, case.example_proposal)
    assert result.accepted and result.state_correct and result.decision_correct


def test_invalid_evidence_rejects_without_partial_state() -> None:
    case = controlled_cases()[0]
    payload = case.example_proposal.model_dump()
    payload["operations"][0]["evidence_span"] = "Zone B has reopened."
    result = replay_case(case, RevisionProposal.model_validate(payload))
    assert not result.accepted
    assert result.after == case.prior_claims
    assert result.error and "substring" in result.error


def test_exact_quote_can_still_support_wrong_semantic_proposal() -> None:
    case = controlled_cases()[0]
    payload = case.example_proposal.model_dump()
    payload["operations"][0]["target_claim_id"] = "b"
    result = replay_case(case, RevisionProposal.model_validate(payload))
    assert result.accepted  # The executor enforces structure and quotes, not meaning.
    assert not result.state_correct


def test_preserve_all_does_not_get_credit_for_required_deferral() -> None:
    case = controlled_cases()[2]
    result = replay_case(case, preserve_proposal())
    assert result.state_correct
    assert not result.decision_correct


def test_baseline_has_transparent_denominators_and_no_fake_zero_rate() -> None:
    score = score_baseline(controlled_cases())
    assert score.case_count == score.accepted_count == 6
    assert score.decision_correct_count == 1
    assert score.state_correct_count == 2
    assert score.preservation_correct_count == score.preservation_total == 9
    assert score.mutation_count == 0
    assert score.unsupported_mutation_rate is None
    assert score.preservation_recall == 1.0


def test_empty_or_duplicate_case_set_is_not_misleading() -> None:
    empty = score_baseline([])
    assert empty.state_accuracy is None and empty.preservation_recall is None
    case = controlled_cases()[0]
    with pytest.raises(ValueError, match="unique"):
        score_baseline([case, case])
