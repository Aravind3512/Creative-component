"""Controlled execution and rejection cases; none measures real-data model accuracy."""

from copy import deepcopy

import pytest

from saferev.proposal_adapter import (
    ExplicitValueProposal,
    FixtureSourcePair,
    apply_fixture_proposal,
)
from saferev.schemas import Claim, Decision


def _fixture() -> tuple[list[Claim], ExplicitValueProposal, FixtureSourcePair]:
    state = [
        Claim(
            claim_id=f"zone-{letter.lower()}",
            entity=f"Zone {letter}",
            predicate="access_status",
            value="CLOSED",
            active=True,
            source_message_id="parent",
            evidence_span=f"Zone {letter} is CLOSED.",
        )
        for letter in ("A", "B")
    ]
    context = FixtureSourcePair.model_validate(
        {
            "context_kind": "controlled_fixture",
            "parent": {
                "message_id": "parent",
                "message_type": "ALERT",
                "text": "Zone A is CLOSED. Zone B is CLOSED.",
            },
            "child": {
                "message_id": "child",
                "message_type": "UPDATE",
                "text": "Zone A has reopened.",
                "references": ["parent"],
            },
        }
    )
    proposal = ExplicitValueProposal.model_validate(
        {
            "adapter_version": "explicit-value-v1",
            "parent_message_id": "parent",
            "child_message_id": "child",
            "source_relation": "UPDATE",
            "claim_decision": "APPLY",
            "replacement": {
                "expected_claim": state[0].model_dump(),
                "new_value": "OPEN",
                "child_evidence_span": "Zone A has reopened.",
            },
        }
    )
    return state, proposal, context


def _defer(proposal: ExplicitValueProposal) -> ExplicitValueProposal:
    data = proposal.model_dump()
    data.update(
        claim_decision="DEFER",
        replacement=None,
        deferred_target_claim_id="zone-a",
        defer_reason="The child references an absent message.",
    )
    return ExplicitValueProposal.model_validate(data)


def test_replacement_changes_only_named_value_and_provenance_on_a_copy() -> None:
    state, proposal, context = _fixture()
    before = deepcopy((state, proposal, context))
    result = apply_fixture_proposal(state, proposal, context)
    assert result.claim_decision == "APPLY"
    assert result.lifecycle_action == "SUPERSEDE_REFERENCED_ALERT"
    assert result.after[0].value == "OPEN"
    assert result.after[0].active is True
    assert result.after[0].source_message_id == "child"
    assert result.after[0].evidence_span == "Zone A has reopened."
    assert result.after[1] == state[1]
    assert (state, proposal, context) == before
    result.after[1].value = "changed result"
    assert state[1].value == "CLOSED"


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("claim_id", "unknown"),
        ("entity", "Zone Z"),
        ("predicate", "warning_end"),
        ("value", "OPEN"),
        ("active", False),
        ("source_message_id", "other-parent"),
        ("evidence_span", "Different historical evidence"),
    ],
)
def test_changed_state_snapshot_is_rejected_without_mutation(field: str, value: object) -> None:
    state, proposal, context = _fixture()
    state[0] = state[0].model_copy(update={field: value})
    before = deepcopy(state)
    with pytest.raises(ValueError, match="snapshot does not match"):
        apply_fixture_proposal(state, proposal, context)
    assert state == before


def test_duplicate_state_and_replayed_replacement_are_rejected() -> None:
    state, proposal, context = _fixture()
    with pytest.raises(ValueError, match="duplicate claim IDs"):
        apply_fixture_proposal([*state, state[0]], proposal, context)
    result = apply_fixture_proposal(state, proposal, context)
    with pytest.raises(ValueError, match="snapshot does not match"):
        apply_fixture_proposal(result.after, proposal, context)


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("parent_message_id", "wrong-parent"),
        ("child_message_id", "wrong-child"),
    ],
)
def test_misrouted_proposal_is_rejected(field: str, value: str) -> None:
    state, proposal, context = _fixture()
    changed = proposal.model_copy(update={field: value})
    with pytest.raises(ValueError, match="do not match the supplied source pair"):
        apply_fixture_proposal(state, changed, context)


def test_matching_state_still_requires_parent_provenance() -> None:
    state, proposal, context = _fixture()
    state[0].source_message_id = "foreign-source"
    data = proposal.model_dump()
    data["replacement"]["expected_claim"] = state[0].model_dump()
    with pytest.raises(ValueError, match="provenance does not match"):
        apply_fixture_proposal(state, ExplicitValueProposal.model_validate(data), context)


@pytest.mark.parametrize("side", ["parent", "child"])
def test_evidence_must_appear_on_the_correct_source_side(side: str) -> None:
    state, proposal, context = _fixture()
    data = context.model_dump()
    data[side]["text"] = "An unrelated exact quotation."
    with pytest.raises(ValueError, match="exact substring"):
        apply_fixture_proposal(state, proposal, FixtureSourcePair.model_validate(data))
    assert [claim.value for claim in state] == ["CLOSED", "CLOSED"]


