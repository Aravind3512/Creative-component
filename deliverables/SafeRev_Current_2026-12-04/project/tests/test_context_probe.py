"""Q2 deterministic software tests; mock token counts/outputs never qualify a model."""

import json
import sqlite3
from pathlib import Path

import httpx
import pytest

from saferev.model_runtime.context_input import (
    GGUF_SHA,
    MODEL_SHA,
    TOKENIZER_SHA,
    TokenProof,
    dispatch,
    frame_request,
    verify_context,
)
from saferev.model_runtime.context_probe import (
    ContextLedger,
    ContextManifest,
    check_manifest,
    configuration,
    run_case,
)
from saferev.research_contract import ResearchPacket, canonical, digest
from saferev.research_demo import make_permit
from saferev.research_native import declared_extraction
from saferev.source_views.packet import PreparedDomainPacket
from saferev.source_views.pair import DevelopmentPairCertificate


def proof(prompt, count=100):
    return TokenProof(prompt_sha256=digest(prompt), tokenizer_sha256=TOKENIZER_SHA,
                      gguf_sha256=GGUF_SHA, tokens=count, token_ids_sha256=digest([1] * count))


@pytest.fixture
def setup(tmp_path):
    prepared = PreparedDomainPacket.model_validate_json(
        Path("outputs/wzdx_domain_packet_v1/prepared_real.json").read_bytes()
    )
    certificate = DevelopmentPairCertificate.model_validate_json(
        Path("outputs/wzdx_pair_certificate_v1/certificate.json").read_bytes()
    )
    # Synthetic structural pins for bounded software checks, not actual admission.
    files = {}
    for name in ("registry", "index"):
        path = tmp_path / name
        path.write_text("SYNTHETIC " + name)
        import hashlib
        files[str(path)] = hashlib.sha256(path.read_bytes()).hexdigest()
    for admitted in prepared.admissions:
        admitted.proof.registry_path = str(tmp_path / "registry")
        admitted.proof.index_path = str(tmp_path / "index")
    certificate = certificate.model_copy(update={
        "prepared_sha256": digest(prepared.model_dump(mode="json")),
        "registry_sha256": files[str(tmp_path / "registry")],
        "index_sha256": files[str(tmp_path / "index")],
    })
    old = json.loads(Path("outputs/week_one_operational_o1/manifest.json").read_bytes())
    control = ResearchPacket.model_validate(old["plan"]["packets"][0])
    packets = [prepared.draft.packet, control]
    cfg = configuration()
    manifest = ContextManifest(
        configuration=cfg, packets=packets,
        extractions=[prepared.draft.current_extraction, declared_extraction(control)],
        permits=[make_permit(p, f"LOCAL_RESEARCH-q2-software-{i}", "structured", cfg).model_copy(
            update={"allow_apply": False}
        ) for i, p in enumerate(packets)],
        prepared=prepared, certificate=certificate, file_pins=files, approval_sha256="a" * 64,
    )
    database = tmp_path / "research.sqlite"
    with sqlite3.connect(database) as db:
        db.executescript("""
            CREATE TABLE week_phase (phase TEXT PRIMARY KEY, manifest TEXT);
            CREATE TABLE week_attempt (id TEXT PRIMARY KEY, phase TEXT, case_sha TEXT,
                method TEXT, stage TEXT, request TEXT, started_at TEXT,
                server_complete INTEGER DEFAULT 0, finished_at TEXT, result TEXT,
                UNIQUE(phase,case_sha,method,stage));
            CREATE TABLE week_operational (id INTEGER PRIMARY KEY, manifest TEXT);
            CREATE TABLE week_probe_case (status TEXT);
            INSERT INTO week_probe_case VALUES ('PASSED'), ('PASSED');
        """)
        db.execute("INSERT INTO week_operational VALUES (1,?)", (json.dumps(old["plan"]),))
        for i in range(12):
            db.execute("INSERT INTO week_attempt VALUES (?,?,?,?,?,?,?,1,'done',?)", (
                str(i), "qualification", str(i), "structured", "old", "{}", "old",
                '{"error":null}',
            ))
    ledger = ContextLedger(database, digest(manifest.model_dump(mode="json")))
    ledger.approve(manifest)
    return ledger, manifest, tmp_path


