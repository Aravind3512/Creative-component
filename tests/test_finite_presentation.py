"""Finite presentation admission and one selected WZDx revision, without live calls."""

import hashlib
import json
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from saferev.operations import finite_demo
from saferev.operations.contracts import Annotation, Verification, WorkItem
from saferev.operations.demo import authored_source
from saferev.operations.domain import expected_partition
from saferev.operations.finite_model import FiniteCallLedger, FiniteDemoPlan, RuntimeOptions
from saferev.operations.model_io import Stage, build_request
from saferev.research_contract import digest


def _pair(tmp_path: Path) -> tuple[Path, Path]:
    admissions = []
    witnesses = []
    views = []
    for version in (1, 2):
        observation, raw = authored_source("WZDX", version)
        sha = hashlib.sha256(raw).hexdigest()
        views.append(sha)
        admissions.append(
            {
                "admission_status": "REGISTERED_DEVELOPMENT_FEATURE",
                "proof": {"record_id": f"authored-{version}"},
                "view": {
                    "data": raw.decode(),
                    "derived_sha256": sha,
                    "binding": {"feature_sha256": sha},
                },
            }
        )
        witnesses.append(
            {
                "record_id": f"authored-{version}",
                "feature_sha256": sha,
                "finished": observation.collected_at.isoformat(),
            }
        )
    packet = {"version": "wzdx-prepared-development-packet-v1", "admissions": admissions}
    certificate = {
        "version": "wzdx-bounded-development-pair-v1",
        "eligible_for_bounded_development_assessment": True,
        "prepared_sha256": digest(packet),
        "source_view_sha256": views,
        "ordered_observations": [witnesses[0], witnesses[0], *([witnesses[1]] * 4)],
    }
    packet_path, certificate_path = tmp_path / "pair.json", tmp_path / "certificate.json"
    packet_path.write_text(json.dumps(packet))
    certificate_path.write_text(json.dumps(certificate))
    return certificate_path, packet_path


def _plan(tmp_path: Path) -> tuple[FiniteDemoPlan, Path, Path, Path]:
    certificate, packet = _pair(tmp_path)
    binary = tmp_path / "ollama"
    binary.write_bytes(b"AUTHORED TEST BINARY")
    now = datetime.now(UTC)
    plan = FiniteDemoPlan(
        starts_at=now - timedelta(minutes=1),
        ends_at=now + timedelta(minutes=30),
        runtime_binary_sha256=hashlib.sha256(binary.read_bytes()).hexdigest(),
        model_digest="a" * 64,
        options=RuntimeOptions(model="qwen3:4b", num_ctx=4096, num_predict=256),
        pair_certificate_sha256=hashlib.sha256(certificate.read_bytes()).hexdigest(),
        pair_packet_sha256=hashlib.sha256(packet.read_bytes()).hexdigest(),
        slurm_account="f2026.coms.5990.01",
        slurm_partition="instruction",
        slurm_qos="instruction",
        gpu_type="a100-pcie",
        max_job_minutes=30,
        max_call_seconds=30,
    )
    return plan, binary, certificate, packet


class FakeRuntime:
    """Deterministic test transport; only production PinnedOllama opens HTTP."""

    fail_last = False

    def __init__(self, plan: FiniteDemoPlan, binary: Path) -> None:
        assert binary.is_file()
        self.plan = plan

    def check_model(self) -> None:
        return None

    def call(
        self,
        item: WorkItem,
        stage: Stage,
        ledger: FiniteCallLedger,
        phase: str,
        *,
        candidate: Annotation | None = None,
        extra_sink=None,
    ) -> Annotation | Verification:
        request = build_request(stage, item, self.plan.options, candidate=candidate)
        call_id = ledger.reserve(phase, stage, request)
        raw = b"AUTHORED MODEL TRANSPORT RESPONSE"
        ledger.append_raw(call_id, raw)
        if extra_sink:
            extra_sink(raw)
        if stage == "annotation":
            result: Annotation | Verification = expected_partition(item)
        else:
            assert candidate is not None
            result = Verification(
                annotation_sha256=digest(candidate.model_dump(mode="json")),
                verdict="SUPPORTED"
                if not item.blockers or phase == "real_wzdx" or self.fail_last
                else "UNSUPPORTED",
                reason="Authored test response",
            )
        ledger.finish(call_id, result, backend_complete=True)
        return result


