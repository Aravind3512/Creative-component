"""Closed-cohort transaction integration; every store/assignment is synthetic."""

import hashlib
import json
from datetime import timedelta
from pathlib import Path

import pytest
from test_fresh_intake import NOW, cohort
from test_source_acceptance import road_fixture

from saferev.group_registry import GroupRegistry
from saferev.mechanical_groups import _cap_node
from saferev.membership import DEPENDENCIES, ingest_closed_cohort
from saferev.metadata_index import load_registered_index


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def setup(tmp_path, old=None):
    # Exposed bytes exercise the synthetic positive branch only. A production
    # complete exposure index would detect these as development, never fresh quota.
    store, _, config_sha, registry = cohort(tmp_path, "WZDX", json.dumps(road_fixture()).encode())
    index = tmp_path / "old_index.jsonl"
    if old:
        registry.ingest([old.version], [], actor="test", role="fixture", session="temp")
        index.write_text(old.model_dump_json() + "\n")
    else:
        index.write_bytes(b"")
    import sqlite3

    with sqlite3.connect(store / "captures.sqlite") as db:
        attempts = [r[0] for r in db.execute("SELECT id FROM attempts ORDER BY id")]
    card = {
        "version": "closed-cohort-membership-v1",
        "capture_store": str(store),
        "config_sha256": config_sha,
        "captures_db_sha256": sha(store / "captures.sqlite"),
        "all_attempt_ids": attempts,
        "registry_index": {"path": str(index), "sha256": sha(index)},
        "dependency_hashes": {p: sha(Path(p)) for p in DEPENDENCIES},
        "gtfs_identity_rule": "dataset_id,zip_sha256,entity_id,content_sha256",
    }
    path = tmp_path / "card.json"
    path.write_text(json.dumps(card))
    return path, card, registry


def run(f, folder, clock=lambda: NOW + timedelta(hours=2)):
    return ingest_closed_cohort(
        f[0],
        expected_card_sha256=sha(f[0]),
        registry=f[2],
        run_folder=folder,
        actor="test",
        session="fixture",
        clock=clock,
    )


def test_full_cohort_assignment_and_next_index_are_consistent(tmp_path):
    f = setup(tmp_path)
    result = run(f, tmp_path / "run")
    assert result["new_assignment_keys"] == 1
    assert result["all_attempts"] == 4 and result["eligible_real_pairs"] == 0
    pin = result["next_metadata_index"]
    nodes = load_registered_index(
        Path(pin["path"]),
        expected_sha256=pin["sha256"],
        registry=f[2],
        actor="test",
        session="after",
    )
    assert sum(n.version.source_policy_ready for n in nodes) == 1
    assert (tmp_path / "run/pending.json").exists() and (tmp_path / "run/result.json").exists()
    assert len(list((tmp_path / "run").glob("policy_*.json"))) == 4


def test_later_cohort_does_not_duplicate_unchanged_old_link_events(tmp_path):
    from saferev.mechanical_groups import screen_links

    f = setup(tmp_path)
    old = [
        _cap_node(b"<invalid/>", Path(name), "", "NWS")
        for name in ("authored-old-a.xml", "authored-old-b.xml")
    ]
    edges = screen_links(old)
    assert len(edges) == 1
    f[2].ingest([n.version for n in old], edges, actor="test", role="fixture", session="old")
    index = Path(f[1]["registry_index"]["path"])
    index.write_text("".join(n.model_dump_json() + "\n" for n in old))
    f[1]["registry_index"]["sha256"] = sha(index)
    f[0].write_text(json.dumps(f[1]))
    result = run(f, tmp_path / "run")
    retained = [
        e for e in f[2].events() if e.kind == "LINK" and e.data["evidence"] == edges[0].evidence
    ]
    assert len(retained) == 1
    assert result["new_assignment_keys"] == 1
    assert all(
        c.status == "development"
        for c in f[2].components()
        if any(n.version.record_id in c.record_ids for n in old)
    )


