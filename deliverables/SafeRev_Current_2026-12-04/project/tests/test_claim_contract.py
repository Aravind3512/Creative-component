"""Authored synthetic contract examples, not real-source extraction or silver labels."""

import copy
import json
from datetime import UTC, datetime
from pathlib import Path

import pytest
from pydantic import ValidationError

from saferev.claim_contract import (
    ClaimAssessment,
    ScopedClaim,
    SourceDocument,
    compatibility_matrix,
    inspect_assessment,
    inspect_candidate,
    inspect_legacy_claim,
)
from saferev.schemas import Claim, Decision, RevisionProposal
from saferev.state import seeded_state

ARTIFACT_ROOT = Path(__file__).resolve().parents[1] / "outputs" / "claim_contract_v1"


def identity(message_id: str = "synthetic-new") -> dict[str, object]:
    return {
        "family": "WZDX",
        "provider_id": "synthetic-provider",
        "message_id": message_id,
        "version_id": "1",
        "raw_sha256": "a" * 64,
    }


def reference(message_id: str = "synthetic-old", unknown: bool = False) -> dict[str, object]:
    data = identity(message_id)
    return {
        **data,
        "version_id": None if unknown else data["version_id"],
        "raw_sha256": None if unknown else data["raw_sha256"],
        "identity_reason": "Unavailable predecessor bytes/version" if unknown else None,
    }


def citation(message_id: str = "synthetic-new", quote: str = "Closed") -> dict[str, object]:
    return {
        "source": identity(message_id),
        "field_path": "status",
        "field_index": 0,
        "start": 0,
        "end": len(quote),
        "quote": quote,
    }


def claim_data(
    claim_id: str = "road-a", message_id: str = "synthetic-new", value: str = "CLOSED"
) -> dict[str, object]:
    return {
        "contract_version": "scoped-claim-v1",
        "claim_id": claim_id,
        "entity": "Road A",
        "predicate": "access_status",
        "value": value,
        "active": True,
        "geography": {
            "status": "KNOWN",
            "identifiers": [
                {"namespace": "authored-map", "identifier": "area-a", "kind": "geography"}
            ],
            "description": "Authored Area A",
            "reason": None,
        },
        "affected_scope": {
            "status": "KNOWN",
            "identifiers": [
                {"namespace": "authored-road", "identifier": "road-a", "kind": "road"},
                {"namespace": "authored-road", "identifier": "lane-1", "kind": "lane"},
                {"namespace": "authored-road", "identifier": "northbound", "kind": "direction"},
            ],
            "reason": None,
        },
        "validity_periods": [
            {
                "start": {
                    "status": "KNOWN",
                    "instant": "2026-10-12T09:00:00-05:00",
                    "reason": None,
                },
                "end": {"status": "KNOWN", "instant": "2026-10-12T10:00:00-05:00", "reason": None},
            },
            {
                "start": {
                    "status": "KNOWN",
                    "instant": "2026-10-13T09:00:00-05:00",
                    "reason": None,
                },
                "end": {"status": "KNOWN", "instant": "2026-10-13T10:00:00-05:00", "reason": None},
            },
        ],
        "source": identity(message_id),
        "citations": [citation(message_id)],
    }


def support(statement: str = "Authored closure assertion") -> dict[str, object]:
    return {"statement": statement, "citations": [citation()], "semantic_status": "NOT_EVALUATED"}


def assessment_data(decision: str = "APPLY", operation: str = "ADD") -> dict[str, object]:
    expected = claim_data(message_id="synthetic-old")
    proposed = claim_data(value="OPEN" if operation == "REPLACE" else "CLOSED")
    context = {
        "relation": "NEW_ALERT" if operation == "ADD" else "UPDATE",
        "current_source": identity(),
        "header_only": False,
        "declared_predecessors": [] if operation == "ADD" else [reference()],
        "available_direct_predecessors": [] if operation == "ADD" else [identity("synthetic-old")],
        "missing_direct_predecessors": [],
        "missing_older_predecessors": [],
        "older_context_status": "COMPLETE",
        "context_reason": None,
    }
    return {
        "contract_version": "claim-assessment-v1",
        "decision": decision,
        "context": context,
        "lifecycle": {
            "action": "NONE",
            "referenced_sources": [],
            "reason": "Authored example has no lifecycle judgment",
        },
        "operations": [
            {
                "operation": operation,
                "expected_claim": None if operation == "ADD" else expected,
                "proposed_claim": proposed if operation in {"ADD", "REPLACE"} else None,
                "support": support(),
            }
        ]
        if decision == "APPLY"
        else [],
        "no_change_evidence": [
            {
                "expected_claim": expected,
                "support": support("Authored explicit unchanged claim support"),
            }
        ]
        if decision == "PRESERVE"
        else [],
        "reason": "Authored structural example only; semantic support not evaluated",
        "execution_authorized": False,
    }


