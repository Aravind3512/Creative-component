"""Explicit-value adapter v1 for controlled fixtures, not real CAP claim extraction."""

from collections.abc import Sequence
from typing import Literal, Self

from pydantic import Field, field_validator, model_validator

from saferev.schemas import (
    Claim,
    Decision,
    Operation,
    RevisionOperation,
    RevisionProposal,
    StrictModel,
)
from saferev.state import apply_revision


class FixtureMessage(StrictModel):
    """A synthetic source message; references are fixture IDs, not CAP tuples."""

    message_id: str = Field(min_length=1, max_length=500)
    message_type: Literal["ALERT", "UPDATE", "CANCEL"]
    text: str = Field(max_length=100_000)
    references: list[str] = Field(default_factory=list, max_length=100)

    @model_validator(mode="after")
    def validate_identity(self) -> Self:
        if not self.message_id.strip() or any(not ref.strip() for ref in self.references):
            raise ValueError("message IDs and references must not be blank")
        if len(set(self.references)) != len(self.references):
            raise ValueError("fixture references must be unique")
        if self.message_id in self.references:
            raise ValueError("a fixture message cannot reference itself")
        return self


class FixtureSourcePair(StrictModel):
    """Only two messages are supplied; any other reference remains missing context."""

    context_kind: Literal["controlled_fixture"]
    parent: FixtureMessage
    child: FixtureMessage

    @model_validator(mode="after")
    def validate_pair(self) -> Self:
        if self.parent.message_id == self.child.message_id:
            raise ValueError("fixture parent and child IDs must differ")
        if self.child.message_type not in {"UPDATE", "CANCEL"}:
            raise ValueError("fixture child must be UPDATE or CANCEL")
        if self.parent.message_id not in self.child.references:
            raise ValueError("fixture child must explicitly reference its parent")
        if self.child.message_id in self.parent.references:
            raise ValueError("fixture pair cannot form a reference cycle")
        return self


class ExplicitReplacement(StrictModel):
    """Full expected claim snapshot guards identity, old value, and provenance."""

    expected_claim: Claim
    new_value: str = Field(min_length=1, max_length=2_000)
    child_evidence_span: str = Field(min_length=1, max_length=10_000)

    @model_validator(mode="after")
    def validate_replacement(self) -> Self:
        expected = self.expected_claim
        if not all(
            value.strip()
            for value in (
                expected.claim_id,
                expected.entity,
                expected.predicate,
                expected.value,
                expected.source_message_id,
                expected.evidence_span,
                self.new_value,
                self.child_evidence_span,
            )
        ):
            raise ValueError("replacement values, identity, and evidence must not be blank")
        if not expected.active:
            raise ValueError("replacement requires an active expected claim")
        if self.new_value == expected.value:
            raise ValueError("replacement requires a different new value")
        return self


# Planned extension (client clarification, 2026-10-07): APPLY is a decision;
# ADD/REPLACE are operations. state.py already executes explicitly supplied ADD
# operations, but this fixture adapter intentionally accepts replacements only.
# Before supporting new live claims, define source-field evidence and entity,
# geography, and validity-time scope; distinguish additions from duplicates and
# corrections; then test new/duplicate/conflicting claims on copied state.
# A separate new alert must not require an invented predecessor. PRESERVE means
# unchanged, while DEFER records insufficient evidence. Neither creates a claim.
# Keep real-data execution disabled until this mapping is validated.


class ExplicitValueProposal(StrictModel):
    """No implicit conversion from annotation prose or rubric PRESERVE into edits."""

    adapter_version: Literal["explicit-value-v1"]
    parent_message_id: str = Field(min_length=1, max_length=500)
    child_message_id: str = Field(min_length=1, max_length=500)
    source_relation: Literal["UPDATE", "CANCEL"]
    claim_decision: Literal["APPLY", "DEFER", "NOT_ASSESSED"]
    replacement: ExplicitReplacement | None = None
    deferred_target_claim_id: str | None = Field(default=None, min_length=1, max_length=200)
    defer_reason: str | None = Field(default=None, min_length=1, max_length=2_000)

    @field_validator(
        "parent_message_id", "child_message_id", "deferred_target_claim_id", "defer_reason"
    )
    @classmethod
    def nonblank(cls, value: str | None) -> str | None:
        if value is not None and not value.strip():
            raise ValueError("proposal identity and reason must not be blank")
        return value

    @model_validator(mode="after")
    def validate_decision(self) -> Self:
        if self.claim_decision == "APPLY":
            if self.source_relation != "UPDATE" or self.replacement is None:
                raise ValueError("v1 APPLY supports only one explicit Update replacement")
        elif self.replacement is not None:
            raise ValueError("only APPLY may carry replacement values")
        if self.claim_decision == "DEFER":
            if self.deferred_target_claim_id is None or self.defer_reason is None:
                raise ValueError("DEFER requires a named target and a reason")
        elif self.deferred_target_claim_id is not None or self.defer_reason is not None:
            raise ValueError("only DEFER may carry a deferred target or reason")
        return self


