"""Deterministic source-domain wiring and recovery; no real LLM or quota evidence."""

import json
import sqlite3

import pytest
from test_view_admission import setup
from test_wzdx_domain import make

from saferev.research_contract import canonical, catalog_hash, digest
from saferev.research_store import ResearchStore
from saferev.research_worker import run_worker
from saferev.source_views.admission import admit_wzdx_view
from saferev.source_views.packet import prepare_admitted_packet
from saferev.source_views.workflow import (
    DeterministicDomainGateway,
    enqueue_domain,
    make_domain_permit,
    run_domain_job,
)


class ControlledGateway(DeterministicDomainGateway):
    def __init__(self, verdict="SUPPORTED", decision="DEFER"):
        self.calls = []
        self.verdict = verdict
        self.decision = decision

    def configuration(self):
        return {
            **super().configuration(),
            "behavior": "controlled-apply-v1",
            "verdict": self.verdict,
            "decision": self.decision,
        }

    def generate(self, stage, payload, schema, *, timeout, raw_sink):
        self.calls.append(stage)
        if stage == "compact-review":
            assert "ANNOTATOR_PRIVATE_REASON" not in canonical(payload).decode()
            value = {
                "verdict": self.verdict,
                "reason": "Controlled check",
                "limitations": "Simulation",
            }
        else:
            candidate = next(
                c
                for c in payload["current_extraction"]["claims"]
                if c["predicate"] == "vehicle_impact"
            )
            value = {
                "decision": self.decision,
                "operations": [
                    {
                        "operation": "REPLACE",
                        "target_id": candidate["claim_id"],
                        "candidate_id": candidate["claim_id"],
                    }
                ]
                if self.decision == "APPLY"
                else [],
                "preserve_ids": [],
                "lifecycle": "NONE",
                "reference_indices": [],
                "reason": "ANNOTATOR_PRIVATE_REASON",
            }
        raw_sink(canonical({"done": True, "simulation": True, "message": {"content": value}}))
        return value


@pytest.fixture
def scenario(tmp_path, monkeypatch):
    _, proof, _, _ = setup(tmp_path)
    first = admit_wzdx_view(proof)
    second = first.model_copy(
        update={"proof": first.proof.model_copy(update={"record_id": "second"})}
    )

    def old(e):
        e["features"][0]["properties"].pop("event_status")

    def changed(e):
        old(e)
        e["features"][0]["properties"]["vehicle_impact"] = "all-lanes-closed"

    a, b = make(mutate=old), make("2026-10-13T01:00:00Z", 5, changed)
    # Explicit synthetic custody responses isolate workflow behavior; no real eligibility claim.
    monkeypatch.setattr(
        "saferev.source_views.packet.input_from_admitted",
        lambda v: b if v.proof.record_id == "second" else a,
    )
    prepared = prepare_admitted_packet(first, second)
    store = ResearchStore(tmp_path / "domain.sqlite")
    store.create_catalog("LOCAL_RESEARCH-domain-test", prepared.draft.packet.prior_claims)
    gateway = ControlledGateway()
    permit = make_domain_permit(prepared, "LOCAL_RESEARCH-domain-test", gateway.configuration())
    return store, prepared, gateway, permit


def test_bound_admission_legacy_isolation_two_stages_and_no_application(scenario):
    store, prepared, gateway, permit = scenario
    job = enqueue_domain(store, prepared, permit)
    assert enqueue_domain(store, prepared, permit) == job
    assert len(store.jobs()) == 1 and store.artifact(job, "workflow-admission")
    with pytest.raises(PermissionError, match="externally bound"):
        store.enqueue(prepared.draft.packet, permit.research_permit)
    assert run_worker(store, gateway, max_seconds=10) == []
    assert gateway.calls == []
    result = run_domain_job(store, job, gateway, max_seconds=10)
    assert result.status == "DEFERRED" and result.outcome["intended_decision"] == "DEFER", (
        result.outcome
    )
    assert result.outcome["actual_model_calls"] == 0 and result.outcome["applied"] is False
    assert store.catalog(result.catalog_id) == prepared.draft.packet.prior_claims
    assert gateway.calls == ["compact-propose", "compact-review"]
    assert all(a["status"] == "VALIDATED" and store.raw(a["id"]) for a in store.attempts(job))
    transition = store.transition(job)
    assert transition["before_sha256"] == transition["after_sha256"]
    assert run_domain_job(ResearchStore(store.path), job, gateway).status == "DEFERRED"
    assert len(gateway.calls) == 2 and store.transition(job) == transition


def test_live_gateway_and_execution_permit_are_denied_without_calls(scenario):
    store, prepared, gateway, permit = scenario
    with pytest.raises(PermissionError, match="deterministic software"):
        make_domain_permit(prepared, "LOCAL_RESEARCH-test", {"provider": "ollama-local"})
    with pytest.raises(ValueError, match="isolated"):
        make_domain_permit(prepared, "ordinary", gateway.configuration())
    apply = permit.model_copy(
        update={"research_permit": permit.research_permit.model_copy(update={"allow_apply": True})}
    )
    with pytest.raises(PermissionError, match="cannot authorize"):
        enqueue_domain(store, prepared, apply)
    job = enqueue_domain(store, prepared, permit)

    class LiveGateway(ControlledGateway):
        def configuration(self):
            return {**super().configuration(), "provider": "ollama-local"}

    with pytest.raises(PermissionError, match="deterministic software"):
        run_domain_job(store, job, LiveGateway())
    assert store.job(job).status == "PENDING" and not store.attempts(job)


