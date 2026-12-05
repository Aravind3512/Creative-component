"""Stateful end-to-end and adversarial boundaries for the local research pipeline."""

import json
import sqlite3
import time

import httpx
import pytest
from pydantic import ValidationError

from saferev.claim_contract import ClaimAssessment, ScopedClaim
from saferev.research_contract import (
    ResearchPacket,
    SemanticReview,
    catalog_hash,
    digest,
    guarded_replay,
)
from saferev.research_demo import FAMILIES, AuthoredGateway, fixture_packet, make_permit
from saferev.research_model import LocalOllama, ModelConfig, parse_json
from saferev.research_store import ResearchStore
from saferev.research_worker import run_worker


def setup_job(tmp_path, *, packet=None, method="structured", gateway=None):
    store = ResearchStore(tmp_path / "research.sqlite")
    packet = packet or fixture_packet("WZDX")
    gateway = gateway or AuthoredGateway()
    store.create_catalog("test", packet.prior_claims)
    permit = make_permit(packet, "test", method, gateway.configuration())
    job_id = store.enqueue(packet, permit)
    return store, packet, permit, job_id


def proposed(packet):
    gateway = AuthoredGateway()
    proposal = ClaimAssessment.model_validate(
        gateway.generate(
            "propose",
            {"packet": packet.model_dump(mode="json")},
            {},
            timeout=1,
            raw_sink=lambda b: None,
        )
    )
    review = SemanticReview(
        assessment_sha256=digest(proposal.model_dump(mode="json")),
        verdict="SUPPORTED",
        reason="Authored test check",
        limitations="No independent accuracy measurement",
    )
    return proposal, review


@pytest.mark.parametrize("family", FAMILIES)
@pytest.mark.parametrize(
    "method,status",
    [
        ("preserve-all", "INACTION"),
        ("metadata-only", "DEFERRED"),
        ("direct", "APPLIED"),
        ("structured", "APPLIED"),
        ("replace-all-offline", "OFFLINE_COMPARISON"),
    ],
)
def test_four_source_pipeline_methods_and_raw_history(tmp_path, family, method, status):
    store, packet, _, job_id = setup_job(tmp_path, packet=fixture_packet(family), method=method)
    run_worker(store, AuthoredGateway(), max_seconds=10)
    assert store.job(job_id).status == status
    assert store.transition(job_id) is not None
    saved = ResearchStore(store.path)
    assert saved.job(job_id) == store.job(job_id)
    assert saved.catalog("test")[0].value == ("OPEN" if status == "APPLIED" else "CLOSED")
    attempts = store.attempts(job_id)
    assert len(attempts) == (
        0
        if method in {"preserve-all", "metadata-only"}
        else 1
        if method == "replace-all-offline"
        else 3
    )
    for attempt in attempts:
        assert attempt["status"] == "VALIDATED"
        assert store.raw(str(attempt["id"]))
    assert run_worker(store, AuthoredGateway(), max_seconds=10) == []
    assert packet.prior_claims[0].value == "CLOSED"


def test_stale_queued_job_does_not_apply_twice(tmp_path):
    store, packet, _, first = setup_job(tmp_path)
    second = store.enqueue(
        packet, make_permit(packet, "test", "direct", AuthoredGateway().configuration())
    )
    run_worker(store, AuthoredGateway(), max_jobs=2, max_seconds=10)
    assert store.job(first).status == "APPLIED"
    assert store.job(second).status == "REJECTED"
    assert "stale" in str(store.job(second).outcome)
    assert not store.attempts(second)


def test_duplicate_admission_is_one_job_before_execution(tmp_path):
    store, packet, permit, job_id = setup_job(tmp_path)
    assert store.enqueue(packet, permit) == job_id
    assert len(store.jobs()) == 1


@pytest.mark.parametrize(
    "corruption", ["quote", "scope", "time", "prior", "context", "review", "permit"]
)
def test_guards_reject_without_mutating_any_claim(tmp_path, corruption):
    store, packet, permit, _ = setup_job(tmp_path)
    proposal, review = proposed(packet)
    data = proposal.model_dump(mode="json")
    if corruption == "quote":
        data["operations"][0]["support"]["citations"][0].update(quote="FAKE", end=4)
    elif corruption == "scope":
        data["operations"][0]["proposed_claim"]["geography"]["identifiers"][0]["identifier"] = "B"
    elif corruption == "time":
        data["operations"][0]["proposed_claim"]["validity_periods"][0]["start"] = {
            "status": "UNKNOWN",
            "instant": None,
            "reason": "Not given",
        }
    elif corruption == "prior":
        data["operations"][0]["expected_claim"]["value"] = "WRONG"
    elif corruption == "context":
        data["context"]["older_context_status"] = "UNKNOWN"
        data["context"]["context_reason"] = "Unproven"
    elif corruption == "review":
        review = review.model_copy(update={"assessment_sha256": "a" * 64})
    elif corruption == "permit":
        permit = permit.model_copy(update={"allow_apply": False})
    proposal = ClaimAssessment.model_validate(data)
    if corruption != "review":
        review = review.model_copy(
            update={"assessment_sha256": digest(proposal.model_dump(mode="json"))}
        )
    before = store.catalog("test")
    with pytest.raises(ValueError):
        guarded_replay(packet, proposal, review, permit, before)
    assert store.catalog("test") == before


