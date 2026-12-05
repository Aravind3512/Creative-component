"""Read-only authored outcome UI stays lazy and exposes incomplete cases honestly."""

from pathlib import Path

import httpx
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]
COMPONENT = """
from saferev.ui.scoped_scorecard import render_scoped_scorecard
render_scoped_scorecard()
"""


def table(app, column):
    return next(item.value for item in app.dataframe if column in item.value.columns)


def test_component_is_lazy_before_explicit_build(monkeypatch):
    import saferev.ui.scoped_scorecard as panel

    def forbidden(*args, **kwargs):
        raise AssertionError("No case scoring before explicit build")

    monkeypatch.setattr(panel, "demo_scorecard", forbidden)
    app = AppTest.from_string(COMPONENT, default_timeout=15).run()
    assert not app.exception
    assert not app.dataframe
    assert not app.get("download_button")
    assert any("Build the scoped scorecard" in item.value for item in app.info)


def test_preserve_everything_exposes_missed_change_and_clears_stale_export():
    app = AppTest.from_string(COMPONENT, default_timeout=15).run()
    app.selectbox(key="scorecard_profile").set_value("Preserve everything").run()
    app.button(key="build_scoped_scorecard").click().run()
    assert not app.exception
    totals = table(app, "Measure").set_index("Measure")
    assert totals.loc["Expected changes achieved", "Recorded"] == "0/1"
    preserved = totals.loc["Unaffected claims preserved", "Recorded"].split("/")
    assert preserved[0] == preserved[1]
    details = table(app, "Case")
    assert "1" in details["Recorded missed changes"].tolist()
    assert len(app.get("download_button")) == 2
    app.selectbox(key="scorecard_family").set_value("GTFS_RT").run()
    assert not app.exception
    assert not app.dataframe
    assert not app.get("download_button")
    assert any("Build the scoped scorecard" in item.value for item in app.info)


def test_rejected_failed_pending_records_remain_visible_without_dispatch(monkeypatch, tmp_path):
    import saferev.research_contract as contract
    import saferev.research_store as store
    import saferev.research_worker as worker

    def forbidden(*args, **kwargs):
        raise AssertionError("Offline scorecard cannot dispatch, open a store or replay")

    monkeypatch.setenv("SAFEREV_RESEARCH_DIR", str(tmp_path))
    monkeypatch.setattr(worker, "run_worker", forbidden)
    monkeypatch.setattr(contract, "guarded_replay", forbidden)
    monkeypatch.setattr(store.ResearchStore, "__init__", forbidden)
    monkeypatch.setattr(httpx.Client, "send", forbidden)
    app = AppTest.from_string(COMPONENT, default_timeout=15).run()
    app.selectbox(key="scorecard_profile").set_value("Rejected / failed / pending").run()
    app.button(key="build_scoped_scorecard").click().run()
    assert not app.exception
    details = table(app, "Case")
    assert details["Status"].tolist() == ["REJECTED", "FAILED", "NOT_RUN"]
    assert details["Recorded missed changes"].tolist()[-2:] == ["Not measured", "Not measured"]
    totals = table(app, "Measure").set_index("Measure")
    assert totals.loc["Cases with snapshots", "Recorded"] == "1/3"
    assert app.metric[0].value == "0/3"
    assert not list(tmp_path.iterdir())
    assert any("no LLM" in item.value for item in app.caption)


def test_full_app_composes_scorecard_without_displacing_scoped_inspector():
    app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=20).run()
    assert not app.exception
    assert any(item.label == "Baseline scorecard" for item in app.tabs)
    app.button(key="build_scoped_scorecard").click().run()
    assert not app.exception
    assert table(app, "Measure").shape[0] >= 5
    assert app.dataframe[-1].value["Outcome"].tolist() == ["CHANGED", "PRESERVED"]
