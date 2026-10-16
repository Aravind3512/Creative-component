"""Additive synthetic container evidence, bound to the unchanged scalar reader."""

import hashlib
import json
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

from saferev.authored_json import AuthoredJsonManifest, derive_authored_json
from saferev.scoped_packet import MAX_PACKET_BYTES


@dataclass(frozen=True)
class AuthoredStructureResult:
    payload: bytes
    sha256: str


def _encode(value: object, bound: int) -> bytes:
    chunks: list[bytes] = []
    size = 0
    encoder = json.JSONEncoder(
        ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False
    )
    for part in encoder.iterencode(value):
        chunk = part.encode("utf-8")
        size += len(chunk)
        if size > bound:
            raise ValueError("Combined authored receipts exceed byte bound")
        chunks.append(chunk)
    return b"".join(chunks)


def _walk(value: object) -> Iterator[tuple[tuple[str | int, ...], object]]:
    nodes = 0

    def visit(
        node: object, path: tuple[str | int, ...]
    ) -> Iterator[tuple[tuple[str | int, ...], object]]:
        nonlocal nodes
        nodes += 1
        if nodes > 4096 or len(path) > 32:
            raise ValueError("Structure exceeds node/depth bound")
        yield path, node
        if isinstance(node, dict):
            for key, child in node.items():
                yield from visit(child, (*path, key))
        elif isinstance(node, list):
            for index, child in enumerate(node):
                yield from visit(child, (*path, index))

    yield from visit(value, ())


def derive_authored_structure(
    manifest_bytes: bytes,
    packet_bytes: bytes,
    raw_sources: tuple[bytes, ...],
    *,
    expected_manifest_sha256: str,
    expected_packet_sha256: str,
    expected_transform_sha256: str,
    expected_derivation_sha256: str,
    expected_scalar_result_sha256: str,
    expected_structure_sha256: str,
) -> AuthoredStructureResult:
    """Prove container presence/shape; preserve scalar bytes and infer no scope."""
    if (
        type(manifest_bytes) is not bytes
        or type(packet_bytes) is not bytes
        or type(raw_sources) is not tuple
        or any(type(raw) is not bytes for raw in raw_sources)
    ):
        raise ValueError("Structure input must use immutable bytes and a tuple of bytes")
    if hashlib.sha256(Path(__file__).read_bytes()).hexdigest() != expected_structure_sha256:
        raise ValueError("Structure implementation differs from external pin")
    scalar = derive_authored_json(
        manifest_bytes,
        packet_bytes,
        raw_sources,
        expected_manifest_sha256=expected_manifest_sha256,
        expected_packet_sha256=expected_packet_sha256,
        expected_transform_sha256=expected_transform_sha256,
        expected_derivation_sha256=expected_derivation_sha256,
    )
    if scalar.sha256 != expected_scalar_result_sha256:
        raise ValueError("Scalar receipt differs from external pin")
    # Reparse only immutable bytes already validated by the pinned v1 reader.
    # Its duplicate-key, finite-number, schema and source binding checks precede this.
    manifest = AuthoredJsonManifest.model_validate_json(manifest_bytes)
    scalar_rows = json.loads(scalar.payload)["observations"]
    containers: list[dict[str, object]] = []
    envelope = {
        "result_version": "authored-json-structure-v1",
        "material_kind": "AUTHORED_FIXTURE",
        "manifest_sha256": expected_manifest_sha256,
        "packet_sha256": expected_packet_sha256,
        "transform_sha256": expected_transform_sha256,
        "derivation_sha256": expected_derivation_sha256,
        "scalar_result_sha256": scalar.sha256,
        "structure_sha256": expected_structure_sha256,
        "containers": containers,
        "provenance": "EXACT_RAW_HASH_AND_TYPED_PAYLOAD_PATH",
        "semantic_support": "NOT_VERIFIED",
        "source_authenticity": "NOT_VERIFIED",
        "isolation": "NOT_ESTABLISHED_BY_THIS_BOUNDARY",
        "actual_execution": "NOT_EXECUTED",
        "execution_authorized": False,
    }
    budget = MAX_PACKET_BYTES - len(scalar.payload)
    charged = len(_encode(envelope, budget))
    for spec, raw in zip(manifest.sources, raw_sources, strict=True):
        source = spec.source.model_dump(mode="json")
        observed_leaves: set[tuple[str | int, ...]] = set()
        for path, value in _walk(json.loads(raw)["payload"]):
            if not isinstance(value, (dict, list)):
                observed_leaves.add(path)
                continue
            row: dict[str, object] = {
                "source": source,
                "payload_path": list(path),
                "kind": "OBJECT" if isinstance(value, dict) else "ARRAY",
            }
            if isinstance(value, dict):
                row["keys"] = sorted(value)
            else:
                row["length"] = len(value)
                row["index_domain"] = {"start": 0, "end_exclusive": len(value)}
            row_bytes = _encode(row, budget - charged)
            charged += len(row_bytes) + (1 if containers else 0)
            if charged > budget:
                raise ValueError("Combined authored receipts exceed byte bound")
            containers.append(row)
        declared = {tuple(row["payload_path"]) for row in scalar_rows if row["source"] == source}
        if declared != observed_leaves:
            raise ValueError("Container/scalar path inventory differs")
    output = _encode(envelope, budget)
    return AuthoredStructureResult(output, hashlib.sha256(output).hexdigest())
