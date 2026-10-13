"""UI integration checks for selection isolation and recoverable failures."""

from datetime import UTC, datetime
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from saferev.cap import parse_cap_xml
from saferev.schemas import AlertAnalysis, AnalysisRecord, NormalizedMessage
from saferev.sources import SourceBatch, SourceError
from saferev.storage import StorageError, message_fingerprint

ROOT = Path(__file__).parents[1]


def button(app: AppTest, label: str):
    return next(b for b in app.button if b.label == label)


def prepare_app(monkeypatch: pytest.MonkeyPatch) -> AppTest:
    message = parse_cap_xml(
        (ROOT / "data/fixtures/sample_cap.xml").read_bytes(), Path("fixture.xml")
    )
    second = message.model_copy(update={"message_id": "second", "headline": "Another issue"})
    batch = SourceBatch(
        source="NWS",
        fetched_at=datetime.now(UTC),
        endpoint="https://example.org",
        raw_path=Path("fixture.xml"),
        messages=[message, second],
        inspected=2,
    )
    monkeypatch.setattr("saferev.sources.fetch_source", lambda *a, **k: batch)
    monkeypatch.setattr("saferev.storage.recent_analyses", lambda *a, **k: [])
    app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=15).run()
    button(app, "Fetch selected source").click().run()
    assert not app.exception
    return app


def test_ui_removes_seed_scenario_and_isolates_selected_analysis(monkeypatch) -> None:
    result = AlertAnalysis.model_validate(
        {
            "summary": "Road flooding",
            "findings": [
                {
                    "issue": "Roads",
                    "explanation": "Avoid flooded roads.",
                    "evidence_span": "Avoid flooded roads.",
                }
            ],
            "uncertainty": "",
        }
    )
    monkeypatch.setattr("saferev.ollama_client.analyze_alert", lambda *a, **k: result)
    records = []

    def save(message, analysis, model, database):
        record = AnalysisRecord(
            analysis_id="test",
            created_at=datetime.now(UTC),
            model=model,
            source=message.source,
            message_id=message.message_id,
            source_sha256=message_fingerprint(message),
            source_json=message.model_dump_json(),
            analysis=analysis,
        )
        records.append(record)
        return record

    monkeypatch.setattr("saferev.storage.save_analysis", save)
    app = prepare_app(monkeypatch)
    assert [tab.label for tab in app.tabs][:4] == [
        "Alert workspace",
        "API connections",
        "Analysis history",
        "Revision research",
    ]
    button(app, "Analyze selected alert").click().run()
    assert not app.exception and len(records) == 1
    options = app.selectbox(key="alert").options
    app.selectbox(key="alert").select_index(len(options) - 1).run()
    assert not app.exception
    assert any("Nothing is generated" in info.value for info in app.info)


def test_failed_persistence_does_not_publish_analysis(monkeypatch) -> None:
    result = AlertAnalysis.model_validate(
        {
            "summary": "Flooding",
            "findings": [
                {
                    "issue": "Roads",
                    "explanation": "Flooded",
                    "evidence_span": "Avoid flooded roads.",
                }
            ],
            "uncertainty": "",
        }
    )
    monkeypatch.setattr("saferev.ollama_client.analyze_alert", lambda *a, **k: result)

    def fail(*args, **kwargs):
        raise StorageError("disk full")

    monkeypatch.setattr("saferev.storage.save_analysis", fail)
    app = prepare_app(monkeypatch)
    button(app, "Analyze selected alert").click().run()
    assert not app.exception
    assert any("disk full" in e.value for e in app.error)
    assert app.session_state.workspace.results == {}


def test_refresh_failure_keeps_previous_snapshot(monkeypatch) -> None:
    app = prepare_app(monkeypatch)

    def fail(*args, **kwargs):
        raise SourceError("network offline")

    monkeypatch.setattr("saferev.sources.fetch_source", fail)
    button(app, "Fetch selected source").click().run()
    assert not app.exception
    assert any("previous successful snapshot" in w.value for w in app.warning)
    assert len(app.session_state.workspace.batches["NWS"].messages) == 2


def test_header_only_cancel_is_visible_but_cannot_be_analyzed(monkeypatch) -> None:
    cancel = NormalizedMessage(
        message_id="cancel-001",
        source="NWS",
        message_type="Cancel",
        sent_at=datetime(2026, 9, 20, tzinfo=UTC),
        references=["sender@example.invalid,earlier,2026-09-19T00:00:00+00:00"],
        raw_path=Path("cancel.xml"),
        event_type="CAP cancellation",
        structured_fields={"info_present": False},
    )
    batch = SourceBatch(
        source="NWS",
        fetched_at=datetime.now(UTC),
        endpoint="https://example.org",
        raw_path=Path("cancel.xml"),
        messages=[cancel],
        inspected=1,
    )
    monkeypatch.setattr("saferev.sources.fetch_source", lambda *a, **k: batch)
    monkeypatch.setattr("saferev.storage.recent_analyses", lambda *a, **k: [])
    app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=15).run()
    button(app, "Fetch selected source").click().run()

    assert not app.exception
    assert button(app, "Analyze selected alert").disabled
    assert any("without an info block" in item.value for item in app.warning)
