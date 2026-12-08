from pathlib import Path
from streamlit.testing.v1 import AppTest

ROOT=Path(__file__).resolve().parents[1]

def test_unified_navigation(monkeypatch):
    for key in ("SAFEREV_PUBLIC_SNAPSHOT","SAFEREV_PUBLIC_SUPABASE_URL","SAFEREV_PUBLIC_SUPABASE_KEY"):
        monkeypatch.delenv(key,raising=False)
    monkeypatch.setenv("SAFEREV_PUBLIC_BACKEND","file")
    monkeypatch.setenv("SAFEREV_PUBLIC_MODE","live")
    monkeypatch.setenv("SAFEREV_MONITOR_FILE", str(ROOT/"deploy"/"public_monitor_bootstrap.json"))
    app=AppTest.from_file(str(ROOT/"streamlit_app.py"),default_timeout=20).run()
    assert not app.exception
    for page in ("Source browser","Alert explorer","Change details","Methods & results","Processing status"):
        app.radio(key="public_page").set_value(page).run()
        assert not app.exception
    app.radio(key="public_page").set_value("Source browser").run()
    assert len(app.checkbox)==4


def test_populated_monitor_and_filters(monkeypatch):
    monkeypatch.setenv("SAFEREV_MONITOR_FILE", str(ROOT/"deploy"/"public_monitor_bootstrap.json"))
    monkeypatch.setenv("SAFEREV_PUBLIC_BACKEND","file")
    monkeypatch.setenv("SAFEREV_PUBLIC_MODE","live")
    monkeypatch.delenv("SAFEREV_PUBLIC_SNAPSHOT",raising=False)
    app=AppTest.from_file(str(ROOT/"streamlit_app.py"),default_timeout=20).run()
    assert not app.exception, app.exception
    assert any(m.label=="Retained observations" and m.value=="467" for m in app.metric)
    app.radio(key="public_page").set_value("Source monitoring").run()
    assert not app.exception, app.exception
    assert any(m.label=="Retained versions" and m.value=="1151" for m in app.metric)
    app.multiselect(key="monitor_sources").set_value(["IPAWS"]).run()
    app.selectbox(key="monitor_view").set_value("Historical archive").run()
    assert not app.exception, app.exception
    assert any(m.label=="Retained versions" and m.value=="100" for m in app.metric)
    assert len(app.selectbox(key="monitor_record_id").options)==25
    app.selectbox(key="monitor_page_size").set_value(100).run()
    assert not app.exception
    assert len(app.selectbox(key="monitor_record_id").options)>20
    app.radio(key="public_page").set_value("Processing status").run()
    assert not app.exception, app.exception
    assert any("Collector worklog" in x.value for x in app.subheader)


def test_remote_failure_uses_dated_public_fallback(monkeypatch):
    import httpx
    from saferev.ui import monitor
    def unavailable(*args,**kwargs):
        raise httpx.ConnectError("offline test")
    monkeypatch.setattr(monitor,"read_response",unavailable)
    monitor.load_monitor.clear()
    try:
        state, origin, degraded=monitor.load_monitor("")
        assert degraded and "Dated bundled" in origin and len(state["versions"])==1151
        assert monitor.observation_status(next(v for v in state["versions"] if v["family"]=="NWS"),state,
            monitor.datetime.now(monitor.UTC),degraded)=="Status unknown / stale"
    finally:
        monitor.load_monitor.clear()


def test_analysis_page_preserves_demo_and_empty_status(monkeypatch):
    monkeypatch.setenv("SAFEREV_MONITOR_FILE",str(ROOT/"deploy"/"public_monitor_bootstrap.json"))
    monkeypatch.setenv("SAFEREV_PUBLIC_BACKEND","file")
    monkeypatch.setenv("SAFEREV_PUBLIC_MODE","live")
    monkeypatch.delenv("SAFEREV_PUBLIC_SNAPSHOT",raising=False)
    app=AppTest.from_file(str(ROOT/"streamlit_app.py"),default_timeout=20).run()
    app.radio(key="public_page").set_value("Methods & results").run()
    assert not app.exception, app.exception
    assert any("No qualified operational" in x.value for x in app.info)
    app.radio(key="ai_view").set_value("Original demo workflow").run()
    assert not app.exception, app.exception
    assert any("AUTHORED ILLUSTRATION" in x.value for x in app.warning)
    app.radio(key="ai_view").set_value("Evaluation & methods").run()
    assert not app.exception, app.exception
    assert any("Original authored scorecard" in x.value for x in app.subheader)


def test_public_compatibility_entrypoint_and_unavailable_analysis(monkeypatch,tmp_path):
    monkeypatch.setenv("SAFEREV_MONITOR_FILE",str(ROOT/"deploy"/"public_monitor_bootstrap.json"))
    monkeypatch.setenv("SAFEREV_PUBLIC_BACKEND","file")
    monkeypatch.setenv("SAFEREV_PUBLIC_SNAPSHOT",str(tmp_path/"missing.json"))
    app=AppTest.from_file(str(ROOT/"public_app.py"),default_timeout=20).run()
    assert not app.exception, app.exception
    assert "LLM analysis" in app.radio(key="public_page").options
    app.radio(key="public_page").set_value("Methods & results").run()
    assert not app.exception, app.exception
    assert any(x.value=="LLM analysis" for x in app.title)
    assert any("Research publication unavailable" in x.value for x in app.warning)
    app.radio(key="ai_view").set_value("Original demo workflow").run()
    assert not app.exception
    assert any("AUTHORED ILLUSTRATION" in x.value for x in app.warning)
