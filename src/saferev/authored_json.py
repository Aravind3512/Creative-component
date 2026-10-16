"""Pinned synthetic JSON locators; presence checks only, no real-source loader."""

import hashlib
import json
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from pydantic import Field, StrictInt, StrictStr

from saferev.claim_contract import Checksum, ContractModel, Identifier, SourceIdentity
from saferev.scoped_packet import MAX_PACKET_BYTES, read_authored_packet

PathPart = StrictStr | StrictInt
ScalarType = Literal["string", "integer", "number", "boolean", "null"]


class FieldAddress(ContractModel):
    field_path: Identifier
    field_index: StrictInt = Field(ge=0)


class JsonLocator(ContractModel):
    path: list[PathPart] = Field(min_length=1, max_length=32)
    scalar_type: ScalarType
    normalized_field: FieldAddress | None


class JsonFixtureSource(ContractModel):
    source: SourceIdentity
    locators: list[JsonLocator] = Field(min_length=1, max_length=4096)


class AuthoredJsonManifest(ContractModel):
    manifest_version: Literal["authored-json-locators-v1"]
    raw_schema: Literal["authored-json-fields-v1"]
    material_kind: Literal["AUTHORED_FIXTURE"]
    packet_sha256: Checksum
    transform_sha256: Checksum
    derivation_sha256: Checksum
    sources: list[JsonFixtureSource] = Field(min_length=1, max_length=32)
    execution_authorized: Literal[False] = False


@dataclass(frozen=True)
class AuthoredJsonResult:
    payload: bytes
    sha256: str