class FixtureAdapterResult(StrictModel):
    adapter_version: Literal["explicit-value-v1"] = "explicit-value-v1"
    context_kind: Literal["controlled_fixture"] = "controlled_fixture"
    claim_decision: Literal["APPLY", "DEFER", "NOT_ASSESSED"]
    deferred_target_claim_id: str | None
    defer_reason: str | None
    lifecycle_action: Literal["SUPERSEDE_REFERENCED_ALERT", "CANCEL_REFERENCED_ALERT"]
    referenced_message_id: str
    child_message_id: str
    missing_direct_message_ids: list[str]
    missing_older_message_ids: list[str]
    executor_proposal: RevisionProposal | None
    after: list[Claim]


def apply_fixture_proposal(
    state: Sequence[Claim], proposal: ExplicitValueProposal, context: FixtureSourcePair
) -> FixtureAdapterResult:
    """Check expected state and execute immediately on a copy; never persist source edits.

    Exact quotes prove presence only. Values are supplied by the fixture author;
    this function does not infer or verify that source text entails a claim change.
    """
    # Nested model_copy/update can bypass validators, so revalidate every boundary.
    proposal = ExplicitValueProposal.model_validate(proposal.model_dump())
    context = FixtureSourcePair.model_validate(context.model_dump())
    if len(state) > 1000:
        raise ValueError("state exceeds 1000 claims")
    copied = [Claim.model_validate(claim.model_dump()) for claim in state]
    indexed = {claim.claim_id: claim for claim in copied}
    if len(indexed) != len(copied):
        raise ValueError("state contains duplicate claim IDs")
    if (
        proposal.parent_message_id != context.parent.message_id
        or proposal.child_message_id != context.child.message_id
        or proposal.source_relation != context.child.message_type
    ):
        raise ValueError("proposal identities or relation do not match the supplied source pair")
    missing_direct = sorted(set(context.child.references) - {context.parent.message_id})
    missing_older = sorted(context.parent.references)
    executor_proposal = None
    if proposal.claim_decision == "APPLY":
        if missing_direct:
            raise ValueError("missing direct predecessor prohibits APPLY; use explicit DEFER")
        replacement = proposal.replacement
        assert replacement is not None
        expected = replacement.expected_claim
        target = indexed.get(expected.claim_id)
        if target is None or target != expected:
            raise ValueError("expected claim snapshot does not match the current state")
        if expected.source_message_id != context.parent.message_id:
            raise ValueError("expected claim provenance does not match the supplied parent")
        if expected.evidence_span not in context.parent.text:
            raise ValueError("old evidence is not an exact substring of the parent")
        executor_proposal = RevisionProposal(
            decision=Decision.APPLY,
            operations=[
                RevisionOperation(
                    operation=Operation.REPLACE,
                    target_claim_id=expected.claim_id,
                    new_value=replacement.new_value,
                    evidence_span=replacement.child_evidence_span,
                )
            ],
            confidence=0,
            summary="Explicit-value-v1 controlled replacement; semantic support not evaluated.",
        )
    elif proposal.claim_decision == "DEFER":
        target_id = proposal.deferred_target_claim_id
        assert target_id is not None
        target = indexed.get(target_id)
        if target is None or not target.active:
            raise ValueError("DEFER target must name an active claim in the supplied state")
        if target.source_message_id != context.parent.message_id:
            raise ValueError("DEFER target provenance does not match the supplied parent")
        executor_proposal = RevisionProposal(
            decision=Decision.DEFER,
            confidence=0,
            summary="Explicit-value-v1 deferral; reason retained in adapter result.",
        )
    # NOT_ASSESSED intentionally has no executor decision; it is not rubric PRESERVE.
    after = (
        apply_revision(copied, executor_proposal, context.child.message_id, context.child.text)
        if executor_proposal is not None
        else copied
    )
    return FixtureAdapterResult(
        claim_decision=proposal.claim_decision,
        deferred_target_claim_id=proposal.deferred_target_claim_id,
        defer_reason=proposal.defer_reason,
        lifecycle_action=(
            "CANCEL_REFERENCED_ALERT"
            if context.child.message_type == "CANCEL"
            else "SUPERSEDE_REFERENCED_ALERT"
        ),
        referenced_message_id=context.parent.message_id,
        child_message_id=context.child.message_id,
        missing_direct_message_ids=missing_direct,
        missing_older_message_ids=missing_older,
        executor_proposal=executor_proposal,
        after=after,
    )
