from datetime import UTC, datetime
from pathlib import Path

import pytest
from pydantic import ValidationError

from saferev.annotations import create_annotation
from saferev.chains import message_fingerprint
from saferev.schemas import NormalizedMessage


def message(message_id: str, *, headline: str, source: str = "NWS") -> NormalizedMessage:
    return NormalizedMessage(
        message_id=message_id,
        source=source,
        message_type="Alert",
        sent_at=datetime(2026, 1, 1, tzinfo=UTC),
        headline=headline,
        raw_path=Path(f"{message_id}.xml"),
    )


def test_annotation_pins_snapshots_and_serializes_as_draft() -> None:
    prior = message("prior", headline="Zone A is closed.")
    update = message("update", headline="Zone A is open.")
    draft = create_annotation(
        prior,
        update,
        annotator="reviewer-1",
        relation="PARTIAL_SUPERSEDES",
        decision="APPLY",
        scope="Zone A access only",
        evidence_span="Zone A is open.",
    )
    encoded = draft.model_dump_json()
    restored = type(draft).model_validate_json(encoded)
    assert restored.status == "draft"
    assert restored.prior_snapshot == prior
    assert restored.update_snapshot == update
    assert restored.prior_fingerprint == message_fingerprint(prior)
    assert restored.update_fingerprint == message_fingerprint(update)
    assert restored.created_at.tzinfo is not None


def test_annotation_snapshots_do_not_follow_later_source_mutation() -> None:
    prior = message("prior", headline="Prior.")
    update = message("update", headline="Zone A is open.")
    draft = create_annotation(
        prior,
        update,
        annotator="reviewer-1",
        relation="SUPERSEDES",
        decision="APPLY",
        scope="Zone A",
        evidence_span="Zone A is open.",
    )
    update.headline = "Changed after annotation."
    assert draft.update_snapshot.headline == "Zone A is open."


def test_metadata_is_not_accepted_as_evidence() -> None:
    prior = message("prior", headline="Prior.")
    update = message("update", headline="Current headline.").model_copy(
        update={"structured_fields": {"instruction": "Hidden metadata phrase."}}
    )
    with pytest.raises(ValidationError, match="evidence_span"):
        create_annotation(
            prior,
            update,
            annotator="reviewer-1",
            relation="SUPPORTS",
            decision="PRESERVE",
            scope="No change",
            evidence_span="Hidden metadata phrase.",
        )


def test_rejects_mismatched_fingerprint_or_invalid_vocabulary() -> None:
    prior = message("prior", headline="Prior.")
    update = message("update", headline="Current.")
    draft = create_annotation(
        prior,
        update,
        annotator="reviewer-1",
        relation="CONFLICTS",
        decision="DEFER",
        scope="Zone A",
        evidence_span="Current.",
    )
    with pytest.raises(ValidationError, match="fingerprint"):
        draft.model_copy(update={"update_fingerprint": "0" * 64}).model_validate(
            draft.model_copy(update={"update_fingerprint": "0" * 64}).model_dump()
        )
    with pytest.raises(ValidationError):
        create_annotation(
            prior,
            update,
            annotator=" ",
            relation="MAKES_GOLD_TRUTH",  # type: ignore[arg-type]
            decision="APPLY",
            scope="Zone A",
            evidence_span="Current.",
        )


def test_evidence_must_be_exact_and_come_from_update_text() -> None:
    prior = message("prior", headline="Quote only in prior.")
    update = message("update", headline="Current details.", source="IPAWS")
    with pytest.raises(ValidationError, match="exactly quote"):
        create_annotation(
            prior,
            update,
            annotator="reviewer-1",
            relation="SUPERSEDES",
            decision="APPLY",
            scope="Entire alert",
            evidence_span="Quote only in prior.",
        )


def test_cancellation_draft_accepts_exact_declared_reference() -> None:
    prior = message("prior", headline="Prior alert.")
    reference = "sender@example.invalid,prior,2026-01-01T00:00:00+00:00"
    cancel = NormalizedMessage(
        message_id="cancel",
        source="NWS",
        message_type="Cancel",
        sent_at=datetime(2026, 1, 1, 1, tzinfo=UTC),
        references=[reference],
        raw_path=Path("cancel.xml"),
        event_type="CAP cancellation",
        structured_fields={"info_present": False},
    )

    draft = create_annotation(
        prior,
        cancel,
        annotator="reviewer-1",
        relation="CANCELS",
        decision="APPLY",
        scope="Referenced alert",
        evidence_span=reference,
    )
    assert draft.relation == "CANCELS"
    assert draft.evidence_span == reference
