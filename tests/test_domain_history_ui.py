"""Read-only inspection of simulated stages; synthetic custody is not pair eligibility."""

import hashlib
import json

import pytest
from streamlit.testing.v1 import AppTest
from test_domain_workflow import scenario  # noqa: F401
from test_wzdx_domain import make

from saferev.research_contract import canonical, digest
from saferev.source_views.domain import compare_domain_views
from saferev.source_views.packet import prepare_admitted_packet
from saferev.source_views.workflow import (
    DeterministicDomainGateway,
    DomainAdmission,
    enqueue_domain,
    make_domain_permit,
    run_domain_job,
)
from saferev.ui.domain_history import load_history


@pytest.fixture
def history(scenario):  # noqa: F811 -- imported pytest fixture
    store, prepared, gateway, _ = scenario

    def old(e):
        e["features"][0]["properties"].pop("event_status")

    def changed(e):
        old(e)
        e["features"][0]["properties"]["vehicle_impact"] = "all-lanes-closed"

    a, b = make(mutate=old), make("2026-10-13T01:00:00Z", 5, changed)
    admitted = [
        item.model_copy(update={"view": source.view})
        for item, source in zip(prepared.admissions, (a, b), strict=True)
    ]
    # scenario supplies explicit synthetic custody callbacks; no real data is read.
    prepared = prepare_admitted_packet(*admitted)
    permit = make_domain_permit(prepared, "LOCAL_RESEARCH-history-test", gateway.configuration())
    store.create_catalog(permit.research_permit.catalog_id, prepared.draft.packet.prior_claims)
    job = enqueue_domain(store, prepared, permit)
    run_domain_job(store, job, gateway, max_seconds=10)
    return store, job, compare_domain_views(a, b), admitted


def test_history_reads_both_stages_without_writes_or_worker(history, monkeypatch):
    from saferev.research_store import ResearchStore

    store, job, comparison, admitted = history
    before = hashlib.sha256(store.path.read_bytes()).hexdigest()

    def forbidden(*args, **kwargs):
        raise AssertionError("UI must not construct a writable store or run a worker")

    monkeypatch.setattr(ResearchStore, "__init__", forbidden)
    monkeypatch.setattr("saferev.source_views.workflow.run_domain_job", forbidden)
    result = load_history(store.path, comparison, admitted)
    assert result.job_id == job and result.status == "DEFERRED"
    assert (result.annotation, result.verification) == ("DEFER", "SUPPORTED")
    assert len(result.stages) == 2 and all(s["Raw bytes retained"] > 0 for s in result.stages)
    assert len(result.state) == 3 and all(s["Before"] == s["After"] for s in result.state)
    assert hashlib.sha256(store.path.read_bytes()).hexdigest() == before


@pytest.mark.parametrize("tamper", ["admission", "runtime", "transition", "source", "status"])
def test_history_withholds_mismatched_or_changed_evidence(history, tamper):
    store, job, comparison, admitted = history
    with store._db() as db:
        if tamper == "admission":
            value = store.artifact(job, "workflow-admission")
            value["prepared"]["draft"]["deferred_predicates"] = {}
            db.execute(
                "UPDATE research_artifact SET payload=?,sha256=? WHERE job_id=? AND stage=?",
                (canonical(value).decode(), digest(value), job, "workflow-admission"),
            )
        elif tamper == "runtime":
            row = db.execute("SELECT id,request FROM research_attempt LIMIT 1").fetchone()
            request = json.loads(row["request"])
            request["model_configuration"]["simulation"] = False
            db.execute(
                "UPDATE research_attempt SET request=? WHERE id=?",
                (canonical(request).decode(), row["id"]),
            )
        elif tamper == "transition":
            db.execute("UPDATE research_transition SET after_sha256=?", ("0" * 64,))
        elif tamper == "status":
            db.execute("UPDATE research_job SET status='APPLIED'")
        else:
            comparison = comparison.model_copy(
                update={"observations": comparison.observations[::-1]}
            )
    with pytest.raises(ValueError):
        load_history(store.path, comparison, admitted)