def test_atomic_admission_rolls_back_without_half_job_or_artifact(scenario):
    store, prepared, _, permit = scenario
    with store._db() as db:
        db.executescript("""
            CREATE TRIGGER reject_workflow BEFORE INSERT ON research_artifact
            WHEN NEW.stage='workflow-admission'
            BEGIN SELECT RAISE(ABORT, 'synthetic admission interruption'); END;
        """)
    with pytest.raises(sqlite3.IntegrityError, match="synthetic admission"):
        enqueue_domain(store, prepared, permit)
    assert not store.jobs()
    with store._db() as db:
        assert db.execute("SELECT count(*) FROM research_artifact").fetchone()[0] == 0


def test_restart_after_validated_annotation_uses_saved_stage(scenario, monkeypatch):
    store, prepared, gateway, permit = scenario
    job = enqueue_domain(store, prepared, permit)
    save = store.save_artifact

    def crash_after_annotation(job_id, stage, value):
        save(job_id, stage, value)
        if stage == "propose":
            raise KeyboardInterrupt("synthetic crash after saved annotation")

    monkeypatch.setattr(store, "save_artifact", crash_after_annotation)
    with pytest.raises(KeyboardInterrupt):
        run_domain_job(store, job, gateway, max_seconds=10)
    assert gateway.calls == ["compact-propose"]
    assert store.attempts(job)[0]["status"] == "VALIDATED"
    restored = ResearchStore(store.path)
    assert run_domain_job(restored, job, gateway, max_seconds=10).status == "DEFERRED"
    assert gateway.calls == ["compact-propose", "compact-review"]
    assert len(restored.attempts(job)) == 2


def test_interrupted_raw_prefix_never_resamples(scenario):
    store, prepared, _, _ = scenario

    class Interrupted(ControlledGateway):
        def generate(self, stage, payload, schema, *, timeout, raw_sink):
            self.calls.append(stage)
            raw_sink(b'{"done":false,')
            raise KeyboardInterrupt("synthetic interrupted call")

    gateway = Interrupted()
    permit = make_domain_permit(prepared, "LOCAL_RESEARCH-domain-test", gateway.configuration())
    job = enqueue_domain(store, prepared, permit)
    with pytest.raises(KeyboardInterrupt):
        run_domain_job(store, job, gateway, max_seconds=10)
    assert run_domain_job(ResearchStore(store.path), job, gateway).status == "INTERRUPTED"
    assert gateway.calls == ["compact-propose"]
    assert store.raw(store.attempts(job)[0]["id"]) == b'{"done":false,'
    assert store.transition(job) is None


@pytest.mark.parametrize("corruption", ["custody", "config", "receipt"])
def test_queued_changes_reject_before_any_stage(scenario, monkeypatch, corruption):
    store, prepared, gateway, permit = scenario
    job = enqueue_domain(store, prepared, permit)
    if corruption == "custody":

        def denied(value):
            raise PermissionError("custody revoked")

        monkeypatch.setattr("saferev.source_views.workflow.verify_prepared_packet", denied)
    elif corruption == "config":
        gateway.verdict = "UNSUPPORTED"
    else:
        value = store.artifact(job, "workflow-admission")
        value["purpose"] = "TAMPERED"
        with store._db() as db:
            # Even recomputing the artifact checksum cannot replace its job-identity binding.
            db.execute(
                "UPDATE research_artifact SET payload=?,sha256=? WHERE job_id=? AND stage=?",
                (canonical(value).decode(), digest(value), job, "workflow-admission"),
            )
    result = run_domain_job(store, job, gateway, max_seconds=10)
    assert result.status == "REJECTED" and not gateway.calls and not store.attempts(job)
    assert store.catalog(result.catalog_id) == prepared.draft.packet.prior_claims


def test_stale_queued_catalog_is_not_overwritten(scenario):
    store, prepared, gateway, permit = scenario
    job = enqueue_domain(store, prepared, permit)
    changed = [
        c.model_copy(update={"value": "concurrent value"})
        for c in prepared.draft.packet.prior_claims
    ]
    with store._db() as db:
        db.execute(
            "UPDATE research_catalog SET claims=?,sha256=? WHERE id=?",
            (
                json.dumps([c.model_dump(mode="json") for c in changed]),
                catalog_hash(changed),
                permit.research_permit.catalog_id,
            ),
        )
    result = run_domain_job(store, job, gateway, max_seconds=10)
    assert result.status == "REJECTED" and "stale" in result.outcome["reason"]
    assert not gateway.calls and store.catalog(result.catalog_id) == changed


def test_attempted_apply_with_unknown_direct_context_fails_before_verification(scenario):
    store, prepared, _, _ = scenario
    gateway = ControlledGateway(decision="APPLY")
    permit = make_domain_permit(prepared, "LOCAL_RESEARCH-domain-test", gateway.configuration())
    job = enqueue_domain(store, prepared, permit)
    result = run_domain_job(store, job, gateway, max_seconds=10)
    assert result.status == "FAILED" and "direct context" in result.outcome["reason"]
    assert gateway.calls == ["compact-propose"] and len(store.attempts(job)) == 1
    assert store.catalog(result.catalog_id) == prepared.draft.packet.prior_claims
