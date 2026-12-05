"""Draft human annotations bound to immutable normalized source snapshots."""

from datetime import UTC, datetime
from typing import Literal

from pydantic import AwareDatetime, Field, field_validator, model_validator

from saferev.chains import message_fingerprint
from saferev.schemas import NormalizedMessage, StrictModel

Relation = Literal[
    "CANCELS",
    "PARTIAL_SUPERSEDES",
    "SUPERSEDES",
    "SUPPORTS",
    "CONFLICTS",
    "INSUFFICIENT",
    "UNRELATED",
]
AnnotationDecision = Literal["APPLY", "PRESERVE", "DEFER"]


class AnnotationDraft(StrictModel):
    """An unreviewed annotation with reproducible source and evidence provenance."""

    prior_snapshot: NormalizedMessage
    update_snapshot: NormalizedMessage
    prior_fingerprint: str = Field(pattern=r"^[0-9a-f]{64}$")
    update_fingerprint: str = Field(pattern=r"^[0-9a-f]{64}$")
    created_at: AwareDatetime
    annotator: str = Field(min_length=1, max_length=200)
    relation: Relation
    decision: AnnotationDecision
    scope: str = Field(min_length=1, max_length=2_000)
    evidence_span: str = Field(min_length=1, max_length=2_000)
    notes: str = Field(default="", max_length=4_000)
    status: Literal["draft"] = "draft"

    @field_validator("annotator", "scope")
    @classmethod
    def nonblank_text(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("field must not be blank")
        return value

    @model_validator(mode="after")
    def validate_provenance(self) -> "AnnotationDraft":
        if not self.prior_snapshot.source.strip() or not self.prior_snapshot.message_id.strip():
            raise ValueError("prior source and message ID must not be blank")
        if not self.update_snapshot.source.strip() or not self.update_snapshot.message_id.strip():
            raise ValueError("update source and message ID must not be blank")
        if self.prior_fingerprint != message_fingerprint(self.prior_snapshot):
            raise ValueError("prior fingerprint does not match its source snapshot")
        if self.update_fingerprint != message_fingerprint(self.update_snapshot):
            raise ValueError("update fingerprint does not match its source snapshot")
        if not self.evidence_span.strip():
            raise ValueError("evidence_span must not be blank")
        evidence_fields = (
            self.update_snapshot.headline,
            self.update_snapshot.description,
            self.update_snapshot.instruction,
            *self.update_snapshot.references,
        )
        if not any(
            field is not None and self.evidence_span in field
            for field in evidence_fields
        ):
            raise ValueError(
                "evidence_span must exactly quote update text or a declared reference"
            )
        return self


def create_annotation(
    prior: NormalizedMessage,
    update: NormalizedMessage,
    *,
    annotator: str,
    relation: Relation,
    decision: AnnotationDecision,
    scope: str,
    evidence_span: str,
    notes: str = "",
) -> AnnotationDraft:
    """Create a draft annotation; it makes no gold-label or mutation claim."""
    return AnnotationDraft(
        prior_snapshot=NormalizedMessage.model_validate(prior.model_dump()),
        update_snapshot=NormalizedMessage.model_validate(update.model_dump()),
        prior_fingerprint=message_fingerprint(prior),
        update_fingerprint=message_fingerprint(update),
        created_at=datetime.now(UTC),
        annotator=annotator,
        relation=relation,
        decision=decision,
        scope=scope,
        evidence_span=evidence_span,
        notes=notes,
    )
