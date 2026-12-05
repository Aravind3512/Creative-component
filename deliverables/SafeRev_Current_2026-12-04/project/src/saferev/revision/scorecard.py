"""Offline structural outcome accounting for explicitly authored scoped examples.

No claim correspondence is inferred: IDs are stable fixture keys. This is development
instrumentation, not a frozen study metric, model reference, semantic judge or executor.
"""

from collections.abc import Sequence
from typing import Literal, Self

from pydantic import Field, model_validator

from saferev.claim_contract import (
    ContractModel,
    Identifier,
    ScopedClaim,
    Text,
    claim_content,
)
from saferev.research_contract import canonical, catalog_hash, digest, validate_catalog

Decision = Literal["APPLY", "PRESERVE", "DEFER"]
Status = Literal["COMPLETED", "REJECTED", "FAILED", "NOT_RUN"]
STATUSES: tuple[Status, ...] = ("COMPLETED", "REJECTED", "FAILED", "NOT_RUN")


def _claims(claims: Sequence[ScopedClaim]) -> list[ScopedClaim]:
    checked = validate_catalog(claims)
    if any(claim.source.provider_id != "AUTHORED-FIXTURE" for claim in checked):
        raise ValueError("This development scorecard accepts authored fixture catalogs only")
    return checked


def _content(claims: Sequence[ScopedClaim]) -> dict[str, bytes]:
    return {claim.claim_id: canonical(claim_content(claim)) for claim in _claims(claims)}


class AuthoredCase(ContractModel):
    material_kind: Literal["AUTHORED_FIXTURE"] = "AUTHORED_FIXTURE"
    case_id: Identifier
    title: Text
    prior: list[ScopedClaim] = Field(max_length=100)
    expected: list[ScopedClaim] = Field(max_length=100)
    expected_decision: Decision

    @model_validator(mode="after")
    def validate_expectation(self) -> Self:
        before, expected = _content(self.prior), _content(self.expected)
        if self.expected_decision != "APPLY" and before != expected:
            raise ValueError("PRESERVE/DEFER expectation must retain prior structural content")
        return self


class RecordedOutcome(ContractModel):
    case_id: Identifier
    status: Status
    decision: Decision | None
    intended_after: list[ScopedClaim] | None = Field(max_length=100)
    recorded_after: list[ScopedClaim] | None = Field(max_length=100)
    reason: Text

    @model_validator(mode="after")
    def validate_record(self) -> Self:
        for catalog in (self.intended_after, self.recorded_after):
            if catalog is not None:
                _claims(catalog)
        if self.status == "COMPLETED" and (
            self.decision is None or self.intended_after is None or self.recorded_after is None
        ):
            raise ValueError("Completed outcome needs decision and both explicit snapshots")
        if self.status in {"FAILED", "NOT_RUN"} and self.recorded_after is not None:
            raise ValueError("Failed/unrun outcome cannot invent a recorded after-state")
        if self.status == "NOT_RUN" and (
            self.decision is not None or self.intended_after is not None
        ):
            raise ValueError("Unrun outcome cannot invent a decision or intended state")
        return self


class Ratio(ContractModel):
    numerator: int
    denominator: int
    value: float | None


def _ratio(numerator: int, denominator: int) -> Ratio:
    return Ratio(
        numerator=numerator,
        denominator=denominator,
        value=numerator / denominator if denominator else None,
    )


class StateScore(ContractModel):
    exact_match: bool
    required_change_ids: list[str]
    achieved_change_ids: list[str]
    missed_change_ids: list[str]
    unaffected_ids: list[str]
    preserved_ids: list[str]
    altered_unaffected_ids: list[str]
    actual_change_ids: list[str]
    unexpected_change_ids: list[str]
    wrong_change_ids: list[str]
    unsupported_change_ids: list[str]


