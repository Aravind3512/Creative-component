"""C2 synthetic ledger/mock transport checks, never actual cloud qualification."""

import json
import sqlite3
from datetime import UTC, datetime, timedelta
from pathlib import Path

import httpx
import pytest

from saferev.model_runtime.cloud_preparation import CloudPreparationConfig, prepare_request
from saferev.model_runtime.cloud_probe import (
    CloudLedger,
    CloudManifest,
    check_manifest,
    configuration,
    run_case,
)
from saferev.research_contract import ExtractedCatalog, ResearchPacket, canonical, digest
from saferev.research_demo import make_permit
from saferev.research_native import NativeAssessment


@pytest.fixture
def setup(tmp_path):
    source = json.loads(
        Path("outputs/ollama_cloud_c1_preparation_v1/c2_authored_input.json").read_bytes()
    )
    packet = ResearchPacket.model_validate(source["packet"])
    extraction = ExtractedCatalog.model_validate(source["current_extraction"])
    cfg = configuration(simulation=True)
    manifest = CloudManifest(
        packet=packet,
        extraction=extraction,
        configuration=cfg,
        approval_sha256="a" * 64,
        permit=make_permit(packet, "LOCAL_RESEARCH-c2-mock", "structured", cfg).model_copy(
            update={"allow_apply": False}
        ),
    )
    database = tmp_path / "research.sqlite"
    with sqlite3.connect(database) as db:
        db.executescript("""
          CREATE TABLE week_phase (phase TEXT PRIMARY KEY, manifest TEXT);
          CREATE TABLE week_attempt (id TEXT PRIMARY KEY, phase TEXT, case_sha TEXT,
            method TEXT, stage TEXT, request TEXT, started_at TEXT,
            server_complete INTEGER DEFAULT 0, finished_at TEXT, result TEXT,
            UNIQUE(phase,case_sha,method,stage));
        """)
        for i in range(13):
            db.execute(
                "INSERT INTO week_attempt VALUES (?,?,?,?,?,?,?,1,'done',?)",
                (
                    str(i),
                    "qualification",
                    str(i),
                    "structured",
                    "old",
                    "{}",
                    "old",
                    '{"error":null}',
                ),
            )
    ledger = CloudLedger(database, digest(manifest.model_dump(mode="json")))
    ledger.approve(manifest)
    return ledger, manifest


class Responses:
    def __init__(self, failure=None):
        self.failure = failure
        self.requests = []

    def handle(self, request):
        data = json.loads(request.content)
        self.requests.append(data)
        review = "separate LLM verification" in data["messages"][0]["content"]
        if self.failure == "timeout":
            raise httpx.ReadTimeout("SIMULATED unresolved server")
        if self.failure == "http":
            return httpx.Response(404, json={"error": "SIMULATED model unavailable"})
        if review:
            assert "PRIVATE_ANNOTATOR_SENTINEL" not in request.content.decode()
            result = {
                "verdict": "UNCERTAIN",
                "reason": "Mock disagreement",
                "limitations": "Not accuracy",
            }
        else:
            result = {
                "decision": "DEFER",
                "operations": [],
                "preserve_ids": [],
                "lifecycle": "NONE",
                "reference_indices": [],
                "reason": "PRIVATE_ANNOTATOR_SENTINEL",
            }
        if self.failure == "ids":
            result.update(decision="PRESERVE", preserve_ids=["unknown"])
        return httpx.Response(
            200,
            json={
                "model": "gemma4:31b-cloud",
                "done": True,
                "done_reason": "length" if self.failure == "length" else "stop",
                "eval_count": 50,
                "message": {
                    "role": "assistant",
                    "content": "bad" if self.failure == "json" else json.dumps(result),
                },
            },
        )

    def transport(self):
        return httpx.MockTransport(self.handle)


def test_two_stages_raw_accounting_disagreement_and_terminal_resume(setup):
    ledger, manifest = setup
    before = ledger.attempts()
    responses = Responses()
    result = run_case(ledger, transport=responses.transport())
    assert result["operational_pass"] and result["simulation"]
    assert result["verification"]["verdict"] == "UNCERTAIN"
    assert not result["execution_authorized"]
    assert result["before_sha256"] == result["after_sha256"]
    assert len(responses.requests) == 2 and len(ledger.attempts()) == 15
    assert ledger.attempts()[:13] == before
    assert all(r["server_complete"] for r in ledger.attempts())
    assert all(ledger.raw(r["id"]) for r in ledger.attempts()[13:])
    saved = ledger.database.read_bytes()
    assert run_case(ledger, transport=responses.transport()) == result
    assert ledger.database.read_bytes() == saved and len(responses.requests) == 2
    ledger.approve(manifest)
    assert len(ledger.attempts()) == 15


@pytest.mark.parametrize("failure", ["timeout", "http", "ids", "length", "json"])
def test_stop_first_failure_no_retry_or_resume_resampling(setup, failure):
    ledger, _ = setup
    responses = Responses(failure)
    result = run_case(ledger, transport=responses.transport())
    assert not result["operational_pass"] and "verification" not in result
    assert len(responses.requests) == 1 and len(ledger.attempts()) == 14
    assert ledger.attempts()[-1]["server_complete"] == (failure not in {"timeout", "http"})
    assert run_case(ledger, transport=responses.transport()) == result
    assert len(responses.requests) == 1
    with pytest.raises(RuntimeError, match="terminal"):
        ledger.reserve_cloud("compact-review", {})


