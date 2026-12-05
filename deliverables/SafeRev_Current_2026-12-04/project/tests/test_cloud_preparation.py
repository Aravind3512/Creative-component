"""C1 mocked cloud contracts only; no actual account, source delivery or inference."""

import json

import httpx
import pytest
from jsonschema import ValidationError

from saferev.model_runtime.cloud_preparation import (
    CloudPreparationConfig,
    OfflineCloudPreparation,
    prepare_request,
    prepare_verification_input,
)
from saferev.model_runtime.study_input import decode_study_input
from saferev.research_contract import canonical
from saferev.research_demo import fixture_packet
from saferev.research_native import NativeAssessment, NativeReview, declared_extraction


@pytest.fixture
def annotation():
    packet = fixture_packet("NWS")
    extraction = declared_extraction(packet)
    payload = {
        "packet": packet.model_dump(mode="json"),
        "current_extraction": extraction.model_dump(mode="json"),
    }
    native = NativeAssessment(
        decision="DEFER",
        operations=[],
        preserve_ids=[],
        lifecycle="NONE",
        reference_indices=[],
        reason="ANNOTATOR_REASON_SENTINEL",
    )
    return packet, extraction, payload, native


def envelope(value):
    return {
        "model": "gemma4:31b-cloud",
        "remote_model": "gemma4:31b",
        "remote_host": "https://ollama.com",
        "done": True,
        "done_reason": "stop",
        "eval_count": 40,
        "message": {"role": "assistant", "content": canonical(value).decode()},
    }


def invoke(payload, value, *, status=200):
    retained, requests = [], []

    def handler(request):
        requests.append(request)
        return httpx.Response(status, content=canonical(value))

    gateway = OfflineCloudPreparation(CloudPreparationConfig(), httpx.MockTransport(handler))
    return gateway, retained, requests


def test_annotation_round_trip_and_cloud_framing_are_explicit(annotation):
    _, _, payload, native = annotation
    raw = envelope(native.model_dump(mode="json"))
    gateway, retained, requests = invoke(payload, raw)
    result = gateway.generate(
        "compact-propose",
        payload,
        NativeAssessment.model_json_schema(),
        timeout=10,
        raw_sink=retained.append,
    )
    assert result == native.model_dump(mode="json")
    assert len(requests) == 1 and str(requests[0].url) == CloudPreparationConfig().endpoint
    sent = json.loads(requests[0].content)
    assert sent["model"] == "gemma4:31b-cloud"
    assert set(sent) == {"model", "stream", "options", "messages"}
    assert set(sent["options"]) == {"temperature", "num_predict"}
    assert "<|im_start|>" not in sent["messages"][0]["content"]
    assert decode_study_input(json.loads(sent["messages"][1]["content"])) == payload
    assert b"".join(retained) == canonical(raw)
    config = gateway.configuration()
    assert config["simulation"] is True and config["actual_model_calls"] == 0
    assert config["live_dispatch_authorized"] is False
    assert config["input_token_fit"] == "UNQUALIFIED_FOR_GEMMA"
    assert config["immutable_weights_pin"] == "NOT_AVAILABLE"


def test_verification_contains_source_and_candidate_facts_but_no_annotation_reason(annotation):
    packet, extraction, _, native = annotation
    payload = prepare_verification_input(packet, extraction, native)
    value = {
        "verdict": "UNCERTAIN",
        "reason": "Missing applicability",
        "limitations": "Model judgment only",
    }
    gateway, retained, requests = invoke(payload, envelope(value))
    result = gateway.generate(
        "compact-review",
        payload,
        NativeReview.model_json_schema(),
        timeout=10,
        raw_sink=retained.append,
    )
    assert result == value and retained
    sent = json.loads(requests[0].content)
    assert "ANNOTATOR_REASON_SENTINEL" not in str(sent)
    assert payload["packet"] == packet.model_dump(mode="json")
    assert payload["assessment"]["decision"] == "DEFER"


@pytest.mark.parametrize("change", ["reason", "host_verdict", "snapshot"])
def test_verification_rejects_leaked_reason_or_altered_candidate_facts(annotation, change):
    packet, extraction, _, native = annotation
    native = native.model_copy(
        update={"decision": "PRESERVE", "preserve_ids": [packet.prior_claims[0].claim_id]}
    )
    payload = prepare_verification_input(packet, extraction, native)
    if change == "reason":
        payload["assessment"]["reason"] = native.reason
    elif change == "host_verdict":
        payload["host_rejection"] = "saved answer"
    else:
        payload["assessment"]["preserved_claims"][0]["value"] = "FORGED"
    with pytest.raises(ValueError):
        prepare_request(
            CloudPreparationConfig(), "compact-review", payload, NativeReview.model_json_schema()
        )


@pytest.mark.parametrize(
    "change",
    [
        "incomplete",
        "capped",
        "fallback",
        "remote",
        "tools",
        "tokens",
        "fences",
        "unknown_id",
        "duplicate_key",
        "missing_stop",
    ],
)
def test_bad_responses_keep_raw_and_never_retry(annotation, change):
    packet, _, payload, native = annotation
    raw = envelope(native.model_dump(mode="json"))
    if change == "incomplete":
        raw["done"] = False
    elif change == "capped":
        raw["done_reason"] = "length"
    elif change == "fallback":
        raw["model"] = "qwen3:4b"
    elif change == "remote":
        raw["remote_host"] = "https://other.example"
    elif change == "tools":
        raw["message"]["tool_calls"] = [{"function": "run"}]
    elif change == "tokens":
        raw["eval_count"] = 513
    elif change == "fences":
        raw["message"]["content"] = "```json\n{}\n```"
    elif change == "duplicate_key":
        raw["message"]["content"] = '{"decision":"APPLY","decision":"DEFER"}'
    elif change == "missing_stop":
        del raw["done_reason"]
    else:
        value = native.model_dump(mode="json")
        value["operations"] = [
            {
                "operation": "REPLACE",
                "target_id": packet.prior_claims[0].claim_id,
                "candidate_id": "UNKNOWN_ID",
            }
        ]
        raw["message"]["content"] = canonical(value).decode()
    gateway, retained, requests = invoke(payload, raw)
    with pytest.raises((ValueError, ValidationError)):
        gateway.generate(
            "compact-propose",
            payload,
            NativeAssessment.model_json_schema(),
            timeout=10,
            raw_sink=retained.append,
        )
    assert len(requests) == 1 and b"".join(retained) == canonical(raw)


