"""The frozen silver-label shape keeps lifecycle and claim decisions distinct."""

import pytest
from pydantic import ValidationError

from saferev.agent_annotation_audit import AgentEvidence
from saferev.agent_annotation_v2 import AgentAnnotationV2, ClaimTarget


def _cancellation() -> dict[str, object]:
    return {
        "candidate_index": 0,
        "parent_message_id": "parent",
        "child_message_id": "cancel",
        "declared_reference": "sender,parent,2026-01-01T00:00:00-00:00",
        "source_relation": "CANCEL",
        "lifecycle_action": "CANCEL_REFERENCED_ALERT",
        "claim_target": None,
        "claim_decision": "NOT_ASSESSED",
        "rationale": "The header cancels the referenced alert; no incident claim was assessed.",
    }


def _target() -> ClaimTarget:
    return ClaimTarget(
        domain="road condition",
        entity="I-285 northbound",
        predicate="access status",
        geography="exits 5 to 7",
        valid_time="at the cancellation's issue time",
    )


def test_header_only_cancel_records_lifecycle_without_all_clear() -> None:
    label = AgentAnnotationV2.model_validate(_cancellation())

    assert label.lifecycle_action == "CANCEL_REFERENCED_ALERT"
    assert label.claim_decision == "NOT_ASSESSED"
    assert label.historical_retention == "RETAIN_RAW_SNAPSHOT"


def test_claim_decision_requires_target() -> None:
    data = _cancellation() | {"claim_decision": "APPLY", "semantic_change": "road open"}

    with pytest.raises(ValidationError, match="specific claim target"):
        AgentAnnotationV2.model_validate(data)


def test_lifecycle_only_record_cannot_claim_semantic_evidence() -> None:
    data = _cancellation() | {
        "semantic_evidence": [
            AgentEvidence(file="cancel.xml", field="references", quote="sender,parent")
        ]
    }

    with pytest.raises(ValidationError, match="cannot include semantic evidence"):
        AgentAnnotationV2.model_validate(data)


def test_unknown_current_condition_is_deferred_separately_from_cancellation() -> None:
    data = _cancellation() | {
        "claim_target": _target(),
        "claim_decision": "DEFER",
        "missing_context": ["Cancellation has no info block or reopening evidence."],
    }

    label = AgentAnnotationV2.model_validate(data)

    assert label.lifecycle_action == "CANCEL_REFERENCED_ALERT"
    assert label.claim_decision == "DEFER"


def test_preserve_needs_positive_basis_and_source_evidence() -> None:
    data = _cancellation() | {"claim_target": _target(), "claim_decision": "PRESERVE"}

    with pytest.raises(ValidationError, match="explicit basis"):
        AgentAnnotationV2.model_validate(data)

    data["preservation_basis"] = "OUT_OF_SCOPE"
    data["semantic_evidence"] = [
        AgentEvidence(file="update.xml", field="info/description", quote="Zone B remains closed")
    ]
    assert AgentAnnotationV2.model_validate(data).claim_decision == "PRESERVE"


def test_missing_predecessor_blocks_apply() -> None:
    data = _cancellation() | {
        "source_relation": "UPDATE",
        "lifecycle_action": "SUPERSEDE_REFERENCED_ALERT",
        "claim_target": _target(),
        "claim_decision": "APPLY",
        "semantic_change": "road open",
        "semantic_evidence": [
            AgentEvidence(file="update.xml", field="info/description", quote="road open")
        ],
        "missing_context": ["another directly referenced predecessor is absent"],
    }

    with pytest.raises(ValidationError, match="missing context"):
        AgentAnnotationV2.model_validate(data)
