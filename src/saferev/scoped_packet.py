"""Offline authored input packets; no extraction, inference, delivery or execution.

This boundary binds supplied fixture fields and prior snapshots structurally. It
does not establish source authenticity, raw-to-field derivation, semantic truth,
clean role isolation, or a complete method/reference freeze.
"""

import hashlib
import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Literal, Self

from pydantic import Field, model_validator

from saferev.claim_contract import (
    Checksum,
    ContractModel,
    Identifier,
    ScopedClaim,
    SourceContext,
    SourceDocument,
    SourceIdentity,
    Text,
    reference_matches,
)

MAX_PACKET_BYTES = 1_000_000


def _canonical(value: object) -> bytes:
    encoder = json.JSONEncoder(
        ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False
    )
    chunks: list[bytes] = []
    size = 0
    for text in encoder.iterencode(value):
        chunk = text.encode("utf-8")
        size += len(chunk)
        if size > MAX_PACKET_BYTES:
            raise ValueError("Authored packet exceeds serialized byte bound")
        chunks.append(chunk)
    return b"".join(chunks)


def _identity(source: SourceIdentity) -> str:
    return source.model_dump_json()


class AuthoredScopedPacket(ContractModel):
    packet_version: Literal["authored-scoped-input-v1"]
    material_kind: Literal["AUTHORED_FIXTURE"]
    task_id: Identifier
    transform_sha256: Checksum
    context: SourceContext
    documents: list[SourceDocument] = Field(min_length=1, max_length=32)
    bounded_older_context: list[SourceIdentity] = Field(max_length=32)
    prior_claims: list[ScopedClaim] = Field(max_length=100)
    prior_inventory: Literal["COMPLETE", "PARTIAL", "UNKNOWN"]
    prior_inventory_reason: Text | None
    source_derivation: Literal["SUPPLIED_AUTHORED_FIELDS_NOT_RAW_VALIDATED"]
    execution_authorized: Literal[False] = False

    @model_validator(mode="after")
    def bind_supplied_inputs(self) -> Self:
        if (self.prior_inventory == "COMPLETE") != (self.prior_inventory_reason is None):
            raise ValueError("Partial/unknown prior inventory needs a reason; complete has none")
        if len({claim.claim_id for claim in self.prior_claims}) != len(self.prior_claims):
            raise ValueError("Duplicate prior claim ID")
        source_keys = [_identity(doc.source) for doc in self.documents]
        if len(set(source_keys)) != len(source_keys):
            raise ValueError("Duplicate supplied source document")
        native = [
            (
                doc.source.family,
                doc.source.provider_id,
                doc.source.message_id,
                doc.source.version_id,
            )
            for doc in self.documents
        ]
        if len(set(native)) != len(native):
            raise ValueError("Conflicting raw identities for one native version; retain ambiguity")
        older = [_identity(source) for source in self.bounded_older_context]
        if len(set(older)) != len(older):
            raise ValueError("Duplicate bounded older-context source")
        direct = {_identity(source) for source in self.context.available_direct_predecessors}
        current = _identity(self.context.current_source)
        if any(_identity(claim.source) == current for claim in self.prior_claims):
            raise ValueError("Prior state cannot already cite the current source version")
        if set(older) & (direct | {current}):
            raise ValueError("Older context overlaps current/direct sources")
        if self.context.relation == "NEW_ALERT" and older:
            raise ValueError("New alert cannot invent older predecessor context")
        required = direct | {current} | set(older)
        required |= {_identity(claim.source) for claim in self.prior_claims}
        if set(source_keys) != required:
            raise ValueError("Supplied documents must exactly cover context and prior provenance")
        missing = self.context.missing_direct_predecessors + self.context.missing_older_predecessors
        if any(reference_matches(ref, doc.source) for ref in missing for doc in self.documents):
            raise ValueError("Supplied source contradicts a declared missing predecessor")
        documents = {_identity(doc.source): doc for doc in self.documents}
        for claim in self.prior_claims:
            fields = {
                (field.field_path, field.field_index): field.text
                for field in documents[_identity(claim.source)].fields
            }
            for quote in claim.citations:
                text = fields.get((quote.field_path, quote.field_index))
                if text is None or text[quote.start : quote.end] != quote.quote:
                    raise ValueError("Prior claim quotation is not bound to supplied source field")
        # Bound serialization before rendering large nested field text. This is a
        # fixture interface, not a loader for live archives or whole corpora.
        if sum(len(field.text) for doc in self.documents for field in doc.fields) > 100_000:
            raise ValueError("Authored source field text exceeds bounded packet input")
        return self


@dataclass(frozen=True)
class FrozenAuthoredPacket:
    payload: bytes
    sha256: str
    prior_state_sha256: str


def _check_transform(expected: str) -> None:
    if re.fullmatch(r"[0-9a-f]{64}", expected) is None:
        raise ValueError("Expected transform digest must be lowercase SHA256")
    if hashlib.sha256(Path(__file__).read_bytes()).hexdigest() != expected:
        raise ValueError("Authored packet transform implementation differs from pin")


def freeze_authored_packet(
    packet: AuthoredScopedPacket, *, expected_transform_sha256: str
) -> FrozenAuthoredPacket:
    """Revalidate unchecked copies; return detached bytes, never mutate input state."""
    _check_transform(expected_transform_sha256)
    # ContractModel revalidates instances recursively. Dumping first would discard
    # unknown attributes attached through model_copy(update=...), hiding extras.
    checked = AuthoredScopedPacket.model_validate(packet)
    if checked.transform_sha256 != expected_transform_sha256:
        raise ValueError("Packet transform pin differs from externally supplied implementation pin")
    payload = _canonical(checked.model_dump(mode="json"))
    if len(payload) > MAX_PACKET_BYTES:
        raise ValueError("Authored packet exceeds serialized byte bound")
    prior = {
        "claims": [claim.model_dump(mode="json") for claim in checked.prior_claims],
        "inventory": checked.prior_inventory,
        "reason": checked.prior_inventory_reason,
    }
    return FrozenAuthoredPacket(
        payload=payload,
        sha256=hashlib.sha256(payload).hexdigest(),
        prior_state_sha256=hashlib.sha256(_canonical(prior)).hexdigest(),
    )


def read_authored_packet(
    payload: bytes, *, expected_sha256: str, expected_transform_sha256: str
) -> AuthoredScopedPacket:
    """Verify externally pinned canonical fixture bytes; no paths or raw sources loaded."""
    if len(payload) > MAX_PACKET_BYTES:
        raise ValueError("Authored packet exceeds serialized byte bound")
    if hashlib.sha256(payload).hexdigest() != expected_sha256:
        raise ValueError("Authored packet digest differs from external pin")
    checked = AuthoredScopedPacket.model_validate_json(payload)
    frozen = freeze_authored_packet(checked, expected_transform_sha256=expected_transform_sha256)
    if frozen.payload != payload:
        raise ValueError("Authored packet must use exact canonical encoding")
    return checked
