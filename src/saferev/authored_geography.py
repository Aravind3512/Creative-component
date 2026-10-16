"""Authored geography-identifier observations; no semantic claim operations."""

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from pydantic import Field, ValidationError

from saferev.authored_json import PathPart, _decode, derive_authored_json
from saferev.authored_structure import derive_authored_structure
from saferev.claim_contract import Checksum, ContractModel, Geography, SourceIdentity
from saferev.scoped_packet import MAX_PACKET_BYTES, freeze_authored_packet, read_authored_packet


class GeographyRoot(ContractModel):
    source: SourceIdentity
    path: list[PathPart] = Field(min_length=1, max_length=32)


class GeographyMapping(ContractModel):
    mapping_version: Literal["authored-geography-mapping-v1"]
    material_kind: Literal["AUTHORED_FIXTURE"]
    manifest_sha256: Checksum
    packet_sha256: Checksum
    transform_sha256: Checksum
    derivation_sha256: Checksum
    scalar_result_sha256: Checksum
    structure_sha256: Checksum
    structure_result_sha256: Checksum
    comparator_sha256: Checksum
    roots: list[GeographyRoot] = Field(min_length=1, max_length=32)
    execution_authorized: Literal[False] = False


@dataclass(frozen=True)
class AuthoredGeographyResult:
    payload: bytes
    sha256: str


def _encode(value: object) -> bytes:
    chunks: list[bytes] = []
    size = 0
    encoder = json.JSONEncoder(
        ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False
    )
    for part in encoder.iterencode(value):
        chunk = part.encode("utf-8")
        size += len(chunk)
        if size > MAX_PACKET_BYTES:
            raise ValueError("Authored geography output exceeds byte bound")
        chunks.append(chunk)
    return b"".join(chunks)


