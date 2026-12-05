"""New, clearly authored comparison scenarios; no replay or repair of model attempts."""

import hashlib
import json
from typing import Literal

from saferev.claim_contract import Family, ScopedClaim, SourceContext
from saferev.research_contract import ExtractedCatalog, ResearchPacket, canonical
from saferev.research_demo import fixture_packet
from saferev.research_native import declared_extraction
from saferev.revision.chains import ChainInput, ChainInspection, inspect_chain
from saferev.revision.comparison import ClaimComparison, compare_authored_claims

Scenario = Literal["Changed value", "Unchanged update", "Missing older context", "Unknown scope"]
SCENARIOS: tuple[Scenario, ...] = (
    "Changed value",
    "Unchanged update",
    "Missing older context",
    "Unknown scope",
)


def authored_comparison(
    family: Family, scenario: Scenario
) -> tuple[ChainInspection, ClaimComparison]:
    if scenario not in SCENARIOS:
        raise ValueError("Unknown authored comparison scenario")
    original = fixture_packet(family)
    data = original.model_dump(mode="json")
    replacements: dict[str, str] = {}
    for index, document in enumerate(data["documents"]):
        document["fields"].append(
            {"field_path": "signage_status", "field_index": 0, "text": "POSTED"}
        )
        if scenario == "Unchanged update" and index == 1:
            next(f for f in document["fields"] if f["field_path"] == "value")["text"] = "CLOSED"
        if scenario == "Unknown scope":
            next(f for f in document["fields"] if f["field_path"] == "geography")["text"] = (
                json.dumps(
                    {
                        "status": "UNKNOWN",
                        "identifiers": [],
                        "description": None,
                        "reason": "Authored geography unavailable",
                    }
                )
            )
        raw = canonical({field["field_path"]: field["text"] for field in document["fields"]})
        replacements[document["source"]["raw_sha256"]] = hashlib.sha256(raw).hexdigest()

    def rebind(value: object) -> None:
        if isinstance(value, dict):
            checksum = value.get("raw_sha256")
            if isinstance(checksum, str) and checksum in replacements:
                value["raw_sha256"] = replacements[checksum]
            for nested in value.values():
                rebind(nested)
        elif isinstance(value, list):
            for nested in value:
                rebind(nested)

    rebind(data)
    if scenario == "Unknown scope":
        data["prior_claims"][0]["geography"] = json.loads(
            next(f for f in data["documents"][0]["fields"] if f["field_path"] == "geography")[
                "text"
            ]
        )
    if scenario == "Missing older context":
        data["context"]["older_context_status"] = "UNKNOWN"
        data["context"]["context_reason"] = "Authored predecessor ancestry is unverified"
    packet = ResearchPacket.model_validate(data)
    old_signage = packet.prior_claims[0].model_dump()
    old_signage.update(
        claim_id=old_signage["claim_id"] + "-signage",
        predicate="signage_status",
        value="POSTED",
        citations=[
            dict(
                source=packet.documents[0].source,
                field_path="signage_status",
                field_index=0,
                start=0,
                end=6,
                quote="POSTED",
            )
        ],
    )
    packet = ResearchPacket.model_validate(
        {**packet.model_dump(), "prior_claims": [*packet.prior_claims, old_signage]}
    )
    extracted = declared_extraction(packet)
    new_signage = extracted.claims[0].model_dump()
    new_signage.update(
        claim_id=old_signage["claim_id"],
        predicate="signage_status",
        value="POSTED",
        citations=[
            dict(
                source=packet.context.current_source,
                field_path="signage_status",
                field_index=0,
                start=0,
                end=6,
                quote="POSTED",
            )
        ],
    )
    current = ExtractedCatalog(
        claims=[*extracted.claims, ScopedClaim.model_validate(new_signage)],
        complete=True,
        reason="Two explicit authored claims; no model or real-feed extraction",
    )
    # This root is an explicit part of the new authored scenario, never inferred for real sources.
    root = SourceContext(
        relation="NEW_ALERT",
        current_source=packet.documents[0].source,
        header_only=False,
        declared_predecessors=[],
        available_direct_predecessors=[],
        missing_direct_predecessors=[],
        missing_older_predecessors=[],
        older_context_status="COMPLETE",
        context_reason=None,
    )
    return inspect_chain(ChainInput(contexts=[root, packet.context])), compare_authored_claims(
        packet, current
    )
