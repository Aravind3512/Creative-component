"""Model labels remain auditable without being promoted to ground truth."""

from pathlib import Path

import pytest

from saferev.agent_annotation_audit import (
    AgentAnnotation,
    AgentEvidence,
    AgentRun,
    CandidateLink,
    audit_runs,
    validate_run,
)


def _fixture(tmp_path: Path) -> tuple[CandidateLink, AgentAnnotation]:
    (tmp_path / "parent.xml").write_text(
        "<alert><identifier>old</identifier><description>Zone A closed</description></alert>"
    )
    (tmp_path / "child.xml").write_text(
        "<alert><identifier>new</identifier><msgType>Update</msgType>"
        "<references>sender,old,2026-01-01T00:00:00Z "
        "sender,missing,2026-01-01T00:01:00Z</references>"
        "<info><headline>Zone A update</headline><description>Zone A reopened</description>"
        "</info></alert>"
    )
    link = CandidateLink(
        source="NWS",
        parent_message_id="old",
        child_message_id="new",
        child_message_type="Update",
        parent_file="parent.xml",
        child_file="child.xml",
        reference="sender,old,2026-01-01T00:00:00Z",
    )
    item = AgentAnnotation(
        candidate_index=0,
        parent_message_id="old",
        child_message_id="new",
        link_verdict="RESOLVED_REFERENCE",
        lifecycle_relation="UPDATE",
        semantic_decision="DEFER",
        semantic_change=None,
        affected_scope="Zone A",
        evidence=[
            AgentEvidence(
                file="child.xml", field="info/description", quote="Zone A reopened"
            )
        ],
        missing_context=["second referenced message"],
        confidence="LOW",
        rationale="Another direct predecessor is missing.",
    )
    return link, item


def test_audit_reports_missing_direct_parent_and_model_disagreement(tmp_path: Path) -> None:
    link, item = _fixture(tmp_path)
    first = AgentRun(annotator="A", protocol_version="agent-silver-v1", items=[item])
    second_item = item.model_copy(update={"semantic_decision": "APPLY"})
    second = AgentRun(annotator="B", protocol_version="agent-silver-v1", items=[second_item])

    result = audit_runs([first, second], [link], tmp_path)

    assert result["source_completeness"] == [
        {
            "candidate_index": 0,
            "direct_references_complete": False,
            "missing_direct_references": ["sender,missing,2026-01-01T00:01:00Z"],
        }
    ]
    assert result["decision_agreement"] == {
        "same": 0,
        "total": 1,
        "disagreements": [{"candidate_index": 0, "first": "DEFER", "second": "APPLY"}],
    }


def test_quote_must_appear_in_declared_field(tmp_path: Path) -> None:
    link, item = _fixture(tmp_path)
    wrong_field = item.model_copy(
        update={
            "evidence": [
                AgentEvidence(file="child.xml", field="info/headline", quote="Zone A reopened")
            ]
        }
    )
    run = AgentRun(annotator="A", protocol_version="agent-silver-v1", items=[wrong_field])

    with pytest.raises(ValueError, match="quote absent"):
        validate_run(run, [link], tmp_path)


def test_candidate_cannot_be_omitted_or_duplicated(tmp_path: Path) -> None:
    link, item = _fixture(tmp_path)
    run = AgentRun(annotator="A", protocol_version="agent-silver-v1", items=[item, item])

    with pytest.raises(ValueError, match="exactly once"):
        validate_run(run, [link], tmp_path)


def test_audited_reference_must_be_declared_by_child(tmp_path: Path) -> None:
    link, item = _fixture(tmp_path)
    forged_link = link.model_copy(
        update={"reference": "sender,other,2026-01-01T00:00:00Z"}
    )
    run = AgentRun(annotator="A", protocol_version="agent-silver-v1", items=[item])

    with pytest.raises(ValueError, match="reference absent"):
        validate_run(run, [forged_link], tmp_path)
