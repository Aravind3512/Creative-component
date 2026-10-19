"""Read-only UI smoke with authored inputs and fingerprint invalidation."""

from streamlit.testing.v1 import AppTest
from test_wzdx_domain import make

from saferev.source_views.domain import compare_domain_views


def test_inspection_is_lazy_and_invalidates_changed_provenance(monkeypatch):
    import saferev.ui.domain_inspection as ui

    calls = []
    result = compare_domain_views(make(), make("2026-10-13T01:00:00Z", 5))
    monkeypatch.setattr(ui, "saved_fingerprint", lambda: "initial")

    def load():
        calls.append("verified")
        return result

    monkeypatch.setattr(ui, "load_saved_comparison", load)
    app = AppTest.from_string(
        "from saferev.ui.domain_inspection import render_domain_inspection\n"
        "render_domain_inspection()"
    ).run()
    assert not app.exception and not calls and not app.dataframe
    app.button(key="load_development_fields").click().run()
    assert not app.exception and calls == ["verified"]
    assert len(app.dataframe[0].value) == 4
    app.run()
    assert calls == ["verified"]
    monkeypatch.setattr(ui, "saved_fingerprint", lambda: "changed")
    app.run()
    assert not app.exception and not app.dataframe
    assert any("Provenance changed" in x.value for x in app.info)


def test_failed_gate_does_not_echo_untrusted_source_or_retain_stale_result(monkeypatch):
    import saferev.ui.domain_inspection as ui

    monkeypatch.setattr(ui, "saved_fingerprint", lambda: "initial")

    def fail():
        raise ValueError("PROTECTED_SIBLING_SENTINEL")

    monkeypatch.setattr(ui, "load_saved_comparison", fail)
    app = AppTest.from_string(
        "from saferev.ui.domain_inspection import render_domain_inspection\n"
        "render_domain_inspection()"
    ).run()
    app.button(key="load_development_fields").click().run()
    assert not app.exception and not app.dataframe
    assert app.error and all("PROTECTED_SIBLING_SENTINEL" not in x.value for x in app.error)
