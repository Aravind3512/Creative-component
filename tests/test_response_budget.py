"""Approved schema-experiment controls; deterministic evidence, never model qualification."""

import sqlite3

import pytest
from test_model_budget import CompletedGateway, done, recovery_setup

from saferev.model_runtime.budget import AttemptBudget
from saferev.model_runtime.response_contract import BoundedResponseGateway


def baseline(tmp_path, *, unresolved=False):
    budget, _, cases = recovery_setup(tmp_path)
    old = {"model": "fixed", "timeout_seconds": 90, "num_ctx": 4096, "num_predict": 256}
    budget.approve_recovery(cases, old, "a" * 64)
    attempt = budget.reserve("qualification", cases[0], "structured", "compact-propose", {}, old)
    budget.finish(attempt, b'{"done":true}', 90, "retained previous failure")
    timeout = {**old, "timeout_seconds": 180}
    budget.approve_timeout(cases, timeout, "b" * 64)
    attempt = budget.reserve(
        "qualification", cases[0], "structured", "compact-propose", {}, timeout
    )
    budget.finish(attempt, b"" if unresolved else b'{"done":true}', 90, "retained output limit")
    added = {
        k: v
        for k, v in BoundedResponseGateway(CompletedGateway()).configuration().items()
        if k.startswith("response_contract")
        or k in {"reason_character_cap", "claim_count_cap", "identifier_character_cap"}
    }
    return budget, cases, {**timeout, **added, "budget_gateway_sha256": "c" * 64}


def snapshot(budget):
    with sqlite3.connect(budget.database) as db:
        return {
            table: db.execute(f"SELECT * FROM {table}").fetchall()
            for table in (
                "week_budget",
                "week_phase",
                "week_recovery",
                "week_timeout",
                "week_attempt",
            )
        }


def test_append_preserves_original_contracts_and_all_seven_attempts(tmp_path):
    budget, cases, config = baseline(tmp_path)
    before = snapshot(budget)
    budget.approve_response_contract(cases, config, "d" * 64)
    recovered = AttemptBudget(budget.database)
    recovered.approve_response_contract(cases, config, "d" * 64)
    assert before == snapshot(recovered)
    with pytest.raises(ValueError, match="differs"):
        recovered.approve_response_contract(cases, config, "e" * 64)
    for case in cases:
        for stage in ("compact-propose", "compact-review"):
            done(
                recovered, recovered.reserve("qualification", case, "structured", stage, {}, config)
            )
    assert len(recovered.attempts()) == 11
    assert recovered.attempts()[:7] == budget.attempts()[:7]
    with pytest.raises(RuntimeError, match="limit exhausted"):
        recovered.reserve("qualification", cases[0], "structured", "compact-propose", {}, config)


def test_fixed_order_no_duplicate_and_no_case_substitution(tmp_path):
    budget, cases, config = baseline(tmp_path)
    budget.approve_response_contract(cases, config, "d" * 64)
    for case, stage in [(cases[1], "compact-propose"), (cases[0], "compact-review")]:
        with pytest.raises(ValueError, match="fixed case/stage order"):
            budget.reserve("qualification", case, "structured", stage, {}, config)
    done(
        budget,
        budget.reserve("qualification", cases[0], "structured", "compact-propose", {}, config),
    )
    with pytest.raises(ValueError, match="no resampling"):
        budget.reserve("qualification", cases[0], "structured", "compact-propose", {}, config)
    with pytest.raises(ValueError, match="not in frozen"):
        budget.reserve("qualification", "f" * 64, "structured", "compact-review", {}, config)
    assert len(budget.attempts()) == 8


def test_first_failed_call_blocks_all_remaining_experiment_slots(tmp_path):
    budget, cases, config = baseline(tmp_path)
    budget.approve_response_contract(cases, config, "d" * 64)
    attempt = budget.reserve("qualification", cases[0], "structured", "compact-propose", {}, config)
    budget.finish(attempt, b'{"done":true,"done_reason":"length"}', 90, "Output limit")
    for case, stage in [(cases[0], "compact-review"), (cases[1], "compact-propose")]:
        with pytest.raises(RuntimeError, match="stopped after failed"):
            budget.reserve("qualification", case, "structured", stage, {}, config)
    assert len(budget.attempts()) == 8


def test_amendment_rejects_unapproved_changes_and_unresolved_work(tmp_path):
    budget, cases, config = baseline(tmp_path)
    with pytest.raises(ValueError, match="exact timeout case order"):
        budget.approve_response_contract(list(reversed(cases)), config, "d" * 64)
    with pytest.raises(ValueError, match="Only approved"):
        budget.approve_response_contract(cases, {**config, "num_predict": 768}, "d" * 64)
    with pytest.raises(ValueError, match="short-response contract"):
        budget.approve_response_contract(cases, {**config, "reason_character_cap": 800}, "d" * 64)
    with pytest.raises(ValueError, match="Approval SHA256"):
        budget.approve_response_contract(cases, config, "missing")
    other = tmp_path / "unresolved"
    other.mkdir()
    pending, fixed, configuration = baseline(other, unresolved=True)
    with pytest.raises(RuntimeError, match="Unresolved"):
        pending.approve_response_contract(fixed, configuration, "d" * 64)
    assert len(pending.attempts()) == 7