def test_qualification_then_real_pair_is_bounded_and_source_derived(tmp_path, monkeypatch):
    plan, binary, certificate, packet = _plan(tmp_path)
    monkeypatch.setenv("SLURM_JOB_ID", "1001")
    monkeypatch.setenv("SLURM_JOB_ACCOUNT", plan.slurm_account)
    monkeypatch.setenv("SLURM_JOB_PARTITION", plan.slurm_partition)
    monkeypatch.setenv("SLURM_GPUS_ON_NODE", "1")
    monkeypatch.setattr(finite_demo, "PinnedOllama", FakeRuntime)
    ledger = FiniteCallLedger.create(tmp_path / "calls.sqlite", plan)
    receipt = finite_demo.qualify(plan, binary, ledger)
    assert receipt["qualified"] is True
    assert len(receipt["calls"]) == 8
    monkeypatch.setenv("SLURM_JOB_ID", "1002")
    snapshot = finite_demo.run_real_pair(
        plan, binary, ledger, certificate, packet, tmp_path / "op.sqlite", tmp_path / "public.json"
    )
    assert ledger.qualified() and len(ledger.receipt()["calls"]) == 10
    assert snapshot.qualification == "QUALIFIED"
    assert len(snapshot.records) == 1
    row = snapshot.records[0]
    assert row.material == "OPERATIONAL_CAPTURE" and row.status == "APPLIED"
    assert row.changed == ["end_date"]
    assert row.preserved == ["event_status", "start_date", "vehicle_impact"]
    assert row.prior["end_date"] != row.recorded["end_date"]
    with pytest.raises(FileExistsError):
        finite_demo.run_real_pair(
            plan,
            binary,
            ledger,
            certificate,
            packet,
            tmp_path / "op.sqlite",
            tmp_path / "second.json",
        )


def test_wrong_final_verifier_cannot_promote_qualification(tmp_path, monkeypatch):
    plan, binary, certificate, packet = _plan(tmp_path)
    monkeypatch.setenv("SLURM_JOB_ID", "1001")
    monkeypatch.setenv("SLURM_JOB_ACCOUNT", plan.slurm_account)
    monkeypatch.setenv("SLURM_JOB_PARTITION", plan.slurm_partition)
    monkeypatch.setenv("SLURM_GPUS_ON_NODE", "1")
    FakeRuntime.fail_last = True
    monkeypatch.setattr(finite_demo, "PinnedOllama", FakeRuntime)
    ledger = FiniteCallLedger.create(tmp_path / "calls.sqlite", plan)
    try:
        with pytest.raises(ValueError, match="verifier failed"):
            finite_demo.qualify(plan, binary, ledger)
        assert not ledger.qualified()
        with pytest.raises(PermissionError):
            finite_demo.run_real_pair(
                plan,
                binary,
                ledger,
                certificate,
                packet,
                tmp_path / "op.sqlite",
                tmp_path / "public.json",
            )
    finally:
        FakeRuntime.fail_last = False


def test_tampered_pair_fails_before_private_store_creation(tmp_path):
    plan, _, certificate, packet = _plan(tmp_path)
    packet.write_text(packet.read_text().replace("AUTHORED-ROAD-1", "OTHER-ROAD-1"))
    with pytest.raises(ValueError, match="packet bytes differ"):
        finite_demo.read_certified_pair(plan, certificate, packet)
    assert not (tmp_path / "op.sqlite").exists()


def test_login_node_cannot_reserve_model_call(tmp_path, monkeypatch):
    plan, _, _, _ = _plan(tmp_path)
    ledger = FiniteCallLedger.create(tmp_path / "calls.sqlite", plan)
    monkeypatch.delenv("SLURM_JOB_ID", raising=False)
    with pytest.raises(PermissionError, match="Slurm job allocation"):
        ledger.reserve("changed", "annotation", {"model": "qwen3:4b"})
    assert ledger.receipt()["calls"] == []
