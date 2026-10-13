"""Source closure and leakage groups are distinct from semantic chain verification."""

from datetime import UTC, datetime, timedelta
from pathlib import Path

from saferev.schemas import NormalizedMessage
from saferev.source_manifest import build_source_manifest

BASE = datetime(2026, 9, 21, 12, tzinfo=UTC)


def _message(
    identifier: str,
    minutes: int,
    *,
    references: list[str] | None = None,
    source: str = "NWS",
    event: str = "Flood Warning",
    headline: str | None = "Flood Warning",
    sender: str = "sender@example.test",
    message_type: str = "Alert",
) -> NormalizedMessage:
    return NormalizedMessage(
        message_id=identifier,
        source=source,
        message_type=message_type,
        sent_at=BASE + timedelta(minutes=minutes),
        references=references or [],
        headline=headline,
        event_type=event,
        raw_path=Path(f"raw/{identifier}.xml"),
        structured_fields={"sender": sender},
    )


def _reference(message: NormalizedMessage) -> str:
    return (
        f"{message.structured_fields['sender']},{message.message_id},"
        f"{message.sent_at.isoformat()}"
    )


def test_three_message_path_has_present_declared_ancestry() -> None:
    first = _message("first", 0)
    second = _message("second", 10, references=[_reference(first)], message_type="Update")
    third = _message("third", 20, references=[_reference(second)], message_type="Update")

    manifest = build_source_manifest([third, first, second])

    assert manifest["summary"]["candidate_link_count"] == 2
    assert manifest["summary"]["resolved_components_with_three_or_more_messages"] == 1
    assert all(pair["declared_ancestor_closure_present"] for pair in manifest["candidate_pairs"])
    assert all(pair["resolved_component_size"] == 3 for pair in manifest["candidate_pairs"])


def test_resolved_pair_can_have_missing_ancestor() -> None:
    older = _message("older", 0)
    parent = _message(
        "parent", 10, references=[_reference(older)], message_type="Update"
    )
    child = _message("child", 20, references=[_reference(parent)], message_type="Update")

    manifest = build_source_manifest([parent, child])
    pair = manifest["candidate_pairs"][0]

    assert pair["child_unresolved_references"] == []
    assert pair["parent_unresolved_references"] == [_reference(older)]
    assert pair["declared_ancestor_closure_present"] is False


def test_missing_second_direct_reference_is_visible() -> None:
    parent = _message("parent", 0)
    missing = _message("missing", 5)
    child = _message(
        "child",
        10,
        references=[_reference(parent), _reference(missing)],
        message_type="Update",
    )

    manifest = build_source_manifest([parent, child])
    pair = manifest["candidate_pairs"][0]

    assert pair["child_unresolved_references"] == [_reference(missing)]
    assert pair["declared_ancestor_closure_present"] is False


def test_review_group_is_conservative_and_order_independent() -> None:
    first = _message("river-a", 0, headline="Flood at River A")
    first_update = _message(
        "river-a-update", 10, references=[_reference(first)], message_type="Update"
    )
    second = _message("river-b", 1, headline="Flood at River B")
    second_update = _message(
        "river-b-update", 11, references=[_reference(second)], message_type="Update"
    )
    other = _message("other", 2, source="IPAWS", event="Road Closure")
    other_update = _message(
        "other-update",
        12,
        references=[_reference(other)],
        source="IPAWS",
        event="Road Closure",
        message_type="Update",
    )
    messages = [first, first_update, second, second_update, other, other_update]

    forward = build_source_manifest(messages)
    reverse = build_source_manifest(list(reversed(messages)))

    assert forward == reverse
    groups = [set(group["candidate_indices"]) for group in forward["review_groups"]]
    assert sorted(len(group) for group in groups) == [1, 2]