def test_missing_parent_is_explicit_defer_without_mutation(tmp_path):
    data = fixture_packet("NWS").model_dump(mode="json")
    context = data["context"]
    context["missing_direct_predecessors"] = context["declared_predecessors"]
    context["available_direct_predecessors"] = []
    # Prior provenance still supplies the old document, so this contradiction must fail.
    with pytest.raises(ValidationError, match="contradicts"):
        ResearchPacket.model_validate(data)
    data["prior_claims"] = []
    data["documents"] = [data["documents"][1]]
    packet = ResearchPacket.model_validate(data)
    store, _, _, job_id = setup_job(tmp_path, packet=packet)
    run_worker(store, AuthoredGateway(), max_seconds=10)
    assert store.job(job_id).status == "DEFERRED"
    assert store.catalog("test") == []


def test_cancel_lifecycle_does_not_reopen_or_retract(tmp_path):
    data = fixture_packet("IPAWS").model_dump(mode="json")
    data["context"].update(relation="CANCEL", header_only=True)
    store, _, _, job_id = setup_job(tmp_path, packet=ResearchPacket.model_validate(data))
    run_worker(store, AuthoredGateway(), max_seconds=10)
    job = store.job(job_id)
    assert job.status == "NOT_ASSESSED"
    assert job.outcome["assessment"]["lifecycle"]["action"] == "CANCEL_REFERENCED_ALERT"
    assert store.catalog("test")[0].active and store.catalog("test")[0].value == "CLOSED"


def test_unrelated_claim_preserved_and_atomic_rejection(tmp_path):
    data = fixture_packet("WZDX").model_dump(mode="json")
    extra = dict(data["prior_claims"][0])
    extra.update(claim_id="unrelated", entity="Other Zone")
    extra["geography"] = {
        "status": "KNOWN",
        "identifiers": [{"kind": "geography", "namespace": "authored-zone", "identifier": "B"}],
        "description": None,
        "reason": None,
    }
    data["prior_claims"].append(extra)
    packet = ResearchPacket.model_validate(data)
    store, _, permit, job_id = setup_job(tmp_path, packet=packet)
    proposal, review = proposed(packet)
    after = guarded_replay(packet, proposal, review, permit, store.catalog("test"))
    assert after[1] == packet.prior_claims[1]
    claimed = store.claim_next()
    assert claimed is not None
    with sqlite3.connect(store.path) as db:
        db.execute(
            "CREATE TRIGGER reject_ledger BEFORE INSERT ON research_transition "
            "BEGIN SELECT RAISE(ABORT, 'injected ledger failure'); END;"
        )
    with pytest.raises(sqlite3.IntegrityError):
        store.finish(claimed, "APPLIED", {}, after)
    assert store.catalog("test") == packet.prior_claims
    assert store.job(job_id).status == "RUNNING"
    assert store.transition(job_id) is None


def test_no_resampling_of_interrupted_attempt_and_raw_prefix_survives(tmp_path):
    store, _, _, job_id = setup_job(tmp_path)
    job = store.claim_next()
    attempt_id = store.start_attempt(job_id, "extract", {"input": "original"})
    store.append_raw(attempt_id, b"partial output")
    assert job is not None
    run_worker(store, AuthoredGateway(), max_seconds=10)
    assert store.job(job_id).status == "INTERRUPTED"
    assert store.raw(attempt_id) == b"partial output"
    assert len(store.attempts(job_id)) == 1


def test_resume_between_completed_stages_without_repeating_inference(tmp_path):
    store, packet, _, job_id = setup_job(tmp_path)
    assert store.claim_next()
    gateway = AuthoredGateway()
    value = gateway.generate(
        "extract",
        {"packet": packet.model_dump(mode="json")},
        {},
        timeout=1,
        raw_sink=lambda b: None,
    )
    store.save_artifact(job_id, "extract", value)
    run_worker(store, gateway, max_seconds=10)
    assert store.job(job_id).status == "APPLIED"
    assert [a["stage"] for a in store.attempts(job_id)] == ["propose", "review"]


