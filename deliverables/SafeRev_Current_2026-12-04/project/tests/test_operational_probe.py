"""O1 deterministic guard tests; simulated outputs never qualify a real runtime."""

import json
import sqlite3
from pathlib import Path

import pytest

from saferev.model_runtime.budget import AttemptBudget
from saferev.model_runtime.operational_probe import (
    OperationalLedger,
    ProbeManifest,
    candidate_payload,
    probe_configuration,
    run_case,
)
from saferev.model_runtime.response_contract import BoundedResponseGateway
from saferev.research_contract import ResearchPacket, canonical, digest
from saferev.research_demo import make_permit
from saferev.research_model import LocalOllama, ModelConfig
from saferev.research_native import NativeAssessment, declared_extraction


class SimulatedGateway:
    def __init__(self, config, fail=None):
        self.config = config
        self.fail = fail
        self.calls = []

    def configuration(self):
        return self.config

    def generate(self, stage, payload, schema, *, timeout, raw_sink):
        self.calls.append(stage)
        assert "PRIVATE_REASON" not in canonical(payload).decode()
        if self.fail == "interrupt":
            raw_sink(b'{"done":false,')
            raise KeyboardInterrupt("simulated interruption")
        if self.fail == "transport":
            raise TimeoutError("simulated timeout")
        if stage == "compact-review":
            value = {
                "verdict": "SUPPORTED",
                "reason": "Simulated judgment",
                "limitations": "Simulation",
            }
        else:
            claim = payload["packet"]["prior_claims"][0]
            value = {
                "decision": "APPLY",
                "operations": [
                    {
                        "operation": "REPLACE",
                        "target_id": claim["claim_id"],
                        "candidate_id": claim["claim_id"],
                    }
                ],
                "preserve_ids": [],
                "lifecycle": "NONE",
                "reference_indices": [],
                "reason": "PRIVATE_REASON",
            }
            if self.fail == "unknown":
                value["operations"][0]["target_id"] = "INVENTED_ID"
        raw_sink(canonical({"done": True, "message": {"content": value}, "simulation": True}))
        return value


@pytest.fixture
def scenario(tmp_path):
    old = json.loads(Path("outputs/week_one_response_contract_v1/manifest.json").read_bytes())
    packets = [ResearchPacket.model_validate(c["packet"]) for c in old["cases"]]
    config = BoundedResponseGateway(
        LocalOllama(ModelConfig.model_validate(old["model_config"]))
    ).configuration()
    gateway = SimulatedGateway(config)
    frozen = probe_configuration(gateway)
    permits = [
        make_permit(p, f"LOCAL_RESEARCH-o1-test-{i}", "structured", frozen).model_copy(
            update={"allow_apply": False}
        )
        for i, p in enumerate(packets)
    ]
    manifest = ProbeManifest(
        configuration=frozen, packets=packets, permits=permits, approval_sha256="a" * 64
    )
    database = tmp_path / "research.sqlite"
    with sqlite3.connect(database) as db:
        # Minimal old budget tables and eight completed synthetic reservations.
        db.executescript("""
            CREATE TABLE week_attempt (id TEXT PRIMARY KEY, phase TEXT, case_sha TEXT,
                method TEXT, stage TEXT, request TEXT, started_at TEXT,
                server_complete INTEGER DEFAULT 0, finished_at TEXT, result TEXT,
                UNIQUE(phase,case_sha,method,stage));
            CREATE TABLE week_phase (phase TEXT PRIMARY KEY,manifest TEXT);
            CREATE TABLE week_response_contract (id INTEGER PRIMARY KEY,manifest TEXT);
        """)
        prior = {
            "cases": [digest(p.model_dump(mode="json")) for p in packets],
            "configuration": old["gateway_configuration"],
        }
        db.execute("INSERT INTO week_response_contract VALUES (1,?)", (canonical(prior).decode(),))
        for i in range(8):
            db.execute(
                "INSERT INTO week_attempt VALUES (?,?,?,?,?,?,?,?,?,?)",
                (
                    str(i),
                    "qualification",
                    str(i),
                    "structured",
                    "compact-propose",
                    "{}",
                    "old",
                    1,
                    "old",
                    "{}",
                ),
            )
    ledger = OperationalLedger(database, digest(manifest.model_dump(mode="json")))
    ledger.approve(manifest)
    return ledger, gateway, manifest


