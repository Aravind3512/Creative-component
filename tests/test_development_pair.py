"""Bounded pair proof boundaries; synthetic custody never establishes real coverage."""

import hashlib
import sqlite3
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from saferev.group_registry import Component, VersionFields, VersionRecord
from saferev.mechanical_groups import MetadataNode, token
from saferev.research_contract import digest
from saferev.source_views.packet import PreparedDomainPacket
from saferev.source_views.pair import (
    ObservedVersion,
    _receipt,
    adjacent_versions,
    certify_development_pair,
)


def observation(i, content, hour):
    return ObservedVersion(
        record_id=str(i),
        feature_sha256=content * 64,
        parent_sha256="c" * 64,
        capture_id=str(i),
        finished=datetime(2026, 10, 14, tzinfo=UTC) + timedelta(hours=hour),
        receipt_sha256="d" * 64,
        database_sha256="e" * 64,
        endpoint="https://example.org/offline",
        stream="WZDX",
    )


def test_repeated_observations_collapse_without_requiring_complete_ancestry():
    values = [
        observation(0, "a", 0),
        observation(1, "a", 1),
        observation(2, "b", 2),
        observation(3, "b", 3),
    ]
    assert adjacent_versions(values[::-1], ["a" * 64, "b" * 64]) == ["a" * 64, "b" * 64]


@pytest.mark.parametrize(
    "values",
    [
        [observation(0, "a", 0), observation(1, "b", 0)],
        [observation(0, "a", 0), observation(1, "c", 1), observation(2, "b", 2)],
        [observation(0, "a", 0), observation(1, "b", 1), observation(2, "a", 2)],
    ],
)
def test_clock_ties_intermediate_versions_and_recurrence_are_not_promoted(values):
    with pytest.raises(ValueError):
        adjacent_versions(values, ["a" * 64, "b" * 64])


@pytest.fixture
def scenario(tmp_path, monkeypatch):
    import saferev.source_views.pair as pair

    prepared = PreparedDomainPacket.model_validate_json(
        Path("outputs/wzdx_domain_packet_v1/prepared_real.json").read_bytes()
    )
    registry = tmp_path / "events.jsonl"
    registry.write_text("synthetic current registry\n")
    nodes = []
    observations = {}
    for i, a in enumerate(prepared.admissions):
        a.proof.registry_path = str(registry)
        fields = VersionFields(
            family="WZDX",
            publisher=a.proof.binding.publisher,
            stream="wzdx-configured-stream-v1",
            source_spec="4.0",
            static_feed_version="NOT_APPLICABLE",
            source_identity=(
                a.proof.binding.source_organization,
                a.proof.binding.data_source_id,
                a.proof.binding.event_id,
                a.proof.binding.feature_sha256,
            ),
            raw_sha256=a.proof.binding.parent_sha256,
        )
        version = VersionRecord(
            record_id=a.proof.record_id,
            fields=fields,
            raw_path=a.proof.capture_store
            + "/raw/"
            + a.proof.binding.parent_sha256
            + "#/features/0",
            origin="REAL_PUBLIC_CAPTURE",
            exposure="STRUCTURAL",
            source_policy_ready=True,
            unresolved_membership=False,
        )
        nodes.append(MetadataNode(version=version, unknown_scope=False, scope_key="known-scope"))
        observations[a.proof.record_id] = ObservedVersion(
            record_id=a.proof.record_id,
            feature_sha256=a.proof.binding.feature_sha256,
            parent_sha256=a.proof.binding.parent_sha256,
            capture_id=a.proof.capture_id,
            finished=datetime(2026, 10, 14 + i, 6 if i == 0 else 13, tzinfo=UTC),
            receipt_sha256=a.proof.capture_receipt_sha256,
            database_sha256="e" * 64,
            endpoint="https://example.org/offline",
            stream=fields.stream,
        )
    index = tmp_path / "index.jsonl"
    index.write_text("".join(n.model_dump_json() + "\n" for n in nodes))
    for a in prepared.admissions:
        a.proof.index_path = str(index)
        a.proof.index_sha256 = hashlib.sha256(index.read_bytes()).hexdigest()
    groups = [
        Component(
            record_ids=[n.version.record_id for n in nodes],
            membership_sha256="f" * 64,
            membership_encoding="PARTIAL_METADATA_RECORDS",
            status="development",
        )
    ]

    class Registry:
        def __init__(self, path):
            self.path = path
            self.lock = path.with_suffix(".lock")

        def _state(self):
            return {n.version.record_id: n.version for n in nodes}, [], [], set()

        def components(self):
            return groups

        def events(self):
            return []

    # Explicit synthetic custody/receipt callbacks isolate pair-policy integration.
    monkeypatch.setattr(pair, "verify_prepared_packet", lambda p: p.draft)
    monkeypatch.setattr(pair, "GroupRegistry", Registry)
    monkeypatch.setattr(pair, "_receipt", lambda n, pins: observations[n.version.record_id])
    return prepared, nodes, groups, index


