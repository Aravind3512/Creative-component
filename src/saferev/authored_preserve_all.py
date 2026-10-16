"""Authored preserve-all intention only; INACTION is not semantic PRESERVE.

No claim execution, inference, source extraction or reference answers occur here.
This fixture prerequisite is not a runnable benchmark method/reference release.
"""

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path

from saferev.scoped_packet import (
    MAX_PACKET_BYTES,
    freeze_authored_packet,
    read_authored_packet,
)


@dataclass(frozen=True)
class AuthoredInactionResult:
    payload: bytes
    sha256: str


def preserve_all_authored(
    payload: bytes,
    *,
    expected_packet_sha256: str,
    expected_transform_sha256: str,
    expected_method_sha256: str,
) -> AuthoredInactionResult:
    """Pin fixture input/code and describe unchanged intentions without applying them."""
    if hashlib.sha256(Path(__file__).read_bytes()).hexdigest() != expected_method_sha256:
        raise ValueError("Authored preserve-all implementation differs from external pin")
    packet = read_authored_packet(
        payload,
        expected_sha256=expected_packet_sha256,
        expected_transform_sha256=expected_transform_sha256,
    )
    frozen = freeze_authored_packet(packet, expected_transform_sha256=expected_transform_sha256)
    result = {
        "method_version": "authored-preserve-all-v1",
        "material_kind": "AUTHORED_FIXTURE",
        "scope": "SUPPLIED_PRIOR_STATE_ONLY",
        "input_packet_sha256": frozen.sha256,
        "input_transform_sha256": expected_transform_sha256,
        "method_sha256": expected_method_sha256,
        "task_id": packet.task_id,
        "intended_action": "INACTION",
        "semantic_decision": None,
        "semantic_judgment": "NOT_PROVIDED",
        "intended_claims": [claim.model_dump(mode="json") for claim in packet.prior_claims],
        "prior_inventory": packet.prior_inventory,
        "prior_inventory_reason": packet.prior_inventory_reason,
        "prior_state_sha256": frozen.prior_state_sha256,
        "intended_state_sha256": frozen.prior_state_sha256,
        "intended_mutations": [],
        "actual_execution": "NOT_EXECUTED",
        "reference_answers_consumed": False,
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
            raise ValueError("Authored method output exceeds byte bound")
        chunks.append(chunk)
    output = b"".join(chunks)
    return AuthoredInactionResult(payload=output, sha256=hashlib.sha256(output).hexdigest())
