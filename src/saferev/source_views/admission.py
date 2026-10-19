"""Audited development-only WZDx derivation, distinct from parent semantic delivery."""

import fcntl
import hashlib
import json
import sqlite3
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path
from typing import Literal
from uuid import uuid4

from saferev import capture_binding, group_registry, metadata_index
from saferev.capture_binding import CaptureReceipt, bind_capture
from saferev.capture_worker import CaptureConfig, _process_lock
from saferev.claim_contract import Checksum, ContractModel, Identifier
from saferev.group_registry import Component, Event, GroupRegistry, ProjectionEvent, VersionRecord
from saferev.metadata_index import load_registered_index
from saferev.registry_snapshot import create_registry_snapshot
from saferev.research_contract import digest
from saferev.source_views.wzdx import (
    WzdxFeatureView,
    WzdxViewBinding,
    project_wzdx_feature,
    transformation_sha256,
)


class ViewProof(ContractModel):
    version: Literal["development-feature-proof-v1"] = "development-feature-proof-v1"
    registry_path: Identifier
    registry_sha256: Checksum
    index_path: Identifier
    index_sha256: Checksum
    record_id: Identifier
    capture_store: Identifier
    capture_id: Identifier
    config_sha256: Checksum
    capture_receipt_sha256: Checksum
    binding: WzdxViewBinding
    transformation_sha256: Checksum
    admission_sha256: Checksum


class AdmittedView(ContractModel):
    version: Literal["admitted-feature-view-v1"] = "admitted-feature-view-v1"
    proof: ViewProof
    view: WzdxFeatureView
    authorization_event_id: Identifier
    delivery_event_id: Identifier
    admission_status: Literal["REGISTERED_DEVELOPMENT_FEATURE"] = "REGISTERED_DEVELOPMENT_FEATURE"
    execution_authorized: Literal[False] = False


def _hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def admission_sha256() -> str:
    return digest(
        {
            "gate": _hash(Path(__file__)),
            "registry": _hash(Path(group_registry.__file__)),
            "capture_binding": _hash(Path(capture_binding.__file__)),
            "index": _hash(Path(metadata_index.__file__)),
        }
    )


def _screen(registry: GroupRegistry, proof: ViewProof) -> tuple[VersionRecord, Component]:
    versions, _, _, _ = registry._state()
    record = versions.get(proof.record_id)
    if record is None:
        raise PermissionError("Selected record is not registered")
    components = [c for c in registry.components() if record.record_id in c.record_ids]
    if len(components) != 1 or components[0].status != "development":
        raise PermissionError("Selected feature is not an isolated development member")
    b = proof.binding
    if (
        record.origin != "REAL_PUBLIC_CAPTURE"
        or not record.source_policy_ready
        or record.unresolved_membership
        or record.fields.family != "WZDX"
        or record.fields.source_spec != "4.0"
        or record.fields.publisher != b.publisher
        or record.fields.raw_sha256 != b.parent_sha256
        or record.fields.source_identity
        != (b.source_organization, b.data_source_id, b.event_id, b.feature_sha256)
        or record.raw_path.partition("#")[2] != f"/features/{b.feature_index}"
    ):
        raise PermissionError("Selected record readiness, identity or original locator differs")
    if proof.admission_sha256 != admission_sha256():
        raise ValueError("Admission implementation differs from external pin")
    if proof.transformation_sha256 != transformation_sha256():
        raise ValueError("Projection code differs from external pin")
    return record, components[0]


def _append(registry: GroupRegistry, projection: ProjectionEvent) -> str:
    event = Event(
        event_id=str(uuid4()),
        when=datetime.now(UTC),
        actor="research-view-projector-v1",
        role="trusted-selected-feature-transform",
        session=projection.proof_sha256,
        kind="PROJECTION",
        data=projection.model_dump(mode="json"),
    )
    registry._append([event])
    return event.event_id


def _capture_view(proof: ViewProof, record: VersionRecord) -> WzdxFeatureView:
    store = Path(proof.capture_store)
    for path in (
        store,
        store / "config.json",
        store / "captures.sqlite",
        store / "raw",
        store / "worker.lock",
    ):
        if path.is_symlink():
            raise ValueError("Capture store children cannot be symlinks")
    with (store / "worker.lock").open("rb") as lock:
        fcntl.flock(lock, fcntl.LOCK_SH | fcntl.LOCK_NB)
        config_path = store / "config.json"
        if config_path.stat().st_size > 100000 or _hash(config_path) != proof.config_sha256:
            raise ValueError("Capture configuration differs from external pin")
        config = CaptureConfig.model_validate_json(config_path.read_bytes())
        if config.max_response_bytes > 20_000_000:
            raise ValueError("Capture body bound exceeds projector capacity")
        with closing(
            sqlite3.connect((store / "captures.sqlite").resolve().as_uri() + "?mode=ro", uri=True)
        ) as db:
            db.row_factory = sqlite3.Row
            row = db.execute("SELECT * FROM attempts WHERE id=?", (proof.capture_id,)).fetchone()
        if row is None:
            raise ValueError("Missing capture receipt")
        if digest(dict(row)) != proof.capture_receipt_sha256:
            raise ValueError("Capture receipt differs from external pin")
        receipt = CaptureReceipt.model_validate_json(json.dumps(dict(row)))
        expected = store.resolve() / "raw" / proof.binding.parent_sha256
        feed = next((f for f in config.feeds if f.stream_id == receipt.stream), None)
        if (
            (receipt.family, receipt.stream, receipt.sha256, receipt.config_sha256)
            != ("WZDX", record.fields.stream, proof.binding.parent_sha256, proof.config_sha256)
            or receipt.raw_path != str(expected)
            or Path(record.raw_path.partition("#")[0]).resolve() != expected
            or feed is None
            or feed.publisher != proof.binding.publisher
        ):
            raise ValueError("Receipt does not bind the selected parent and publisher")
        # Body is opened only after the recorded authorization and metadata match.
        bound = bind_capture(store, proof.capture_id, expected_config_sha256=proof.config_sha256)
        if not bound.capture_usable or bound.body is None:
            raise ValueError("Capture receipt/body is unusable; no derived delivery")
        return project_wzdx_feature(bound.body, proof.binding)


