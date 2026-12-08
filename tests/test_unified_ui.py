from pathlib import Path
from streamlit.testing.v1 import AppTest

ROOT=Path(__file__).resolve().parents[1]

def test_unified_navigation(monkeypatch):
    for key in ("SAFEREV_PUBLIC_SNAPSHOT","SAFEREV_PUBLIC_SUPABASE_URL","SAFEREV_PUBLIC_SUPABASE_KEY"):
        monkeypatch.delenv(key,raising=False)
    monkeypatch.setenv("SAFEREV_PUBLIC_BACKEND","file")
    monkeypatch.setenv("SAFEREV_PUBLIC_MODE","live")
    app=AppTest.from_file(str(ROOT/"streamlit_app.py"),default_timeout=20).run()
    assert not app.exception
    for page in ("Source browser","Alert explorer","Change details","Methods & results","Processing status"):
        app.radio(key="public_page").set_value(page).run()
        assert not app.exception
    app.radio(key="public_page").set_value("Source browser").run()
    assert len(app.checkbox)==4
