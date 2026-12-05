"""Versioned shape for agent-only CAP revision annotations.

Shape validation is deliberately separate from source and semantic validation.
"""

from typing import Literal, Self

from pydantic import Field, field_validator, model_validator

from saferev.agent_annotation_audit import AgentEvidence
from saferev.schemas import StrictModel


class ClaimTarget(StrictModel):
    """One claim whose current treatment the annotator is assessing."""

    domain: str = Field(min_length=1, max_length=100)
    entity: str = Field(min_length=1, max_length=500)
    predicate: str = Field(min_length=1, max_length=200)
    geography: str = Field(min_length=1, max_length=500)
    valid_time: str = Field(min_length=1, max_length=500)
    claim_id: str | None = Field(default=None, min_length=1, max_length=200)

    @field_validator("domain", "entity", "predicate", "geography", "valid_time")
    @classmethod
    def nonblank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("claim target fields must not be blank")
        return value


class AgentAnnotationV2(StrictModel):
    """One source-declared lifecycle action plus one optional claim assessment."""

    rubric_version: Literal["agent-silver-v2"] = "agent-silver-v2"
    label_status: Literal["model_silver"] = "model_silver"
    candidate_index: int = Field(ge=0)
    parent_message_id: str = Field(min_length=1)
    child_message_id: str = Field(min_length=1)
    declared_reference: str = Field(min_length=1)
    source_relation: Literal["UPDATE", "CANCEL"]
    lifecycle_action: Literal["SUPERSEDE_REFERENCED_ALERT", "CANCEL_REFERENCED_ALERT"]
    claim_target: ClaimTarget | None
    claim_decision: Literal["APPLY", "PRESERVE", "DEFER", "NOT_ASSESSED"]
    semantic_change: str | None = None
    preservation_basis: Literal["EXPLICIT_UNCHANGED", "OUT_OF_SCOPE"] | None = None
    semantic_evidence: list[AgentEvidence] = Field(default_factory=list)
    missing_context: list[str] = Field(default_factory=list)
    historical_retention: Literal["RETAIN_RAW_SNAPSHOT"] = "RETAIN_RAW_SNAPSHOT"
    rationale: str = Field(min_length=1, max_length=4_000)

    @model_validator(mode="after")
    def validate_decision_contract(self) -> Self:
        expected_action = (
            "CANCEL_REFERENCED_ALERT"
            if self.source_relation == "CANCEL"
            else "SUPERSEDE_REFERENCED_ALERT"
        )
        if self.lifecycle_action != expected_action:
            raise ValueError("lifecycle action does not match the source relation")
        if self.claim_target is None:
            if self.claim_decision != "NOT_ASSESSED":
                raise ValueError("a claim decision requires a specific claim target")
        elif self.claim_decision == "NOT_ASSESSED":
            raise ValueError("NOT_ASSESSED cannot name a claim target")
        if self.claim_decision == "NOT_ASSESSED" and self.semantic_evidence:
            raise ValueError("NOT_ASSESSED cannot include semantic evidence")
        if self.claim_decision == "APPLY":
            if not self.semantic_change or not self.semantic_change.strip():
                raise ValueError("APPLY requires a supported semantic change")
            if not self.semantic_evidence:
                raise ValueError("APPLY requires semantic source evidence")
        elif self.semantic_change is not None:
            raise ValueError("only APPLY may specify a semantic change")
        if self.claim_decision == "PRESERVE":
            if self.preservation_basis is None or not self.semantic_evidence:
                raise ValueError("PRESERVE requires an explicit basis and source evidence")
        elif self.preservation_basis is not None:
            raise ValueError("preservation basis is only valid for PRESERVE")
        if self.claim_decision == "DEFER" and not self.missing_context:
            raise ValueError("DEFER requires a reason in missing_context")
        if self.missing_context and self.claim_decision in {"APPLY", "PRESERVE"}:
            raise ValueError("missing context cannot support APPLY or PRESERVE")
        if not self.rationale.strip():
            raise ValueError("rationale must not be blank")
        return self
