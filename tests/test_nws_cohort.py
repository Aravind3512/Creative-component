"""Closed cohort transaction tests use authored captures and isolated ledgers only."""

import fcntl
import json
from datetime import timedelta
from pathlib import Path

import pytest
from test_fresh_intake import NOW
from test_nws_attachment import fixture
from test_nws_body import sha

import saferev.nws_cohort as cohort
from saferev.group_registry import Access
from saferev.mechanical_groups import MetadataNode, screen_links


def setup(tmp_path, *, failed=False, reference=False):
    f = fixture(tmp_path, status=503 if failed else 200, reference=reference)
    result = json.loads((f[0] / "result.json").read_bytes())
    card = {
        "version": "closed-nws-conservative-import-v1",
        "store": str(f[0]),
        "body_card_sha256": f[2],
        "result_sha256": sha(f[0] / "result.json"),
        "registry_index": {"path": str(f[4]), "sha256": sha(f[4])},
        "all_attempt_ids": [r["id"] for r in result["attempts"]],
        "dependency_hashes": {p: sha(Path(p)) for p in cohort.DEPENDENCIES},
    }
    path = tmp_path / "cohort.json"
    path.write_text(json.dumps(card))
    return f, path, tmp_path / "run"


def ingest(f, path, run, *, clock=lambda: NOW + timedelta(hours=2)):
    return cohort.ingest_nws_cohort(
        path,
        expected_card_sha256=sha(path),
        registry=f[3],
        run_folder=run,
        actor="test",
        session="fixture",
        clock=clock,
    )


def test_whole_cohort_links_fresh_bodies_and_preserves_stubs(tmp_path):
    f, path, run = setup(tmp_path, reference=True)
    old = f[3]._state()[0]
    result = ingest(f, path, run)
    assert result["all_attempts"] == 2 and result["incoming_records"] == 2
    assert result["new_assignment_keys"] == 0 and result["eligible_real_pairs"] == 0
    versions, links, assignments, _ = f[3]._state()
    assert all(versions[k] == v for k, v in old.items()) and not assignments
    fresh = set(versions) - set(old)
    assert any({e.left, e.right} == fresh and e.kind == "EXACT_COPY" for e in links)
    assert all(not versions[k].source_policy_ready for k in fresh)
    nodes = [
        MetadataNode.model_validate_json(line)
        for line in (run / "metadata_index.jsonl").read_bytes().splitlines()
    ]
    assert {n.version.record_id: n.version for n in nodes} == versions
    assert sha(f[3].path) == result["registry_sha256"]
    assert len(list(run.glob("attempt_*.json"))) == 2


def test_failed_attempt_retained_without_manufacturing_version(tmp_path):
    f, path, run = setup(tmp_path, failed=True)
    before = f[3]._state()[0]
    result = ingest(f, path, run)
    assert result["incoming_records"] == 0 and f[3]._state()[0] == before
    report = json.loads((run / "attempt_000.json").read_text())
    assert report["node"] is None and "FAILED_CAPTURE_RETAINED" in report["issues"]


def test_existing_identical_link_facts_are_not_appended_again(tmp_path):
    f, path, run = setup(tmp_path)
    nodes = [MetadataNode.model_validate_json(line) for line in f[4].read_bytes().splitlines()]
    for node in nodes:
        node.copy_keys.append("authored-old-shared-copy")
    edges = screen_links(nodes)
    assert len(edges) == 1
    f[3].ingest([], edges, actor="test", role="fixture", session="fixture")
    f[4].write_text("".join(n.model_dump_json() + "\n" for n in nodes))
    card = json.loads(path.read_text())
    card["registry_index"]["sha256"] = sha(f[4])
    path.write_text(json.dumps(card))
    ingest(f, path, run)
    retained = [
        e
        for e in f[3].events()
        if e.kind == "LINK" and e.data["evidence"] == "authored-old-shared-copy"
    ]
    assert len(retained) == 1


@pytest.mark.parametrize("change", ["missing_attempt", "dependency", "active_window"])
def test_precommit_gate_retains_failure_without_version_mutation(tmp_path, change):
    f, path, run = setup(tmp_path, reference=True)
    before = f[3]._state()[0]
    card = json.loads(path.read_text())
    if change == "missing_attempt":
        card["all_attempt_ids"] = card["all_attempt_ids"][:1]
    if change == "dependency":
        card["dependency_hashes"]["src/saferev/nws_cohort.py"] = "a" * 64
    path.write_text(json.dumps(card))
    with pytest.raises(ValueError):
        ingest(
            f,
            path,
            run,
            clock=(lambda: NOW) if change == "active_window" else lambda: NOW + timedelta(hours=2),
        )
    assert f[3]._state()[0] == before and (run / "failure.json").exists()
    assert not (run / "result.json").exists()


def test_active_capture_lock_blocks_import(tmp_path):
    f, path, run = setup(tmp_path)
    with (f[0] / "capture.lock").open("rb") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        with pytest.raises(BlockingIOError):
            ingest(f, path, run)
    assert (run / "failure.json").exists()


def test_concurrent_writer_before_audit_prevents_commit(tmp_path, monkeypatch):
    f, path, run = setup(tmp_path)
    before = f[3]._state()[0]
    original = cohort.screen_registered_intake

    def interleave(*args, **kwargs):
        edges = original(*args, **kwargs)
        f[3].record_access(
            Access(
                record_ids=[],
                material_paths_hashes={"synthetic": "a" * 64},
                kind="STRUCTURAL",
                purpose="concurrent writer",
                allowed_split="structural",
                decision="ALLOWED",
            ),
            actor="other",
            role="fixture",
            session="other",
        )
        return edges

    monkeypatch.setattr(cohort, "screen_registered_intake", interleave)
    with pytest.raises(ValueError, match="Registry changed"):
        ingest(f, path, run)
    assert f[3]._state()[0] == before and (run / "failure.json").exists()


def test_duplicate_job_folder_cannot_reimport(tmp_path):
    f, path, run = setup(tmp_path)
    ingest(f, path, run)
    before = f[3].path.read_bytes()
    with pytest.raises(FileExistsError):
        ingest(f, path, run)
    assert f[3].path.read_bytes() == before


@pytest.mark.parametrize("change", ["writer", "proof"])
def test_change_after_final_audit_cannot_import_versions(tmp_path, monkeypatch, change):
    f, path, run = setup(tmp_path)
    before = f[3]._state()[0]
    original = f[3].record_access

    def interleave(access, **kwargs):
        head = original(access, **kwargs)
        if kwargs.get("expected_registry_sha256") is not None:
            if change == "writer":
                original(
                    Access(
                        record_ids=[],
                        material_paths_hashes={"synthetic": "a" * 64},
                        kind="STRUCTURAL",
                        purpose="late concurrent writer",
                        allowed_split="structural",
                        decision="ALLOWED",
                    ),
                    actor="other",
                    role="fixture",
                    session="other",
                )
            else:
                (run / "screening.json").write_text("changed after audit")
        return head

    monkeypatch.setattr(f[3], "record_access", interleave)
    with pytest.raises(ValueError, match="Registry changed|proof changed"):
        ingest(f, path, run)
    assert f[3]._state()[0] == before and (run / "failure.json").exists()
