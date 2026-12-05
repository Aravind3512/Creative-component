"""Compact model-native decisions with explicit host-side scoped provenance binding.

This is a new development transform, never repair of an earlier failed response.
The declared literal-field extractor supports authored fixtures only; real source
extraction remains a separate unfulfilled gate.
"""

import json
from typing import Literal, Self

from pydantic import Field, StrictInt, model_validator

from saferev.claim_contract import ClaimAssessment, ContractModel, ScopedClaim
from saferev.research_contract import ExtractedCatalog, ResearchPacket, SemanticReview, digest


class NativeOperation(ContractModel):
    operation: Literal["ADD", "REPLACE", "RETRACT", "CONFIRM"]
    target_id: str | None
    candidate_id: str | None


class NativeAssessment(ContractModel):
    decision: Literal["APPLY", "PRESERVE", "DEFER", "NOT_ASSESSED"]
    operations: list[NativeOperation] = Field(max_length=10)
    preserve_ids: list[str] = Field(max_length=10)
    lifecycle: Literal["NONE", "SUPERSEDE_REFERENCED_ALERT", "CANCEL_REFERENCED_ALERT"]
    reference_indices: list[StrictInt] = Field(max_length=10)
    reason: str = Field(min_length=1, max_length=2000)

    @model_validator(mode="after")
    def decision_shape(self) -> Self:
        if (self.decision == "APPLY") != bool(self.operations):
            raise ValueError("Only APPLY requires nonempty operations")
        if (self.decision == "PRESERVE") != bool(self.preserve_ids):
            raise ValueError("Only PRESERVE requires named no-change evidence")
        if len(self.preserve_ids) != len(set(self.preserve_ids)):
            raise ValueError("Duplicate named preservation target")
        return self


class NativeReview(ContractModel):
    verdict: Literal["SUPPORTED", "UNSUPPORTED", "UNCERTAIN"]
    reason: str = Field(min_length=1, max_length=2000)
    limitations: str = Field(min_length=1, max_length=2000)


def declared_extraction(packet: ResearchPacket) -> ExtractedCatalog:
    if packet.material_kind != "AUTHORED_FIXTURE":
        return ExtractedCatalog(
            claims=[],
            complete=False,
            reason="Real source extraction is not implemented in this transform",
        )
    current = next(d for d in packet.documents if d.source == packet.context.current_source)
    fields = {(f.field_path, f.field_index): f.text for f in current.fields}
    names = (
        "entity",
        "predicate",
        "value",
        "geography",
        "affected_scope",
        "start_date",
        "end_date",
    )
    if any((key, 0) not in fields for key in names):
        return ExtractedCatalog(
            claims=[],
            complete=False,
            reason="Explicit declared scope/value/time fields are missing",
        )
    data: dict[str, object] = {
        "contract_version": "scoped-claim-v1",
        "claim_id": "unmapped",
        "entity": fields["entity", 0],
        "predicate": fields["predicate", 0],
        "value": fields["value", 0],
        "active": True,
        "geography": json.loads(fields["geography", 0]),
        "affected_scope": json.loads(fields["affected_scope", 0]),
        "validity_periods": [
            {
                "start": {"status": "KNOWN", "instant": fields["start_date", 0], "reason": None},
                "end": {"status": "KNOWN", "instant": fields["end_date", 0], "reason": None},
            }
        ],
        "source": current.source,
        "citations": [
            {
                "source": current.source,
                "field_path": key,
                "field_index": 0,
                "start": 0,
                "end": len(fields[key, 0]),
                "quote": fields[key, 0],
            }
            for key in names
        ],
    }
    candidate = ScopedClaim.model_validate(data)
    matches = [
        c
        for c in packet.prior_claims
        if c.active
        and (c.entity, c.predicate, c.geography, c.affected_scope)
        == (candidate.entity, candidate.predicate, candidate.geography, candidate.affected_scope)
    ]
    if len(matches) > 1:
        raise ValueError("Multiple prior targets match declared scope; no ID guessing")
    data["claim_id"] = (
        matches[0].claim_id
        if matches
        else "research-claim:"
        + digest(
            {
                "provider": current.source.provider_id,
                "family": current.source.family,
                "entity": candidate.entity,
                "predicate": candidate.predicate,
                "geography": candidate.geography.model_dump(mode="json"),
                "affected_scope": candidate.affected_scope.model_dump(mode="json"),
            }
        )
    )
    return ExtractedCatalog(
        claims=[ScopedClaim.model_validate(data)],
        complete=True,
        reason="Declared authored scalar/JSON fields; no NLP/default scope",
    )