def test_wrong_semantics_still_verified_but_never_executable_and_no_repeats(scenario):
    ledger, gateway, manifest = scenario
    before = ledger.attempts()
    result = run_case(ledger, gateway, 0)
    assert result["operational_pass"] is True
    assert result["host_binding"] == "REJECTED_NONEXECUTABLE"
    assert result["verification"]["verdict"] == "SUPPORTED"  # Cannot override rejection.
    assert result["execution_authorized"] is False
    assert result["before_sha256"] == result["after_sha256"]
    assert gateway.calls == ["compact-propose", "compact-review"]
    assert run_case(ledger, gateway, 0) == result and len(gateway.calls) == 2
    assert ledger.attempts()[:8] == before
    assert ledger.raw(ledger.attempts()[-2]["id"])
    run_case(ledger, gateway, 1)
    assert len(ledger.attempts()) == 12
    ledger.approve(manifest)  # Idempotent, no reset.
    assert len(ledger.attempts()) == 12
    with pytest.raises(ValueError, match="no resampling"):
        ledger.reserve_probe(1, "compact-review", {})
    with pytest.raises(RuntimeError, match="assessment-only"):
        AttemptBudget(ledger.database).reserve(
            "study", "a" * 64, "structured", "compact-propose", {}, {}
        )


@pytest.mark.parametrize("failure", ["unknown", "transport", "interrupt"])
def test_failed_call_stops_remaining_stages_and_cases_without_resampling(scenario, failure):
    ledger, gateway, _ = scenario
    gateway.fail = failure
    if failure == "interrupt":
        with pytest.raises(KeyboardInterrupt):
            run_case(ledger, gateway, 0)
    else:
        assert run_case(ledger, gateway, 0)["operational_pass"] is False
    assert len(ledger.attempts()) == 9 and gateway.calls == ["compact-propose"]
    with pytest.raises(RuntimeError, match="stopped"):
        run_case(ledger, gateway, 1)
    saved = run_case(ledger, gateway, 0)
    assert saved["operational_pass"] is False and len(gateway.calls) == 1
    if failure == "interrupt":
        assert ledger.raw(ledger.attempts()[-1]["id"]) == b'{"done":false,'


def test_no_reason_leak_and_unchanged_candidate_facts(scenario):
    _, _, manifest = scenario
    packet = manifest.packets[0]
    native = NativeAssessment(
        decision="APPLY",
        operations=[
            {
                "operation": "REPLACE",
                "target_id": packet.prior_claims[0].claim_id,
                "candidate_id": declared_extraction(packet).claims[0].claim_id,
            }
        ],
        preserve_ids=[],
        lifecycle="NONE",
        reference_indices=[],
        reason="PRIVATE_REASON",
    )
    payload = candidate_payload(packet, native)
    assert "PRIVATE_REASON" not in canonical(payload).decode()
    assert payload["assessment"]["operations"][0]["expected_claim"] == packet.prior_claims[
        0
    ].model_dump(mode="json")
    assert payload["assessment"]["operations"][0]["proposed_claim"] == declared_extraction(
        packet
    ).claims[0].model_dump(mode="json")


def test_changed_configuration_frozen_manifest_and_order_are_denied(scenario):
    ledger, gateway, manifest = scenario
    with pytest.raises(RuntimeError, match="order"):
        run_case(ledger, gateway, 1)
    gateway.config = {**gateway.config, "num_predict": 768}
    with pytest.raises(ValueError, match="changed"):
        run_case(ledger, gateway, 0)
    with pytest.raises(ValueError, match="differs"):
        ledger.approve(manifest.model_copy(update={"approval_sha256": "b" * 64}))
    assert len(ledger.attempts()) == 8


def test_manifest_tampering_and_terminal_raw_writes_are_denied(scenario):
    ledger, gateway, manifest = scenario
    run_case(ledger, gateway, 0)
    last = ledger.attempts()[-1]
    with pytest.raises(ValueError, match="pending O1"):
        ledger.append_raw(last["id"], b"replacement")
    changed = manifest.model_dump(mode="json")
    changed["packets"][0]["prior_claims"][0]["value"] = "EDITED"
    with ledger._db() as db:
        db.execute("UPDATE week_operational SET manifest=?", (canonical(changed).decode(),))
    with pytest.raises(ValueError, match="external pin"):
        run_case(ledger, gateway, 1)
    assert len(gateway.calls) == 2


def test_unresolved_backend_blocks_before_dispatch(scenario):
    ledger, gateway, _ = scenario
    with ledger._db() as db:
        db.execute("UPDATE week_attempt SET server_complete=0 WHERE id='7'")
    result = run_case(ledger, gateway, 0)
    assert result["operational_pass"] is False and "unresolved" in result["failure"]
    assert not gateway.calls and len(ledger.attempts()) == 8


def test_shared_worker_lock_blocks_concurrent_probe(scenario):
    import fcntl

    ledger, gateway, _ = scenario
    with ledger.database.with_suffix(".worker.lock").open("a+b") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        with pytest.raises(BlockingIOError):
            run_case(ledger, gateway, 0)
    assert not gateway.calls and len(ledger.attempts()) == 8