def test_omitted_attempts_fail_and_keep_pending_failure_evidence(tmp_path):
    f = setup(tmp_path)
    f[1]["all_attempt_ids"] = f[1]["all_attempt_ids"][:-1]
    f[0].write_text(json.dumps(f[1]))
    with pytest.raises(ValueError, match="every stored attempt"):
        run(f, tmp_path / "run")
    assert (tmp_path / "run/pending.json").exists() and (tmp_path / "run/failure.json").exists()
    assert not any(e.kind == "ASSIGNMENT" for e in f[2].events())


def test_active_window_cannot_be_declared_closed(tmp_path):
    f = setup(tmp_path)
    with pytest.raises(ValueError, match="has not ended"):
        run(f, tmp_path / "run", clock=lambda: NOW)
    assert not any(e.kind == "VERSION" for e in f[2].events())


def test_dependency_pin_drift_and_existing_run_never_overwrite(tmp_path):
    f = setup(tmp_path)
    f[1]["dependency_hashes"][DEPENDENCIES[0]] = "0" * 64
    f[0].write_text(json.dumps(f[1]))
    with pytest.raises(ValueError, match="dependency changed"):
        run(f, tmp_path / "run")
    before = (tmp_path / "run/failure.json").read_bytes()
    with pytest.raises(FileExistsError):
        run(f, tmp_path / "run")
    assert (tmp_path / "run/failure.json").read_bytes() == before


def test_guarded_registry_commit_refuses_stale_snapshot(tmp_path):
    r = GroupRegistry(tmp_path / "events.jsonl")
    old_head = hashlib.sha256(b"").hexdigest()
    from pathlib import Path

    n = _cap_node(b"<invalid/>", Path("fixture.xml"), "", "NWS")
    r.ingest([n.version], [], actor="test", role="fixture", session="one")
    saved = r.path.read_bytes()
    with pytest.raises(ValueError, match="stale commit"):
        r.ingest(
            [], [], actor="test", role="fixture", session="two", expected_registry_sha256=old_head
        )
    assert r.path.read_bytes() == saved


def test_known_exposed_content_never_gets_fresh_assignment(tmp_path):
    from pathlib import Path

    from saferev.mechanical_groups import MetadataNode, _legacy_record, token
    from saferev.wzdx_policy import WzdxContext, WzdxSource, decode_wzdx

    body = json.dumps(road_fixture()).encode()
    digest = hashlib.sha256(body).hexdigest()
    source = WzdxSource(
        data=body,
        context=WzdxContext(
            publisher="Iowa DOT",
            stream_id="legacy",
            endpoint="https://example.org",
            raw_path="exposed.json",
            raw_sha256=digest,
        ),
    )
    feature = decode_wzdx(source).features[0]
    old = MetadataNode(
        version=_legacy_record(
            Path("exposed.json"),
            "/features/0",
            "WZDX",
            digest,
            (feature.event_id, feature.content_sha256),
            "4.0",
        ),
        copy_keys=[token("WZDX_CANONICAL_FEATURE", feature.content_sha256)],
    )
    f = setup(tmp_path, old=old)
    result = run(f, tmp_path / "run")
    assert result["new_assignment_keys"] == 0
    assert "reserved" not in result["component_statuses"]


def test_tied_clock_different_content_never_assigns(tmp_path):
    import sqlite3

    import httpx

    from saferev.capture_worker import CaptureConfig, CaptureWorker

    f = setup(tmp_path)
    store = Path(f[1]["capture_store"])
    body = road_fixture()
    body["features"][0]["properties"]["core_details"]["description"] = "different synthetic fixture"
    worker = CaptureWorker(
        CaptureConfig.model_validate_json((store / "config.json").read_bytes()), store
    )
    with httpx.Client(
        transport=httpx.MockTransport(
            lambda req: httpx.Response(200, content=json.dumps(body).encode())
        )
    ) as client:
        worker.cycle(client, clock=lambda: NOW + timedelta(minutes=15))
    with sqlite3.connect(store / "captures.sqlite") as db:
        f[1]["all_attempt_ids"] = [r[0] for r in db.execute("SELECT id FROM attempts ORDER BY id")]
    f[1]["captures_db_sha256"] = sha(store / "captures.sqlite")
    f[0].write_text(json.dumps(f[1]))
    result = run(f, tmp_path / "run")
    assert result["new_assignment_keys"] == 0 and result["all_attempts"] == 8
    screening = json.loads((tmp_path / "run/screening.json").read_text())
    assert any(e["blocks_reservation"] for e in screening["links"])