def document(message_id: str = "synthetic-new", text: str = "Closed") -> SourceDocument:
    return SourceDocument.model_validate(
        {
            "source": identity(message_id),
            "fields": [{"field_path": "status", "field_index": 0, "text": text}],
        }
    )


def validated_examples() -> dict[str, object]:
    """Generate artifacts only from validated synthetic objects."""
    unknown = claim_data("unknown-scope")
    unknown["geography"] = {
        "status": "UNKNOWN",
        "identifiers": [],
        "description": None,
        "reason": "Source does not state geography",
    }
    unknown["affected_scope"] = {
        "status": "UNKNOWN",
        "identifiers": [],
        "reason": "Source does not identify lane or direction",
    }
    unknown["validity_periods"] = [
        {
            "start": {"status": "UNKNOWN", "instant": None, "reason": "Start omitted"},
            "end": {"status": "UNKNOWN", "instant": None, "reason": "End omitted"},
        }
    ]
    transit = claim_data("transit-trip")
    transit["source"] = {**identity(), "family": "GTFS_RT"}
    transit["citations"] = [{**citation(), "source": transit["source"]}]
    transit["entity"] = "Authored Trip A"
    transit["affected_scope"] = {
        "status": "KNOWN",
        "identifiers": [
            {"namespace": "authored-gtfs", "identifier": "trip-a", "kind": "trip"},
            {"namespace": "authored-gtfs", "identifier": "stop-a", "kind": "stop"},
        ],
        "reason": None,
    }
    examples: dict[str, object] = {
        "authored_synthetic": True,
        "semantic_support": "NOT_VERIFIED",
        "execution_authorized": False,
        "claims": {
            name: ScopedClaim.model_validate(data).model_dump(mode="json")
            for name, data in {"road": claim_data(), "unknown": unknown, "transit": transit}.items()
        },
    }
    assessments: dict[str, object] = {}
    for operation in ["ADD", "REPLACE", "RETRACT", "CONFIRM"]:
        assessments[operation.lower()] = ClaimAssessment.model_validate(
            assessment_data(operation=operation)
        ).model_dump(mode="json")
    for decision in ["PRESERVE", "DEFER", "NOT_ASSESSED"]:
        assessments[decision.lower()] = ClaimAssessment.model_validate(
            assessment_data(decision, "CONFIRM")
        ).model_dump(mode="json")
    cancel = assessment_data("NOT_ASSESSED", "CONFIRM")
    context = dict(cancel["context"])  # type: ignore[arg-type]
    context.update(relation="CANCEL", header_only=True)
    cancel["context"] = context
    cancel["lifecycle"] = {
        "action": "CANCEL_REFERENCED_ALERT",
        "referenced_sources": [reference()],
        "reason": "Source-declared cancellation, incident facts not assessed",
    }
    assessments["header_only_cancel"] = ClaimAssessment.model_validate(cancel).model_dump(
        mode="json"
    )
    examples["assessments"] = assessments
    original = ScopedClaim.model_validate(claim_data())
    candidates = {
        "new": ScopedClaim.model_validate({**claim_data("different-entity"), "entity": "Road B"}),
        "exact_duplicate": original,
        "id_conflict": ScopedClaim.model_validate(claim_data(value="OPEN")),
        "structural_duplicate": ScopedClaim.model_validate(claim_data("other-id", "other-source")),
        "overlap_conflict": ScopedClaim.model_validate(
            claim_data("other-id", "other-source", "OPEN")
        ),
        "unknown_scope": ScopedClaim.model_validate(unknown),
    }
    examples["catalog_examples"] = {
        name: {
            "candidate": candidate.model_dump(mode="json"),
            "catalog": [original.model_dump(mode="json")],
            "diagnostics": [
                item.model_dump(mode="json") for item in inspect_candidate(candidate, [original])
            ],
        }
        for name, candidate in candidates.items()
    }
    examples["invalid_examples"] = [
        {
            "description": "Unsupported version is retained as rejected input",
            "contract": "ScopedClaim",
            "input": {**claim_data(), "contract_version": "scoped-claim-v99"},
        },
        {
            "description": "Missing geography cannot be guessed",
            "contract": "ScopedClaim",
            "input": {key: value for key, value in claim_data().items() if key != "geography"},
        },
        {
            "description": "Executor NOOP is not a claim assessment decision",
            "contract": "ClaimAssessment",
            "input": {**assessment_data("DEFER"), "decision": "NOOP"},
        },
    ]
    return examples