def _state_score(case: AuthoredCase, actual: Sequence[ScopedClaim]) -> StateScore:
    before, expected, after = _content(case.prior), _content(case.expected), _content(actual)
    required = {
        key for key in before.keys() | expected.keys() if before.get(key) != expected.get(key)
    }
    changed = {key for key in before.keys() | after.keys() if before.get(key) != after.get(key)}
    achieved = {key for key in required if after.get(key) == expected.get(key)}
    unaffected = {key for key in before if expected.get(key) == before[key]}
    preserved = {key for key in unaffected if after.get(key) == before[key]}
    unsupported = {key for key in changed if after.get(key) != expected.get(key)}
    return StateScore(
        exact_match=after == expected,
        required_change_ids=sorted(required),
        achieved_change_ids=sorted(achieved),
        missed_change_ids=sorted(required - achieved),
        unaffected_ids=sorted(unaffected),
        preserved_ids=sorted(preserved),
        altered_unaffected_ids=sorted(unaffected - preserved),
        actual_change_ids=sorted(changed),
        unexpected_change_ids=sorted(changed - required),
        wrong_change_ids=sorted(required & changed - achieved),
        unsupported_change_ids=sorted(unsupported),
    )


class CaseScore(ContractModel):
    case_id: str
    title: str
    status: Status
    expected_decision: Decision
    recorded_decision: Decision | None
    decision_match: bool | None
    intended: StateScore | None
    recorded: StateScore | None
    reason: str


class StateTotals(ContractModel):
    available_cases: Ratio
    exact_states: Ratio
    achieved_changes: Ratio
    preserved_claims: Ratio
    unsupported_changes: Ratio
    expected_changes_not_measured: int
    unaffected_claims_not_measured: int
    unexpected_changes: int
    wrong_changes: int
    unavailable_case_ids: list[str]


class OutcomeScorecard(ContractModel):
    version: Literal["authored-scoped-outcome-scorecard-v1"] = (
        "authored-scoped-outcome-scorecard-v1"
    )
    method: str
    evidence_kind: Literal["AUTHORED_STRUCTURAL_AGREEMENT"] = "AUTHORED_STRUCTURAL_AGREEMENT"
    input_sha256: str
    case_count: int
    supplied_outcome_count: int
    status_counts: dict[str, int]
    deferral_count: int
    decision_agreement: Ratio
    completed_joint_agreement: Ratio
    intended: StateTotals
    recorded: StateTotals
    rows: list[CaseScore]
    execution_authorized: Literal[False] = False
    model_calls: Literal[0] = 0
    real_pair_quota_credit: Literal[0] = 0


def _totals(
    rows: list[CaseScore], stage: Literal["intended", "recorded"], required: int, unaffected: int
) -> StateTotals:
    available = [(row.case_id, getattr(row, stage)) for row in rows]
    scores: list[StateScore] = [score for _, score in available if score is not None]
    measured_changes = sum(len(score.required_change_ids) for score in scores)
    measured_unaffected = sum(len(score.unaffected_ids) for score in scores)
    return StateTotals(
        available_cases=_ratio(len(scores), len(rows)),
        exact_states=_ratio(sum(score.exact_match for score in scores), len(scores)),
        achieved_changes=_ratio(sum(len(s.achieved_change_ids) for s in scores), measured_changes),
        preserved_claims=_ratio(sum(len(s.preserved_ids) for s in scores), measured_unaffected),
        unsupported_changes=_ratio(
            sum(len(s.unsupported_change_ids) for s in scores),
            sum(len(s.actual_change_ids) for s in scores),
        ),
        expected_changes_not_measured=required - measured_changes,
        unaffected_claims_not_measured=unaffected - measured_unaffected,
        unexpected_changes=sum(len(s.unexpected_change_ids) for s in scores),
        wrong_changes=sum(len(s.wrong_change_ids) for s in scores),
        unavailable_case_ids=[case_id for case_id, score in available if score is None],
    )


