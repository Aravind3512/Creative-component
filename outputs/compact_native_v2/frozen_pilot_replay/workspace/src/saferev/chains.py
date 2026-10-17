"""Conservative, bounded linking of source messages by explicit references."""

from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path

from pydantic import Field

from saferev.schemas import NormalizedMessage, StrictModel
from saferev.storage import message_fingerprint as message_fingerprint

MAX_CHAIN_MESSAGES = 500


class ReferenceLink(StrictModel):
    """One resolved reference from an updating message to a prior snapshot."""

    parent_fingerprint: str = Field(pattern=r"^[0-9a-f]{64}$")
    child_fingerprint: str = Field(pattern=r"^[0-9a-f]{64}$")
    reference: str = Field(min_length=1, max_length=2_000)


class ChainInspection(StrictModel):
    """Deduplicated records, defensible reference links, and unresolved conditions."""

    messages: list[NormalizedMessage]
    links: list[ReferenceLink]
    issues: list[str]


def _cap_identity(message: NormalizedMessage) -> tuple[str, str, str, datetime] | None:
    sender = message.structured_fields.get("sender")
    if not isinstance(sender, str) or not sender.strip():
        return None
    return (message.source, sender, message.message_id, message.sent_at.astimezone(UTC))


def _parse_cap_reference(reference: str, source: str) -> tuple[str, str, str, datetime] | None:
    parts = reference.split(",", maxsplit=2)
    if len(parts) != 3:
        return None
    sender, identifier, timestamp = (part.strip() for part in parts)
    if not sender or not identifier:
        return None
    try:
        sent_at = datetime.fromisoformat(timestamp)
    except ValueError:
        return None
    if sent_at.tzinfo is None or sent_at.utcoffset() is None:
        return None
    return (source, sender, identifier, sent_at.astimezone(UTC))


def _would_cycle(parent: str, child: str, adjacency: dict[str, set[str]]) -> bool:
    pending = [child]
    visited: set[str] = set()
    while pending:
        current = pending.pop()
        if current == parent:
            return True
        if current not in visited:
            visited.add(current)
            pending.extend(adjacency.get(current, set()))
    return False


def inspect_references(messages: Sequence[NormalizedMessage]) -> ChainInspection:
    """Resolve only explicit IDs or CAP tuples; never infer a link from content/time."""
    if len(messages) > MAX_CHAIN_MESSAGES:
        raise ValueError(f"message batch exceeds {MAX_CHAIN_MESSAGES} records")

    by_fingerprint: dict[str, NormalizedMessage] = {}
    for message in messages:
        fingerprint = message_fingerprint(message)
        by_fingerprint.setdefault(fingerprint, message)
    ordered = sorted(
        by_fingerprint.items(),
        key=lambda item: (
            item[1].sent_at.astimezone(UTC),
            item[1].source,
            item[1].message_id,
            item[0],
        ),
    )
    fingerprint_by_identity: dict[tuple[str, str], list[str]] = {}
    fingerprint_by_cap: dict[tuple[str, str, str, datetime], list[str]] = {}
    for fingerprint, message in ordered:
        fingerprint_by_identity.setdefault((message.source, message.message_id), []).append(
            fingerprint
        )
        cap_identity = _cap_identity(message)
        if cap_identity is not None:
            fingerprint_by_cap.setdefault(cap_identity, []).append(fingerprint)

    issues: set[str] = set()
    for (source, message_id), fingerprints in fingerprint_by_identity.items():
        if len(fingerprints) > 1:
            issues.add(f"ambiguous conflicting versions for {source} message {message_id}")

    links: dict[tuple[str, str, str], ReferenceLink] = {}
    adjacency: dict[str, set[str]] = {}
    for child_fingerprint, child in ordered:
        for reference in sorted(set(child.references)):
            cap_reference = _parse_cap_reference(reference, child.source)
            if cap_reference is not None:
                candidates = fingerprint_by_cap.get(cap_reference, [])
            else:
                candidates = fingerprint_by_identity.get((child.source, reference), [])
            if not candidates:
                issues.add(
                    f"unresolved reference from {child.source} message "
                    f"{child.message_id}: {reference}"
                )
                continue
            if len(candidates) != 1:
                issues.add(
                    f"ambiguous reference from {child.source} message "
                    f"{child.message_id}: {reference}"
                )
                continue
            parent_fingerprint = candidates[0]
            parent = by_fingerprint[parent_fingerprint]
            if parent_fingerprint == child_fingerprint:
                issues.add(f"self-reference rejected for {child.source} message {child.message_id}")
                continue
            if parent.sent_at.astimezone(UTC) >= child.sent_at.astimezone(UTC):
                issues.add(
                    f"non-chronological reference rejected from {child.source} message "
                    f"{child.message_id}: {reference}"
                )
                continue
            if _would_cycle(parent_fingerprint, child_fingerprint, adjacency):
                issues.add(
                    f"cyclic reference rejected from {child.source} message "
                    f"{child.message_id}: {reference}"
                )
                continue
            link = ReferenceLink(
                parent_fingerprint=parent_fingerprint,
                child_fingerprint=child_fingerprint,
                reference=reference,
            )
            links[(parent_fingerprint, child_fingerprint, reference)] = link
            adjacency.setdefault(parent_fingerprint, set()).add(child_fingerprint)

    return ChainInspection(
        messages=[message for _, message in ordered],
        links=sorted(
            links.values(),
            key=lambda link: (link.parent_fingerprint, link.child_fingerprint, link.reference),
        ),
        issues=sorted(issues),
    )


def controlled_messages() -> list[NormalizedMessage]:
    """Return three clearly synthetic CAP-like records for offline harness checks."""
    base_time = datetime(2026, 1, 1, 12, 0, tzinfo=UTC)
    sender = "synthetic@example.invalid"
    first_id = "controlled-001"
    second_id = "controlled-002"
    first_ref = f"{sender},{first_id},{base_time.isoformat()}"
    second_time = base_time.replace(minute=15)
    return [
        NormalizedMessage(
            message_id=first_id,
            source="SYNTHETIC",
            message_type="Alert",
            sent_at=base_time,
            headline="Controlled drill: Zone A is closed.",
            raw_path=Path("controlled/first.xml"),
            structured_fields={"sender": sender},
        ),
        NormalizedMessage(
            message_id=second_id,
            source="SYNTHETIC",
            message_type="Update",
            sent_at=second_time,
            references=[first_ref],
            headline="Controlled drill update: Zone A is open.",
            raw_path=Path("controlled/second.xml"),
            structured_fields={"sender": sender},
        ),
        NormalizedMessage(
            message_id="controlled-003",
            source="SYNTHETIC",
            message_type="Update",
            sent_at=base_time.replace(minute=30),
            references=[f"{sender},missing-999,{base_time.isoformat()}"],
            headline="Controlled drill update: further details pending.",
            raw_path=Path("controlled/third.xml"),
            structured_fields={"sender": sender},
        ),
    ]