@pytest.mark.parametrize("operation", ["ADD", "REPLACE", "RETRACT", "CONFIRM"])
def test_operation_roundtrip_and_read_only_snapshot_binding(operation: str) -> None:
    assessment = ClaimAssessment.model_validate(assessment_data(operation=operation))
    assert ClaimAssessment.model_validate_json(assessment.model_dump_json()) == assessment
    existing = (
        []
        if operation == "ADD"
        else [ScopedClaim.model_validate(claim_data(message_id="synthetic-old"))]
    )
    before = [item.model_dump_json() for item in existing]
    original = assessment.model_dump_json()
    report = inspect_assessment(assessment, existing, [document(), document("synthetic-old")])
    assert report.structurally_consistent
    assert report.semantic_support == "NOT_VERIFIED"
    assert report.execution_authorized is False
    assert [item.model_dump_json() for item in existing] == before
    assert assessment.model_dump_json() == original


@pytest.mark.parametrize(
    "field", ["geography", "affected_scope", "validity_periods", "source", "citations"]
)
def test_missing_explicit_dimensions_rejected(field: str) -> None:
    data = claim_data()
    del data[field]
    with pytest.raises(ValidationError):
        ScopedClaim.model_validate(data)


@pytest.mark.parametrize(
    "field,value",
    [
        ("contract_version", "v99"),
        ("entity", "  "),
        ("predicate", 5),
        ("value", False),
        ("active", "true"),
        ("active", 1),
        ("unexpected", "extra"),
    ],
)
def test_strict_claim_inputs(field: str, value: object) -> None:
    with pytest.raises(ValidationError):
        ScopedClaim.model_validate({**claim_data(), field: value})


def test_claim_checksum_citation_binding_and_index_range() -> None:
    data = claim_data()
    data["citations"] = [{**citation(), "source": identity("wrong-source")}]
    with pytest.raises(ValidationError, match="claim citations"):
        ScopedClaim.model_validate(data)
    for field, value in [("field_index", True), ("start", "0"), ("end", 2), ("quote", " ")]:
        data["citations"] = [{**citation(), field: value}]
        with pytest.raises(ValidationError):
            ScopedClaim.model_validate(data)
    data["source"] = {**identity(), "raw_sha256": "bad"}
    with pytest.raises(ValidationError):
        ScopedClaim.model_validate(data)


@pytest.mark.parametrize("instant", ["2026-10-12T09:00:00", "not-a-date"])
def test_naive_or_invalid_time_rejected(instant: str) -> None:
    data = claim_data()
    data["validity_periods"] = [
        {
            "start": {"status": "KNOWN", "instant": instant, "reason": None},
            "end": {"status": "UNKNOWN", "instant": None, "reason": "Not stated"},
        }
    ]
    with pytest.raises(ValidationError):
        ScopedClaim.model_validate(data)


def test_unknown_scope_and_time_is_explicit_and_roundtrips() -> None:
    examples = validated_examples()
    claim = ScopedClaim.model_validate(examples["claims"]["unknown"])  # type: ignore[index]
    assert claim.geography.status == "UNKNOWN"
    assert claim.validity_periods[0].end.instant is None
    assert ScopedClaim.model_validate_json(claim.model_dump_json()) == claim
    bad = claim.model_dump()
    bad["geography"]["reason"] = None
    with pytest.raises(ValidationError):
        ScopedClaim.model_validate(bad)
    bad = claim.model_dump()
    bad["geography"]["description"] = "global"
    with pytest.raises(ValidationError):
        ScopedClaim.model_validate(bad)


