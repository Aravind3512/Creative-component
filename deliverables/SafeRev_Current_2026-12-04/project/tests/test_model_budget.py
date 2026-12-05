"""Deterministic budget/recovery checks, never actual model-performance evidence."""

from concurrent.futures import ThreadPoolExecutor

import pytest

from saferev.model_runtime.budget import AttemptBudget, BudgetedGateway, verification_payload
from saferev.research_contract import canonical, digest
from saferev.research_demo import fixture_packet, make_permit
from saferev.research_model import ModelConfig
from saferev.research_native import NativeAssessment, bind_assessment, declared_extraction
from saferev.research_store import ResearchStore
from saferev.research_worker import run_worker


def setup(tmp_path, cases=None):
    store = ResearchStore(tmp_path / "research.sqlite")
    budget = AttemptBudget(store.path)
    budget.initialize({"start": "2026-10-18T05:30:32Z"})
    cases = cases or [digest({"case": i}) for i in range(4)]
    budget.register_phase("qualification", cases, {})
    return budget, cases


def reserve(budget, case, stage="compact-propose"):
    return budget.reserve("qualification", case, "structured", stage, {}, {})


def done(budget, attempt):
    budget.finish(attempt, b'{"done":true,"eval_count":12}', 0.1, None)


def test_crash_and_timeout_cannot_reset_or_dispatch_again(tmp_path):
    budget, cases = setup(tmp_path)
    attempt = reserve(budget, cases[0])
    recovered = AttemptBudget(budget.database)
    recovered.initialize({"start": "2026-10-18T05:30:32Z"})
    with pytest.raises(RuntimeError, match="Unresolved"):
        reserve(recovered, cases[1])
    recovered.finish(attempt, b'{"partial":', 90, "TimeoutError")
    with pytest.raises(RuntimeError, match="Unresolved"):
        reserve(recovered, cases[1])
    assert len(recovered.attempts()) == 1
    with pytest.raises(ValueError, match="differs"):
        recovered.initialize({"start": "new clock"})


def test_done_failure_counts_and_cannot_resample(tmp_path):
    budget, cases = setup(tmp_path)
    attempt = reserve(budget, cases[0])
    budget.finish(attempt, b'{"done":true,"done_reason":"length"}', 1, "Output limit")
    with pytest.raises(ValueError, match="resampling"):
        reserve(budget, cases[0])
    done(budget, reserve(budget, cases[1]))
    assert len(budget.attempts()) == 2
    assert "Output limit" in budget.attempts()[0]["result"]


def test_cumulative_cap_survives_reconstruction(tmp_path):
    budget, cases = setup(tmp_path)
    for case in cases:
        for stage in ("compact-propose", "compact-review"):
            done(budget, reserve(AttemptBudget(budget.database), case, stage))
    with pytest.raises(RuntimeError, match="limit exhausted"):
        reserve(budget, cases[0])
    assert len(budget.attempts()) == 8
    with pytest.raises(ValueError, match="Frozen"):
        budget.register_phase("qualification", [digest({"new": 0})], {})


def test_concurrent_reservations_allow_one_pending_call(tmp_path):
    budget, cases = setup(tmp_path)

    def attempt(case):
        try:
            return reserve(AttemptBudget(budget.database), case)
        except RuntimeError:
            return None

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(attempt, cases[:2]))
    assert sum(result is not None for result in results) == 1
    assert len(budget.attempts()) == 1


def test_unlisted_case_configuration_and_missing_database_refused(tmp_path):
    budget, cases = setup(tmp_path)
    with pytest.raises(ValueError, match="not in frozen"):
        reserve(budget, "f" * 64)
    with pytest.raises(ValueError, match="Configuration"):
        budget.reserve("qualification", cases[0], "structured", "compact-propose", {}, {"x": 1})
    with pytest.raises(ValueError, match="no silent budget reset"):
        AttemptBudget(tmp_path / "missing.sqlite")
    assert budget.attempts() == []


def test_verification_withholds_all_annotation_reasoning_without_losing_facts():
    packet = fixture_packet("WZDX")
    extraction = declared_extraction(packet)
    native = NativeAssessment(
        decision="APPLY",
        operations=[
            {
                "operation": "REPLACE",
                "target_id": packet.prior_claims[0].claim_id,
                "candidate_id": extraction.claims[0].claim_id,
            }
        ],
        preserve_ids=[],
        lifecycle="NONE",
        reference_indices=[],
        reason="ANNOTATOR SECRET REASON",
    )
    assessment = bind_assessment(native, packet, extraction)
    original = {
        "packet": packet.model_dump(mode="json"),
        "assessment": assessment.model_dump(mode="json"),
    }
    presented = verification_payload(original)
    assert "ANNOTATOR SECRET REASON" not in canonical(presented).decode()
    assert "ANNOTATOR SECRET REASON" in canonical(original).decode()
    assert presented["packet"] == original["packet"]
    assert presented["assessment"]["operations"][0]["proposed_claim"] == (
        assessment.operations[0].proposed_claim.model_dump(mode="json")
    )
    assert presented["assessment"]["operations"][0]["citations"]