def test_stop_and_resume_are_explicit_and_bounded(tmp_path):
    store, _, _, job_id = setup_job(tmp_path)
    store.request_stop(True)
    assert run_worker(store, AuthoredGateway(), max_seconds=10) == []
    assert store.job(job_id).status == "PENDING"
    store.request_stop(False)
    assert run_worker(store, AuthoredGateway(), max_jobs=1, max_seconds=10) == [job_id]


class MalformedGateway(AuthoredGateway):
    def generate(self, stage, payload, schema, *, timeout, raw_sink):
        raw_sink(b"{malformed source-presence is not semantic correctness")
        return {"invalid": "schema"}


def test_malformed_attempt_preserved_without_repair_call(tmp_path):
    gateway = MalformedGateway()
    store, _, _, job_id = setup_job(tmp_path, gateway=gateway)
    run_worker(store, gateway, max_seconds=10)
    assert store.job(job_id).status == "FAILED"
    assert len(store.attempts(job_id)) == 1
    attempt = store.attempts(job_id)[0]
    assert attempt["status"] == "FAILED"
    assert store.raw(attempt["id"]).startswith(b"{malformed")
    assert store.catalog("test")[0].value == "CLOSED"


def test_changed_model_configuration_rejects_before_call(tmp_path):
    store, _, _, job_id = setup_job(tmp_path)

    class OtherConfig(AuthoredGateway):
        def configuration(self):
            return {"provider": "different"}

    run_worker(store, OtherConfig(), max_seconds=10)
    assert store.job(job_id).status == "REJECTED"
    assert not store.attempts(job_id)


def test_external_execution_flag_stays_outside_model_output():
    packet = fixture_packet("WZDX")
    proposal, _ = proposed(packet)
    for flag in (True, 1, "false"):
        data = proposal.model_dump()
        data["execution_authorized"] = flag
        with pytest.raises(ValidationError):
            ClaimAssessment.model_validate(data)


def test_real_material_cannot_enter_via_fixture_admission(tmp_path):
    packet = fixture_packet("WZDX").model_copy(update={"material_kind": "REGISTERED_DEVELOPMENT"})
    store = ResearchStore(tmp_path / "research.sqlite")
    store.create_catalog("test", packet.prior_claims)
    permit = make_permit(packet, "test", "structured", AuthoredGateway().configuration())
    with pytest.raises(PermissionError):
        store.enqueue(packet, permit)


def test_model_gateway_retains_invalid_http_body_before_failure(tmp_path, monkeypatch):
    monkeypatch.setattr("saferev.research_model.tempfile.gettempdir", lambda: str(tmp_path))
    config = ModelConfig(digest="a" * 64)
    calls = []

    def handler(request):
        calls.append(str(request.url))
        if request.url.path == "/api/tags":
            return httpx.Response(200, json={"models": [{"name": "qwen3:4b", "digest": "a" * 64}]})
        return httpx.Response(500, content=b"original server failure")

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        gateway = LocalOllama(config, client)
        raw = []
        with pytest.raises(httpx.HTTPStatusError):
            gateway.generate("extract", {}, {}, timeout=2, raw_sink=raw.append)
    assert b"".join(raw) == b"original server failure" and len(calls) == 2


def test_duplicate_json_and_missing_model_are_terminal(tmp_path, monkeypatch):
    monkeypatch.setattr("saferev.research_model.tempfile.gettempdir", lambda: str(tmp_path))
    with pytest.raises(ValueError, match="Duplicate"):
        parse_json('{"decision":"APPLY","decision":"DEFER"}')
    with (
        httpx.Client(
            transport=httpx.MockTransport(lambda r: httpx.Response(200, json={"models": []}))
        ) as client,
        pytest.raises(ValueError, match="missing or changed"),
    ):
        LocalOllama(ModelConfig(digest="a" * 64), client).generate(
            "extract", {}, {}, timeout=1, raw_sink=lambda b: None
        )


def test_worker_process_deadline_retains_failure(tmp_path):
    class SlowGateway(AuthoredGateway):
        def generate(self, stage, payload, schema, *, timeout, raw_sink):
            raw_sink(b"partial before deadline")
            time.sleep(3)
            return {}

    gateway = SlowGateway()
    store, _, _, job_id = setup_job(tmp_path, gateway=gateway)
    # Reserve checks require at least 2 seconds to start a stage.
    run_worker(store, gateway, max_seconds=2.5)
    assert store.job(job_id).status == "FAILED"
    assert store.raw(store.attempts(job_id)[0]["id"]) == b"partial before deadline"