def compare_authored_geography(
    mapping_bytes: bytes,
    manifest_bytes: bytes,
    packet_bytes: bytes,
    raw_sources: tuple[bytes, ...],
    *,
    expected_mapping_sha256: str,
) -> AuthoredGeographyResult:
    """Compare exact declared machine selectors for all available direct parents."""
    if type(mapping_bytes) is not bytes or len(mapping_bytes) > MAX_PACKET_BYTES:
        raise ValueError("Mapping must be bounded immutable bytes")
    if hashlib.sha256(mapping_bytes).hexdigest() != expected_mapping_sha256:
        raise ValueError("Geography mapping differs from external pin")
    # Use the already pinned reader's duplicate-key and finite-number decoder.
    # A JSON object with repeated mapping keys must never silently select a root.
    mapping = GeographyMapping.model_validate(_decode(mapping_bytes))
    if hashlib.sha256(Path(__file__).read_bytes()).hexdigest() != mapping.comparator_sha256:
        raise ValueError("Geography comparator differs from mapping pin")
    structure = derive_authored_structure(
        manifest_bytes,
        packet_bytes,
        raw_sources,
        expected_manifest_sha256=mapping.manifest_sha256,
        expected_packet_sha256=mapping.packet_sha256,
        expected_transform_sha256=mapping.transform_sha256,
        expected_derivation_sha256=mapping.derivation_sha256,
        expected_scalar_result_sha256=mapping.scalar_result_sha256,
        expected_structure_sha256=mapping.structure_sha256,
    )
    if structure.sha256 != mapping.structure_result_sha256:
        raise ValueError("Structure receipt differs from mapping pin")
    packet = read_authored_packet(
        packet_bytes,
        expected_sha256=mapping.packet_sha256,
        expected_transform_sha256=mapping.transform_sha256,
    )
    prior = freeze_authored_packet(packet, expected_transform_sha256=mapping.transform_sha256)
    selected = [packet.context.current_source, *packet.context.available_direct_predecessors]
    roots = {root.source.model_dump_json(): root for root in mapping.roots}
    if len(roots) != len(mapping.roots) or set(roots) != {s.model_dump_json() for s in selected}:
        raise ValueError("Geography roots must uniquely cover current and every direct parent")
    # Recreate only declared geography roots from the validated structure receipt
    # and the same pinned scalar result. No raw parsing or default empty members.
    scalar = derive_authored_json(
        manifest_bytes,
        packet_bytes,
        raw_sources,
        expected_manifest_sha256=mapping.manifest_sha256,
        expected_packet_sha256=mapping.packet_sha256,
        expected_transform_sha256=mapping.transform_sha256,
        expected_derivation_sha256=mapping.derivation_sha256,
    )
    containers = {
        (r["source"]["raw_sha256"], tuple(r["payload_path"])): r
        for r in json.loads(structure.payload)["containers"]
    }
    values = {
        (r["source"]["raw_sha256"], tuple(r["payload_path"])): r["value"]
        for r in json.loads(scalar.payload)["observations"]
    }

    def rebuild(raw_sha: str, path: tuple[str | int, ...]) -> object:
        key = (raw_sha, path)
        if key in values:
            return values[key]
        row = containers[key]  # Absent differs from an observed null or empty container.
        if row["kind"] == "OBJECT":
            return {name: rebuild(raw_sha, (*path, name)) for name in row["keys"]}
        return [rebuild(raw_sha, (*path, i)) for i in range(row["length"])]

    observations = []
    keys: dict[str, list[tuple[str, str, str]] | None] = {}
    for source in selected:
        root = roots[source.model_dump_json()]
        selector: Geography | None = None
        try:
            selector = Geography.model_validate(rebuild(source.raw_sha256, tuple(root.path)))
            if selector.status == "UNKNOWN":
                status = "DECLARED_UNKNOWN"
            elif not selector.identifiers:
                status = "UNMAPPED_DESCRIPTION_ONLY"
            else:
                status = "KNOWN_IDENTIFIERS_OBSERVED"
        except KeyError:
            status = "UNMAPPED_ROOT_ABSENT"
        except ValidationError:
            status = "UNMAPPED_TYPED_GEOGRAPHY"
        keys[source.raw_sha256] = (
            sorted((i.namespace, i.identifier, i.kind) for i in selector.identifiers)
            if selector is not None and status == "KNOWN_IDENTIFIERS_OBSERVED"
            else None
        )
        observations.append(
            {
                "source": source.model_dump(mode="json"),
                "root_path": root.path,
                "status": status,
                "geography": None if selector is None else selector.model_dump(mode="json"),
            }
        )
    current = keys[packet.context.current_source.raw_sha256]
    relationships = []
    for source in packet.context.available_direct_predecessors:
        parent = keys[source.raw_sha256]
        relationships.append(
            {
                "parent_source": source.model_dump(mode="json"),
                "identifier_observation": "UNASSESSED"
                if current is None or parent is None
                else "IDENTIFIERS_EQUAL"
                if current == parent
                else "IDENTIFIERS_DIFFERENT",
            }
        )
    output = _encode(
        {
            "result_version": "authored-geography-observations-v1",
            "material_kind": "AUTHORED_FIXTURE",
            "mapping_sha256": expected_mapping_sha256,
            "structure_result_sha256": structure.sha256,
            "scalar_result_sha256": scalar.sha256,
            "input_subset": "DECLARED_MACHINE_GEOGRAPHY_IDENTIFIERS_ONLY_NO_ALIASES_OR_NLP",
            "observations": observations,
            "relationships": relationships,
            "context": packet.context.model_dump(mode="json"),
            "claim_decision": "NOT_ASSESSED" if packet.context.relation == "CANCEL" else "DEFER",
            "intended_mutations": [],
            "prior_state_sha256": prior.prior_state_sha256,
            "intended_state_sha256": prior.prior_state_sha256,
            "prior_inventory": packet.prior_inventory,
            "prior_inventory_reason": packet.prior_inventory_reason,
            "semantic_support": "NOT_VERIFIED",
            "source_authenticity": "NOT_VERIFIED",
            "isolation": "NOT_ESTABLISHED_BY_THIS_BOUNDARY",
            "actual_execution": "NOT_EXECUTED",
            "execution_authorized": False,
        }
    )
    return AuthoredGeographyResult(output, hashlib.sha256(output).hexdigest())