@pytest.mark.parametrize("status", [401, 403, 429, 500, 302])
def test_http_errors_are_retained_without_auth_changes_fallback_or_retry(annotation, status):
    _, _, payload, _ = annotation
    gateway, retained, requests = invoke(payload, {"error": "SIMULATED_FAILURE"}, status=status)
    with pytest.raises(httpx.HTTPStatusError):
        gateway.generate(
            "compact-propose",
            payload,
            NativeAssessment.model_json_schema(),
            timeout=10,
            raw_sink=retained.append,
        )
    assert len(requests) == 1 and retained


def test_live_transport_and_unchecked_config_cannot_enable_dispatch():
    with pytest.raises(PermissionError):
        OfflineCloudPreparation(CloudPreparationConfig(), object())
    config = CloudPreparationConfig().model_copy(update={"live_dispatch_authorized": True})
    with pytest.raises(ValueError):
        OfflineCloudPreparation(config, httpx.MockTransport(lambda r: httpx.Response(200)))


def test_extra_reference_answers_and_oversized_source_are_rejected_before_transport(annotation):
    _, _, payload, _ = annotation
    with pytest.raises(ValueError, match="only source"):
        prepare_request(
            CloudPreparationConfig(),
            "compact-propose",
            {**payload, "reference_answers": "LEAK"},
            NativeAssessment.model_json_schema(),
        )
    payload["packet"]["documents"][0]["fields"].append(
        {"field_path": "extra", "field_index": 0, "text": "x" * 20001}
    )
    with pytest.raises(ValueError, match="character bound"):
        prepare_request(
            CloudPreparationConfig(),
            "compact-propose",
            payload,
            NativeAssessment.model_json_schema(),
        )


def test_mock_timeout_preserves_prefix_and_never_retries(annotation):
    _, _, payload, _ = annotation
    calls, retained = [], []

    class Interrupted(httpx.SyncByteStream):
        def __iter__(self):
            yield b"partial raw response"
            raise httpx.ReadTimeout("SIMULATED")

    def handler(request):
        calls.append(request)
        return httpx.Response(200, stream=Interrupted())

    gateway = OfflineCloudPreparation(CloudPreparationConfig(), httpx.MockTransport(handler))
    with pytest.raises(httpx.ReadTimeout):
        gateway.generate(
            "compact-propose",
            payload,
            NativeAssessment.model_json_schema(),
            timeout=10,
            raw_sink=retained.append,
        )
    assert len(calls) == 1 and b"".join(retained) == b"partial raw response"


def test_output_byte_bound_and_elapsed_deadline_are_rejections(annotation, monkeypatch):
    import saferev.model_runtime.cloud_preparation as module

    _, _, payload, native = annotation
    oversized = envelope(native.model_dump(mode="json"))
    oversized["message"]["content"] = "x" * 16385
    gateway, retained, requests = invoke(payload, oversized)
    with pytest.raises(ValueError, match="content exceeds"):
        gateway.generate(
            "compact-propose",
            payload,
            NativeAssessment.model_json_schema(),
            timeout=10,
            raw_sink=retained.append,
        )
    assert requests and retained
    clock = [0.0]
    monkeypatch.setattr(module.time, "monotonic", lambda: clock[0])

    def handler(request):
        clock[0] = 2
        return httpx.Response(200, content=canonical(envelope(native.model_dump(mode="json"))))

    retained = []
    gateway = OfflineCloudPreparation(CloudPreparationConfig(), httpx.MockTransport(handler))
    with pytest.raises(TimeoutError, match="deadline exceeded"):
        gateway.generate(
            "compact-propose",
            payload,
            NativeAssessment.model_json_schema(),
            timeout=1,
            raw_sink=retained.append,
        )
    assert retained


def test_preparation_is_not_accepted_as_a_live_or_domain_gateway(annotation):
    from saferev.source_views.workflow import _configuration

    _, _, payload, native = annotation
    gateway, _, _ = invoke(payload, envelope(native.model_dump(mode="json")))
    with pytest.raises(PermissionError):
        _configuration(gateway.configuration())


def test_raw_response_limit_retains_only_bounded_prefix(annotation):
    _, _, payload, _ = annotation
    retained = []

    class Oversized(httpx.SyncByteStream):
        def __iter__(self):
            yield b'{"message":'
            yield b"x" * 1_000_001

    gateway = OfflineCloudPreparation(
        CloudPreparationConfig(),
        httpx.MockTransport(lambda r: httpx.Response(200, stream=Oversized())),
    )
    with pytest.raises(httpx.DecodingError):
        gateway.generate(
            "compact-propose",
            payload,
            NativeAssessment.model_json_schema(),
            timeout=10,
            raw_sink=retained.append,
        )
    prefix = b"".join(retained)
    assert prefix.startswith(b'{"message":')
    assert len(prefix) <= CloudPreparationConfig().max_response_bytes