def admit_wzdx_view(proof: ViewProof) -> AdmittedView:
    proof = ViewProof.model_validate(proof)
    path = Path(proof.registry_path)
    if not path.is_file() or path.is_symlink() or _hash(path) != proof.registry_sha256:
        raise ValueError("Existing registry must match external pin; no empty replacement")
    registry = GroupRegistry(path)
    try:
        nodes = load_registered_index(
            Path(proof.index_path),
            expected_sha256=proof.index_sha256,
            registry=registry,
            actor="research-view-projector-v1",
            session="view-preflight-v1",
        )
    finally:
        create_registry_snapshot(path)
    indexed = {n.version.record_id: n.version for n in nodes}
    with _process_lock(registry.lock):
        if registry._state()[0] != indexed:
            raise ValueError("Registry metadata changed during complete-index screening")
        record, component = _screen(registry, proof)
        event = ProjectionEvent(
            record_id=record.record_id,
            phase="AUTHORIZED",
            proof_sha256=digest(proof.model_dump(mode="json")),
            record_sha256=digest(record.model_dump(mode="json")),
            membership_sha256=component.membership_sha256,
            parent_sha256=proof.binding.parent_sha256,
            transformation_sha256=proof.transformation_sha256,
        )
        authorization = _append(registry, event)
    create_registry_snapshot(path)
    try:
        with _process_lock(registry.lock):
            current, membership = _screen(registry, proof)
            if current != record or membership.membership_sha256 != component.membership_sha256:
                raise ValueError("Membership or record changed after authorization")
            view = _capture_view(proof, record)
            delivery = _append(
                registry,
                ProjectionEvent.model_validate(
                    {
                        **event.model_dump(),
                        "phase": "DELIVERED",
                        "authorization_event_id": authorization,
                        "view_sha256": digest(view.model_dump(mode="json")),
                    }
                ),
            )
    except BaseException as error:
        with _process_lock(registry.lock):
            _append(
                registry,
                ProjectionEvent.model_validate(
                    {
                        **event.model_dump(),
                        "phase": "FAILED",
                        "failure_type": type(error).__name__,
                        "authorization_event_id": authorization,
                    }
                ),
            )
        raise
    finally:
        create_registry_snapshot(path)
    return AdmittedView(
        proof=proof, view=view, authorization_event_id=authorization, delivery_event_id=delivery
    )


def verify_admitted_view(admitted: AdmittedView) -> WzdxFeatureView:
    admitted = AdmittedView.model_validate(admitted)
    registry = GroupRegistry(Path(admitted.proof.registry_path))
    with _process_lock(registry.lock):
        record, component = _screen(registry, admitted.proof)
        events = {e.event_id: e for e in registry.events()}
        auth = events.get(admitted.authorization_event_id)
        delivery = events.get(admitted.delivery_event_id)
        if (
            auth is None
            or delivery is None
            or auth.kind != "PROJECTION"
            or delivery.kind != "PROJECTION"
        ):
            raise PermissionError("Missing projection audit events")
        a, d = (
            ProjectionEvent.model_validate(auth.data),
            ProjectionEvent.model_validate(delivery.data),
        )
        if (
            a.phase != "AUTHORIZED"
            or d.phase != "DELIVERED"
            or d.authorization_event_id != auth.event_id
            or a.proof_sha256 != digest(admitted.proof.model_dump(mode="json"))
            or a.record_sha256 != digest(record.model_dump(mode="json"))
            or a.membership_sha256 != component.membership_sha256
            or d.model_dump(exclude={"phase", "authorization_event_id", "view_sha256"})
            != a.model_dump(exclude={"phase", "authorization_event_id", "view_sha256"})
            or d.view_sha256 != digest(admitted.view.model_dump(mode="json"))
            or admitted.view.binding != admitted.proof.binding
            or admitted.view.transformation_sha256 != admitted.proof.transformation_sha256
            or hashlib.sha256(admitted.view.data).hexdigest() != admitted.view.derived_sha256
        ):
            raise PermissionError("Derived view or audit binding differs; no delivery")
    return admitted.view
