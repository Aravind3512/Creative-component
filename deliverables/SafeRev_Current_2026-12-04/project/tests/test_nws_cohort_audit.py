"""Post-import verification uses authored captures and temporary ledgers only."""

import json

import pytest
from test_nws_body import sha
from test_nws_cohort import ingest, setup

import saferev.nws_cohort_audit as audit
from saferev.group_registry import Access


def completed(tmp_path):
    f, card, run = setup(tmp_path, reference=True)
    ingest(f, card, run)
    return f, card, run


def verify(f, card, run, **kwargs):
    return audit.audit_nws_import(
        run,
        card_path=card,
        expected_card_sha256=sha(card),
        expected_result_sha256=kwargs.get("result_pin", sha(run / "result.json")),
        registry=f[3],
        actor="test",
        session="audit",
    )


def test_completed_import_and_repeated_structural_audits(tmp_path):
    f, card, run = completed(tmp_path)
    versions = f[3]._state()[0]
    before = {str(p): sha(p) for p in run.rglob("*") if p.is_file()}
    result = verify(f, card, run)
    assert result.attempts == 2 and result.imported_records == 2
    assert result.current_index_records == len(versions) and result.eligible_real_pairs == 0
    assert verify(f, card, run).registry_snapshot_sha256 == result.registry_snapshot_sha256
    assert f[3]._state()[0] == versions
    assert before == {str(p): sha(p) for p in run.rglob("*") if p.is_file()}


@pytest.mark.parametrize("target", ["raw", "attempt", "index", "result"])
def test_changed_or_missing_proofs_never_get_success(tmp_path, target):
    f, card, run = completed(tmp_path)
    result_pin = sha(run / "result.json")
    if target == "raw":
        next((f[0] / "raw").iterdir()).write_bytes(b"changed")
    elif target == "attempt":
        (run / "attempt_000.json").unlink()
    elif target == "index":
        (run / "metadata_index.jsonl").unlink()
    else:
        saved = json.loads((run / "result.json").read_text())
        saved["incoming_records"] = 0
        (run / "result.json").write_text(json.dumps(saved))
    with pytest.raises((ValueError, FileNotFoundError)):
        verify(f, card, run, result_pin=result_pin)


def test_later_version_event_cannot_reuse_old_snapshot_completion(tmp_path):
    f, card, run = completed(tmp_path)
    old = next(iter(f[3]._state()[0].values()))
    f[3].ingest(
        [old.model_copy(update={"record_id": old.record_id + ":later"})],
        [],
        actor="other",
        role="fixture",
        session="other",
    )
    with pytest.raises(ValueError, match="Later nonstructural or membership"):
        verify(f, card, run)


def test_saved_counter_with_new_file_pin_cannot_override_committed_events(tmp_path):
    f, card, run = completed(tmp_path)
    path = run / "result.json"
    saved = json.loads(path.read_text())
    saved["incoming_records"] = 0
    path.write_text(json.dumps(saved))
    with pytest.raises(ValueError, match="counters disagree"):
        verify(f, card, run)


def test_writer_during_proof_hashing_invalidates_audit(tmp_path, monkeypatch):
    f, card, run = completed(tmp_path)
    original = audit._digest
    changed = False

    def interleave(path):
        nonlocal changed
        value = original(path)
        if not changed:
            changed = True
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
        return value

    monkeypatch.setattr(audit, "_digest", interleave)
    with pytest.raises(ValueError, match="Registry changed"):
        verify(f, card, run)
