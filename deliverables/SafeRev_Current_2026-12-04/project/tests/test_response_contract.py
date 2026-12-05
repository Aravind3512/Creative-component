"""Offline output-contract checks; mock calls are not actual model qualification."""

import copy
import json

import httpx
import pytest
from jsonschema import Draft202012Validator
from jsonschema.exceptions import ValidationError
from test_model_budget import CompletedGateway

from saferev.model_runtime.budget import AttemptBudget, BudgetedGateway
from saferev.model_runtime.response_contract import BoundedResponseGateway, bounded_native_schema
from saferev.research_contract import digest
from saferev.research_demo import fixture_packet, make_permit
from saferev.research_model import LocalOllama, ModelConfig
from saferev.research_native import NativeAssessment, NativeReview, declared_extraction
from saferev.research_store import ResearchStore
from saferev.research_worker import run_worker


def payload():
    packet = fixture_packet("WZDX")
    return {
        "packet": packet.model_dump(mode="json"),
        "current_extraction": declared_extraction(packet).model_dump(mode="json"),
    }


def test_short_schema_preserves_input_and_all_decision_options():
    supplied = payload()
    schema = NativeAssessment.model_json_schema()
    original = copy.deepcopy(schema)
    bounded = bounded_native_schema("compact-propose", supplied, schema)
    assert schema == original
    assert bounded["properties"]["reason"]["maxLength"] == 80
    assert bounded["properties"]["decision"] == original["properties"]["decision"]
    op = bounded["$defs"]["NativeOperation"]["properties"]
    assert op["target_id"]["enum"] == [None, supplied["packet"]["prior_claims"][0]["claim_id"]]
    assert op["candidate_id"]["enum"] == [
        None,
        supplied["current_extraction"]["claims"][0]["claim_id"],
    ]
    assert bounded["properties"]["operations"]["maxItems"] == 2


def test_disjoint_removal_and_addition_remain_representable():
    supplied = payload()
    candidate = supplied["current_extraction"]["claims"][0]
    candidate["claim_id"] = "new-current-claim"
    schema = bounded_native_schema(
        "compact-propose", supplied, NativeAssessment.model_json_schema()
    )
    assessment = {
        "decision": "APPLY",
        "operations": [
            {
                "operation": "RETRACT",
                "target_id": supplied["packet"]["prior_claims"][0]["claim_id"],
                "candidate_id": None,
            },
            {"operation": "ADD", "target_id": None, "candidate_id": candidate["claim_id"]},
        ],
        "preserve_ids": [],
        "lifecycle": "NONE",
        "reference_indices": [],
        "reason": "Disjoint removal and addition remain expressible; support checked separately.",
    }
    Draft202012Validator(schema).validate(assessment)
    NativeAssessment.model_validate(assessment)


def test_bounded_request_raw_retention_and_no_silent_repair(tmp_path, monkeypatch):
    monkeypatch.setattr("saferev.research_model.tempfile.gettempdir", lambda: str(tmp_path))
    calls = []

    def handler(request):
        if request.url.path == "/api/tags":
            return httpx.Response(200, json={"models": [{"name": "qwen3:4b", "digest": "a" * 64}]})
        sent = json.loads(request.content)
        calls.append(sent)
        assert sent["format"]["properties"]["reason"]["maxLength"] == 80
        assert sent["format"]["properties"]["limitations"]["maxLength"] == 80
        body = {"verdict": "UNCERTAIN", "reason": "x" * 81, "limitations": "Incomplete support"}
        return httpx.Response(
            200,
            json={"done": True, "done_reason": "stop", "message": {"content": json.dumps(body)}},
        )

    raw = []
    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        gateway = BoundedResponseGateway(
            LocalOllama(
                ModelConfig(
                    digest="a" * 64,
                    interface="compact-lowmem-v3",
                    num_ctx=4096,
                    num_predict=256,
                    timeout_seconds=180,
                ),
                client,
            )
        )
        with pytest.raises(ValidationError):
            gateway.generate(
                "compact-review",
                {"packet": payload()["packet"]},
                NativeReview.model_json_schema(),
                timeout=2,
                raw_sink=raw.append,
            )
    assert len(calls) == 1 and b'"done":true' in b"".join(raw)
    assert ("x" * 81).encode() in b"".join(raw)


def test_old_worker_two_stages_accepts_adapter_without_core_changes(tmp_path):
    store = ResearchStore(tmp_path / "research.sqlite")
    budget = AttemptBudget(store.path)
    budget.initialize({"test": True})
    gateway = BudgetedGateway(BoundedResponseGateway(CompletedGateway()), budget, "qualification")
    packet = fixture_packet("WZDX")
    budget.register_phase(
        "qualification", [digest(packet.model_dump(mode="json"))], gateway.configuration()
    )
    store.create_catalog("test", packet.prior_claims)
    job = store.enqueue(packet, make_permit(packet, "test", "structured", gateway.configuration()))
    run_worker(store, gateway, max_seconds=10)
    assert store.job(job).status == "REJECTED"
    assert len(budget.attempts()) == 2 and all(
        a["status"] == "VALIDATED" for a in store.attempts(job)
    )
    assert store.catalog("test") == packet.prior_claims
    assert gateway.configuration()["response_contract"] == "native-short-explanations-v1"


def test_contract_never_truncates_oversized_claim_ids_or_substitutes_schema():
    supplied = payload()
    supplied["packet"]["prior_claims"][0]["claim_id"] = "x" * 161
    with pytest.raises(ValueError, match="bound exceeded"):
        bounded_native_schema("compact-propose", supplied, NativeAssessment.model_json_schema())
    with pytest.raises(ValueError, match="Unsupported"):
        bounded_native_schema("compact-propose", payload(), {"type": "object"})


def test_empty_target_set_and_review_keep_defer_and_uncertainty_available():
    data = payload()
    data["packet"]["prior_claims"] = []
    data["packet"]["prior_inventory_complete"] = False
    data["packet"]["inventory_reason"] = "No established prior targets"
    schema = bounded_native_schema("compact-propose", data, NativeAssessment.model_json_schema())
    assert schema["properties"]["preserve_ids"]["maxItems"] == 0
    assert "DEFER" in schema["properties"]["decision"]["enum"]
    review = bounded_native_schema(
        "compact-review", {"packet": data["packet"]}, NativeReview.model_json_schema()
    )
    assert review["properties"]["verdict"]["enum"] == ["SUPPORTED", "UNSUPPORTED", "UNCERTAIN"]
