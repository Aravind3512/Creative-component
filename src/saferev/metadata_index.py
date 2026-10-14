"""Pinned complete metadata-index screening; no decoding or automatic assignment.

Fresh node provenance/readiness must be established by receipt-bound intake. This
module deliberately returns candidate links without granting policy eligibility.
"""

import hashlib
from pathlib import Path

from saferev.group_registry import Access, GroupRegistry, LinkEvidence
from saferev.mechanical_groups import MetadataNode, screen_links

MAX_INDEX_BYTES = 128_000_000
MAX_NODES = 100_000


def load_registered_index(
    path: Path,
    *,
    expected_sha256: str,
    registry: GroupRegistry,
    actor: str,
    session: str,
) -> list[MetadataNode]:
    """Log structural access first, then verify pinned bytes and complete coverage.

    Expected digest is external to the index. A self-declared file digest is not a
    pin. Context changes or newly registered records require an additive new index.
    """
    access = Access(
        record_ids=[],
        material_paths_hashes={str(path): expected_sha256},
        kind="STRUCTURAL",
        purpose="Pinned complete metadata-index integrity/coverage screening",
        allowed_split="structural only",
        decision="ALLOWED",
    )
    registry.record_access(access, actor=actor, role="metadata_screening", session=session)
    if path.is_symlink():
        raise ValueError("Metadata index cannot be a symlink")
    with path.open("rb") as handle:
        data = handle.read(MAX_INDEX_BYTES + 1)
    if len(data) > MAX_INDEX_BYTES or hashlib.sha256(data).hexdigest() != expected_sha256:
        raise ValueError("Metadata index exceeds bound or differs from external pin")
    if data and not data.endswith(b"\n"):
        raise ValueError("Metadata index has an incomplete tail")
    lines = data.splitlines()
    if len(lines) > MAX_NODES:
        raise ValueError("Metadata index exceeds node bound")
    nodes = [MetadataNode.model_validate_json(line) for line in lines]
    indexed = {n.version.record_id: n.version for n in nodes}
    if len(indexed) != len(nodes):
        raise ValueError("Metadata index contains duplicate record IDs")
    versions, _, _, _ = registry._state()
    if indexed != versions:
        raise ValueError("Metadata index does not exactly cover current registry versions")
    return nodes


def screen_registered_intake(
    existing: list[MetadataNode],
    fresh: list[MetadataNode],
    *,
    registry: GroupRegistry,
) -> list[LinkEvidence]:
    """Screen complete old+new metadata without promoting assertions to assignments.

    Callers must retain a structural access event before producing fresh metadata.
    Receipt-bound provenance, context, policy and completeness remain separate gates.
    """
    old = [MetadataNode.model_validate(n.model_dump()) for n in existing]
    incoming = [MetadataNode.model_validate(n.model_dump()) for n in fresh]
    versions, _, _, _ = registry._state()
    indexed = {n.version.record_id: n.version for n in old}
    if len(indexed) != len(old) or indexed != versions:
        raise ValueError("Full current registry metadata is required before intake screening")
    if any(
        n.version.origin != "REAL_PUBLIC_CAPTURE" or n.version.exposure != "STRUCTURAL"
        for n in incoming
    ):
        raise ValueError("Incoming metadata is not fresh structural public capture")
    if any(n.version.record_id in indexed for n in incoming):
        raise ValueError("Incoming IDs already exist; use retained records/context resolution")
    return screen_links([*old, *incoming])