@pytest.mark.parametrize(
    "operation,mutation",
    [
        ("ADD", "expected"),
        ("ADD", "inactive"),
        ("REPLACE", "missing_expected"),
        ("REPLACE", "same_content"),
        ("REPLACE", "wrong_id"),
        ("RETRACT", "proposed"),
        ("CONFIRM", "proposed"),
        ("CONFIRM", "inactive_expected"),
    ],
)
def test_operation_shapes_rejected(operation: str, mutation: str) -> None:
    data = assessment_data(operation=operation)
    item = data["operations"][0]  # type: ignore[index]
    if mutation == "expected":
        item["expected_claim"] = claim_data(message_id="synthetic-old")
    elif mutation == "inactive":
        item["proposed_claim"]["active"] = False
    elif mutation == "missing_expected":
        item["expected_claim"] = None
    elif mutation == "same_content":
        item["proposed_claim"] = claim_data()
    elif mutation == "wrong_id":
        item["proposed_claim"]["claim_id"] = "different"
    elif mutation == "proposed":
        item["proposed_claim"] = claim_data()
    else:
        item["expected_claim"]["active"] = False
    with pytest.raises(ValidationError):
        ClaimAssessment.model_validate(data)


@pytest.mark.parametrize("decision", ["NOOP", "UNKNOWN", "claim-assessment-v2"])
def test_unsupported_assessment_decisions(decision: str) -> None:
    with pytest.raises(ValidationError):
        ClaimAssessment.model_validate({**assessment_data("DEFER"), "decision": decision})


def test_preserve_requires_explicit_named_no_change_support() -> None:
    data = assessment_data("PRESERVE", "CONFIRM")
    assessment = ClaimAssessment.model_validate(data)
    report = inspect_assessment(
        assessment,
        [ScopedClaim.model_validate(claim_data(message_id="synthetic-old"))],
        [document(), document("synthetic-old")],
    )
    assert report.structurally_consistent and report.semantic_support == "NOT_VERIFIED"
    data["no_change_evidence"] = []
    with pytest.raises(ValidationError, match="no-change"):
        ClaimAssessment.model_validate(data)


def test_direct_gaps_block_claim_judgment_and_older_gaps_remain_local() -> None:
    data = assessment_data(operation="REPLACE")
    data["context"]["available_direct_predecessors"] = []  # type: ignore[index]
    data["context"]["missing_direct_predecessors"] = [reference()]  # type: ignore[index]
    with pytest.raises(ValidationError, match="missing direct"):
        ClaimAssessment.model_validate(data)
    data["decision"] = "DEFER"
    data["operations"] = []
    deferred = ClaimAssessment.model_validate(data)
    assert deferred.context.missing_direct_predecessors
    data = assessment_data(operation="REPLACE")
    data["context"]["missing_older_predecessors"] = [reference("synthetic-older", unknown=True)]  # type: ignore[index]
    data["context"]["older_context_status"] = "GAPS"  # type: ignore[index]
    data["context"]["context_reason"] = "Older ancestry unavailable; bounded local assertion"  # type: ignore[index]
    assert ClaimAssessment.model_validate(data).context.missing_older_predecessors


def test_context_rejects_fabricated_new_alert_predecessor_and_duplicate_identity() -> None:
    data = assessment_data()
    data["context"]["declared_predecessors"] = [reference()]  # type: ignore[index]
    data["context"]["available_direct_predecessors"] = [identity("synthetic-old")]  # type: ignore[index]
    with pytest.raises(ValidationError, match="invent"):
        ClaimAssessment.model_validate(data)
    data = assessment_data(operation="CONFIRM")
    data["context"]["declared_predecessors"] *= 2  # type: ignore[index]
    with pytest.raises(ValidationError, match="duplicate"):
        ClaimAssessment.model_validate(data)


