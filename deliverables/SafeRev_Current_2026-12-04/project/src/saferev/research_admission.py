"""Fail-closed registered development delivery; never open protected aggregate bytes."""

import hashlib
import json
import re
from pathlib import Path

from saferev.claim_contract import SourceDocument, SourceIdentity
from saferev.group_registry import Access, GroupRegistry, VersionRecord, encode_version
from saferev.metadata_index import load_registered_index
from saferev.registry_snapshot import create_registry_snapshot
from saferev.research_contract import DevelopmentProof, ResearchPacket, canonical, digest


def _document(record: VersionRecord, data: bytes) -> SourceDocument:
    """Exact normalized strings from one registered JSON feature, no semantic mapping."""
    if record.fields.family != "WZDX":
        raise ValueError("Real pipeline v1 supports WZDx JSON views only; other adapters pending")
    raw: object = json.loads(data)
    fragment = record.raw_path.partition("#")[2]
    match = re.fullmatch(r"/features/(\d+)", fragment)
    if not isinstance(raw, dict) or match is None:
        raise ValueError("Registered WZDx feature locator is unavailable")
    features = raw.get("features")
    if not isinstance(features, list) or int(match[1]) >= len(features):
        raise ValueError("Registered feature locator is outside the retained envelope")
    feature: object = features[int(match[1])]
    feature_hash = hashlib.sha256(
        json.dumps(feature, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()
    ).hexdigest()
    identity = record.fields.source_identity
    if not identity or identity[-1] != feature_hash:
        raise ValueError("Selected raw feature differs from registered content identity")
    fields: list[dict[str, object]] = []

    def walk(value: object, path: str) -> None:
        if len(fields) >= 800:
            raise ValueError("Real feature exceeds normalized field bound")
        if isinstance(value, dict):
            for key, child in sorted(value.items()):
                escaped = str(key).replace("~", "~0").replace("/", "~1")
                walk(child, path + "/" + escaped)
        elif isinstance(value, list):
            for index, child in enumerate(value):
                walk(child, path + "/" + str(index))
        else:
            fields.append(
                {
                    "field_path": path,
                    "field_index": 0,
                    "text": value if isinstance(value, str) else canonical(value).decode(),
                }
            )

    walk(feature, "")
    source = SourceIdentity(
        family="WZDX",
        provider_id=record.fields.publisher or "",
        message_id=digest(list(identity[:-1])),
        version_id=hashlib.sha256(encode_version(record.fields)).hexdigest(),
        raw_sha256=record.fields.raw_sha256,
    )
    return SourceDocument.model_validate({"source": source, "fields": fields})


def admitted_documents(proof: DevelopmentProof) -> list[SourceDocument]:
    proof = DevelopmentProof.model_validate(proof)
    registry = GroupRegistry(Path(proof.registry_path))
    try:
        nodes = load_registered_index(
            Path(proof.index_path),
            expected_sha256=proof.index_sha256,
            registry=registry,
            actor="research-pipeline",
            session="development-admission-v1",
        )
    finally:
        if registry.path.exists():
            create_registry_snapshot(registry.path)
    by_id = {n.version.record_id: n.version for n in nodes}
    if len(set(proof.record_ids)) != len(proof.record_ids):
        raise ValueError("Duplicate development record IDs")
    records = [by_id[r] for r in proof.record_ids]
    if any(
        not r.source_policy_ready or r.unresolved_membership or r.origin != "REAL_PUBLIC_CAPTURE"
        for r in records
    ):
        raise PermissionError("Development record lacks source policy/membership readiness")
    head = hashlib.sha256(registry.path.read_bytes()).hexdigest()
    material = {r.raw_path.split("#", 1)[0]: r.fields.raw_sha256 for r in records}
    try:
        registry.record_access(
            Access(
                record_ids=proof.record_ids,
                material_paths_hashes=material,
                kind="SEMANTIC",
                purpose="Bounded isolated research development",
                allowed_split="development",
                decision="ALLOWED",
            ),
            actor="research-pipeline",
            role="development-loader",
            session="development-admission-v1",
            expected_registry_sha256=head,
        )
    finally:
        create_registry_snapshot(registry.path)
    documents = []
    for record in records:
        path = Path(record.raw_path.split("#", 1)[0])
        if path.is_symlink():
            raise ValueError("Development raw path cannot be a symlink")
        with path.open("rb") as handle:
            data = handle.read(20_000_001)
        if len(data) > 20_000_000 or hashlib.sha256(data).hexdigest() != record.fields.raw_sha256:
            raise ValueError("Development raw bytes differ from registry or exceed bound")
        documents.append(_document(record, data))
    return documents


def verify_development_packet(packet: ResearchPacket) -> None:
    proof = packet.development_proof
    if proof is None or packet.admission_receipt != digest(proof.model_dump(mode="json")):
        raise PermissionError("Real material needs an externally bound registry proof")
    if (
        packet.context.relation != "OTHER"
        or packet.context.older_context_status != "UNKNOWN"
        or packet.prior_claims
        or packet.prior_inventory_complete
        or packet.context.declared_predecessors
        or packet.context.available_direct_predecessors
        or packet.context.missing_direct_predecessors
        or packet.context.missing_older_predecessors
        or packet.context.header_only
    ):
        raise PermissionError(
            "Real v1 mapping is inspection-only until ancestry/target proof exists"
        )
    if packet.documents != admitted_documents(proof):
        raise PermissionError("Development packet fields differ from registered retained sources")


def development_packet(proof: DevelopmentProof) -> ResearchPacket:
    documents = admitted_documents(proof)
    return ResearchPacket.model_validate(
        {
            "material_kind": "REGISTERED_DEVELOPMENT",
            "context": {
                "relation": "OTHER",
                "current_source": documents[-1].source,
                "header_only": False,
                "declared_predecessors": [],
                "available_direct_predecessors": [],
                "missing_direct_predecessors": [],
                "missing_older_predecessors": [],
                "older_context_status": "UNKNOWN",
                "context_reason": "Raw views are bound; update ancestry is not established",
            },
            "documents": documents,
            "prior_claims": [],
            "prior_inventory_complete": False,
            "inventory_reason": "Real initial extraction/target inventory not yet frozen",
            "development_proof": proof,
            "admission_receipt": digest(proof.model_dump(mode="json")),
        }
    )