def test_full_expected_state_is_checked_at_commit(tmp_path):
    store, packet, permit, job_id = setup_job(tmp_path)
    claimed = store.claim_next()
    proposal, review = proposed(packet)
    after = guarded_replay(packet, proposal, review, permit, packet.prior_claims)
    mutated = [
        ScopedClaim.model_validate({**packet.prior_claims[0].model_dump(), "value": "OTHER"})
    ]
    with sqlite3.connect(store.path) as db:
        db.execute(
            "UPDATE research_catalog SET claims=?,sha256=? WHERE id=?",
            (
                json.dumps([c.model_dump(mode="json") for c in mutated]),
                catalog_hash(mutated),
                "test",
            ),
        )
    with pytest.raises(ValueError, match="stale"):
        store.finish(claimed, "APPLIED", {}, after)
    assert store.catalog("test") == mutated
    assert store.transition(job_id) is None


def test_duplicate_completed_job_returns_same_receipt_without_reapplication(tmp_path):
    store, packet, permit, job_id = setup_job(tmp_path)
    run_worker(store, AuthoredGateway(), max_seconds=10)
    assert store.enqueue(packet, permit) == job_id
    assert len(store.jobs()) == 1 and store.job(job_id).status == "APPLIED"


def test_valid_quotation_does_not_override_negative_semantic_review(tmp_path):
    store, packet, permit, _ = setup_job(tmp_path)
    proposal, review = proposed(packet)
    wrong = proposal.model_dump()
    wrong["operations"][0]["proposed_claim"]["value"] = "ALL_CLEAR_EVERYWHERE"
    proposal = ClaimAssessment.model_validate(wrong)
    review = SemanticReview(
        assessment_sha256=digest(proposal.model_dump(mode="json")),
        verdict="UNSUPPORTED",
        reason="Value exceeds source scope",
        limitations="Authored counterexample",
    )
    with pytest.raises(ValueError, match="did not support"):
        guarded_replay(packet, proposal, review, permit, packet.prior_claims)
    assert store.catalog("test") == packet.prior_claims


def test_shared_protected_parent_is_denied_before_raw_open(tmp_path, monkeypatch):
    import hashlib

    from test_group_registry import for_split, ingest

    from saferev.group_registry import GroupRegistry
    from saferev.mechanical_groups import MetadataNode
    from saferev.research_admission import admitted_documents
    from saferev.research_contract import DevelopmentProof

    registry = GroupRegistry(tmp_path / "registry" / "events.jsonl")
    dev = for_split("development")
    reserved = for_split("reserved")
    assert dev.fields.raw_sha256 == reserved.fields.raw_sha256
    ingest(registry, [dev, reserved])
    index = tmp_path / "index.jsonl"
    index.write_text(
        "".join(MetadataNode(version=v).model_dump_json() + "\n" for v in (dev, reserved))
    )
    proof = DevelopmentProof(
        registry_path=str(registry.path),
        index_path=str(index),
        index_sha256=hashlib.sha256(index.read_bytes()).hexdigest(),
        record_ids=[dev.record_id],
    )
    with pytest.raises(PermissionError, match="Semantic access blocked"):
        admitted_documents(proof)
    assert registry.events()[-1].data["decision"] == "DENIED"
    assert (registry.path.parent / "REGISTRY_SNAPSHOT.json").exists()


def test_two_model_calls_cannot_overlap(tmp_path, monkeypatch):
    monkeypatch.setattr("saferev.research_model.tempfile.gettempdir", lambda: str(tmp_path))
    config = ModelConfig(digest="a" * 64)

    def handler(request):
        if request.url.path == "/api/tags":
            return httpx.Response(200, json={"models": [{"name": "qwen3:4b", "digest": "a" * 64}]})
        with (
            httpx.Client(transport=httpx.MockTransport(lambda r: httpx.Response(200))) as nested,
            pytest.raises(RuntimeError, match="already active"),
        ):
            LocalOllama(config, nested).generate(
                "extract", {}, {}, timeout=1, raw_sink=lambda b: None
            )
        return httpx.Response(200, json={"done": True, "message": {"content": "{}"}})

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        assert (
            LocalOllama(config, client).generate(
                "extract", {}, {}, timeout=1, raw_sink=lambda b: None
            )
            == {}
        )


def test_compressed_model_inventory_is_bounded_before_inference(tmp_path, monkeypatch):
    import gzip

    monkeypatch.setattr("saferev.research_model.tempfile.gettempdir", lambda: str(tmp_path))
    calls = []

    def handler(request):
        calls.append(request.url.path)
        return httpx.Response(
            200,
            headers={"Content-Encoding": "gzip"},
            stream=httpx.ByteStream(gzip.compress(b"x" * 100001)),
        )

    with (
        httpx.Client(transport=httpx.MockTransport(handler)) as client,
        pytest.raises(httpx.DecodingError),
    ):
        LocalOllama(ModelConfig(digest="a" * 64), client).generate(
            "extract", {}, {}, timeout=2, raw_sink=lambda b: None
        )
    assert calls == ["/api/tags"]
