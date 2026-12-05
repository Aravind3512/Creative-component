"""Additive short native-output contract; no retry, repair or model dispatch on its own."""

import copy
import hashlib
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

from saferev.research_contract import ExtractedCatalog, ResearchPacket, validate_extraction
from saferev.research_model import ModelGateway, RawSink
from saferev.research_native import NativeAssessment, NativeReview

REASON_CHARACTERS = 80
MAX_CLAIMS = 4
MAX_IDENTIFIER_CHARACTERS = 160


def bounded_native_schema(
    stage: str, payload: dict[str, object], schema: dict[str, object]
) -> dict[str, Any]:
    """Constrain explanations/IDs supplied in input, never select the answer/decision."""
    expected = NativeReview if stage == "compact-review" else NativeAssessment
    if (
        stage not in {"compact-propose", "compact-direct", "compact-review"}
        or schema != expected.model_json_schema()
    ):
        raise ValueError("Unsupported stage/schema for bounded native contract")
    result: dict[str, Any] = copy.deepcopy(expected.model_json_schema())
    properties = result["properties"]
    if not isinstance(properties, dict):
        raise ValueError("Native schema properties missing")
    properties["reason"]["maxLength"] = REASON_CHARACTERS
    if stage == "compact-review":
        properties["limitations"]["maxLength"] = REASON_CHARACTERS
    else:
        packet = ResearchPacket.model_validate(payload["packet"])
        extracted = validate_extraction(
            ExtractedCatalog.model_validate(payload["current_extraction"]), packet
        )
        prior = [c.claim_id for c in packet.prior_claims]
        candidates = [c.claim_id for c in extracted.claims]
        if any(
            len(ids) > MAX_CLAIMS or len(ids) != len(set(ids)) for ids in (prior, candidates)
        ) or any(len(i) > MAX_IDENTIFIER_CHARACTERS for i in prior + candidates):
            raise ValueError("Supplied claim/identifier bound exceeded; no truncation")
        definitions = result["$defs"]
        operation = definitions["NativeOperation"]["properties"]
        operation["target_id"]["enum"] = [None, *prior]
        operation["candidate_id"]["enum"] = [None, *candidates]
        # Disjoint removals and additions can require one operation for each side.
        properties["operations"]["maxItems"] = len(prior) + len(candidates)
        properties["preserve_ids"]["maxItems"] = len(prior)
        properties["preserve_ids"]["items"]["enum"] = prior
        references = len(packet.context.declared_predecessors)
        if references > MAX_CLAIMS:
            raise ValueError("Lifecycle reference bound exceeded; no truncation")
        properties["reference_indices"]["maxItems"] = references
        if references:
            properties["reference_indices"]["items"].update(minimum=0, maximum=references - 1)
    Draft202012Validator.check_schema(result)
    return result


class BoundedResponseGateway:
    """Preserve the existing provider/worker interface; version only the response contract."""

    def __init__(self, gateway: ModelGateway) -> None:
        self.gateway = gateway

    def configuration(self) -> dict[str, object]:
        return {
            **self.gateway.configuration(),
            "response_contract": "native-short-explanations-v1",
            "response_contract_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "reason_character_cap": REASON_CHARACTERS,
            "claim_count_cap": MAX_CLAIMS,
            "identifier_character_cap": MAX_IDENTIFIER_CHARACTERS,
        }

    def generate(
        self,
        stage: str,
        payload: dict[str, object],
        schema: dict[str, object],
        *,
        timeout: float,
        raw_sink: RawSink,
    ) -> object:
        bounded = bounded_native_schema(stage, payload, schema)
        # Provider retains raw bytes before parse. Reject violations; never shorten/repair output.
        result = self.gateway.generate(stage, payload, bounded, timeout=timeout, raw_sink=raw_sink)
        Draft202012Validator(bounded).validate(result)
        return result