class CompletedGateway:
    def configuration(self):
        return {
            **ModelConfig(digest="a" * 64, interface="compact-native-v2").model_dump(),
            "provider": "DETERMINISTIC_TEST_ONLY",
        }

    def generate(self, stage, payload, schema, *, timeout, raw_sink):
        if stage == "compact-propose":
            target = payload["packet"]["prior_claims"][0]["claim_id"]
            result = {
                "decision": "APPLY",
                "operations": [
                    {
                        "operation": "REPLACE",
                        "target_id": target,
                        "candidate_id": target,
                    }
                ],
                "preserve_ids": [],
                "lifecycle": "NONE",
                "reference_indices": [],
                "reason": "ANNOTATOR SECRET REASON",
            }
        else:
            assert "ANNOTATOR SECRET REASON" not in canonical(payload).decode()
            result = {
                "verdict": "UNSUPPORTED",
                "reason": "Test disagreement",
                "limitations": "Deterministic test, no model judgment",
            }
        raw_sink(canonical({"done": True, "message": {"content": result}}))
        return result


def test_existing_worker_integration_raw_disagreement_and_no_repeat(tmp_path):
    store = ResearchStore(tmp_path / "research.sqlite")
    budget = AttemptBudget(store.path)
    budget.initialize({"start": "fixed"})
    gateway = BudgetedGateway(CompletedGateway(), budget, "qualification")
    packet = fixture_packet("WZDX")
    budget.register_phase(
        "qualification", [digest(packet.model_dump(mode="json"))], gateway.configuration()
    )
    store.create_catalog("test", packet.prior_claims)
    job = store.enqueue(packet, make_permit(packet, "test", "structured", gateway.configuration()))
    run_worker(store, gateway, max_seconds=10)
    assert store.job(job).status == "REJECTED"
    assert store.catalog("test") == packet.prior_claims
    assert len(budget.attempts()) == len(store.attempts(job)) == 2
    assert all(store.raw(a["id"]) for a in store.attempts(job))
    assert run_worker(store, gateway, max_seconds=10) == []
    assert len(budget.attempts()) == 2


def test_qualification_cases_are_new_valid_source_bound_inputs():
    from saferev.model_runtime.qualification import qualification_packets
    from saferev.research_contract import validate_extraction

    packets = qualification_packets()
    assert len({digest(p.model_dump(mode="json")) for p in packets}) == 4
    for packet in packets:
        assert packet != fixture_packet(packet.context.current_source.family)
        for doc in packet.documents:
            assert doc.source.raw_sha256 == digest({f.field_path: f.text for f in doc.fields})
        extraction = declared_extraction(packet)
        validate_extraction(extraction, packet)
        assert extraction.complete and len(extraction.claims) == 1
        assert extraction.claims[0].claim_id == packet.prior_claims[0].claim_id
    assert packets[0].prior_claims[0].value == declared_extraction(packets[0]).claims[0].value
    assert packets[-1].context.older_context_status == "UNKNOWN"


def test_total_104_cap_across_qualification_and_three_study_methods(tmp_path):
    budget, cases = setup(tmp_path)
    for case in cases:
        for stage in ("compact-propose", "compact-review"):
            done(budget, reserve(budget, case, stage))
    study_cases = [digest({"study": i}) for i in range(16)]
    budget.register_phase("study", study_cases, {})
    for case in study_cases:
        for method in ("reference", "direct", "structured"):
            annotation = "compact-direct" if method == "direct" else "compact-propose"
            for stage in (annotation, "compact-review"):
                done(budget, budget.reserve("study", case, method, stage, {}, {}))
    assert len(AttemptBudget(budget.database).attempts()) == 104
    with pytest.raises(RuntimeError, match="limit exhausted"):
        budget.reserve("study", study_cases[0], "direct", "compact-review", {}, {})


def test_interrupted_worker_retains_prefix_and_budget_after_recovery(tmp_path):
    class InterruptedGateway(CompletedGateway):
        def generate(self, stage, payload, schema, *, timeout, raw_sink):
            raw_sink(b'{"done":false,')
            raise KeyboardInterrupt("simulated interruption")

    store = ResearchStore(tmp_path / "research.sqlite")
    budget = AttemptBudget(store.path)
    budget.initialize({"start": "fixed"})
    gateway = BudgetedGateway(InterruptedGateway(), budget, "qualification")
    packet = fixture_packet("WZDX")
    budget.register_phase(
        "qualification", [digest(packet.model_dump(mode="json"))], gateway.configuration()
    )
    store.create_catalog("test", packet.prior_claims)
    job = store.enqueue(packet, make_permit(packet, "test", "structured", gateway.configuration()))
    with pytest.raises(KeyboardInterrupt):
        run_worker(store, gateway, max_seconds=10)
    store.recover()
    assert store.job(job).status == "INTERRUPTED"
    assert store.raw(store.attempts(job)[0]["id"]) == b'{"done":false,'
    assert budget.attempts()[0]["server_complete"] == 0
    assert run_worker(store, gateway, max_seconds=10) == []
    assert len(budget.attempts()) == 1


