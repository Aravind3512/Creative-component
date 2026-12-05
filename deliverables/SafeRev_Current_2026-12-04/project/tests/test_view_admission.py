"""Authored capture/registry tests. Synthetic receipt metadata never earns real quota."""

import copy
import hashlib
import json
import sqlite3
from datetime import UTC, datetime, timedelta
from pathlib import Path

import httpx
import pytest
from test_wzdx_policy import envelope

from saferev.capture_worker import CaptureConfig, CaptureWorker, FeedConfig
from saferev.group_registry import (
    GroupRegistry,
    VersionFields,
    VersionRecord,
    component_bytes,
    encode_version,
    split_for_key,
)
from saferev.mechanical_groups import MetadataNode
from saferev.research_admission import admitted_documents
from saferev.research_contract import DevelopmentProof, digest
from saferev.source_views.admission import (
    ViewProof,
    admission_sha256,
    admit_wzdx_view,
    verify_admitted_view,
)
from saferev.source_views.wzdx import WzdxViewBinding, feature_sha256, transformation_sha256


def setup(tmp_path):
    e = envelope()
    other = copy.deepcopy(e["features"][0])
    other["id"] = "protected"
    other["properties"]["core_details"]["description"] = "PROTECTED_SIBLING_CONTENT"
    e["features"].append(other)
    store = tmp_path / "capture"
    registry = GroupRegistry(tmp_path / "registry" / "events.jsonl")
    for i in range(100):
        e["features"][0]["id"] = f"event-{i}"
        body = json.dumps(e).encode()
        sha = hashlib.sha256(body).hexdigest()
        records = []
        for index, feature in enumerate(e["features"]):
            fields = VersionFields(
                family="WZDX",
                publisher="fixture publisher",
                stream="WZDX",
                source_spec="4.0",
                static_feed_version="NOT_APPLICABLE",
                source_identity=(
                    "fixture organization",
                    "source",
                    feature["id"],
                    feature_sha256(feature),
                ),
                raw_sha256=sha,
            )
            records.append(
                VersionRecord(
                    record_id=f"record-{index}",
                    fields=fields,
                    raw_path=str(store / "raw" / sha) + f"#/features/{index}",
                    origin="REAL_PUBLIC_CAPTURE",
                    exposure="STRUCTURAL",
                    source_policy_ready=True,
                    unresolved_membership=False,
                )
            )
        if [
            split_for_key(hashlib.sha256(component_bytes([encode_version(r.fields)])).hexdigest())
            for r in records
        ] == ["development", "reserved"]:
            break
    else:
        pytest.fail("synthetic parity fixture unavailable")
    now = datetime(2026, 10, 13, 4, tzinfo=UTC)
    config = CaptureConfig(
        cohort_id="AUTHORED-view-admission",
        starts_at=now - timedelta(hours=1),
        ends_at=now + timedelta(hours=1),
        live_enabled=True,
        feeds=[
            FeedConfig(
                family=f,
                publisher="fixture publisher",
                stream_id=f,
                endpoint=f"https://example.org/{f}",
                raw_format="json",
                spec_context="4.0",
            )
            for f in ("NWS", "IPAWS", "GTFS_RT", "WZDX")
        ],
    )
    worker = CaptureWorker(config, store)
    with httpx.Client(
        transport=httpx.MockTransport(lambda r: httpx.Response(200, content=body))
    ) as client:
        captures = worker.cycle(client, clock=lambda: now)
    registry.ingest(records, [], actor="test", role="SYNTHETIC_ONLY", session="authored-fixture")
    index = tmp_path / "index.jsonl"
    index.write_text("".join(MetadataNode(version=r).model_dump_json() + "\n" for r in records))
    with sqlite3.connect(store / "captures.sqlite") as db:
        db.row_factory = sqlite3.Row
        receipt = dict(
            db.execute(
                "SELECT * FROM attempts WHERE id=?", (str(captures[3]["attempt"]),)
            ).fetchone()
        )
    proof = ViewProof(
        registry_path=str(registry.path),
        registry_sha256=hashlib.sha256(registry.path.read_bytes()).hexdigest(),
        index_path=str(index),
        index_sha256=hashlib.sha256(index.read_bytes()).hexdigest(),
        record_id=records[0].record_id,
        capture_store=str(store),
        capture_id=str(captures[3]["attempt"]),
        capture_receipt_sha256=digest(receipt),
        config_sha256=hashlib.sha256((store / "config.json").read_bytes()).hexdigest(),
        binding=WzdxViewBinding(
            parent_sha256=sha,
            feature_index=0,
            feature_sha256=feature_sha256(e["features"][0]),
            event_id=e["features"][0]["id"],
            data_source_id="source",
            publisher="fixture publisher",
            source_organization="fixture organization",
        ),
        transformation_sha256=transformation_sha256(),
        admission_sha256=admission_sha256(),
    )
    return registry, proof, records, e


