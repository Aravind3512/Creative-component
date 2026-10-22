"""Historical actual failure inspection; copied ledgers are never inference evidence."""

import hashlib
import json
import shutil
import sqlite3
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from saferev.model_runtime import context_input
from saferev.model_runtime.failure_inspection import load_q2_failure
from saferev.research_contract import canonical, digest

ROOT = Path(__file__).parents[1]
ARTIFACTS = ROOT / "outputs/week_one_context_q2"
DATABASE = ROOT / "outputs/week_one_qualification_v1/research.sqlite"


@pytest.fixture
def saved(tmp_path):
    database = tmp_path / "research.sqlite"
    shutil.copyfile(DATABASE, database)
    folder = tmp_path / "outputs/week_one_context_q2"
    folder.mkdir(parents=True)
    for name in ("manifest.json", "case_1_result.json", "backend_shutdown.json",
                 "case_1_annotation.raw"):
        shutil.copyfile(ARTIFACTS / name, folder / name)
    return database, folder


def change(database, statement, args=()):
    with sqlite3.connect(database) as db:
        db.execute(statement, args)


def test_actual_failure_is_read_only_metadata_with_no_dispatch(saved, monkeypatch):
    database, folder = saved
    before = database.read_bytes()
    paths_before = sorted(p.name for p in database.parent.iterdir())
    with sqlite3.connect(database.as_uri() + "?mode=ro", uri=True) as db:
        expected_counts = dict(db.execute("SELECT phase,count(*) FROM week_attempt GROUP BY phase"))

    def forbidden(*args, **kwargs):
        raise AssertionError("Inspection cannot dispatch, renew admission or create a ledger")

    from saferev.model_runtime.context_probe import ContextLedger
    monkeypatch.setattr(context_input, "dispatch", forbidden)
    monkeypatch.setattr(ContextLedger, "__init__", forbidden)
    monkeypatch.setattr("saferev.source_views.pair.certify_development_pair", forbidden)
    value = load_q2_failure(database, folder)
    assert value.qualification_attempts == expected_counts["qualification"] >= 13
    assert value.study_attempts == expected_counts.get("study", 0)
    assert value.raw_response_bytes == 0
    assert value.prompt_tokens + value.output_cap < value.context_tokens
    assert 180 <= value.elapsed_seconds < 181
    assert "ReadTimeout" not in str(value)  # Arbitrary error text is not returned to UI.
    assert database.read_bytes() == before
    assert sorted(p.name for p in database.parent.iterdir()) == paths_before


@pytest.mark.parametrize("name", ["manifest.json", "case_1_result.json", "backend_shutdown.json"])
def test_external_evidence_tampering_fails(saved, name):
    database, folder = saved
    with (folder / name).open("ab") as handle:
        handle.write(b" ")
    with pytest.raises(ValueError, match="differ"):
        load_q2_failure(database, folder)


@pytest.mark.parametrize("statement", [
    "DELETE FROM week_context_resolution",
    "UPDATE week_attempt SET server_complete=0 WHERE rowid=13",
    "UPDATE week_context_case SET status='PASSED'",
    "INSERT INTO week_context_case VALUES(1,'RUNNING',NULL,'now',NULL)",
    "UPDATE week_attempt SET phase='study' WHERE rowid=13",
    "UPDATE week_attempt SET result='{}' WHERE rowid=13",
    "INSERT INTO week_context_raw SELECT id,0,x'61' FROM week_attempt WHERE rowid=13",
    "UPDATE week_context_q2 SET manifest='{}'",
])
def test_ledger_tampering_cannot_promote_failure(saved, statement):
    database, folder = saved
    change(database, statement)
    with pytest.raises(ValueError):
        load_q2_failure(database, folder)


def test_prompt_and_matching_forged_proof_still_fail(saved):
    database, folder = saved
    with sqlite3.connect(database) as db:
        row = db.execute("SELECT request FROM week_attempt WHERE rowid=13").fetchone()
        value = json.loads(row[0])
    value["request"]["request"]["prompt"] = "substituted evidence"
    value["request"]["proof"]["prompt_sha256"] = digest("substituted evidence")
    change(
        database, "UPDATE week_attempt SET request=? WHERE rowid=13", (canonical(value).decode(),)
    )
    with pytest.raises(ValueError, match="input or context"):
        load_q2_failure(database, folder)


def test_extra_owned_attempt_cannot_hide_under_a_different_case_hash(saved):
    database, folder = saved
    change(database,
           "INSERT INTO week_attempt SELECT 'hidden','qualification','unrelated',method,"
           "stage,request,started_at,server_complete,finished_at,result "
           "FROM week_attempt WHERE rowid=13")
    with pytest.raises(ValueError, match="only its first annotation"):
        load_q2_failure(database, folder)


def test_missing_database_is_never_created(saved):
    _, folder = saved
    missing = folder / "missing.sqlite"
    with pytest.raises(ValueError):
        load_q2_failure(missing, folder)
    assert not missing.exists()


def test_pipeline_panel_is_lazy_and_clears_failed_reload(tmp_path, monkeypatch):
    import saferev.ui.qualification_history as panel

    monkeypatch.setenv("SAFEREV_RESEARCH_DIR", str(tmp_path))
    app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=15).run()
    assert not app.exception
    assert not list(tmp_path.iterdir())
    assert not any("Q2 FAILED_STOPPED" in item.value for item in app.error)
    app.button(key="inspect_q2_failure").click().run()
    assert not app.exception
    assert any("Q2 FAILED_STOPPED" in item.value for item in app.error)
    assert any("abort receipt" in item.value for item in app.warning)
    assert any("NOT DISPATCHED" in item.value for item in app.markdown)
    assert not list(tmp_path.iterdir())

    def changed(*args):
        raise ValueError("secret source text must never be rendered")

    monkeypatch.setattr(panel, "load_q2_failure", changed)
    app.button(key="inspect_q2_failure").click().run()
    assert not app.exception
    assert not any("Q2 FAILED_STOPPED" in item.value for item in app.error)
    assert any("could not be verified" in item.value for item in app.warning)
    assert not any("secret source" in item.value for item in app.warning)


def test_actual_app_inspection_preserves_saved_ledger(monkeypatch, tmp_path):
    monkeypatch.setenv("SAFEREV_RESEARCH_DIR", str(tmp_path))
    before = hashlib.sha256(DATABASE.read_bytes()).hexdigest()
    app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=15).run()
    app.button(key="inspect_q2_failure").click().run()
    assert not app.exception
    assert hashlib.sha256(DATABASE.read_bytes()).hexdigest() == before
    assert any("incomplete" in item.value for item in app.info)