class Responses:
    def __init__(self, fail=None, rejected_control=False):
        self.fail, self.rejected_control = fail, rejected_control
        self.requests = []

    def handle(self, request):
        if request.method == "GET":
            return httpx.Response(200, json={"models": [{"name": "qwen3:4b", "digest": MODEL_SHA}]})
        value = json.loads(request.content)
        self.requests.append(value)
        assert value["raw"] and value["keep_alive"] == 0
        assert value["prompt"].endswith("<think>\n\n</think>\n\n")
        if self.fail == "transport":
            raise httpx.ReadTimeout("SIMULATED unresolved timeout")
        review = "UNTRUSTED candidate" in value["prompt"]
        if review:
            assert "SIM_PRIVATE_REASON" not in value["prompt"]
            native = {"verdict": "SUPPORTED", "reason": "Simulated", "limitations": "Not accuracy"}
        else:
            native = {"decision": "DEFER", "operations": [], "preserve_ids": [],
                      "lifecycle": "NONE", "reference_indices": [], "reason": "SIM_PRIVATE_REASON"}
            if self.rejected_control and "authored-recovery-1" in value["prompt"]:
                native.update(decision="APPLY", operations=[{
                    "operation": "REPLACE", "target_id": "authored-recovery-1",
                    "candidate_id": "authored-recovery-1",
                }])
            if self.fail == "unknown":
                native.update(decision="PRESERVE", preserve_ids=["UNKNOWN"])
        return httpx.Response(200, json={
            "done": True, "done_reason": "length" if self.fail == "cap" else "stop",
            "response": "bad JSON" if self.fail == "json" else json.dumps(native),
            "prompt_eval_count": 101 if self.fail == "tokens" else 100, "eval_count": 50,
        })

    def client(self):
        return httpx.Client(transport=httpx.MockTransport(self.handle))


def test_two_mock_cases_cached_resume_no_application_and_rejected_judgment(setup):
    ledger, manifest, _ = setup
    responses = Responses(rejected_control=True)
    with responses.client() as client:
        first = run_case(ledger, 0, proof, client=client, simulation=True)
        second = run_case(ledger, 1, proof, client=client, simulation=True)
        assert first["operational_pass"] and second["operational_pass"]
        assert second["host_binding"] == "REJECTED_NONEXECUTABLE"
        assert second["verification"]["verdict"] == "SUPPORTED"
        assert run_case(ledger, 1, proof, client=client, simulation=True) == second
    assert len(responses.requests) == 4 and len(ledger.attempts()) == 16
    assert all(r["server_complete"] for r in ledger.attempts())
    assert first["before_sha256"] == first["after_sha256"] and not first["execution_authorized"]
    ledger.approve(manifest)  # Same immutable amendment does not reset anything.
    assert len(ledger.attempts()) == 16


@pytest.mark.parametrize("failure", ["unknown", "cap", "json", "tokens", "transport"])
def test_first_failure_retains_raw_stops_stages_and_no_repeat(setup, failure):
    ledger, _, _ = setup
    responses = Responses(failure)
    with responses.client() as client:
        result = run_case(ledger, 0, proof, client=client, simulation=True)
        assert not result["operational_pass"]
        assert run_case(ledger, 0, proof, client=client, simulation=True) == result
        with pytest.raises(RuntimeError):
            run_case(ledger, 1, proof, client=client, simulation=True)
    assert len(responses.requests) == 1 and len(ledger.attempts()) == 13
    row = ledger.attempts()[-1]
    assert row["server_complete"] == (failure != "transport")
    assert bool(ledger.raw(row["id"])) == (failure != "transport")
    with pytest.raises(ValueError, match="pending owned"):
        ledger.append_raw("0", b"cannot alter old row")


def test_context_overflow_fails_before_reservation_and_model_request(setup):
    ledger, _, _ = setup
    responses = Responses()
    with responses.client() as client:
        result = run_case(ledger, 0, lambda text: proof(text, 7681), client=client, simulation=True)
    assert not result["operational_pass"] and "exceeds8192" in result["failure"]
    assert len(ledger.attempts()) == 12 and responses.requests == []