def test_audited_selected_view_does_not_deliver_parent_or_expose_reserved_sibling(tmp_path):
    registry, proof, records, e = setup(tmp_path)
    admitted = admit_wzdx_view(proof)
    assert verify_admitted_view(admitted) == admitted.view
    assert b"PROTECTED_SIBLING_CONTENT" not in admitted.view.data
    assert json.loads(admitted.view.data)["features"] == [e["features"][0]]
    assert admitted.execution_authorized is False
    events = [v for v in registry.events() if v.kind == "PROJECTION"]
    assert [v.data["phase"] for v in events] == ["AUTHORIZED", "DELIVERED"]
    assert events[1].data["authorization_event_id"] == events[0].event_id
    assert registry._state()[3] == {records[0].record_id}
    assert {c.record_ids[0]: c.status for c in registry.components()} == {
        "record-0": "development",
        "record-1": "reserved",
    }
    assert (registry.path.parent / "REGISTRY_SNAPSHOT.json").exists()
    # Original admission still denies shared parent, even after valid derived delivery.
    with pytest.raises(PermissionError, match="Semantic access blocked"):
        admitted_documents(
            DevelopmentProof(
                registry_path=str(registry.path),
                index_path=proof.index_path,
                index_sha256=proof.index_sha256,
                record_ids=[records[0].record_id],
            )
        )


@pytest.mark.parametrize("change", ["reserved", "locator", "hash", "code", "registry", "index"])
def test_invalid_selection_is_rejected_before_capture_body_open(tmp_path, monkeypatch, change):
    registry, proof, records, _ = setup(tmp_path)
    if change == "reserved":
        proof.record_id = records[1].record_id
    elif change == "locator":
        proof.binding.feature_index = 1
    elif change == "hash":
        proof.binding.feature_sha256 = "f" * 64
    elif change == "code":
        proof.transformation_sha256 = "f" * 64
    elif change == "registry":
        proof.registry_sha256 = "f" * 64
    else:
        proof.index_sha256 = "f" * 64
    monkeypatch.setattr(
        "saferev.source_views.admission.bind_capture",
        lambda *a, **k: pytest.fail("body read before screening"),
    )
    with pytest.raises((ValueError, PermissionError)):
        admit_wzdx_view(proof)
    assert not any(v.kind == "PROJECTION" for v in registry.events())


@pytest.mark.parametrize("change", ["receipt", "raw", "interruption"])
def test_failed_or_interrupted_projection_retains_terminal_audit(tmp_path, monkeypatch, change):
    registry, proof, records, _ = setup(tmp_path)
    if change == "receipt":
        with sqlite3.connect(Path(proof.capture_store) / "captures.sqlite") as db:
            db.execute("UPDATE attempts SET stream='wrong' WHERE id=?", (proof.capture_id,))
    elif change == "raw":
        Path(records[0].raw_path.partition("#")[0]).write_bytes(b"bad parent")
    else:

        def interrupt(*a, **k):
            raise KeyboardInterrupt("test interruption")

        monkeypatch.setattr("saferev.source_views.admission.bind_capture", interrupt)
    with pytest.raises((ValueError, KeyboardInterrupt)):
        admit_wzdx_view(proof)
    events = [e for e in registry.events() if e.kind == "PROJECTION"]
    assert [e.data["phase"] for e in events] == ["AUTHORIZED", "FAILED"]
    assert events[-1].data["failure_type"] in {"ValueError", "KeyboardInterrupt"}
    assert b"PROTECTED_SIBLING_CONTENT" not in registry.path.read_bytes()


def test_view_and_audit_tampering_and_later_membership_change_deny_delivery(tmp_path):
    registry, proof, records, _ = setup(tmp_path)
    admitted = admit_wzdx_view(proof)
    for key, value in [
        ("data", b"{}"),
        ("derived_sha256", "f" * 64),
        ("binding", proof.binding.model_copy(update={"event_id": "wrong"})),
    ]:
        with pytest.raises(PermissionError):
            verify_admitted_view(
                admitted.model_copy(update={"view": admitted.view.model_copy(update={key: value})})
            )
    with pytest.raises(PermissionError):
        verify_admitted_view(
            admitted.model_copy(update={"delivery_event_id": admitted.authorization_event_id})
        )
    from saferev.group_registry import LinkEvidence

    registry.ingest(
        [],
        [
            LinkEvidence(
                left=records[0].record_id,
                right=records[1].record_id,
                kind="POSSIBLE_MIRROR",
                evidence="authored later conflict",
                resolved=False,
            )
        ],
        actor="test",
        role="test",
        session="test",
    )
    with pytest.raises(PermissionError):
        verify_admitted_view(admitted)
