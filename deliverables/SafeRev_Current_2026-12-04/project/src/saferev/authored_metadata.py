"""Authored identity/relationship-only metadata differences, with no entailment.

The fixed input subset excludes natural language, scope/value extraction and time
interpretation. Differences are observations, never semantic changes or all-clear.
"""

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path

from saferev.scoped_packet import MAX_PACKET_BYTES, freeze_authored_packet, read_authored_packet

IDENTITY_FIELDS = ("family", "provider_id", "message_id", "version_id", "raw_sha256")


@dataclass(frozen=True)
class AuthoredMetadataResult:
    payload: bytes
    sha256: str


def compare_authored_metadata(
    payload: bytes,
    *,
    expected_packet_sha256: str,
    expected_transform_sha256: str,
    expected_method_sha256: str,
) -> AuthoredMetadataResult:
    """Describe every supplied direct relationship; make no claim/state edits."""
    if hashlib.sha256(Path(__file__).read_bytes()).hexdigest() != expected_method_sha256:
        raise ValueError("Authored metadata implementation differs from external pin")
    packet = read_authored_packet(
        payload,
        expected_sha256=expected_packet_sha256,
        expected_transform_sha256=expected_transform_sha256,
    )
    frozen = freeze_authored_packet(packet, expected_transform_sha256=expected_transform_sha256)
    context = packet.context
    current = context.current_source.model_dump(mode="json")
    relationships = []
    for source in context.available_direct_predecessors:
        parent = source.model_dump(mode="json")
        relationships.append(
            {
                "parent_source": parent,
                "current_source": current,
                "changed_identity_fields": [
                    {"field": field, "before": parent[field], "after": current[field]}
                    for field in IDENTITY_FIELDS
                    if parent[field] != current[field]
                ],
            }
        )
    lifecycle_only = context.relation == "CANCEL"
    result = {
        "method_version": "authored-identity-metadata-v1",
        "material_kind": "AUTHORED_FIXTURE",
        "input_packet_sha256": frozen.sha256,
        "input_transform_sha256": expected_transform_sha256,
        "method_sha256": expected_method_sha256,
        "task_id": packet.task_id,
        "input_subset": "TYPED_SOURCE_IDENTITIES_AND_DECLARED_RELATIONSHIP_CONTEXT_ONLY",
        "identity_field_allowlist": IDENTITY_FIELDS,
        "common_packet_validation": "FULL_PACKET_STRUCTURAL_CHECKS_ONLY",
        "source_derivation": packet.source_derivation,
        "source_declared_relation": context.relation,
        "header_only": context.header_only,
        "relationship_observations": relationships,
        "missing_direct_predecessors": [
            r.model_dump(mode="json") for r in context.missing_direct_predecessors
        ],
        "missing_older_predecessors": [
            r.model_dump(mode="json") for r in context.missing_older_predecessors
        ],
        "older_context_status": context.older_context_status,
        "context_reason": context.context_reason,
        "claim_decision": "NOT_ASSESSED" if lifecycle_only else "DEFER",
        "decision_reason": "LIFECYCLE_ONLY_NO_CURRENT_CLAIM_JUDGMENT"
        if lifecycle_only
        else "IDENTITY_DIFFERENCES_HAVE_NO_DECLARED_SEMANTIC_MAPPING",
        "intended_mutations": [],
        "prior_state_sha256": frozen.prior_state_sha256,
        "intended_state_sha256": frozen.prior_state_sha256,
        "prior_inventory": packet.prior_inventory,
        "prior_inventory_reason": packet.prior_inventory_reason,
        "actual_execution": "NOT_EXECUTED",
        "semantic_support": "NOT_VERIFIED",
        "isolation": "NOT_ESTABLISHED_BY_THIS_BOUNDARY",
    }
    encoder = json.JSONEncoder(
        ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False
    )
    chunks: list[bytes] = []
    size = 0
    for part in encoder.iterencode(result):
        chunk = part.encode("utf-8")
        size += len(chunk)
        if size > MAX_PACKET_BYTES:
            raise ValueError("Authored metadata result exceeds byte bound")
        chunks.append(chunk)
    output = b"".join(chunks)
    return AuthoredMetadataResult(payload=output, sha256=hashlib.sha256(output).hexdigest())
