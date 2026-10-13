"""Controlled revision fixtures, offline replay, and an honest preserve-all baseline.

Fixtures are developer-authored examples, not human-adjudicated gold data. No model
is called here. Semantic state scoring excludes provenance-only changes.
"""

from collections.abc import Sequence

from pydantic import Field

from saferev.schemas import Claim, Decision, RevisionProposal, StrictModel
from saferev.state import apply_revision


class ReplayCase(StrictModel):
    case_id: str
    title: str
    description: str
    prior_claims: list[Claim]
    source_message_id: str
    message_text: str
    example_proposal: RevisionProposal
    expected_decision: Decision
    expected_claims: list[Claim]


class ReplayResult(StrictModel):
    accepted: bool
    after: list[Claim]
    error: str | None = None
    decision_correct: bool
    state_correct: bool


class BaselineScore(StrictModel):
    baseline: str = "Preserve all (NOOP for every case)"
    dataset: str = "SafeRev W6 controlled examples v1; not real-world or model evaluation"
    case_count: int
    accepted_count: int
    decision_correct_count: int
    state_correct_count: int
    preservation_correct_count: int
    preservation_total: int
    unsupported_mutation_count: int
    mutation_count: int
    decision_accuracy: float | None
    state_accuracy: float | None
    preservation_recall: float | None
    unsupported_mutation_rate: float | None
    results: list[dict[str, object]] = Field(default_factory=list)


def preserve_proposal() -> RevisionProposal:
    """A baseline, deliberately ignorant of the message and expected outcome."""
    return RevisionProposal(decision=Decision.NOOP, confidence=0, summary="Preserve all")


def _semantic_state(claims: Sequence[Claim]) -> dict[str, tuple[str, str, str, bool]]:
    if len({claim.claim_id for claim in claims}) != len(claims):
        raise ValueError("Duplicate claim IDs cannot be scored")
    return {
        claim.claim_id: (claim.entity, claim.predicate, claim.value, claim.active)
        for claim in claims
    }


def replay_case(case: ReplayCase, proposal: RevisionProposal) -> ReplayResult:
    """Replay on a copy; rejected proposals never modify the supplied state."""
    case = ReplayCase.model_validate(case.model_dump())
    try:
        proposal = RevisionProposal.model_validate(proposal.model_dump())
        after = apply_revision(
            case.prior_claims, proposal, case.source_message_id, case.message_text
        )
    except ValueError as error:
        return ReplayResult(
            accepted=False,
            after=[claim.model_copy(deep=True) for claim in case.prior_claims],
            error=str(error),
            decision_correct=False,
            state_correct=False,
        )
    return ReplayResult(
        accepted=True,
        after=after,
        decision_correct=proposal.decision == case.expected_decision,
        state_correct=_semantic_state(after) == _semantic_state(case.expected_claims),
    )


def _ratio(numerator: int, denominator: int) -> float | None:
    return numerator / denominator if denominator else None


def score_baseline(cases: Sequence[ReplayCase]) -> BaselineScore:
    """Report denominators and undefined rates; do not equate no edits with success."""
    if len(cases) > 500:
        raise ValueError("Score at most 500 cases at once")
    if len({case.case_id for case in cases}) != len(cases):
        raise ValueError("Case IDs must be unique")
    accepted = correct_decisions = correct_states = preserved = preservation_total = 0
    mutations = unsupported = 0
    rows: list[dict[str, object]] = []
    for case in cases:
        result = replay_case(case, preserve_proposal())
        accepted += result.accepted
        correct_decisions += result.decision_correct
        correct_states += result.state_correct
        before = _semantic_state(case.prior_claims)
        expected = _semantic_state(case.expected_claims)
        after = _semantic_state(result.after)
        for claim_id, value in before.items():
            if expected.get(claim_id) == value:
                preservation_total += 1
                preserved += after.get(claim_id) == value
        for claim_id in before.keys() | after.keys():
            if before.get(claim_id) != after.get(claim_id):
                mutations += 1
                unsupported += after.get(claim_id) != expected.get(claim_id)
        rows.append(
            {
                "case_id": case.case_id,
                "expected_decision": case.expected_decision.value,
                "predicted_decision": Decision.NOOP.value,
                "decision_correct": result.decision_correct,
                "state_correct": result.state_correct,
            }
        )
    return BaselineScore(
        case_count=len(cases),
        accepted_count=accepted,
        decision_correct_count=correct_decisions,
        state_correct_count=correct_states,
        preservation_correct_count=preserved,
        preservation_total=preservation_total,
        unsupported_mutation_count=unsupported,
        mutation_count=mutations,
        decision_accuracy=_ratio(correct_decisions, len(cases)),
        state_accuracy=_ratio(correct_states, len(cases)),
        preservation_recall=_ratio(preserved, preservation_total),
        unsupported_mutation_rate=_ratio(unsupported, mutations),
        results=rows,
    )


