"""Read-only structural checks for supplied proposals on the five-target pilot."""

import argparse
import hashlib
import json
import re
from pathlib import Path
from typing import Annotated, Literal, Self

from pydantic import Field, StringConstraints, model_validator

from saferev.agent_annotation_v2 import ClaimTarget
from saferev.development_packet import build_saved_packet
from saferev.schemas import StrictModel

Text = Annotated[str, StringConstraints(min_length=1, max_length=10_000, pattern=r"\S")]


class FieldCitation(StrictModel):
    field: Text
    quote: Text


class HeadlineProposal(StrictModel):
    candidate_index: int = Field(ge=0, strict=True)
    claim_question: ClaimTarget
    decision: Literal["APPLY", "PRESERVE", "DEFER"]
    reason: Text
    old_value: Text | None = None
    new_value: Text | None = None
    parent_evidence: FieldCitation | None = None
    child_evidence: FieldCitation | None = None

    @model_validator(mode="after")
    def decision_shape(self) -> Self:
        values = (self.old_value, self.new_value, self.parent_evidence, self.child_evidence)
        if self.decision == "DEFER":
            if any(value is not None for value in values):
                raise ValueError("DEFER must not supply replacement values or change evidence")
        else:
            if any(value is None for value in values):
                raise ValueError("APPLY/PRESERVE requires values and evidence from both records")
            assert self.old_value is not None and self.new_value is not None
            same = self.old_value.strip() == self.new_value.strip()
            if self.decision == "APPLY" and same:
                raise ValueError("APPLY requires different explicit values")
            if self.decision == "PRESERVE" and not same:
                raise ValueError("PRESERVE requires an unchanged value")
        return self


class ProposalBatch(StrictModel):
    protocol_version: Literal["headline-proposal-dry-run-v1"]
    packet_sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    producer: Text
    items: list[HeadlineProposal] = Field(min_length=5, max_length=5)


def packet_digest(packet: dict[str, object]) -> str:
    """Canonical JSON digest, independent of file indentation and object key order."""
    content = json.dumps(packet, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(content.encode("utf-8")).hexdigest()


def check_saved_proposals(batch: ProposalBatch) -> dict[str, object]:
    """Revalidate all inputs, report proposals, and never call the state executor.

    This pins curated scope metadata and checks source presence. It does not infer
    dates, decide semantic support, construct Claim objects, or score accuracy.
    """
    batch = ProposalBatch.model_validate(batch.model_dump())
    packet = build_saved_packet()
    saved = json.loads(Path("outputs/development_packet.json").read_bytes())
    if packet != saved:
        raise ValueError("saved development packet differs from rebuilt sources")
    if batch.packet_sha256 != packet_digest(packet):
        raise ValueError("proposal batch is bound to a different source packet")
    targets = packet["targets"]
    assert isinstance(targets, list)
    by_index = {row["candidate_index"]: row for row in targets}
    indices = [item.candidate_index for item in batch.items]
    if sorted(indices) != sorted(by_index):
        raise ValueError("proposals must cover each development target exactly once")
    rows = []
    for item in sorted(batch.items, key=lambda value: value.candidate_index):
        target = by_index[item.candidate_index]
        if item.claim_question.model_dump() != target["claim_question"]:
            raise ValueError("proposal scope differs from the fixed claim question")
        if target["missing_direct_references"] and item.decision != "DEFER":
            raise ValueError("missing direct predecessor requires DEFER")
        for side, citation, value in (
            ("parent", item.parent_evidence, item.old_value),
            ("child", item.child_evidence, item.new_value),
        ):
            if citation is None:
                continue
            if not re.fullmatch(r"alert/info\[[1-9][0-9]*\]/headline\[1\]", citation.field):
                raise ValueError("this pilot requires an indexed headline field")
            fields = target["sources"][side]["fields"]
            matching = [field["text"] for field in fields if field["field"] == citation.field]
            if len(matching) != 1 or citation.quote not in matching[0]:
                raise ValueError(f"{side} quote absent from the specified field")
            if value is None or value not in citation.quote:
                raise ValueError(f"{side} explicit value must occur in its quote")
        rows.append(
            {
                "proposal": item.model_dump(),
                "context_status": target["context_status"],
                "missing_direct_references": target["missing_direct_references"],
                "missing_parent_references": target["missing_parent_references"],
                "structural_status": "VALID_FOR_REVIEW",
                "semantic_status": "NOT_EVALUATED",
            }
        )
    return {
        "protocol_version": "headline-proposal-dry-run-v1",
        "packet_sha256": batch.packet_sha256,
        "producer": batch.producer,
        "execution_enabled": False,
        "claim_state_mutations_executed": False,
        "model_called": False,
        "limits": [
            "Supplied proposals only; producer metadata is self-reported.",
            "Exact scope metadata matching does not establish semantic scope correctness.",
            "Quote/value presence does not establish that a value is a warning end time.",
            "PRESERVE evidence rationale is recorded, not semantically verified.",
            "No parsed dates, final-state result, independent accuracy, or complete-chain claim.",
        ],
        "items": rows,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    options = parser.add_mutually_exclusive_group(required=True)
    options.add_argument("--schema", action="store_true")
    options.add_argument("--proposals", type=Path)
    args = parser.parse_args()
    if args.schema:
        result = ProposalBatch.model_json_schema()
    else:
        result = check_saved_proposals(
            ProposalBatch.model_validate_json(args.proposals.read_bytes())
        )
    # stdout only: this command never opens an output, annotation, or state file for writing.
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