def bind_assessment(
    native: NativeAssessment, packet: ResearchPacket, extraction: ExtractedCatalog
) -> ClaimAssessment:
    native = NativeAssessment.model_validate(native)
    prior = {c.claim_id: c for c in packet.prior_claims}
    current = {c.claim_id: c for c in extraction.claims}
    quotes = [q.model_dump(mode="json") for c in extraction.claims for q in c.citations]
    support = {"statement": native.reason, "citations": quotes, "semantic_status": "NOT_EVALUATED"}
    operations = []
    for operation in native.operations:
        expected = prior.get(operation.target_id or "")
        proposed = current.get(operation.candidate_id or "")
        if operation.operation == "ADD":
            if operation.target_id is not None or proposed is None:
                raise ValueError("Native ADD requires a supplied candidate and no target")
        elif expected is None:
            raise ValueError("Native operation names an unknown full prior snapshot")
        if operation.operation == "REPLACE" and proposed is None:
            raise ValueError("Native replacement names no supplied current candidate")
        if operation.operation in {"RETRACT", "CONFIRM"} and operation.candidate_id is not None:
            raise ValueError("Native retract/confirm cannot invent a proposed claim")
        operations.append(
            {
                "operation": operation.operation,
                "expected_claim": expected,
                "proposed_claim": proposed,
                "support": support,
            }
        )
    if any(claim_id not in prior for claim_id in native.preserve_ids):
        raise ValueError("Native PRESERVE names an unknown prior snapshot")
    references = packet.context.declared_predecessors
    if any(i < 0 or i >= len(references) for i in native.reference_indices):
        raise ValueError("Native lifecycle reference is outside supplied context")
    return ClaimAssessment.model_validate(
        {
            "contract_version": "claim-assessment-v1",
            "decision": native.decision,
            "context": packet.context,
            "operations": operations,
            "no_change_evidence": [
                {"expected_claim": prior[i], "support": support} for i in native.preserve_ids
            ],
            "lifecycle": {
                "action": native.lifecycle,
                "referenced_sources": [references[i] for i in native.reference_indices],
                "reason": native.reason,
            },
            "reason": native.reason,
            "execution_authorized": False,
        }
    )


def bind_review(native: NativeReview, assessment: ClaimAssessment) -> SemanticReview:
    native = NativeReview.model_validate(native)
    return SemanticReview(
        assessment_sha256=digest(assessment.model_dump(mode="json")),
        verdict=native.verdict,
        reason=native.reason,
        limitations=native.limitations,
    )


def compact_sources(payload: dict[str, object]) -> dict[str, object]:
    """Losslessly intern repeated source identities; raw fields/citations stay intact."""
    from saferev.claim_contract import SourceIdentity
    from saferev.research_contract import canonical

    keys = {"family", "provider_id", "message_id", "version_id", "raw_sha256"}
    sources: list[dict[str, object]] = []
    lookup: dict[bytes, int] = {}

    def encode(value: object) -> object:
        if isinstance(value, list):
            return [encode(v) for v in value]
        if isinstance(value, dict):
            if "$source" in value:
                raise ValueError("Reserved compact source key in original input")
            if set(value) == keys:
                source = SourceIdentity.model_validate(value).model_dump(mode="json")
                encoded = canonical(source)
                if encoded not in lookup:
                    lookup[encoded] = len(sources)
                    sources.append(source)
                return {"$source": lookup[encoded]}
            return {k: encode(v) for k, v in value.items()}
        return value

    transformed = encode(payload)
    result: dict[str, object] = {
        "encoding": "source-identity-table-v1",
        "sources": sources,
        "payload": transformed,
    }
    if canonical(expand_sources(result)) != canonical(payload):
        raise ValueError("Compact source encoding is not lossless")
    return result


def expand_sources(envelope: dict[str, object]) -> object:
    from saferev.claim_contract import SourceIdentity

    if envelope.get("encoding") != "source-identity-table-v1":
        raise ValueError("Unknown source-table encoding")
    sources = envelope.get("sources")
    if not isinstance(sources, list):
        raise ValueError("Missing source table")
    checked = [SourceIdentity.model_validate(s).model_dump(mode="json") for s in sources]

    def decode(value: object) -> object:
        if isinstance(value, list):
            return [decode(v) for v in value]
        if isinstance(value, dict):
            if "$source" in value:
                index = value["$source"]
                if (
                    set(value) != {"$source"}
                    or type(index) is not int
                    or not 0 <= index < len(checked)
                ):
                    raise ValueError("Invalid source-table reference")
                return dict(checked[index])
            return {k: decode(v) for k, v in value.items()}
        return value

    return decode(envelope.get("payload"))