def _claim(claim_id: str, entity: str, value: str, *, active: bool = True) -> Claim:
    return Claim(
        claim_id=claim_id,
        entity=entity,
        predicate="access_status",
        value=value,
        active=active,
        source_message_id="controlled-initial",
        evidence_span=f"{entity}: {value}",
    )


def controlled_cases() -> list[ReplayCase]:
    """Six small cases with independently declared expected semantic states."""
    initial = [_claim("a", "Zone A", "CLOSED"), _claim("b", "Zone B", "CLOSED")]
    descriptions = [
        (
            "partial",
            "Partial reopening",
            "Zone A has reopened.",
            Decision.APPLY,
            [{"operation": "REPLACE", "target_claim_id": "a", "new_value": "OPEN"}],
            [_claim("a", "Zone A", "OPEN"), _claim("b", "Zone B", "CLOSED")],
        ),
        (
            "unrelated",
            "Unrelated update",
            "The library will host a book sale.",
            Decision.NOOP,
            [],
            initial,
        ),
        (
            "ambiguous",
            "Ambiguous scope",
            "Some zones may reopen later.",
            Decision.DEFER,
            [],
            initial,
        ),
        (
            "extension",
            "Time extension",
            "Zone B remains closed until 8 PM.",
            Decision.APPLY,
            [{"operation": "REPLACE", "target_claim_id": "b", "new_value": "CLOSED until 8 PM"}],
            [_claim("a", "Zone A", "CLOSED"), _claim("b", "Zone B", "CLOSED until 8 PM")],
        ),
        (
            "retract",
            "Retract a claim",
            "The previous claim that Zone B is closed is withdrawn.",
            Decision.APPLY,
            [{"operation": "RETRACT", "target_claim_id": "b"}],
            [_claim("a", "Zone A", "CLOSED"), _claim("b", "Zone B", "CLOSED", active=False)],
        ),
        (
            "addition",
            "Add a new claim",
            "Zone C is now closed.",
            Decision.APPLY,
            [
                {
                    "operation": "ADD",
                    "new_claim_id": "c",
                    "entity": "Zone C",
                    "predicate": "access_status",
                    "new_value": "CLOSED",
                }
            ],
            [*initial, _claim("c", "Zone C", "CLOSED")],
        ),
    ]
    cases = []
    for case_id, title, text, decision, operations, expected in descriptions:
        proposal = RevisionProposal.model_validate(
            {
                "decision": decision,
                "operations": [{**operation, "evidence_span": text} for operation in operations],
                "confidence": 1.0,
                "summary": "Developer-authored example proposal, not model output",
            }
        )
        cases.append(
            ReplayCase(
                case_id=case_id,
                title=title,
                description=(
                    "Controlled fixture. Expected labels require human review before research use."
                ),
                prior_claims=[claim.model_copy(deep=True) for claim in initial],
                source_message_id=f"controlled-{case_id}",
                message_text=text,
                example_proposal=proposal,
                expected_decision=decision,
                expected_claims=[claim.model_copy(deep=True) for claim in expected],
            )
        )
    return cases