def test_header_only_cancellation_changes_lifecycle_without_claim_assertion() -> None:
    data = validated_examples()["assessments"]["header_only_cancel"]  # type: ignore[index]
    cancel = ClaimAssessment.model_validate(data)
    assert cancel.decision == "NOT_ASSESSED"
    assert not cancel.operations and not cancel.no_change_evidence
    assert cancel.lifecycle.action == "CANCEL_REFERENCED_ALERT"
    for decision in ["APPLY", "PRESERVE"]:
        bad = copy.deepcopy(data)
        bad["decision"] = decision
        bad["operations"] = (
            assessment_data(operation="RETRACT")["operations"] if decision == "APPLY" else []
        )
        bad["no_change_evidence"] = (
            assessment_data("PRESERVE", "CONFIRM")["no_change_evidence"]
            if decision == "PRESERVE"
            else []
        )
        with pytest.raises(ValidationError, match="header-only"):
            ClaimAssessment.model_validate(bad)
    assert ClaimAssessment.model_validate({**data, "decision": "DEFER"}).decision == "DEFER"


def test_lifecycle_and_provenance_bindings_rejected() -> None:
    data = assessment_data(operation="RETRACT")
    data["lifecycle"] = {
        "action": "CANCEL_REFERENCED_ALERT",
        "referenced_sources": [reference()],
        "reason": "wrong relation",
    }
    with pytest.raises(ValidationError):
        ClaimAssessment.model_validate(data)
    data = assessment_data()
    data["operations"][0]["support"]["citations"] = [citation("wrong-source")]  # type: ignore[index]
    with pytest.raises(ValidationError, match="current source"):
        ClaimAssessment.model_validate(data)


def test_exact_quote_must_bind_index_offsets_source_and_full_checksum() -> None:
    assessment = ClaimAssessment.model_validate(assessment_data())
    for docs in [
        [],
        [document(text="Other")],
        [
            document().model_copy(
                update={"source": document().source.model_copy(update={"raw_sha256": "b" * 64})}
            )
        ],
    ]:
        report = inspect_assessment(assessment, [], docs)
        assert not report.structurally_consistent
        assert any("quotation binding" in issue for issue in report.issues)
    moved = document().model_dump()
    moved["fields"][0]["field_index"] = 1
    assert not inspect_assessment(
        assessment, [], [SourceDocument.model_validate(moved)]
    ).structurally_consistent


def test_stale_expected_snapshot_is_reported_and_catalog_is_not_mutated() -> None:
    assessment = ClaimAssessment.model_validate(assessment_data(operation="REPLACE"))
    stale = ScopedClaim.model_validate(claim_data(message_id="synthetic-old", value="OTHER"))
    before = stale.model_dump_json()
    result = inspect_assessment(assessment, [stale], [document(), document("synthetic-old")])
    assert result.issues == ["expected snapshot mismatch: road-a"]
    assert stale.model_dump_json() == before


def test_catalog_new_exact_duplicate_id_conflict_content_duplicate_overlap() -> None:
    claim = ScopedClaim.model_validate(claim_data())
    assert inspect_candidate(claim, [])[0].kind == "NEW_CANDIDATE"
    assert inspect_candidate(claim, [claim])[0].kind == "EXACT_DUPLICATE"
    changed = ScopedClaim.model_validate(claim_data(value="OPEN"))
    assert inspect_candidate(changed, [claim])[0].kind == "ID_CONFLICT"
    duplicate = ScopedClaim.model_validate(claim_data("new-id", "other-source"))
    assert inspect_candidate(duplicate, [claim])[0].kind == "DUPLICATE_CANDIDATE"
    conflict = ScopedClaim.model_validate(claim_data("new-id", "other-source", "OPEN"))
    diagnostic = inspect_candidate(conflict, [claim])[0]
    assert diagnostic.kind == "OVERLAPPING_VALUE_CONFLICT"
    assert diagnostic.disposition == "DEFER_REQUIRED" and not diagnostic.execution_authorized


def test_catalog_unknown_scope_or_time_and_different_identifiers_require_review() -> None:
    original = ScopedClaim.model_validate(claim_data())
    unknown = ScopedClaim.model_validate(validated_examples()["claims"]["unknown"])  # type: ignore[index]
    assert inspect_candidate(unknown, [original])[0].kind == "SEMANTIC_DUPLICATE_AMBIGUITY"
    for field in ["geography", "affected_scope", "validity_periods"]:
        data = claim_data("new-id", value="OPEN")
        data[field] = unknown.model_dump()[field]
        assert (
            inspect_candidate(ScopedClaim.model_validate(data), [original])[0].kind
            == "SEMANTIC_DUPLICATE_AMBIGUITY"
        )
    data = claim_data("different-road", value="OPEN")
    data["geography"]["identifiers"][0]["identifier"] = "may-overlap-area-b"  # type: ignore[index]
    assert (
        inspect_candidate(ScopedClaim.model_validate(data), [original])[0].kind
        == "SEMANTIC_DUPLICATE_AMBIGUITY"
    )


