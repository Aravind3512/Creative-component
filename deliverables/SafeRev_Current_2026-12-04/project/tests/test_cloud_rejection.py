"""C2 failure evidence checks; copied historical ledgers never authorize inference."""

import json
import shutil
import sqlite3
from dataclasses import asdict
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from saferev.model_runtime.cloud_rejection import ATTEMPT_ID, PINS, load_cloud_rejection, main

ROOT = Path(__file__).parents[1]
ARTIFACTS = ROOT / "outputs/ollama_cloud_c2_connectivity_v1"


@pytest.fixture
def saved(tmp_path):
    database = tmp_path / "research.sqlite"
    shutil.copyfile(ARTIFACTS / "after_c2.sqlite", database)
    folder = tmp_path / "evidence"
    folder.mkdir()
    for name in PINS:
        shutil.copyfile(ARTIFACTS / name, folder / name)
    return database, folder


def change(database, statement, args=()):
    with sqlite3.connect(database) as db:
        db.execute(statement, args)


def test_actual_rejection_is_read_only_no_network_or_dispatch(saved, monkeypatch):
    import httpx

    from saferev.model_runtime.cloud_probe import CloudLedger

    database, folder = saved
    before = database.read_bytes()
    inventory = sorted(p.name for p in database.parent.iterdir())

    def forbidden(*args, **kwargs):
        raise AssertionError("Historical inspection cannot dispatch or create a ledger")

    monkeypatch.setattr(httpx.Client, "__init__", forbidden)
    monkeypatch.setattr(CloudLedger, "__init__", forbidden)
    receipt = load_cloud_rejection(database, folder)
    assert receipt.disposition == "RETAINED_HTTP_401_AUTH_REJECTION"
    assert receipt.http_status == 401 and receipt.raw_response_bytes == 25
    assert receipt.qualification_reservations == 14 and receipt.study_reservations == 0
    assert 0.10 <= receipt.elapsed_seconds < 0.11
    assert not receipt.original_server_complete and not receipt.backend_completion_established
    assert not receipt.annotation_validated and not receipt.verification_dispatched
    assert not receipt.new_dispatch_authorized
    assert "HTTPStatusError" not in str(receipt) and "messages" not in str(receipt)
    assert database.read_bytes() == before
    assert sorted(p.name for p in database.parent.iterdir()) == inventory


@pytest.mark.parametrize("name", PINS)
def test_external_bytes_cannot_be_substituted(saved, name):
    database, folder = saved
    with (folder / name).open("ab") as handle:
        handle.write(b" ")
    with pytest.raises(ValueError, match="bytes differ"):
        load_cloud_rejection(database, folder)


@pytest.mark.parametrize("statement", [
    "UPDATE week_cloud_c2 SET manifest='{}'",
    "UPDATE week_cloud_case SET status='PASSED_OPERATIONAL_ONLY'",
    "UPDATE week_cloud_case SET result='{}'",
    "UPDATE week_cloud_case SET started_at='substituted'",
    "DELETE FROM week_cloud_case",
    "UPDATE week_attempt SET phase='study' WHERE rowid=14",
    "UPDATE week_attempt SET stage='compact-review' WHERE rowid=14",
    "UPDATE week_attempt SET request='{}' WHERE rowid=14",
    "UPDATE week_attempt SET result='{}' WHERE rowid=14",
    "UPDATE week_attempt SET server_complete=1 WHERE rowid=14",
    "UPDATE week_attempt SET finished_at=NULL WHERE rowid=14",
    "UPDATE week_attempt SET started_at='substituted' WHERE rowid=14",
    "UPDATE week_attempt SET finished_at='substituted' WHERE rowid=14",
    "DELETE FROM week_cloud_raw",
    "UPDATE week_cloud_raw SET seq=1",
    "UPDATE week_cloud_raw SET bytes=x'7b7d'",
    "INSERT INTO week_cloud_raw SELECT attempt_id,1,bytes FROM week_cloud_raw",
])
def test_ledger_changes_cannot_promote_or_rebind_rejection(saved, statement):
    database, folder = saved
    change(database, statement)
    before = database.read_bytes()
    with pytest.raises(ValueError):
        load_cloud_rejection(database, folder)
    assert database.read_bytes() == before


