"""Versioned runtime checks with deterministic transport, not model qualification."""

import json

import httpx
import pytest
from test_model_budget import CompletedGateway

from saferev.model_runtime.budget import AttemptBudget, BudgetedGateway
from saferev.research_contract import digest
from saferev.research_demo import fixture_packet, make_permit
from saferev.research_model import LocalOllama, ModelConfig
from saferev.research_store import ResearchStore
from saferev.research_worker import run_worker


def config():
    return ModelConfig(
        digest="a" * 64, interface="compact-lowmem-v3", num_ctx=4096, num_predict=256
    )


def test_context_reduction_is_only_available_in_pinned_new_interface():
    for interface in ("scoped-v1", "compact-native-v2"):
        with pytest.raises(ValueError, match="Historical interfaces"):
            ModelConfig(digest="a" * 64, interface=interface, num_ctx=4096)
    with pytest.raises(ValueError, match="context4096/output256"):
        ModelConfig(digest="a" * 64, interface="compact-lowmem-v3")
    assert config().num_ctx == 4096


def test_new_gateway_declares_zero_based_sources_and_retains_output_limit(tmp_path, monkeypatch):
    monkeypatch.setattr("saferev.research_model.tempfile.gettempdir", lambda: str(tmp_path))
    requests = []
    raw = []

    def handler(request):
        if request.url.path == "/api/tags":
            return httpx.Response(200, json={"models": [{"name": "qwen3:4b", "digest": "a" * 64}]})
        requests.append(json.loads(request.content))
        return httpx.Response(
            200, json={"done": True, "done_reason": "length", "message": {"content": "{}"}}
        )

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        gateway = LocalOllama(config(), client)
        with pytest.raises(ValueError, match="output limit"):
            gateway.generate(
                "compact-review",
                {"packet": fixture_packet("NWS").model_dump(mode="json")},
                {},
                timeout=2,
                raw_sink=raw.append,
            )
    sent = requests[0]
    assert sent["options"] == {"temperature": 0, "num_ctx": 4096, "num_predict": 256}
    assert "sources[0], the FIRST entry" in sent["messages"][0]["content"]
    assert isinstance(json.loads(sent["messages"][1]["content"])["sources"], list)
    assert b'"done_reason":"length"' in b"".join(raw)
    assert len(requests) == 1


def test_new_interface_uses_two_stage_existing_worker(tmp_path):
    class NewGateway(CompletedGateway):
        def configuration(self):
            return {**config().model_dump(), "provider": "DETERMINISTIC_TEST_ONLY"}

    store = ResearchStore(tmp_path / "research.sqlite")
    budget = AttemptBudget(store.path)
    budget.initialize({"test": True})
    gateway = BudgetedGateway(NewGateway(), budget, "qualification")
    packet = fixture_packet("WZDX")
    budget.register_phase(
        "qualification", [digest(packet.model_dump(mode="json"))], gateway.configuration()
    )
    store.create_catalog("new", packet.prior_claims)
    job = store.enqueue(packet, make_permit(packet, "new", "structured", gateway.configuration()))
    run_worker(store, gateway, max_seconds=10)
    assert store.job(job).status == "REJECTED"
    assert [a["stage"] for a in store.attempts(job)] == ["compact-propose", "compact-review"]
    assert store.catalog("new") == packet.prior_claims
