"""A v2 Cancel label must match the raw CAP relationship it describes."""

from pathlib import Path

import pytest

from saferev.agent_annotation_audit import CandidateLink
from saferev.agent_annotation_v2 import AgentAnnotationV2
from saferev.agent_annotation_v2_audit import (
    AgentV2Run,
    audit_cancel_runs,
    validate_cancel_run,
)


def _fixture(tmp_path: Path) -> tuple[CandidateLink, AgentV2Run]:
    reference = "sender,first,2026-01-01T00:00:00-00:00"
    (tmp_path / "parent.xml").write_text(
        "<alert><sender>sender</sender><identifier>first</identifier>"
        "<sent>2026-01-01T00:00:00-00:00</sent><msgType>Alert</msgType>"
        "<info><headline>Road closure</headline></info></alert>"
    )
    (tmp_path / "child.xml").write_text(
        "<alert><sender>sender</sender><identifier>second</identifier>"
        "<sent>2026-01-01T01:00:00-00:00</sent><msgType>Cancel</msgType>"
        f"<references>{reference}</references></alert>"
    )
    link = CandidateLink(
        source="IPAWS",
        parent_message_id="first",
        child_message_id="second",
        child_message_type="Cancel",
        parent_file="parent.xml",
        child_file="child.xml",
        reference=reference,
    )
    item = AgentAnnotationV2(
        candidate_index=0,
        parent_message_id="first",
        child_message_id="second",
        declared_reference=reference,
        source_relation="CANCEL",
        lifecycle_action="CANCEL_REFERENCED_ALERT",
        claim_target=None,
        claim_decision="NOT_ASSESSED",
        rationale="Header-only Cancel names the prior alert without describing road conditions.",
    )
    return link, AgentV2Run(annotator="A", items=[item])


def test_lifecycle_only_cancel_pass_is_audited_without_semantic_gold(tmp_path: Path) -> None:
    link, run = _fixture(tmp_path)

    result = audit_cancel_runs([run], [link], tmp_path)

    assert result["candidate_indices"] == [0]
    assert result["runs"] == [{"annotator": "A", "validated_items": 1}]
    assert "no current claim assessed" in str(result["label_status"])


def test_cancel_with_body_cannot_be_silently_treated_as_header_only(tmp_path: Path) -> None:
    link, run = _fixture(tmp_path)
    path = tmp_path / "child.xml"
    path.write_text(path.read_text().replace("</alert>", "<info/>\n</alert>"))

    with pytest.raises(ValueError, match="has an info block"):
        validate_cancel_run(run, [link], tmp_path)


def test_forged_parent_tuple_is_rejected(tmp_path: Path) -> None:
    link, run = _fixture(tmp_path)
    path = tmp_path / "parent.xml"
    path.write_text(path.read_text().replace("<sender>sender</sender>", "<sender>other</sender>"))

    with pytest.raises(ValueError, match="CAP tuple mismatch"):
        validate_cancel_run(run, [link], tmp_path)


def test_every_cancel_candidate_must_appear_once(tmp_path: Path) -> None:
    link, run = _fixture(tmp_path)
    duplicated = AgentV2Run(annotator="A", items=[run.items[0], run.items[0]])

    with pytest.raises(ValueError, match="exactly once"):
        validate_cancel_run(duplicated, [link], tmp_path)