def score_outcomes(
    method: str, cases: Sequence[AuthoredCase], outcomes: Sequence[RecordedOutcome]
) -> OutcomeScorecard:
    """Account for every scheduled fixture; never turn missing/failure into preservation."""
    if not method.strip() or len(method) > 200:
        raise ValueError("Supply a nonempty method label of at most 200 characters")
    if len(cases) > 500 or len(outcomes) > 500:
        raise ValueError("Score at most 500 cases/outcomes")
    checked = [AuthoredCase.model_validate(case) for case in cases]
    recorded = [RecordedOutcome.model_validate(outcome) for outcome in outcomes]
    case_ids = {case.case_id for case in checked}
    if len(case_ids) != len(checked):
        raise ValueError("Duplicate case IDs")
    by_id = {outcome.case_id: outcome for outcome in recorded}
    if len(by_id) != len(recorded) or by_id.keys() - case_ids:
        raise ValueError("Duplicate outcomes or outcome for unscheduled case")
    binding = {
        "method": method,
        "cases": [case.model_dump(mode="json") for case in checked],
        "outcomes": [outcome.model_dump(mode="json") for outcome in recorded],
    }
    if len(canonical(binding)) > 2_000_000:
        raise ValueError("Scorecard input exceeds 2 MB; no silent truncation")
    rows = []
    total_required = total_unaffected = 0
    for case in checked:
        expected = _state_score(case, case.expected)
        total_required += len(expected.required_change_ids)
        total_unaffected += len(expected.unaffected_ids)
        outcome = by_id.get(case.case_id)
        if outcome is None:
            outcome = RecordedOutcome(
                case_id=case.case_id,
                status="NOT_RUN",
                decision=None,
                intended_after=None,
                recorded_after=None,
                reason="No outcome supplied for this scheduled authored case",
            )
        if (
            outcome.status == "REJECTED"
            and outcome.recorded_after is not None
            and catalog_hash(outcome.recorded_after) != catalog_hash(case.prior)
        ):
            raise ValueError("Rejected outcome must retain the exact prior snapshot")
        if outcome.decision in {"PRESERVE", "DEFER"} and any(
            catalog is not None and _content(catalog) != _content(case.prior)
            for catalog in (outcome.intended_after, outcome.recorded_after)
        ):
            raise ValueError("PRESERVE/DEFER outcome cannot carry changed structural content")
        rows.append(
            CaseScore(
                case_id=case.case_id,
                title=case.title,
                status=outcome.status,
                expected_decision=case.expected_decision,
                recorded_decision=outcome.decision,
                decision_match=outcome.decision == case.expected_decision
                if outcome.decision is not None
                else None,
                intended=_state_score(case, outcome.intended_after)
                if outcome.intended_after is not None
                else None,
                recorded=_state_score(case, outcome.recorded_after)
                if outcome.recorded_after is not None
                else None,
                reason=outcome.reason,
            )
        )
    return OutcomeScorecard(
        method=method,
        input_sha256=digest(binding),
        case_count=len(checked),
        supplied_outcome_count=len(recorded),
        status_counts={status: sum(row.status == status for row in rows) for status in STATUSES},
        deferral_count=sum(row.recorded_decision == "DEFER" for row in rows),
        decision_agreement=_ratio(
            sum(row.decision_match is True for row in rows),
            sum(row.recorded_decision is not None for row in rows),
        ),
        completed_joint_agreement=_ratio(
            sum(
                row.status == "COMPLETED"
                and row.decision_match is True
                and row.recorded is not None
                and row.recorded.exact_match
                for row in rows
            ),
            len(rows),
        ),
        intended=_totals(rows, "intended", total_required, total_unaffected),
        recorded=_totals(rows, "recorded", total_required, total_unaffected),
        rows=rows,
    )


def _literal(value: str) -> str:
    """Keep supplied method/case/reason strings literal in a downloadable report."""
    import html
    import re

    return (
        re.sub(r"([\\`*_{}\[\]()#+.!|>~-])", r"\\\1", html.escape(value))
        .replace("\r", "")
        .replace("\n", "<br>")
    )