def test_extra_c2_attempt_tagged_under_other_case_cannot_be_hidden(saved):
    database, folder = saved
    change(database,
           "INSERT INTO week_attempt SELECT 'hidden',phase,'different-case',method,stage,"
           "request,started_at,server_complete,finished_at,result "
           "FROM week_attempt WHERE id=?", (ATTEMPT_ID,))
    with pytest.raises(ValueError, match="only its first annotation"):
        load_cloud_rejection(database, folder)


def test_chunk_segmentation_is_allowed_but_order_and_bytes_remain_bound(saved):
    database, folder = saved
    raw = (folder / "compact-propose.actual.raw.json").read_bytes()
    change(database, "DELETE FROM week_cloud_raw")
    with sqlite3.connect(database) as db:
        db.executemany("INSERT INTO week_cloud_raw VALUES(?,?,?)", [
            (ATTEMPT_ID, 0, raw[:10]), (ATTEMPT_ID, 1, raw[10:]),
        ])
    assert load_cloud_rejection(database, folder).raw_response_bytes == 25


def test_missing_or_symlinked_inputs_never_create_a_database(saved):
    database, folder = saved
    missing = database.with_name("missing.sqlite")
    with pytest.raises(ValueError, match="database required"):
        load_cloud_rejection(missing, folder)
    assert not missing.exists()
    link = database.with_name("linked.sqlite")
    link.symlink_to(database)
    with pytest.raises(ValueError, match="database required"):
        load_cloud_rejection(link, folder)
    original = folder / "result.json"
    moved = folder / "original-result.json"
    original.rename(moved)
    original.symlink_to(moved)
    with pytest.raises(ValueError, match="symlinked"):
        load_cloud_rejection(database, folder)


def test_cli_prints_only_verified_receipt_without_writes(saved, monkeypatch, capsys):
    database, folder = saved
    before = database.read_bytes()
    monkeypatch.setattr("sys.argv", [
        "cloud_rejection", "--database", str(database), "--artifacts", str(folder),
    ])
    main()
    assert json.loads(capsys.readouterr().out) == asdict(load_cloud_rejection(database, folder))
    assert database.read_bytes() == before


def test_pipeline_c2_panel_is_lazy_and_failed_reload_hides_old_receipt(tmp_path, monkeypatch):
    import saferev.ui.qualification_history as panel

    real_loader = panel.load_cloud_rejection
    seen = []

    def inspected(*args):
        seen.append(args)
        return real_loader(*args)

    monkeypatch.setattr(panel, "load_cloud_rejection", inspected)
    monkeypatch.setenv("SAFEREV_RESEARCH_DIR", str(tmp_path))
    app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=15).run()
    assert not app.exception and not seen and not list(tmp_path.iterdir())
    app.button(key="inspect_c2_rejection").click().run()
    assert not app.exception and len(seen) == 1
    assert any("C2 FAILED_STOPPED" in item.value for item in app.error)
    assert any("NOT DISPATCHED" in item.value for item in app.markdown)
    assert any("completion flag remains unchanged" in item.value for item in app.warning)
    assert not list(tmp_path.iterdir())

    def failed(*args):
        raise ValueError("PRIVATE_STORED_ERROR")

    monkeypatch.setattr(panel, "load_cloud_rejection", failed)
    app.button(key="inspect_c2_rejection").click().run()
    assert not app.exception
    assert not any("C2 FAILED_STOPPED" in item.value for item in app.error)
    assert any("could not be verified" in item.value for item in app.warning)
    assert not any("PRIVATE_STORED_ERROR" in item.value for item in app.warning)
    assert not list(tmp_path.iterdir())