def test_disjoint_periods_do_not_report_value_conflict() -> None:
    existing = ScopedClaim.model_validate(claim_data())
    data = claim_data("different-time", value="OPEN")
    data["validity_periods"] = [
        {
            "start": {"status": "KNOWN", "instant": "2026-10-14T00:00:00Z", "reason": None},
            "end": {"status": "KNOWN", "instant": "2026-10-15T00:00:00Z", "reason": None},
        }
    ]
    assert (
        inspect_candidate(ScopedClaim.model_validate(data), [existing])[0].kind
        != "OVERLAPPING_VALUE_CONFLICT"
    )


def test_add_collision_is_read_only_unresolved_issue() -> None:
    assessment = ClaimAssessment.model_validate(assessment_data())
    claim = ScopedClaim.model_validate(claim_data())
    result = inspect_assessment(assessment, [claim], [document()])
    assert not result.structurally_consistent
    assert result.catalog_diagnostics[0].kind == "EXACT_DUPLICATE"
    assert len([claim]) == 1 and claim.active


def test_unchecked_nested_model_copies_revalidated_at_every_read_only_boundary() -> None:
    claim = ScopedClaim.model_validate(claim_data())
    invalid_geo = claim.geography.model_copy(update={"status": "UNKNOWN", "reason": None})
    bad_claim = claim.model_copy(update={"geography": invalid_geo})
    with pytest.raises(ValidationError):
        inspect_candidate(bad_claim, [])
    with pytest.raises(ValidationError):
        inspect_candidate(claim, [bad_claim])
    assessment = ClaimAssessment.model_validate(assessment_data())
    bad_op = assessment.operations[0].model_copy(update={"proposed_claim": bad_claim})
    with pytest.raises(ValidationError):
        inspect_assessment(assessment.model_copy(update={"operations": [bad_op]}), [], [document()])
    with pytest.raises(ValidationError):
        inspect_assessment(
            assessment,
            [],
            [
                document().model_copy(
                    update={
                        "fields": [document().fields[0].model_copy(update={"field_index": True})]
                    }
                )
            ],
        )
    with pytest.raises(ValueError, match="duplicate claim IDs"):
        inspect_candidate(claim, [claim, claim])


def test_legacy_shape_remains_valid_without_scope_projection_or_execution() -> None:
    old = seeded_state()[0]
    original = old.model_dump_json()
    assert Claim.model_validate_json(original) == old
    result = inspect_legacy_claim(old)
    assert result.legacy_claim == old and result.upgraded_claim is None
    assert "geography" in result.missing_dimensions
    assert old.model_dump_json() == original
    old_proposal = RevisionProposal(decision=Decision.NOOP, confidence=0, summary="Legacy inaction")
    assert RevisionProposal.model_validate_json(old_proposal.model_dump_json()) == old_proposal
    with pytest.raises(ValidationError):
        ScopedClaim.model_validate(old.model_dump())
    with pytest.raises(ValidationError):
        Claim.model_validate(claim_data())
    rows = compatibility_matrix()
    preserve = next(row for row in rows if row.contract == "PRESERVE -> legacy NOOP")
    assert not preserve.lossless_projection and not preserve.executable_conversion
    with pytest.raises(ValidationError):
        inspect_legacy_claim(old.model_copy(update={"claim_id": ""}))


def test_schema_and_example_artifacts_are_generated_contracts() -> None:
    if not ARTIFACT_ROOT.exists() or not (ARTIFACT_ROOT / "examples.json").exists():
        pytest.fail("contract artifacts are required")
    assert (
        json.loads((ARTIFACT_ROOT / "claim_schema.json").read_text())
        == ScopedClaim.model_json_schema()
    )
    assert (
        json.loads((ARTIFACT_ROOT / "assessment_schema.json").read_text())
        == ClaimAssessment.model_json_schema()
    )
    saved = json.loads((ARTIFACT_ROOT / "examples.json").read_text())
    assert saved == validated_examples()
    for item in saved["claims"].values():
        ScopedClaim.model_validate(item)
    for item in saved["assessments"].values():
        ClaimAssessment.model_validate(item)
    for item in saved["invalid_examples"]:
        model = ScopedClaim if item["contract"] == "ScopedClaim" else ClaimAssessment
        with pytest.raises(ValidationError):
            model.model_validate(item["input"])
    saved_rows = json.loads((ARTIFACT_ROOT / "compatibility.json").read_text())
    assert saved_rows == [row.model_dump(mode="json") for row in compatibility_matrix()]