def build_scorecard_report(score: OutcomeScorecard) -> str:
    """Readable development report with all denominators and unmeasured outcomes."""
    score = OutcomeScorecard.model_validate(score)
    lines = [
        "# Authored scoped outcome scorecard",
        "",
        "Controlled structural agreement only; no independent semantic accuracy is measured.",
        "LLM annotation: not run. Separate LLM verification: not run. Model calls: 0.",
        "Execution: not authorized. Recorded snapshots are supplied offline fixture outcomes.",
        "No study runtime/input/method freeze or real-data quota credit is granted.",
        "",
        "Method/profile: " + _literal(score.method),
        "Input SHA-256: " + score.input_sha256,
        f"Scheduled cases: {score.case_count}; supplied outcomes: {score.supplied_outcome_count}.",
        "; ".join(f"{key}: {value}" for key, value in score.status_counts.items()),
        f"Explicit DEFER decisions: {score.deferral_count}.",
        "",
        "| Measure | Intended snapshot | Recorded snapshot |",
        "| --- | --- | --- |",
    ]
    for label, key in (
        ("Cases with measurable snapshots / scheduled", "available_cases"),
        ("Exact expected states / measured", "exact_states"),
        ("Expected claim changes achieved / measured expected changes", "achieved_changes"),
        ("Unaffected claims preserved / measured unaffected claims", "preserved_claims"),
        ("Unsupported claim changes / measured changes", "unsupported_changes"),
    ):
        values = []
        for totals in (score.intended, score.recorded):
            ratio: Ratio = getattr(totals, key)
            suffix = "undefined" if ratio.value is None else f"{ratio.value:.1%}"
            values.append(f"{ratio.numerator}/{ratio.denominator} ({suffix})")
        lines.append(f"| {label} | {' | '.join(values)} |")
    joint = score.completed_joint_agreement
    lines += [
        "",
        f"Completed cases with both matching decision and recorded state: "
        f"{joint.numerator}/{joint.denominator} scheduled cases.",
        "A matching unchanged state cannot turn a rejection, failure or missing run into success.",
        "Missed changes include wrong final values. Unexpected changes include unsupported "
        "additions, "
        "removals or edits outside the declared expected change set.",
        "Only exact supplied fields are compared; provenance-only refreshes do not count as "
        "content changes. Claim IDs are stable fixture correspondence keys; no text rematching.",
        "",
    ]
    for label, totals in (("Intended", score.intended), ("Recorded", score.recorded)):
        lines.append(
            f"{label} unmeasured: {totals.expected_changes_not_measured} expected changes, "
            f"{totals.unaffected_claims_not_measured} unaffected claims; unavailable cases: "
            + (_literal(", ".join(totals.unavailable_case_ids)) or "none")
            + "."
        )
    lines += [
        "",
        "| Case | Status | Expected decision | Recorded decision | Reason |",
        "| --- | --- | --- | --- | --- |",
    ]
    for row in score.rows:
        lines.append(
            f"| {_literal(row.case_id)} | {row.status} | {row.expected_decision} | "
            f"{row.recorded_decision or 'Not measured'} | {_literal(row.reason)} |"
        )
        for label, state in (("Intended", row.intended), ("Recorded", row.recorded)):
            if state is not None:
                details = (
                    f"{label}: achieved={state.achieved_change_ids}; "
                    f"missed={state.missed_change_ids}; preserved={state.preserved_ids}; "
                    f"altered unaffected={state.altered_unaffected_ids}; "
                    f"unexpected={state.unexpected_change_ids}; wrong={state.wrong_change_ids}"
                )
                lines.append(f"| {_literal(details)} | | | | |")
    result = "\n".join(lines) + "\n"
    if len(result.encode()) > 2_000_000:
        raise ValueError("Scorecard report exceeds 2 MB; no silent truncation")
    return result
