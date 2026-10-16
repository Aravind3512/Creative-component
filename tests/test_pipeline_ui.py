"""AppTest smoke of the persistent workflow and isolated source walkthrough."""

from pathlib import Path

from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).parents[1]


def test_pipeline_queue_inspection_and_explicit_stop(tmp_path, monkeypatch):
    monkeypatch.setenv("SAFEREV_RESEARCH_DIR", str(tmp_path))
    app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=15).run()
    assert not app.exception
    assert any(tab.label == "Pipeline" for tab in app.tabs)
    assert not list(tmp_path.iterdir())
    app.button(key="pipeline_queue").click().run()
    assert not app.exception
    assert (tmp_path / "authored.sqlite").exists()
    assert any("Queued" in s.value for s in app.success)
    app.button(key="pipeline_stop").click().run()
    assert not app.exception
    assert any("Stop requested" in s.value for s in app.info)
    assert any("PENDING" in s.value for s in app.markdown)


def test_ui_launches_bounded_worker_and_displays_applied_history(tmp_path, monkeypatch):
    import time

    from saferev.research_store import ResearchStore

    monkeypatch.setenv("SAFEREV_RESEARCH_DIR", str(tmp_path))
    app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=15).run()
    app.button(key="pipeline_queue").click().run()
    app.button(key="pipeline_run").click().run()
    assert not app.exception
    store = ResearchStore(tmp_path / "authored.sqlite")
    deadline = time.monotonic() + 10
    while time.monotonic() < deadline and store.jobs()[0].status in {"PENDING", "RUNNING"}:
        time.sleep(0.1)
    app.button(key="pipeline_refresh").click().run()
    assert not app.exception
    job = store.jobs()[0]
    assert job.status == "APPLIED"
    assert (
        store.transition(job.job_id)["before_sha256"]
        != store.transition(job.job_id)["after_sha256"]
    )
    assert len(app.get("download_button")) >= 3
    assert any("APPLIED" in item.value for item in app.markdown)