def _pairs(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON object key")
        result[key] = value
    return result


def _constant(value: str) -> object:
    raise ValueError(f"Nonfinite JSON constant: {value}")


def _decode(payload: bytes) -> object:
    if len(payload) > MAX_PACKET_BYTES:
        raise ValueError("Authored JSON exceeds byte bound")
    try:
        return json.loads(
            payload.decode("utf-8"), object_pairs_hook=_pairs, parse_constant=_constant
        )
    except (UnicodeError, RecursionError) as error:
        raise ValueError("Invalid or excessively nested authored JSON") from error


def _leaves(value: object) -> dict[tuple[str | int, ...], object]:
    leaves: dict[tuple[str | int, ...], object] = {}
    visited = 0

    def visit(node: object, path: tuple[str | int, ...]) -> None:
        nonlocal visited
        visited += 1
        if visited > 4096 or len(path) > 32:
            raise ValueError("Authored JSON exceeds node/depth bound")
        if isinstance(node, dict):
            for key, child in node.items():
                visit(child, (*path, key))
        elif isinstance(node, list):
            for index, child in enumerate(node):
                visit(child, (*path, index))
        else:
            if isinstance(node, float) and not math.isfinite(node):
                raise ValueError("Nonfinite JSON number")
            leaves[path] = node

    visit(value, ())
    return leaves


def _type(value: object) -> str:
    # bool is a subclass of int: exact types prevent a boolean/integer alias.
    return {str: "string", int: "integer", float: "number", bool: "boolean", type(None): "null"}[
        type(value)
    ]


def _encode(value: object) -> bytes:
    chunks: list[bytes] = []
    size = 0
    encoder = json.JSONEncoder(
        ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False
    )
    for text in encoder.iterencode(value):
        chunk = text.encode("utf-8")
        size += len(chunk)
        if size > MAX_PACKET_BYTES:
            raise ValueError("Authored locator result exceeds byte bound")
        chunks.append(chunk)
    return b"".join(chunks)


def derive_authored_json(
    manifest_bytes: bytes,
    packet_bytes: bytes,
    raw_sources: tuple[bytes, ...],
    *,
    expected_manifest_sha256: str,
    expected_packet_sha256: str,
    expected_transform_sha256: str,
    expected_derivation_sha256: str,
) -> AuthoredJsonResult:
    """Bind all synthetic scalar leaves and packet fields; never infer meaning."""
    if hashlib.sha256(Path(__file__).read_bytes()).hexdigest() != expected_derivation_sha256:
        raise ValueError("Derivation implementation differs from external pin")
    if hashlib.sha256(manifest_bytes).hexdigest() != expected_manifest_sha256:
        raise ValueError("Manifest differs from external pin")
    manifest = AuthoredJsonManifest.model_validate(_decode(manifest_bytes))
    if (
        manifest.packet_sha256 != expected_packet_sha256
        or manifest.transform_sha256 != expected_transform_sha256
        or manifest.derivation_sha256 != expected_derivation_sha256
    ):
        raise ValueError("Manifest implementation/packet pins differ from external pins")
    packet = read_authored_packet(
        packet_bytes,
        expected_sha256=expected_packet_sha256,
        expected_transform_sha256=expected_transform_sha256,
    )
    if len(raw_sources) != len(manifest.sources) or sum(map(len, raw_sources)) > MAX_PACKET_BYTES:
        raise ValueError("Raw fixture count or aggregate byte bound mismatch")
    documents = {doc.source.model_dump_json(): doc for doc in packet.documents}
    identities = [item.source.model_dump_json() for item in manifest.sources]
    raw_hashes = [item.source.raw_sha256 for item in manifest.sources]
    if len(set(identities)) != len(identities) or len(set(raw_hashes)) != len(raw_hashes):
        raise ValueError("Duplicate or ambiguous fixture source")
    if set(identities) != set(documents):
        raise ValueError("Fixture sources must exactly cover supplied packet documents")
    observations = []
    for spec, raw in zip(manifest.sources, raw_sources, strict=True):
        if hashlib.sha256(raw).hexdigest() != spec.source.raw_sha256:
            raise ValueError("Raw fixture differs from source identity hash")
        decoded = _decode(raw)
        if (
            not isinstance(decoded, dict)
            or set(decoded) != {"schema_version", "payload"}
            or decoded["schema_version"] != manifest.raw_schema
            or not isinstance(decoded["payload"], dict)
        ):
            raise ValueError("Unsupported authored JSON schema")
        leaves = _leaves(decoded["payload"])
        paths = [tuple(locator.path) for locator in spec.locators]
        if len(set(paths)) != len(paths) or set(paths) != set(leaves):
            raise ValueError("Locators must uniquely cover every scalar leaf")
        fields = {
            (field.field_path, field.field_index): field.text
            for field in documents[spec.source.model_dump_json()].fields
        }
        bound: set[tuple[str, int]] = set()
        for locator in spec.locators:
            path = tuple(locator.path)
            value = leaves[path]
            if _type(value) != locator.scalar_type:
                raise ValueError("Declared scalar type differs from exact JSON type")
            address = locator.normalized_field
            if address is not None:
                key = (address.field_path, address.field_index)
                if (
                    key in bound
                    or key not in fields
                    or type(value) is not str
                    or fields[key] != value
                ):
                    raise ValueError("Normalized field has duplicate, missing or non-exact binding")
                bound.add(key)
            observations.append(
                {
                    "source": spec.source.model_dump(mode="json"),
                    "payload_path": locator.path,
                    "scalar_type": locator.scalar_type,
                    "value": value,
                    "normalized_field": None if address is None else address.model_dump(),
                }
            )
        if bound != set(fields):
            raise ValueError("Every supplied normalized source field must be bound")
    output = _encode(
        {
            "result_version": "authored-json-presence-v1",
            "material_kind": "AUTHORED_FIXTURE",
            "manifest_sha256": expected_manifest_sha256,
            "packet_sha256": expected_packet_sha256,
            "transform_sha256": expected_transform_sha256,
            "derivation_sha256": expected_derivation_sha256,
            "observations": observations,
            "provenance": "RAW_HASH_AND_DECODED_JSON_PATH_NOT_RAW_BYTE_OFFSETS",
            "semantic_support": "NOT_VERIFIED",
            "source_authenticity": "NOT_VERIFIED",
            "isolation": "NOT_ESTABLISHED_BY_THIS_BOUNDARY",
            "actual_execution": "NOT_EXECUTED",
            "execution_authorized": False,
        }
    )
    return AuthoredJsonResult(output, hashlib.sha256(output).hexdigest())