def test_bound_source_policy_pair_is_assessment_only_and_no_quota(scenario):
    prepared, _, _, _ = scenario
    proof = certify_development_pair(prepared)
    assert proof.eligible_for_bounded_development_assessment
    assert not proof.model_dispatch_authorized and not proof.execution_authorized
    assert not proof.authenticated_lineage and proof.older_ancestry == "UNKNOWN"
    assert proof.original_benchmark_quota_credit == 0
    assert proof.prepared_sha256 == digest(prepared.model_dump(mode="json"))


@pytest.mark.parametrize("change", ["reserved", "index", "scope", "custody"])
def test_current_group_index_scope_or_custody_changes_fail_closed(scenario, monkeypatch, change):
    import saferev.source_views.pair as pair

    prepared, nodes, groups, index = scenario
    if change == "reserved":
        groups[0].status = "reserved"
    elif change == "index":
        index.write_text(index.read_text() + "\n")
    elif change == "scope":
        nodes[0].unknown_scope = True
        index.write_text("".join(n.model_dump_json() + "\n" for n in nodes))
        sha = hashlib.sha256(index.read_bytes()).hexdigest()
        for a in prepared.admissions:
            a.proof.index_sha256 = sha
    else:

        def revoked(p):
            raise PermissionError("source custody revoked")

        monkeypatch.setattr(pair, "verify_prepared_packet", revoked)
    with pytest.raises((ValueError, PermissionError)):
        certify_development_pair(prepared)


def test_receipt_pin_and_native_record_identity_without_parent_body(tmp_path):
    store = tmp_path / "capture"
    store.mkdir()
    config = store / "config.json"
    config.write_text("{}")
    config_sha = hashlib.sha256(config.read_bytes()).hexdigest()
    sha = "a" * 64
    raw_path = str(store / "raw" / sha)  # Intentionally nonexistent: no parent body may be opened.
    row = dict(
        id="capture",
        stream="WZDX",
        family="WZDX",
        endpoint="https://example.org/offline",
        params="{}",
        started="2026-10-14T00:00:00Z",
        finished="2026-10-14T00:01:00Z",
        status="CAPTURED",
        http_status=200,
        received=20,
        charged=20,
        raw_path=raw_path,
        sha256=sha,
        error=None,
        config_sha256=config_sha,
        response_headers="{}",
        truncated=0,
        completeness="UNKNOWN",
        decoding="NOT_DECODED",
        exposure="STRUCTURAL_RAW_INTAKE",
    )
    database = store / "captures.sqlite"
    with sqlite3.connect(database) as db:
        db.execute(
            "CREATE TABLE attempts ("
            + ",".join(k + (" INTEGER" if isinstance(v, int) else " TEXT") for k, v in row.items())
            + ")"
        )
        db.execute(
            "INSERT INTO attempts VALUES (" + ",".join("?" for _ in row) + ")", tuple(row.values())
        )
    node = MetadataNode(
        version=VersionRecord(
            record_id=token("fresh-capture-record", config_sha, "capture", "/features/0"),
            fields=VersionFields(
                family="WZDX",
                publisher="publisher",
                stream="WZDX",
                source_spec="4.0",
                static_feed_version="NOT_APPLICABLE",
                source_identity=("organization", "source", "event", "b" * 64),
                raw_sha256=sha,
            ),
            raw_path=raw_path + "#/features/0",
            origin="REAL_PUBLIC_CAPTURE",
            exposure="STRUCTURAL",
            source_policy_ready=True,
            unresolved_membership=False,
        )
    )
    pins = {
        str(database): {hashlib.sha256(database.read_bytes()).hexdigest()},
        str(config): {config_sha},
    }
    assert _receipt(node, pins).capture_id == "capture" and not Path(raw_path).exists()
    with sqlite3.connect(database) as db:
        db.execute("UPDATE attempts SET finished='2026-10-15T00:01:00Z'")
    with pytest.raises(ValueError, match="closed-cohort pin"):
        _receipt(node, pins)


def test_pinned_subset_is_not_a_complete_registry_index(scenario):
    prepared, nodes, _, index = scenario
    index.write_text(nodes[0].model_dump_json() + "\n")
    for a in prepared.admissions:
        a.proof.index_sha256 = hashlib.sha256(index.read_bytes()).hexdigest()
    with pytest.raises(ValueError, match="exactly cover"):
        certify_development_pair(prepared)


def test_registry_change_between_custody_and_pair_gate_is_rejected(scenario, monkeypatch):
    import saferev.source_views.pair as pair

    prepared, _, _, _ = scenario

    def race(p):
        Path(p.admissions[0].proof.registry_path).write_text("synthetic concurrent change\n")
        return p.draft

    monkeypatch.setattr(pair, "verify_prepared_packet", race)
    with pytest.raises(ValueError, match="between custody"):
        certify_development_pair(prepared)