def test_datetime_objects_accept_aware_only() -> None:
    data = claim_data()
    data["validity_periods"] = [
        {
            "start": {
                "status": "KNOWN",
                "instant": datetime(2026, 10, 12, tzinfo=UTC),
                "reason": None,
            },
            "end": {"status": "UNKNOWN", "instant": None, "reason": "End omitted"},
        }
    ]
    assert ScopedClaim.model_validate(data).validity_periods[0].start.instant is not None


@pytest.mark.parametrize("instant", [True, 0, 1760284800, 1760284800.5])
def test_numeric_time_coercion_rejected(instant: object) -> None:
    data = claim_data()
    data["validity_periods"] = [
        {
            "start": {"status": "KNOWN", "instant": instant, "reason": None},
            "end": {"status": "UNKNOWN", "instant": None, "reason": "End omitted"},
        }
    ]
    with pytest.raises(ValidationError, match="not numeric epoch"):
        ScopedClaim.model_validate(data)


@pytest.mark.parametrize("value", [True, 0, 1, "false", "False", None])
def test_authorization_rejects_nonliteral_false(value: object) -> None:
    with pytest.raises(ValidationError, match="boolean false"):
        ClaimAssessment.model_validate({**assessment_data(), "execution_authorized": value})


def test_missing_predecessor_keeps_unknown_raw_identity_without_fabrication() -> None:
    data = assessment_data("DEFER", "CONFIRM")
    missing = reference(unknown=True)
    data["context"]["declared_predecessors"] = [missing]  # type: ignore[index]
    data["context"]["available_direct_predecessors"] = []  # type: ignore[index]
    data["context"]["missing_direct_predecessors"] = [missing]  # type: ignore[index]
    checked = ClaimAssessment.model_validate(data)
    assert checked.context.missing_direct_predecessors[0].raw_sha256 is None
    assert checked.context.missing_direct_predecessors[0].version_id is None
    assert ClaimAssessment.model_validate_json(checked.model_dump_json()) == checked
    missing["identity_reason"] = None
    with pytest.raises(ValidationError, match="explicit reason"):
        ClaimAssessment.model_validate(data)


def test_peer_adds_cannot_hide_duplicate_or_conflicting_content() -> None:
    for value in ["CLOSED", "OPEN"]:
        data = assessment_data()
        second = copy.deepcopy(data["operations"][0])  # type: ignore[index]
        second["proposed_claim"] = claim_data("second", value=value)
        data["operations"].append(second)  # type: ignore[union-attr]
        result = inspect_assessment(ClaimAssessment.model_validate(data), [], [document()])
        assert not result.structurally_consistent
        expected = "DUPLICATE_CANDIDATE" if value == "CLOSED" else "OVERLAPPING_VALUE_CONFLICT"
        assert any(item.kind == expected for item in result.catalog_diagnostics)
        assert len(data["operations"]) == 2  # type: ignore[arg-type]


def test_replacement_conflict_checks_other_claims_and_peers() -> None:
    data = assessment_data(operation="REPLACE")
    old = ScopedClaim.model_validate(claim_data(message_id="synthetic-old"))
    other = ScopedClaim.model_validate(claim_data("other", "synthetic-old", value="CLOSED"))
    result = inspect_assessment(
        ClaimAssessment.model_validate(data), [old, other], [document(), document("synthetic-old")]
    )
    assert not result.structurally_consistent
    assert any(item.kind == "OVERLAPPING_VALUE_CONFLICT" for item in result.catalog_diagnostics)
    second = copy.deepcopy(data["operations"][0])  # type: ignore[index]
    second["expected_claim"] = other.model_dump(mode="json")
    second["proposed_claim"] = claim_data("other", value="LIMITED")
    data["operations"].append(second)  # type: ignore[union-attr]
    result = inspect_assessment(
        ClaimAssessment.model_validate(data), [old, other], [document(), document("synthetic-old")]
    )
    assert any(item.kind == "OVERLAPPING_VALUE_CONFLICT" for item in result.catalog_diagnostics)