def test_interrupted_reservation_cannot_redispatch(setup):
    ledger, manifest = setup
    ledger.open_case()
    payload = {
        "packet": manifest.packet.model_dump(mode="json"),
        "current_extraction": manifest.extraction.model_dump(mode="json"),
    }
    request = prepare_request(
        CloudPreparationConfig(), "compact-propose", payload, NativeAssessment.model_json_schema()
    )
    ledger.reserve_cloud("compact-propose", request)
    responses = Responses()
    result = run_case(ledger, transport=responses.transport())
    assert not result["operational_pass"] and not responses.requests
    assert len(ledger.attempts()) == 14 and ledger.attempts()[-1]["finished_at"] is None


def test_completed_annotation_is_recovered_without_redispatch(setup):
    ledger, manifest = setup
    ledger.open_case()
    payload = {
        "packet": manifest.packet.model_dump(mode="json"),
        "current_extraction": manifest.extraction.model_dump(mode="json"),
    }
    request = prepare_request(
        CloudPreparationConfig(), "compact-propose", payload, NativeAssessment.model_json_schema()
    )
    attempt, cached = ledger.reserve_cloud("compact-propose", request)
    assert not cached
    raw = (
        Responses()
        .handle(
            httpx.Request("POST", CloudPreparationConfig().endpoint, content=canonical(request))
        )
        .content
    )
    ledger.append_raw(attempt, raw)
    ledger.finish(attempt, raw, 0.1, None)
    responses = Responses()
    result = run_case(ledger, transport=responses.transport())
    assert result["operational_pass"] and len(responses.requests) == 1
    assert "separate LLM verification" in responses.requests[0]["messages"][0]["content"]
    assert len(ledger.attempts()) == 15


def test_expired_case_window_and_unresolved_backend_block_dispatch(setup):
    ledger, _ = setup
    ledger.open_case()
    with sqlite3.connect(ledger.database) as db:
        db.execute(
            "UPDATE week_cloud_case SET started_at=?",
            ((datetime.now(UTC) - timedelta(seconds=370)).isoformat(),),
        )
    responses = Responses()
    result = run_case(ledger, transport=responses.transport())
    assert not result["operational_pass"] and not responses.requests
    assert len(ledger.attempts()) == 13


def test_stale_permit_changed_input_config_and_external_pin_are_rejected(setup):
    ledger, manifest = setup
    for bad in [
        manifest.model_copy(
            update={"permit": manifest.permit.model_copy(update={"allow_apply": True})}
        ),
        manifest.model_copy(update={"configuration": {**manifest.configuration, "temperature": 1}}),
        manifest.model_copy(
            update={"extraction": manifest.extraction.model_copy(update={"reason": "changed"})}
        ),
    ]:
        with pytest.raises(ValueError):
            check_manifest(bad)
    ledger.expected_manifest_sha256 = "0" * 64
    with pytest.raises(ValueError, match="external pin"):
        ledger.manifest()


def test_simulation_never_uses_live_transport_and_old_rows_are_not_writable(setup):
    ledger, _ = setup
    with pytest.raises(PermissionError, match="mismatch"):
        run_case(ledger)
    with pytest.raises(ValueError, match="owned"):
        ledger.append_raw("0", b"wrong")
    assert len(ledger.attempts()) == 13


def test_duplicate_and_wrong_order_cannot_reserve_extra_calls(setup):
    ledger, manifest = setup
    ledger.open_case()
    with pytest.raises(ValueError, match="order"):
        ledger.reserve_cloud("compact-review", {})
    payload = {
        "packet": manifest.packet.model_dump(mode="json"),
        "current_extraction": manifest.extraction.model_dump(mode="json"),
    }
    request = prepare_request(
        CloudPreparationConfig(), "compact-propose", payload, NativeAssessment.model_json_schema()
    )
    ledger.reserve_cloud("compact-propose", request)
    with pytest.raises(RuntimeError, match="cannot resample"):
        ledger.reserve_cloud("compact-propose", request)
    with pytest.raises(ValueError, match="differs"):
        ledger.reserve_cloud("compact-propose", {})


def test_failed_completed_stage_cannot_advance_directly(setup):
    ledger, _ = setup
    ledger.open_case()
    attempt, _ = ledger.reserve_cloud("compact-propose", {})
    raw = canonical({"done": True, "error": "SIMULATED malformed judgment"})
    ledger.append_raw(attempt, raw)
    ledger.finish(attempt, raw, 0.1, "SIMULATED invalid response")
    with pytest.raises(RuntimeError, match="Earlier C2 stage failed"):
        ledger.reserve_cloud("compact-review", {})
    assert len(ledger.attempts()) == 14


def test_extra_reservation_cannot_exceed_protocol_two_call_bound(setup):
    ledger, _ = setup
    responses = Responses()
    assert run_case(ledger, transport=responses.transport())["operational_pass"]
    # A corrupted RUNNING flag must not open a third call or bypass cumulative caps.
    with sqlite3.connect(ledger.database) as db:
        db.execute("UPDATE week_cloud_case SET status='RUNNING',result=NULL")
    with pytest.raises(ValueError, match="extra calls"):
        ledger.reserve_cloud("compact-propose-extra", {})
    assert len(ledger.attempts()) == 15