@pytest.mark.parametrize("interleaving", ["after_screening", "after_audit"])
def test_concurrent_exposed_copy_rejects_membership_without_assignment(
    tmp_path, monkeypatch, interleaving
):
    import saferev.membership as membership
    from saferev.group_registry import VersionRecord

    f = setup(tmp_path)
    registry = f[2]
    original_screen = membership.screen_registered_intake
    original_access = registry.record_access
    targets = []

    def insert_exposed_copy():
        value = targets[0].version.model_dump()
        value.update(
            record_id="concurrent-exposed-copy",
            raw_path=str(tmp_path / "exposed-copy.json"),
            origin="EXPOSED_LEGACY",
            exposure="SEMANTIC",
        )
        registry.ingest(
            [VersionRecord.model_validate(value)],
            [],
            actor="second-writer",
            role="fixture",
            session="interleaved",
        )

    def screened(old, incoming, *, registry):
        links = original_screen(old, incoming, registry=registry)
        targets.append(next(n for n in incoming if n.version.source_policy_ready))
        if interleaving == "after_screening":
            insert_exposed_copy()
        return links

    def audited(access, **kwargs):
        head = original_access(access, **kwargs)
        if interleaving == "after_audit" and access.purpose.startswith("Recomputed"):
            insert_exposed_copy()
        return head

    monkeypatch.setattr(membership, "screen_registered_intake", screened)
    monkeypatch.setattr(registry, "record_access", audited)
    folder = tmp_path / "run"
    with pytest.raises(ValueError, match="stale"):
        run(f, folder)
    versions, _, assignments, _ = registry._state()
    assert set(versions) == {"concurrent-exposed-copy"}
    assert not assignments
    assert (folder / "failure.json").exists() and (folder / "pending.json").exists()
    assert not (folder / "result.json").exists()
    assert not (folder / "metadata_index.jsonl").exists()


def test_membership_receipt_stays_bound_to_commit_when_another_writer_follows(
    tmp_path, monkeypatch
):
    f = setup(tmp_path)
    registry = f[2]
    original = registry.ingest_with_receipt
    committed = []

    def followed_by_writer(*args, **kwargs):
        receipt = original(*args, **kwargs)
        committed.append((receipt, registry.path.read_bytes()))
        late = _cap_node(b"<invalid/>", tmp_path / "late.xml", "", "NWS")
        original([late.version], [], actor="other", role="fixture", session="after")
        return receipt

    monkeypatch.setattr(registry, "ingest_with_receipt", followed_by_writer)
    result = run(f, tmp_path / "run")
    receipt, snapshot = committed[0]
    assert result["registry_sha256"] == hashlib.sha256(snapshot).hexdigest()
    assert result["registry_sha256"] != sha(registry.path)
    assert result["new_assignment_keys"] == receipt.assignment_count == 1
    pin = result["next_metadata_index"]
    indexed = [json.loads(line) for line in Path(pin["path"]).read_text().splitlines()]
    assert {n["version"]["record_id"] for n in indexed} == {
        record_id for component in receipt.components for record_id in component.record_ids
    }
    # A later write makes this historical snapshot stale, rather than changing
    # its receipt's identity or silently pretending the new index covers it.
    with pytest.raises(ValueError, match="exactly cover"):
        load_registered_index(
            Path(pin["path"]),
            expected_sha256=pin["sha256"],
            registry=registry,
            actor="test",
            session="after",
        )
