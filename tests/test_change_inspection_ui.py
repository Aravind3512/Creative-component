"""The authored change view is visible and updates without source/model access."""

from pathlib import Path

from streamlit.testing.v1 import AppTest


def test_visible_comparison_and_context_deferral():
    app = AppTest.from_file(str(Path(__file__).parents[1] / "app.py"), default_timeout=20).run()
    assert not app.exception
    assert any(tab.label == "Scoped changes" for tab in app.tabs)
    values = app.dataframe[-1].value
    assert values["Outcome"].tolist() == ["CHANGED", "PRESERVED"]
    assert values["Before"].tolist() == ["CLOSED", "POSTED"]
    app.radio(key="change_scenario").set_value("Missing older context").run()
    assert not app.exception
    assert app.dataframe[-1].value["Outcome"].tolist() == ["DEFERRED", "DEFERRED"]
    app.selectbox(key="change_family").set_value("GTFS_RT").run()
    app.radio(key="change_scenario").set_value("Unchanged update").run()
    assert not app.exception
    assert app.dataframe[-1].value["Outcome"].tolist() == ["PRESERVED", "PRESERVED"]
