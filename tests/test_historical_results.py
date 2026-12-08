"""Historical model responses remain visible without live inference or publication."""

import hashlib
import json
from datetime import UTC, datetime
from pathlib import Path

import httpx
import pytest
from pydantic import ValidationError
from streamlit.testing.v1 import AppTest

from saferev.operations.contracts import PublicSnapshot
from saferev.ui import unified
from saferev.ui.experiment_results import HistoricalResults, load_historical_results

ROOT = Path(__file__).resolve().parents[1]


def test_packaged_responses_match_retained_authored_evidence() -> None:
    results = load_historical_results()
    for case in results.cases:
        path = ROOT / case.source_path
        raw = path.read_bytes()
        saved = json.loads(raw)
        assert hashlib.sha256(raw).hexdigest() == case.result_sha256
        assert saved["annotation"] == case.annotation
        assert saved["verification"] == case.verification
        assert saved["before_sha256"] == saved["after_sha256"] == case.before_sha256
        assert saved["host_binding"] == case.host_binding
        for stage, digest in (
            ("annotation", case.raw_annotation_sha256),
            ("verification", case.raw_verification_sha256),
        ):
            envelope = path.with_name(path.name.replace("result", stage + "_raw"))
            data = envelope.read_bytes()
            assert hashlib.sha256(data).hexdigest() == digest
            response = json.loads(data)
            assert response["done"] is True
            assert response["model"] == case.model
            assert json.loads(response["message"]["content"]) == getattr(case, stage)


@pytest.mark.parametrize(
    "change",
    [
        {"execution_authorized": True},
        {"recorded_value": "INVENTED"},
        {"after_sha256": "a" * 64},
        {"host_binding": "ACCEPTED_ASSESSMENT_ONLY"},
    ],
)
def test_changed_execution_or_catalog_claim_is_rejected(change: dict[str, object]) -> None:
    payload = load_historical_results().model_dump(mode="json")
    payload["cases"][0].update(change)
    with pytest.raises(ValidationError):
        HistoricalResults.model_validate(payload)


@pytest.mark.parametrize("entrypoint", ["streamlit_app.py", "public_app.py"])
def test_saved_model_results_are_default_and_survive_missing_publication(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, entrypoint: str
) -> None:
    monkeypatch.setenv("SAFEREV_PUBLIC_BACKEND", "file")
    monkeypatch.setenv("SAFEREV_PUBLIC_SNAPSHOT", str(tmp_path / "missing.json"))
    monkeypatch.setenv("SAFEREV_MONITOR_FILE", str(ROOT / "deploy/public_monitor_bootstrap.json"))

    def no_client(*args: object, **kwargs: object) -> None:
        raise AssertionError("Historical results must not construct an HTTP client")

    monkeypatch.setattr(httpx.Client, "__init__", no_client)
    app = AppTest.from_file(str(ROOT / entrypoint), default_timeout=20).run()
    app.button(key="top_analysis").click().run()
    assert not app.exception, app.exception
    assert app.radio(key="ai_view").value == "Historical model results"
    assert any(x.label == "Saved model responses" and x.value == "4" for x in app.metric)
    assert any("Host rejected" in x.value for x in app.warning)
    assert any("Research publication unavailable" in x.value for x in app.warning)
    app.selectbox(key="historical_case").set_value("O1-2").run()
    assert not app.exception, app.exception
    assert any("Host accepted the assessment only" in x.value for x in app.info)
    values = app.dataframe[1].value.iloc[0]
    assert values["Prior claim"] == values["Recorded value"] == "PREPARE"
    assert values["New source value"] == "EVACUATE"
    assert any(x.label == "Applied changes" and x.value == "0" for x in app.metric)
    # Original features remain available after inspecting actual historical responses.
    for view in ("Original demo workflow", "Evaluation & methods", "Published AI results"):
        app.radio(key="ai_view").set_value(view).run()
        assert not app.exception, app.exception


def test_explicit_snapshot_precedes_hosted_settings_in_auto_mode(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    snapshot = PublicSnapshot(generated_at=datetime.now(UTC))
    monkeypatch.setattr(unified, "read_snapshot", lambda _: snapshot)

    def no_host(*args: object, **kwargs: object) -> None:
        raise AssertionError("Explicit local snapshot should take precedence")

    monkeypatch.setattr(unified, "read_supabase_snapshot", no_host)
    assert unified._load("reviewed.json", "https://example.invalid", "key") is snapshot