def recovery_setup(tmp_path):
    budget, cases = setup(tmp_path)
    for case, stage in [(c, s) for c in cases for s in ("compact-propose", "compact-review")][:5]:
        done(budget, reserve(budget, case, stage))
    new = [digest({"approved_new": i}) for i in range(2)]
    return budget, cases, new


def test_approved_recovery_preserves_old_records_and_counts(tmp_path):
    budget, old, new = recovery_setup(tmp_path)
    with budget._db() as db:
        before = [tuple(r) for r in db.execute("SELECT * FROM week_budget")]
        phase = [tuple(r) for r in db.execute("SELECT * FROM week_phase")]
    attempts = budget.attempts()
    budget.approve_recovery(new, {"revised": True}, "a" * 64)
    recovered = AttemptBudget(budget.database)
    recovered.approve_recovery(new, {"revised": True}, "a" * 64)
    assert recovered.attempts() == attempts
    with recovered._db() as db:
        assert before == [tuple(r) for r in db.execute("SELECT * FROM week_budget")]
        assert phase == [tuple(r) for r in db.execute("SELECT * FROM week_phase")]
    with pytest.raises(ValueError, match="not in frozen"):
        reserve(recovered, old[-1])
    with pytest.raises(ValueError, match="Configuration"):
        reserve(recovered, new[0])
    for case in new:
        for stage in ("compact-propose", "compact-review"):
            done(
                recovered,
                recovered.reserve(
                    "qualification", case, "structured", stage, {}, {"revised": True}
                ),
            )
    assert len(recovered.attempts()) == 9
    with pytest.raises(RuntimeError, match="limit exhausted"):
        recovered.reserve(
            "qualification", new[0], "structured", "compact-propose", {}, {"revised": True}
        )
    with pytest.raises(ValueError, match="differs"):
        recovered.approve_recovery(new, {"revised": False}, "a" * 64)
    with pytest.raises(ValueError, match="fifteen"):
        recovered.register_phase("study", [digest({"study": i}) for i in range(16)], {})


def test_recovery_cannot_extend_wrong_baseline_or_clear_unresolved_call(tmp_path):
    budget, cases = setup(tmp_path)
    new = [digest({"new": i}) for i in range(2)]
    with pytest.raises(ValueError, match="five prior"):
        budget.approve_recovery(new, {}, "a" * 64)
    with pytest.raises(ValueError, match="must be new"):
        budget.approve_recovery(cases[:2], {}, "a" * 64)
    for case, stage in [(c, s) for c in cases for s in ("compact-propose", "compact-review")][:4]:
        done(budget, reserve(budget, case, stage))
    pending = reserve(budget, cases[2])
    budget.finish(pending, b"", 90, "Timeout")
    budget.approve_recovery(new, {}, "a" * 64)
    with pytest.raises(RuntimeError, match="Unresolved"):
        reserve(budget, new[0])
    assert len(budget.attempts()) == 5


def test_timeout_amendment_allows_only_explicit_experiment_repeat(tmp_path):
    budget, _, cases = recovery_setup(tmp_path)
    old_config = {"timeout_seconds": 90, "model": "fixed"}
    new_config = {"timeout_seconds": 180, "model": "fixed"}
    budget.approve_recovery(cases, old_config, "a" * 64)
    first = budget.reserve(
        "qualification", cases[0], "structured", "compact-propose", {}, old_config
    )
    budget.finish(first, b'{"done":true}', 90, "previous experiment failure")
    before = budget.attempts()
    with pytest.raises(ValueError, match="exact recovery"):
        budget.approve_timeout(list(reversed(cases)), new_config, "b" * 64)
    with pytest.raises(ValueError, match="Only approved"):
        budget.approve_timeout(cases, {**new_config, "model": "changed"}, "b" * 64)
    budget.approve_timeout(cases, new_config, "b" * 64)
    assert budget.attempts() == before
    recovered = AttemptBudget(budget.database)
    recovered.approve_timeout(cases, new_config, "b" * 64)
    second = recovered.reserve(
        "qualification", cases[0], "structured", "compact-propose", {}, new_config
    )
    done(recovered, second)
    assert second != first
    assert recovered.attempts()[-1]["case_sha"] != cases[0]
    with pytest.raises(ValueError, match="no resampling"):
        recovered.reserve(
            "qualification", cases[0], "structured", "compact-propose", {}, new_config
        )
    for case, stage in [
        (cases[0], "compact-review"),
        (cases[1], "compact-propose"),
        (cases[1], "compact-review"),
    ]:
        done(
            recovered, recovered.reserve("qualification", case, "structured", stage, {}, new_config)
        )
    assert len(recovered.attempts()) == 10
    with pytest.raises(RuntimeError, match="limit exhausted"):
        recovered.reserve("qualification", cases[0], "structured", "compact-review", {}, new_config)
    with pytest.raises(ValueError, match="differs"):
        recovered.approve_timeout(cases, new_config, "c" * 64)
    assert recovered.attempts()[:6] == before
