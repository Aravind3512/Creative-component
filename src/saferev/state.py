"""Deterministic, all-or-nothing claim state transitions."""

from saferev.schemas import Claim, Decision, Operation, RevisionOperation, RevisionProposal

SEED_SOURCE_ID = "seed-demo-1"
DEFAULT_UPDATE = "Zone A has reopened."


def seeded_state() -> list[Claim]:
    """Return a fresh four-zone Demo-1 state."""
    return [
        Claim(
            claim_id=f"zone-{letter.lower()}-status",
            entity=f"Zone {letter}",
            predicate="access_status",
            value="CLOSED",
            active=True,
            source_message_id=SEED_SOURCE_ID,
            evidence_span=f"Zone {letter} is CLOSED.",
        )
        for letter in ("A", "B", "C", "D")
    ]


def _required(value: str | None, field_name: str) -> str:
    if value is None:
        raise ValueError(f"operation is missing {field_name}")
    return value


def _index_unique(state: list[Claim]) -> dict[str, Claim]:
    indexed = {claim.claim_id: claim for claim in state}
    if len(indexed) != len(state):
        raise ValueError("state contains duplicate claim IDs")
    return indexed


def _validate_target(
    operation: RevisionOperation,
    indexed: dict[str, Claim],
    targeted: set[str],
) -> None:
    target_id = _required(operation.target_claim_id, "target_claim_id")
    target = indexed.get(target_id)
    if target is None:
        raise ValueError(f"target claim does not exist: {target_id}")
    if not target.active:
        raise ValueError(f"target claim is inactive: {target_id}")
    if target_id in targeted:
        raise ValueError(f"claim targeted more than once: {target_id}")
    targeted.add(target_id)


def _preflight(state: list[Claim], proposal: RevisionProposal, message_text: str) -> None:
    indexed = _index_unique(state)
    targeted: set[str] = set()
    new_ids: set[str] = set()
    for operation in proposal.operations:
        if not operation.evidence_span.strip() or operation.evidence_span not in message_text:
            raise ValueError("evidence_span is not an exact substring of the source message")
        if operation.operation is Operation.ADD:
            new_id = _required(operation.new_claim_id, "new_claim_id")
            if new_id in indexed or new_id in new_ids:
                raise ValueError(f"new claim ID already exists: {new_id}")
            new_ids.add(new_id)
        else:
            _validate_target(operation, indexed, targeted)


def _apply_operation(
    state: list[Claim],
    operation: RevisionOperation,
    source_message_id: str,
) -> list[Claim]:
    if operation.operation is Operation.ADD:
        state.append(
            Claim(
                claim_id=_required(operation.new_claim_id, "new_claim_id"),
                entity=_required(operation.entity, "entity"),
                predicate=_required(operation.predicate, "predicate"),
                value=_required(operation.new_value, "new_value"),
                active=True,
                source_message_id=source_message_id,
                evidence_span=operation.evidence_span,
            )
        )
        return state

    target_id = _required(operation.target_claim_id, "target_claim_id")
    position = next(index for index, claim in enumerate(state) if claim.claim_id == target_id)
    target = state[position]
    if operation.operation is Operation.REPLACE:
        state[position] = target.model_copy(
            update={
                "value": _required(operation.new_value, "new_value"),
                "source_message_id": source_message_id,
                "evidence_span": operation.evidence_span,
            }
        )
    elif operation.operation is Operation.RETRACT:
        state[position] = target.model_copy(
            update={
                "active": False,
                "source_message_id": source_message_id,
                "evidence_span": operation.evidence_span,
            }
        )
    else:
        state[position] = target.model_copy(
            update={
                "source_message_id": source_message_id,
                "evidence_span": operation.evidence_span,
            }
        )
    return state


def apply_revision(
    state: list[Claim],
    proposal: RevisionProposal,
    source_message_id: str,
    message_text: str,
) -> list[Claim]:
    """Validate and apply a proposal to a deep copy of state."""
    # Revalidate at the executor boundary: model_copy(update=...) bypasses Pydantic.
    proposal = RevisionProposal.model_validate(proposal.model_dump())
    if len(state) > 1000 or len(message_text) > 100_000:
        raise ValueError("state or source message exceeds the processing limit")
    copied = [Claim.model_validate(claim.model_dump()) for claim in state]
    _index_unique(copied)
    if proposal.decision in {Decision.NOOP, Decision.DEFER}:
        return copied
    if not source_message_id.strip() or len(source_message_id) > 500:
        raise ValueError("source_message_id must not be empty")
    _preflight(copied, proposal, message_text)
    if len(copied) + sum(op.operation is Operation.ADD for op in proposal.operations) > 1000:
        raise ValueError("resulting state exceeds 1000 claims")
    for operation in proposal.operations:
        copied = _apply_operation(copied, operation, source_message_id)
    return copied


def deterministic_fallback(state: list[Claim], message_text: str) -> RevisionProposal:
    """Return the explicitly requested fallback for the fixed seeded sentence only."""
    target = next((claim for claim in state if claim.claim_id == "zone-a-status"), None)
    if message_text != DEFAULT_UPDATE or target is None or not target.active:
        raise ValueError("fallback is available only for the active seeded Zone A scenario")
    return RevisionProposal(
        decision=Decision.APPLY,
        operations=[
            RevisionOperation(
                operation=Operation.REPLACE,
                target_claim_id=target.claim_id,
                new_value="OPEN",
                evidence_span=DEFAULT_UPDATE,
            )
        ],
        confidence=1.0,
        summary="Deterministic demo fallback: reopen Zone A only.",
    )
