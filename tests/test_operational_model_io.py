"""Operational model boundaries use local authored inputs; no dispatch/qualification."""

import gzip
import json
from datetime import UTC, datetime

import httpx
import pytest

from saferev.operations.contracts import Verification
from saferev.operations.demo import authored_source
from saferev.operations.domain import expected_partition
from saferev.operations.model_io import (
    ResponseFailure,
    RuntimeOptions,
    build_request,
    read_response,
)
from saferev.operations.store import OperationalStore
from saferev.research_contract import digest


@pytest.fixture
def item(tmp_path):
    store = OperationalStore.create(tmp_path / "model.sqlite")
    store.ingest(authored_source("NWS", 1)[0])
    return store.claim(datetime.now(UTC))


def envelope(content, **updates):
    return json.dumps(
        {
            "model": "AUTHORED-TEST:1",
            "done": True,
            "done_reason": "stop",
            "message": {"role": "assistant", "content": content},
            **updates,
        }
    ).encode()


def test_verifier_input_withholds_reason_and_host_authority(item):
    candidate = expected_partition(item).model_copy(update={"reason": "PRIVATE_ANNOTATOR_REASON"})
    options = RuntimeOptions(model="AUTHORED-TEST:1", num_ctx=4096, num_predict=256)
    request = build_request("verification", item, options, candidate=candidate)
    text = request["messages"][1]["content"]
    payload = json.loads(text)
    assert "PRIVATE_ANNOTATOR_REASON" not in text
    assert item.lease not in text and item.job_id not in text
    assert payload["observation"] == item.observation.model_dump(mode="json")
    assert payload["annotation_sha256"] == digest(candidate.model_dump(mode="json"))
    candidate.changed.append("MUTATED")
    assert "MUTATED" not in text
    with pytest.raises(ValueError):
        build_request("annotation", item, options, candidate=candidate)
    with pytest.raises(ValueError):
        build_request("verification", item, options)


def test_complete_envelope_is_retained_before_validation(item):
    result = expected_partition(item)
    raw = envelope(result.model_dump_json())
    saved = []
    assert (
        read_response(
            httpx.Response(200, content=raw),
            "annotation",
            model="AUTHORED-TEST:1",
            sink=saved.append,
        )
        == result
    )
    assert b"".join(saved) == raw


@pytest.mark.parametrize("content", ['{"changed":NaN}', '{"reason":"a","reason":"b"}', "[]"])
def test_terminal_malformed_content_is_not_unknown_backend_completion(content):
    raw, saved = envelope(content), []
    with pytest.raises(ResponseFailure) as error:
        read_response(
            httpx.Response(200, content=raw),
            "annotation",
            model="AUTHORED-TEST:1",
            sink=saved.append,
        )
    assert error.value.backend_complete is True
    assert b"".join(saved) == raw


@pytest.mark.parametrize(
    "updates,complete",
    [
        ({"done": False}, False),
        ({"done": "true"}, False),
        ({"done_reason": "length"}, True),
        ({"done_reason": None}, False),
        ({"model": "SUBSTITUTED"}, False),
    ],
)
def test_incomplete_truncated_or_substituted_envelopes_are_never_validated(updates, complete):
    saved = []
    raw = envelope("{}", **updates)
    with pytest.raises(ResponseFailure) as error:
        read_response(
            httpx.Response(200, content=raw),
            "annotation",
            model="AUTHORED-TEST:1",
            sink=saved.append,
        )
    assert error.value.backend_complete is complete
    assert b"".join(saved) == raw


def test_verifier_cannot_substitute_annotation_digest():
    result = Verification(annotation_sha256="a" * 64, verdict="SUPPORTED", reason="AUTHORED")
    raw = envelope(result.model_dump_json())
    with pytest.raises(ResponseFailure) as error:
        read_response(
            httpx.Response(200, content=raw),
            "verification",
            model="AUTHORED-TEST:1",
            sink=lambda _: None,
            expected_annotation_sha256="b" * 64,
        )
    assert error.value.backend_complete


def test_failed_http_body_is_retained_and_not_successfully_completed():
    raw, saved = envelope("{}"), []
    with pytest.raises(ResponseFailure) as error:
        read_response(
            httpx.Response(503, content=raw),
            "annotation",
            model="AUTHORED-TEST:1",
            sink=saved.append,
        )
    assert not error.value.backend_complete and b"".join(saved) == raw


def test_compression_bomb_stays_bounded_and_unknown():
    saved = []
    response = httpx.Response(
        200,
        headers={"content-encoding": "gzip"},
        stream=httpx.ByteStream(gzip.compress(b"x" * 100000)),
    )
    with pytest.raises(ResponseFailure) as error:
        read_response(
            response, "annotation", model="AUTHORED-TEST:1", sink=saved.append, max_bytes=1000
        )
    assert not error.value.backend_complete and len(b"".join(saved)) == 1000