def test_unknown_scope_add_requires_review_with_empty_catalog() -> None:
    data = assessment_data()
    unknown = validated_examples()["claims"]["unknown"]  # type: ignore[index]
    data["operations"][0]["proposed_claim"] = unknown  # type: ignore[index]
    result = inspect_assessment(ClaimAssessment.model_validate(data), [], [document()])
    assert not result.structurally_consistent
    assert result.catalog_diagnostics[0].disposition == "REVIEW_REQUIRED"


def test_target_provenance_must_be_available_direct_context() -> None:
    data = assessment_data(operation="CONFIRM")
    data["operations"][0]["expected_claim"] = claim_data(message_id="unrelated")  # type: ignore[index]
    with pytest.raises(ValidationError, match="provenance"):
        ClaimAssessment.model_validate(data)


@pytest.mark.parametrize("instant", ["1760284800", "1760284800.5", "0", "true"])
def test_numeric_or_invalid_datetime_strings_do_not_coerce(instant: str) -> None:
    data = claim_data()
    data["validity_periods"] = [
        {
            "start": {"status": "KNOWN", "instant": instant, "reason": None},
            "end": {"status": "UNKNOWN", "instant": None, "reason": "End omitted"},
        }
    ]
    with pytest.raises(ValidationError, match="ISO datetime"):
        ScopedClaim.model_validate(data)


def test_unknown_version_and_assessment_extra_fields_rejected() -> None:
    for update in [{"contract_version": "claim-assessment-v2"}, {"extra": True}]:
        with pytest.raises(ValidationError):
            ClaimAssessment.model_validate({**assessment_data(), **update})


def test_multiple_target_or_add_ids_are_rejected() -> None:
    for operation in ["ADD", "RETRACT"]:
        data = assessment_data(operation=operation)
        data["operations"] *= 2  # type: ignore[operator]
        with pytest.raises(ValidationError, match="once|duplicate"):
            ClaimAssessment.model_validate(data)


def test_quotation_presence_can_pass_for_semantically_wrong_value() -> None:
    data = assessment_data()
    data["operations"][0]["proposed_claim"]["value"] = "UNSUPPORTED_ALL_CLEAR"  # type: ignore[index]
    result = inspect_assessment(ClaimAssessment.model_validate(data), [], [document()])
    assert result.structurally_consistent
    assert result.semantic_support == "NOT_VERIFIED"
    assert not result.execution_authorized


def test_source_document_ambiguity_rejected_without_mutation() -> None:
    assessment = ClaimAssessment.model_validate(assessment_data())
    source = document()
    before = source.model_dump_json()
    with pytest.raises(ValueError, match="duplicate supplied source"):
        inspect_assessment(assessment, [], [source, source])
    assert source.model_dump_json() == before


def test_context_rejects_overlapping_unknown_reference_and_unmatched_available() -> None:
    data = assessment_data("DEFER", "CONFIRM")
    data["context"]["declared_predecessors"] = [reference(unknown=True), reference()]  # type: ignore[index]
    data["context"]["available_direct_predecessors"] = [
        identity("synthetic-old"),
        identity("unrelated"),
    ]  # type: ignore[index]
    with pytest.raises(ValidationError, match="overlapping"):
        ClaimAssessment.model_validate(data)
    data["context"]["declared_predecessors"] = [reference()]  # type: ignore[index]
    with pytest.raises(ValidationError, match="exactly one"):
        ClaimAssessment.model_validate(data)


def test_one_reference_cannot_match_multiple_available_raw_versions() -> None:
    data = assessment_data("DEFER", "CONFIRM")
    data["context"]["declared_predecessors"] = [reference(unknown=True)]  # type: ignore[index]
    data["context"]["available_direct_predecessors"] = [
        identity("synthetic-old"),
        {**identity("synthetic-old"), "version_id": "2", "raw_sha256": "b" * 64},
    ]  # type: ignore[index]
    with pytest.raises(ValidationError, match="ambiguously"):
        ClaimAssessment.model_validate(data)
