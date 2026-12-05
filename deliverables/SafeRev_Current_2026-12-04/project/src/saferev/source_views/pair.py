"""Current source-policy certificate for a bounded admitted development pair.

No parent body, new collection, model dispatch, execution or global quota update.
"""

import hashlib
import json
import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Literal

from pydantic import AwareDatetime

from saferev.capture_binding import CaptureReceipt
from saferev.capture_worker import _process_lock
from saferev.claim_contract import Checksum, ContractModel
from saferev.group_registry import Access, GroupRegistry
from saferev.mechanical_groups import MetadataNode, token
from saferev.policy_inventory import build_policy_inventory
from saferev.research_contract import digest
from saferev.source_views.packet import PreparedDomainPacket, verify_prepared_packet
from saferev.wzdx_policy import WzdxContext, WzdxSource

PROTOCOL_SHA256 = "7b95ed701b37349b3a9b26ccf483a40a447c8939d5aea7a1d4504fdf1906ebde"


def implementation_sha256() -> str:
    package = Path(__file__).parents[1]
    paths = [
        Path(__file__),
        *[
            package / name
            for name in (
                "policy_inventory.py",
                "wzdx_policy.py",
                "source_schema.py",
                "group_registry.py",
                "mechanical_groups.py",
                "capture_binding.py",
                "capture_worker.py",
                "claim_contract.py",
                "research_contract.py",
                "research_model.py",
                "source_views/packet.py",
                "source_views/admission.py",
                "source_views/domain.py",
                "source_views/wzdx.py",
            )
        ],
    ]
    return digest(
        {str(p.relative_to(package)): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    )


class ObservedVersion(ContractModel):
    record_id: str
    feature_sha256: Checksum
    parent_sha256: Checksum
    capture_id: str
    finished: AwareDatetime
    receipt_sha256: Checksum
    database_sha256: Checksum
    endpoint: str
    stream: str


class DevelopmentPairCertificate(ContractModel):
    version: Literal["wzdx-bounded-development-pair-v1"] = "wzdx-bounded-development-pair-v1"
    prepared_sha256: Checksum
    registry_sha256: Checksum
    index_sha256: Checksum
    component_sha256: Checksum
    policy_sha256: Checksum
    implementation_sha256: Checksum
    protocol_sha256: Checksum
    source_view_sha256: list[Checksum]
    ordered_observations: list[ObservedVersion]
    distinct_feature_sha256: list[Checksum]
    eligible_for_bounded_development_assessment: Literal[True] = True
    older_ancestry: Literal["UNKNOWN"] = "UNKNOWN"
    authenticated_lineage: Literal[False] = False
    semantic_accuracy: Literal["NOT_MEASURED"] = "NOT_MEASURED"
    original_benchmark_quota_credit: Literal[0] = 0
    model_dispatch_authorized: Literal[False] = False
    execution_authorized: Literal[False] = False


def _read(path: Path, limit: int) -> bytes:
    if path.is_symlink() or not path.is_file():
        raise ValueError("Missing or symlinked pair evidence")
    with path.open("rb") as handle:
        data = handle.read(limit + 1)
    if len(data) > limit:
        raise ValueError("Pair evidence byte bound exceeded")
    return data


def adjacent_versions(observations: list[ObservedVersion], selected: list[str]) -> list[str]:
    """Collapse repeat entity contents; never sort tied conflicting versions by hash."""
    if len(selected) != 2 or selected[0] == selected[1] or not observations:
        raise ValueError("Two distinct selected feature versions required")
    ordered = sorted(observations, key=lambda o: o.finished)
    distinct: list[str] = []
    last: ObservedVersion | None = None
    for item in ordered:
        if last and item.finished == last.finished and item.feature_sha256 != last.feature_sha256:
            raise ValueError("Tied capture clock with conflicting entity content")
        if not distinct or item.feature_sha256 != distinct[-1]:
            distinct.append(item.feature_sha256)
        last = item
    if distinct != selected:
        raise ValueError("Selected versions are not the sole adjacent changed observed versions")
    return distinct


def _receipt(node: MetadataNode, pins: dict[str, set[str]]) -> ObservedVersion:
    raw, sep, fragment = node.version.raw_path.partition("#")
    if not sep or not fragment.startswith("/features/"):
        raise ValueError("Original feature locator required")
    store = Path(raw).parent.parent
    database = store / "captures.sqlite"
    data = _read(database, 128_000_000)
    db_sha = hashlib.sha256(data).hexdigest()
    # Closed-cohort registry access pins, not self-declared receipt database integrity.
    if db_sha not in pins.get(str(database), set()):
        raise ValueError("Capture database differs from registered closed-cohort pin")
    with closing(sqlite3.connect(database.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        db.row_factory = sqlite3.Row
        rows = db.execute(
            "SELECT * FROM attempts WHERE sha256=?", (node.version.fields.raw_sha256,)
        ).fetchall()
    matching = []
    for row in rows:
        receipt = CaptureReceipt.model_validate_json(json.dumps(dict(row)))
        if (
            token("fresh-capture-record", receipt.config_sha256, receipt.id, fragment)
            == node.version.record_id
        ):
            matching.append((receipt, digest(dict(row))))
    if hashlib.sha256(_read(database, 128_000_000)).hexdigest() != db_sha:
        raise ValueError("Capture receipt database changed while reading")
    if len(matching) != 1:
        raise ValueError("Metadata record does not bind one exact original receipt")
    receipt, receipt_sha = matching[0]
    config_sha = hashlib.sha256(_read(store / "config.json", 2_000_000)).hexdigest()
    if (
        receipt.status != "CAPTURED"
        or receipt.family != "WZDX"
        or receipt.http_status != 200
        or receipt.truncated != 0
        or receipt.error is not None
        or receipt.finished is None
        or receipt.sha256 is None
        or receipt.stream != node.version.fields.stream
        or receipt.raw_path != raw
        or receipt.config_sha256 != config_sha
        or config_sha not in pins.get(str(store / "config.json"), set())
    ):
        raise ValueError("Receipt/configuration is not a bound usable WZDx observation")
    identity = node.version.fields.source_identity
    if identity is None or len(identity) != 4:
        raise ValueError("Scoped feature identity required")
    return ObservedVersion(
        record_id=node.version.record_id,
        feature_sha256=identity[-1],
        parent_sha256=receipt.sha256,
        capture_id=receipt.id,
        finished=receipt.finished,
        receipt_sha256=receipt_sha,
        database_sha256=db_sha,
        endpoint=receipt.endpoint,
        stream=receipt.stream,
    )


def certify_development_pair(prepared: PreparedDomainPacket) -> DevelopmentPairCertificate:
    prepared = PreparedDomainPacket.model_validate_json(prepared.model_dump_json())
    entry_registry_sha = hashlib.sha256(
        _read(Path(prepared.admissions[0].proof.registry_path), 256_000_000)
    ).hexdigest()
    verify_prepared_packet(prepared)  # Current custody/receipts; original parents stay closed.
    first, second = prepared.admissions
    if (first.proof.index_path, first.proof.index_sha256, first.proof.registry_path) != (
        second.proof.index_path,
        second.proof.index_sha256,
        second.proof.registry_path,
    ):
        raise ValueError("Both endpoints require one complete current registry/index")
    registry = GroupRegistry(Path(first.proof.registry_path))
    with _process_lock(registry.lock):
        registry_sha = hashlib.sha256(_read(registry.path, 256_000_000)).hexdigest()
        if registry_sha != entry_registry_sha:
            raise ValueError("Registry changed between custody and pair certification")
        index_bytes = _read(Path(first.proof.index_path), 128_000_000)
        if hashlib.sha256(
            index_bytes
        ).hexdigest() != first.proof.index_sha256 or not index_bytes.endswith(b"\n"):
            raise ValueError("Externally pinned metadata index changed")
        if len(index_bytes.splitlines()) > 100_000:
            raise ValueError("Metadata index node bound exceeded")
        nodes = [MetadataNode.model_validate_json(line) for line in index_bytes.splitlines()]
        versions, _, _, _ = registry._state()
        indexed = {n.version.record_id: n.version for n in nodes}
        if len(indexed) != len(nodes) or indexed != versions:
            raise ValueError("Index does not exactly cover current registered versions")
        binding = first.proof.binding
        matched = [
            n
            for n in nodes
            if n.version.fields.family == "WZDX"
            and n.version.fields.publisher == binding.publisher
            and n.version.fields.stream == versions[first.proof.record_id].fields.stream
            and n.version.fields.source_spec == "4.0"
            and (n.version.fields.source_identity or ())[:3]
            == (binding.source_organization, binding.data_source_id, binding.event_id)
        ]
        ids = {n.version.record_id for n in matched}
        if not {a.proof.record_id for a in prepared.admissions}.issubset(ids):
            raise ValueError("Selected endpoints missing from source-scoped observed stream")
        groups = [g for g in registry.components() if ids.intersection(g.record_ids)]
        if (
            len(groups) != 1
            or groups[0].status != "development"
            or not ids.issubset(groups[0].record_ids)
        ):
            raise PermissionError("Pair is not in one current eligible development component")
        if (
            any(
                n.unknown_scope
                or n.possible_keys
                or n.version.unresolved_membership
                or not n.version.source_policy_ready
                or n.version.origin != "REAL_PUBLIC_CAPTURE"
                for n in matched
            )
            or len({n.scope_key for n in matched}) != 1
        ):
            raise ValueError("Unknown/conflicting source scope or membership")
        pins: dict[str, set[str]] = {}
        for event in registry.events():
            if event.kind == "ACCESS":
                access = Access.model_validate(event.data)
                if (
                    access.decision == "ALLOWED"
                    and access.kind == "STRUCTURAL"
                    and event.role == "membership"
                    and access.purpose
                    == "Closed cohort configuration and complete receipt inventory"
                ):
                    for path, sha in access.material_paths_hashes.items():
                        pins.setdefault(str(Path(path).resolve()), set()).add(sha)
        observations = sorted([_receipt(n, pins) for n in matched], key=lambda o: o.finished)
        selected = [a.view.binding.feature_sha256 for a in prepared.admissions]
        distinct = adjacent_versions(observations, selected)
        by_id = {o.record_id: o for o in observations}
        endpoint_rows = [by_id[a.proof.record_id] for a in prepared.admissions]
        if len({(o.endpoint, o.stream) for o in observations}) != 1:
            raise ValueError("Observed source endpoint/stream changes")
        for a, o in zip(prepared.admissions, endpoint_rows, strict=True):
            if (
                o.receipt_sha256 != a.proof.capture_receipt_sha256
                or o.capture_id != a.proof.capture_id
            ):
                raise ValueError("Selected receipt differs from view custody")
        sources = [
            WzdxSource(
                data=a.view.data,
                context=WzdxContext(
                    publisher=a.view.binding.publisher,
                    stream_id=o.stream,
                    endpoint=o.endpoint,
                    raw_path="derived-view:" + a.view.derived_sha256,
                    raw_sha256=a.view.derived_sha256,
                    capture_id=o.capture_id,
                    retrieved_at=o.finished,
                    receipt_bound=True,
                    truncated=False,
                    response_status=200,
                ),
            )
            for a, o in zip(prepared.admissions, endpoint_rows, strict=True)
        ]
        policy = build_policy_inventory(wzdx_sources=sources)
        if (
            len(policy.pairs) != 1
            or not policy.pairs[0].policy_eligible_local_pair
            or policy.pairs[0].relationship != "CHANGED_OBSERVATION"
        ):
            raise ValueError("Original source policy/schema does not qualify this local pair")
        if registry_sha != hashlib.sha256(_read(registry.path, 256_000_000)).hexdigest():
            raise ValueError("Registry changed during pair certification")
        protocol = (
            Path(__file__).resolve().parents[3] / "outputs/evaluation_protocol_v1/protocol.md"
        )
        if hashlib.sha256(_read(protocol, 2_000_000)).hexdigest() != PROTOCOL_SHA256:
            raise ValueError("Frozen original pair protocol changed")
        return DevelopmentPairCertificate(
            prepared_sha256=digest(prepared.model_dump(mode="json")),
            registry_sha256=registry_sha,
            index_sha256=first.proof.index_sha256,
            component_sha256=groups[0].membership_sha256,
            policy_sha256=digest(policy.model_dump(mode="json")),
            implementation_sha256=implementation_sha256(),
            protocol_sha256=PROTOCOL_SHA256,
            source_view_sha256=[a.view.derived_sha256 for a in prepared.admissions],
            ordered_observations=observations,
            distinct_feature_sha256=distinct,
        )
