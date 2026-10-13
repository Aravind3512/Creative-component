from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from saferev.chains import controlled_messages, inspect_references, message_fingerprint
from saferev.schemas import NormalizedMessage
from saferev.storage import message_fingerprint as stored_message_fingerprint


def message(
    message_id: str,
    *,
    source: str = "NWS",
    sent_at: datetime | None = None,
    references: list[str] | None = None,
    sender: str | None = "sender@example.invalid",
    headline: str = "Synthetic source text.",
) -> NormalizedMessage:
    stamp = sent_at or datetime(2026, 1, 1, tzinfo=UTC)
    fields: dict[str, object] = {}
    if sender is not None:
        fields["sender"] = sender
    return NormalizedMessage(
        message_id=message_id,
        source=source,
        message_type="Alert",
        sent_at=stamp,
        references=references or [],
        headline=headline,
        raw_path=Path(f"{message_id}.xml"),
        structured_fields=fields,
    )


def test_resolves_cap_tuple_and_deduplicates_identical_snapshot() -> None:
    prior = message("prior", sent_at=datetime(2026, 1, 1, tzinfo=UTC))
    ref = f"sender@example.invalid,prior,{prior.sent_at.isoformat()}"
    update = message("update", sent_at=prior.sent_at + timedelta(minutes=1), references=[ref])

    result = inspect_references([update, prior, prior])

    assert len(result.messages) == 2
    assert len(result.links) == 1
    assert result.links[0].parent_fingerprint == message_fingerprint(prior)
    assert result.links[0].child_fingerprint == message_fingerprint(update)
    assert result.issues == []


def test_cap_tuple_does_not_cross_source_and_fingerprint_ignores_raw_path() -> None:
    prior = message("prior", source="NWS", sent_at=datetime(2026, 1, 1, tzinfo=UTC))
    ref = f"sender@example.invalid,prior,{prior.sent_at.isoformat()}"
    update = message(
        "update",
        source="IPAWS",
        sent_at=prior.sent_at + timedelta(minutes=1),
        references=[ref],
    )
    assert inspect_references([prior, update]).links == []
    same_snapshot_other_path = prior.model_copy(update={"raw_path": Path("elsewhere.xml")})
    assert message_fingerprint(prior) == stored_message_fingerprint(prior)
    assert message_fingerprint(prior) == message_fingerprint(same_snapshot_other_path)
    assert len(inspect_references([prior, same_snapshot_other_path]).messages) == 1


def test_bare_ids_are_source_scoped_and_missing_reference_is_reported() -> None:
    prior = message("same-id", source="NWS")
    update = message(
        "update",
        source="IPAWS",
        sent_at=prior.sent_at + timedelta(minutes=1),
        references=["same-id"],
    )
    result = inspect_references([prior, update])
    assert result.links == []
    assert any("unresolved reference" in issue for issue in result.issues)


def test_conflicting_same_source_identifier_is_ambiguous() -> None:
    stamp = datetime(2026, 1, 1, tzinfo=UTC)
    first = message("prior", sent_at=stamp, headline="First version.")
    conflict = message("prior", sent_at=stamp, headline="Conflicting version.")
    update = message("update", sent_at=stamp + timedelta(minutes=1), references=["prior"])
    result = inspect_references([first, conflict, update])
    assert result.links == []
    assert any("ambiguous conflicting versions" in issue for issue in result.issues)
    assert any("ambiguous reference" in issue for issue in result.issues)


def test_rejects_non_chronological_and_self_references() -> None:
    stamp = datetime(2026, 1, 1, tzinfo=UTC)
    later_parent = message("later", sent_at=stamp + timedelta(minutes=2))
    child = message("child", sent_at=stamp + timedelta(minutes=1), references=["later"])
    self_ref = message("self", sent_at=stamp, references=["self"])
    result = inspect_references([later_parent, child, self_ref])
    assert result.links == []
    assert any("non-chronological" in issue for issue in result.issues)
    assert any("self-reference" in issue for issue in result.issues)


def test_controlled_batch_has_resolved_and_missing_cap_references() -> None:
    result = inspect_references(controlled_messages())
    assert len(result.messages) == 3
    assert len(result.links) == 1
    assert any("unresolved reference" in issue for issue in result.issues)
    assert all(message.source_url is None for message in result.messages)


def test_message_batch_is_bounded() -> None:
    one = message("one")
    with pytest.raises(ValueError, match="exceeds 500"):
        inspect_references([one] * 501)
