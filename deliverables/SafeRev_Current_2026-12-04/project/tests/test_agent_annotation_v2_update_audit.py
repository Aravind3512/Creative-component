"""Targeted Update labels need exact linkage, context, and paired source evidence."""

from pathlib import Path

import pytest

from saferev.agent_annotation_audit import AgentEvidence, CandidateLink
from saferev.agent_annotation_v2 import AgentAnnotationV2, ClaimTarget
from saferev.agent_annotation_v2_audit import AgentV2Run
from saferev.agent_annotation_v2_update_audit import (
    UpdateTarget,
    UpdateTargetManifest,
    audit_update_runs,
    validate_update_run,
)


def _fixture(tmp_path: Path) -> tuple[CandidateLink, UpdateTargetManifest, AgentV2Run]:
    reference = "sender,first,2026-01-01T00:00:00-00:00"
    (tmp_path / "parent.xml").write_text(
        "<alert><sender>sender</sender><identifier>first</identifier>"
        "<sent>2026-01-01T00:00:00-00:00</sent><msgType>Alert</msgType>"
        "<info><headline>Flood Warning until 4 PM</headline></info></alert>"
    )
    (tmp_path / "child.xml").write_text(
        "<alert><sender>sender</sender><identifier>second</identifier>"
        "<sent>2026-01-01T01:00:00-00:00</sent><msgType>Update</msgType>"
        f"<references>{reference}</references>"
        "<info><headline>Flood Warning until 6 PM</headline></info></alert>"
    )
    link = CandidateLink(
        source="NWS",
        parent_message_id="first",
        child_message_id="second",
        child_message_type="Update",
        parent_file="parent.xml",
        child_file="child.xml",
        reference=reference,
    )
    target = ClaimTarget(
        domain="flood warning",
        entity="river at town",
        predicate="headline-stated warning end time",
        geography="county, state",
        valid_time="at child issue time",
    )
    manifest = UpdateTargetManifest(
        protocol_version="agent-silver-v2-targets-1",
        source_audit_sha256="a" * 64,
        purpose="Fixed comparison question",
        targets=[UpdateTarget(candidate_index=0, claim_target=target)],
    )
    item = AgentAnnotationV2(
        candidate_index=0,
        parent_message_id="first",
        child_message_id="second",
        declared_reference=reference,
        source_relation="UPDATE",
        lifecycle_action="SUPERSEDE_REFERENCED_ALERT",
        claim_target=target,
        claim_decision="APPLY",
        semantic_change="Headline end extends from 4 PM to 6 PM.",
        semantic_evidence=[
            AgentEvidence(file="parent.xml", field="info/headline", quote="until 4 PM"),
            AgentEvidence(file="child.xml", field="info/headline", quote="until 6 PM"),
        ],
        rationale="The same targeted warning has a later end time.",
    )
    return link, manifest, AgentV2Run(annotator="A", items=[item])


def test_complete_pair_with_exact_quotes_passes(tmp_path: Path) -> None:
    link, manifest, run = _fixture(tmp_path)

    report = audit_update_runs([run], [link], manifest, tmp_path)

    assert report["candidate_indices"] == [0]
    assert report["missing_direct_predecessor_indices"] == []


def test_missing_direct_parent_forces_defer(tmp_path: Path) -> None:
    link, manifest, run = _fixture(tmp_path)
    child = tmp_path / "child.xml"
    child.write_text(
        child.read_text().replace(
            "</references>", " sender,missing,2026-01-01T00:10:00-00:00</references>"
        )
    )

    with pytest.raises(ValueError, match="missing direct predecessor"):
        validate_update_run(run, [link], manifest, tmp_path)


def test_quote_from_wrong_field_or_record_is_rejected(tmp_path: Path) -> None:
    link, manifest, run = _fixture(tmp_path)
    wrong = run.items[0].model_dump()
    wrong["semantic_evidence"][1]["quote"] = "until 4 PM"
    bad_run = AgentV2Run(annotator="A", items=[AgentAnnotationV2.model_validate(wrong)])

    with pytest.raises(ValueError, match="quote absent"):
        validate_update_run(bad_run, [link], manifest, tmp_path)


def test_fixed_target_cannot_change_between_annotators(tmp_path: Path) -> None:
    link, manifest, run = _fixture(tmp_path)
    changed = run.items[0].model_dump()
    changed["claim_target"]["entity"] = "unrelated river"
    bad_run = AgentV2Run(annotator="B", items=[AgentAnnotationV2.model_validate(changed)])

    with pytest.raises(ValueError, match="fixed claim target"):
        validate_update_run(bad_run, [link], manifest, tmp_path)