def test_history_ui_is_lazy_refreshes_and_hides_failure_text(history, monkeypatch):
    import saferev.ui.domain_history as ui

    store, _, comparison, admitted = history
    monkeypatch.setattr(ui, "DATABASE", store.path)
    calls = []
    original = ui.load_history

    def load(*args):
        calls.append("read")
        return original(*args)

    monkeypatch.setattr(ui, "load_history", load)
    app = AppTest.from_string(
        "import streamlit as st\n"
        "from saferev.ui.domain_history import render_domain_history\n"
        "render_domain_history(st.session_state.comparison, st.session_state.admitted)"
    )
    app.session_state["comparison"] = comparison
    app.session_state["admitted"] = admitted
    app.run()
    assert not app.exception and not calls and not app.dataframe
    assert len(app.button) == 1 and "Simulation only" in app.caption[0].value
    app.button(key="load_domain_history").click().run()
    assert not app.exception and calls == ["read"] and len(app.dataframe) == 2
    assert len(app.button) == 1  # No enqueue, worker, retry or application controls.

    def denied(*args):
        raise ValueError("PROTECTED_SIBLING_SENTINEL")

    monkeypatch.setattr(ui, "load_history", denied)
    app.run()
    assert not app.exception and not app.dataframe
    assert app.warning and "PROTECTED_SIBLING_SENTINEL" not in app.warning[0].value


def test_failed_stage_is_visible_without_echoing_raw_or_failure_contents(history):
    store, job, comparison, admitted = history
    bound = DomainAdmission.model_validate_json(
        canonical(store.artifact(job, "workflow-admission"))
    )

    class FailingGateway(DeterministicDomainGateway):
        def configuration(self):
            return {**super().configuration(), "behavior": "synthetic-failure"}

        def generate(self, stage, payload, schema, *, timeout, raw_sink):
            raw_sink(b"PROTECTED_SIBLING_SENTINEL")
            raise ValueError("PROTECTED_SIBLING_SENTINEL")

    gateway = FailingGateway()
    permit = make_domain_permit(
        bound.prepared, bound.permit.research_permit.catalog_id, gateway.configuration()
    )
    failed = enqueue_domain(store, bound.prepared, permit)
    run_domain_job(store, failed, gateway, max_seconds=10)
    result = load_history(store.path, comparison, admitted)
    assert result.job_id == failed and result.status == "FAILED"
    assert result.annotation == result.verification == "Not completed"
    assert result.stages[0]["Failure recorded"] == "Yes"
    assert result.stages[0]["Status"] == "FAILED"
    assert "PROTECTED_SIBLING_SENTINEL" not in repr(result)


def test_source_gate_invalidation_hides_previously_opened_history(history, monkeypatch):
    import saferev.ui.domain_history as history_ui
    import saferev.ui.domain_inspection as source_ui

    store, _, comparison, admitted = history
    calls = []
    original = history_ui.load_history

    def load(*args):
        calls.append("read")
        return original(*args)

    monkeypatch.setattr(history_ui, "DATABASE", store.path)
    monkeypatch.setattr(history_ui, "load_history", load)
    monkeypatch.setattr(source_ui, "saved_fingerprint", lambda: "initial")
    monkeypatch.setattr(source_ui, "load_saved_comparison", lambda: comparison)
    monkeypatch.setattr(source_ui, "_admitted_inputs", lambda: admitted)
    app = AppTest.from_string(
        "from saferev.ui.domain_inspection import render_domain_inspection\n"
        "render_domain_inspection()"
    ).run()
    app.button(key="load_development_fields").click().run()
    app.button(key="load_domain_history").click().run()
    assert not app.exception and calls == ["read"] and len(app.dataframe) == 3
    monkeypatch.setattr(source_ui, "saved_fingerprint", lambda: "changed")
    app.run()
    assert not app.exception and not app.dataframe and calls == ["read"]