def test_missing_direct_reference_requires_explicit_deferral() -> None:
    state, proposal, context = _fixture()
    context.child.references.append("missing-direct")
    with pytest.raises(ValueError, match="missing direct predecessor"):
        apply_fixture_proposal(state, proposal, context)
    result = apply_fixture_proposal(state, _defer(proposal), context)
    assert result.claim_decision == "DEFER"
    assert result.executor_proposal.decision == Decision.DEFER
    assert result.deferred_target_claim_id == "zone-a"
    assert result.defer_reason == "The child references an absent message."
    assert result.missing_direct_message_ids == ["missing-direct"]
    assert result.after == state
    assert result.after[0] is not state[0]


def test_older_ancestry_gap_is_retained_without_blocking_local_replacement() -> None:
    state, proposal, context = _fixture()
    context.parent.references.append("missing-older")
    result = apply_fixture_proposal(state, proposal, context)
    assert result.after[0].value == "OPEN"
    assert result.missing_direct_message_ids == []
    assert result.missing_older_message_ids == ["missing-older"]


def test_header_only_cancel_is_lifecycle_only_and_keeps_claims_active() -> None:
    state, proposal, context = _fixture()
    data = proposal.model_dump()
    data.update(source_relation="CANCEL", claim_decision="NOT_ASSESSED", replacement=None)
    context.child.message_type = "CANCEL"
    context.child.text = ""
    result = apply_fixture_proposal(state, ExplicitValueProposal.model_validate(data), context)
    assert result.lifecycle_action == "CANCEL_REFERENCED_ALERT"
    assert result.referenced_message_id == "parent"
    assert result.claim_decision == "NOT_ASSESSED"
    assert result.executor_proposal is None
    assert result.after == state
    assert all(claim.active for claim in result.after)
    assert result.after[0] is not state[0]


@pytest.mark.parametrize("decision", ["DEFER", "NOT_ASSESSED"])
def test_non_apply_decisions_cannot_smuggle_replacement_values(decision: str) -> None:
    state, proposal, context = _fixture()
    tampered = proposal.model_copy(update={"claim_decision": decision})
    with pytest.raises(ValueError, match="only APPLY may carry replacement"):
        apply_fixture_proposal(state, tampered, context)


@pytest.mark.parametrize("change", ["inactive", "missing", "foreign-parent"])
def test_defer_requires_an_active_target_from_the_parent(change: str) -> None:
    state, proposal, context = _fixture()
    if change == "inactive":
        state[0].active = False
    elif change == "missing":
        state.pop(0)
    else:
        state[0].source_message_id = "foreign-parent"
    with pytest.raises(ValueError, match="DEFER target"):
        apply_fixture_proposal(state, _defer(proposal), context)


@pytest.mark.parametrize(
    "tamper", ["version", "cancel_apply", "blank_new", "blank_reason", "same_value"]
)
def test_boundary_revalidates_unchecked_models(tamper: str) -> None:
    state, proposal, context = _fixture()
    if tamper == "version":
        proposal = proposal.model_copy(update={"adapter_version": "unknown"})
    elif tamper == "cancel_apply":
        proposal = proposal.model_copy(update={"source_relation": "CANCEL"})
    elif tamper == "blank_reason":
        proposal = _defer(proposal).model_copy(update={"defer_reason": "  "})
    else:
        replacement = proposal.replacement.model_copy(
            update={"new_value": "  " if tamper == "blank_new" else "CLOSED"}
        )
        proposal = proposal.model_copy(update={"replacement": replacement})
    with pytest.raises(ValueError):
        apply_fixture_proposal(state, proposal, context)


def test_pair_reference_and_relation_are_checked_even_without_a_claim_edit() -> None:
    state, proposal, context = _fixture()
    data = proposal.model_dump()
    data.update(claim_decision="NOT_ASSESSED", replacement=None)
    proposal = ExplicitValueProposal.model_validate(data)
    context.child.message_type = "CANCEL"
    with pytest.raises(ValueError, match="relation do not match"):
        apply_fixture_proposal(state, proposal, context)
    context.child.message_type = "UPDATE"
    context.child.references = []
    with pytest.raises(ValueError, match="explicitly reference its parent"):
        apply_fixture_proposal(state, proposal, context)


def test_pair_cycle_is_rejected_at_boundary() -> None:
    state, proposal, context = _fixture()
    context.parent.references = ["child"]
    with pytest.raises(ValueError, match="reference cycle"):
        apply_fixture_proposal(state, proposal, context)


def test_exact_quote_does_not_establish_semantic_support_for_the_target() -> None:
    """Document the remaining entailment gap, rather than claiming it is solved."""
    state, proposal, context = _fixture()
    context.child.text = "Zone B has reopened."
    data = proposal.model_dump()
    data["replacement"]["child_evidence_span"] = "Zone B has reopened."
    result = apply_fixture_proposal(state, ExplicitValueProposal.model_validate(data), context)
    # Structurally accepted, semantically wrong: this boundary is not an entailment judge.
    assert result.after[0].entity == "Zone A"
    assert result.after[0].value == "OPEN"
    assert result.after[1].value == "CLOSED"
