"""Ensure model output is bound to evidence and durable source snapshots."""

import json
from pathlib import Path

import httpx
import pytest

from saferev.cap import parse_cap_xml
from saferev.ollama_client import OllamaClientError, analyze_alert
from saferev.schemas import AlertAnalysis
from saferev.storage import StorageError, message_fingerprint, recent_analyses, save_analysis

FIXTURE = Path(__file__).parents[1] / "data/fixtures/sample_cap.xml"


def analysis_body(evidence: str = "Avoid flooded roads.") -> dict[str, object]:
    return {
        "summary": "Flooding affects roads in Demo County.",
        "findings": [
            {
                "issue": "Flooded roads",
                "explanation": "The source says to avoid flooded roads.",
                "evidence_span": evidence,
            }
        ],
        "uncertainty": "",
    }


def test_model_reads_selected_alert_and_returns_exact_evidence() -> None:
    message = parse_cap_xml(FIXTURE.read_bytes(), FIXTURE)

    def handler(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content)
        assert body["format"]["additionalProperties"] is False
        assert "Demo County" in body["messages"][1]["content"]
        assert "Zone A" not in body["messages"][1]["content"]
        return httpx.Response(
            200,
            json={
                "message": {"content": json.dumps(analysis_body())},
                "done": True,
                "done_reason": "stop",
            },
        )

    with httpx.Client(transport=httpx.MockTransport(handler)) as client:
        result = analyze_alert(message, client=client)
    assert result.findings[0].evidence_span == "Avoid flooded roads."


def test_header_only_cancel_cannot_be_sent_for_llm_analysis() -> None:
    prior = parse_cap_xml(FIXTURE.read_bytes(), FIXTURE)
    cancel = prior.model_copy(
        update={
            "message_type": "Cancel",
            "headline": None,
            "description": None,
            "instruction": None,
            "structured_fields": {**prior.structured_fields, "info_present": False},
        }
    )
    with pytest.raises(OllamaClientError, match="no info block to analyze"):
        analyze_alert(cancel)


@pytest.mark.parametrize("evidence", ["Evacuate immediately.", "   ", "avoid flooded roads."])
def test_invalid_evidence_rejects_entire_analysis(evidence: str) -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200, json={"message": {"content": json.dumps(analysis_body(evidence))}}
        )

    with (
        httpx.Client(transport=httpx.MockTransport(handler)) as client,
        pytest.raises(OllamaClientError, match="absent"),
    ):
        analyze_alert(parse_cap_xml(FIXTURE.read_bytes(), FIXTURE), client=client)


def test_truncated_generation_is_rejected_even_if_json_valid() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200, json={"done_reason": "length", "message": {"content": json.dumps(analysis_body())}}
        )

    with (
        httpx.Client(transport=httpx.MockTransport(handler)) as client,
        pytest.raises(OllamaClientError, match="incomplete"),
    ):
        analyze_alert(parse_cap_xml(FIXTURE.read_bytes(), FIXTURE), client=client)


def test_saved_result_includes_original_source_and_unique_id(tmp_path: Path) -> None:
    message = parse_cap_xml(FIXTURE.read_bytes(), FIXTURE)
    result = AlertAnalysis.model_validate(analysis_body())
    db = tmp_path / "test.db"
    a = save_analysis(message, result, "test-model", db)
    b = save_analysis(message, result, "test-model", db)
    records = recent_analyses(db)
    assert a.analysis_id != b.analysis_id
    assert len(records) == 2
    assert records[0].source_json == message.model_dump_json()
    changed = message.model_copy(update={"description": "Different alert content."})
    assert message_fingerprint(message) != message_fingerprint(changed)


def test_persistence_failure_is_wrapped(tmp_path: Path) -> None:
    blocked = tmp_path / "not-a-dir"
    blocked.write_text("blocking file")
    with pytest.raises(StorageError):
        save_analysis(
            parse_cap_xml(FIXTURE.read_bytes(), FIXTURE),
            AlertAnalysis.model_validate(analysis_body()),
            "test",
            blocked / "db",
        )