def test_wrong_permit_scope_pins_order_and_manifest_are_rejected(setup):
    ledger, manifest, tmp_path = setup
    with pytest.raises(RuntimeError):
        ledger.open_case(1)
    altered = manifest.model_copy(deep=True)
    altered.permits[0].allow_apply = True
    with pytest.raises(ValueError, match="assessment-only"):
        check_manifest(altered)
    with pytest.raises(ValueError, match="external pin"):
        ContextLedger(ledger.database, "b" * 64).manifest()
    (tmp_path / "registry").write_text("changed custody")
    with pytest.raises(ValueError, match="artifact changed"):
        ledger.manifest()


def test_interrupted_preflight_cannot_resume_or_resample(setup):
    ledger, _, _ = setup

    def interrupted(_):
        raise KeyboardInterrupt("SIMULATED")

    with pytest.raises(KeyboardInterrupt):
        run_case(ledger, 0, interrupted, simulation=True)
    result = run_case(ledger, 0, proof, simulation=True)
    assert not result["operational_pass"] and len(ledger.attempts()) == 12


def test_framed_request_and_proof_are_bound_to_exact_assets_and_no_hidden_template(setup):
    _, manifest, _ = setup
    payload = {"packet": manifest.packets[0].model_dump(mode="json"),
               "current_extraction": manifest.extractions[0].model_dump(mode="json")}
    request = frame_request("compact-propose", payload)
    token_proof = proof(request["prompt"])
    verify_context(request, token_proof)
    assert request["raw"] and canonical(request["format"]).decode() in request["prompt"]
    assert '"NativeOperation"' in request["prompt"]
    with pytest.raises(ValueError, match="differs"):
        verify_context({**request, "prompt": request["prompt"] + " changed"}, token_proof)
    with pytest.raises(ValueError, match="configuration changed"):
        dispatch({**request, "options": {}}, token_proof, timeout=1, raw_sink=lambda _: None)


def test_installed_counter_wire_contract_and_cleanup_without_starting_a_real_process(
    tmp_path, monkeypatch
):
    import importlib.util

    path = Path("outputs/week_one_context_q2/native_tokenizer.py")
    spec = importlib.util.spec_from_file_location("q2_tokenizer_software_test", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    class SimulatedProcess:
        returncode = None

        def poll(self):
            return self.returncode

        def terminate(self):
            self.returncode = 0

        def wait(self, timeout):
            return 0

    class SimulatedSocket:
        def __enter__(self):
            return self

        def __exit__(self, *_):
            pass

        def bind(self, address):
            assert address == ("127.0.0.1", 18081)

    calls = []

    def simulated_response(client, method, url, **kwargs):
        calls.append((method, url, kwargs))
        if method == "GET":
            return b'{"status":"ok"}'
        assert kwargs["json_body"] == {
            "content": "EXACT_PROMPT", "add_special": True,
            "parse_special": True, "with_pieces": False,
        }
        return b'{"tokens":[1,2,3]}'

    monkeypatch.setattr(module, "sha", lambda p: TOKENIZER_SHA if p == module.SERVER else GGUF_SHA)
    monkeypatch.setattr(module.subprocess, "Popen", lambda *a, **k: SimulatedProcess())
    monkeypatch.setattr(module.socket, "socket", lambda: SimulatedSocket())
    monkeypatch.setattr(module, "read_response", simulated_response)
    counter = module.InstalledTokenizer(tmp_path / "counter")
    first = counter("EXACT_PROMPT")
    assert first.tokens == 3 and counter("EXACT_PROMPT") == first and len(calls) == 2
    report = json.loads(next((tmp_path / "counter").rglob("report.json")).read_bytes())
    assert report["owned_process_stopped"] and report["model_calls"] == 0


def test_saved_external_manifest_uses_json_mode_for_strict_embedded_source_bytes(
    setup, monkeypatch
):
    import runpy

    _, manifest, _ = setup
    monkeypatch.syspath_prepend("outputs/week_one_context_q2")
    adapter = runpy.run_path("outputs/week_one_context_q2/launch_json.py")
    serialized = canonical(manifest.model_dump(mode="json"))
    recovered = adapter["load_plan"](json.loads(serialized))
    assert recovered == manifest
    assert canonical(recovered.model_dump(mode="json")) == serialized
    assert isinstance(recovered.prepared.admissions[0].view.data, bytes)
