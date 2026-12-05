"""Compare supplied claims without promoting fixtures or missing evidence to semantics."""

import copy

import pytest

from saferev.research_contract import ExtractedCatalog, ResearchPacket
from saferev.revision.comparison import compare_authored_claims
from saferev.revision.demo import SCENARIOS, authored_comparison


@pytest.mark.parametrize("family", ["NWS", "IPAWS", "GTFS_RT", "WZDX"])
@pytest.mark.parametrize("scenario", SCENARIOS)
def test_authored_changed_preserved_and_deferred_rows(family, scenario):
    chain, result = authored_comparison(family, scenario)
    expected = {
        "Changed value": ["CHANGED", "PRESERVED"],
        "Unchanged update": ["PRESERVED", "PRESERVED"],
        "Missing older context": ["DEFERRED", "DEFERRED"],
        "Unknown scope": ["DEFERRED", "DEFERRED"],
    }
    assert [r.status for r in result.rows] == expected[scenario]
    assert result.execution_authorized is False and result.semantic_status == "NOT_EVALUATED"
    assert result.real_pair_quota_credit == 0 and chain.real_sequence_quota_credit == 0
    if scenario == "Changed value":
        assert result.rows[0].changed_fields == ["value"]
        assert result.rows[1].changed_fields == []
    assert len(result.packet.prior_claims) == 2


def base():
    return authored_comparison("WZDX", "Changed value")[1]


def test_missing_current_claim_never_means_retraction():
    report = base()
    current = report.current_extraction.model_dump()
    current["claims"] = current["claims"][:1]
    result = compare_authored_claims(report.packet, ExtractedCatalog.model_validate(current))
    assert [r.status for r in result.rows] == ["CHANGED", "DEFERRED"]
    assert result.rows[1].current is None


def test_partial_current_or_prior_inventory_defers_every_row():
    report = base()
    partial = ExtractedCatalog.model_validate(
        {**report.current_extraction.model_dump(), "complete": False, "reason": "Partial"}
    )
    assert all(r.status == "DEFERRED" for r in compare_authored_claims(report.packet, partial).rows)
    packet = ResearchPacket.model_validate(
        {
            **report.packet.model_dump(),
            "prior_inventory_complete": False,
            "inventory_reason": "Authored partial inventory",
        }
    )
    assert all(
        r.status == "DEFERRED"
        for r in compare_authored_claims(packet, report.current_extraction).rows
    )


def test_ambiguous_scope_targets_defer_instead_of_choosing_first():
    report = base()
    data = report.current_extraction.model_dump()
    other = copy.deepcopy(data["claims"][0])
    other["claim_id"] = "another"
    data["claims"].append(other)
    result = compare_authored_claims(report.packet, ExtractedCatalog.model_validate(data))
    assert result.rows[0].status == "DEFERRED"


def test_cancellation_does_not_retract_or_announce_all_clear():
    report = base()
    data = report.packet.model_dump()
    data["context"]["relation"] = "CANCEL"
    data["context"]["header_only"] = True
    result = compare_authored_claims(ResearchPacket.model_validate(data), report.current_extraction)
    assert all(r.status == "DEFERRED" and "Cancellation" in r.reason for r in result.rows)


def test_unknown_time_and_existing_id_with_scope_change_defer():
    report = base()
    data = report.current_extraction.model_dump()
    data["claims"][0]["validity_periods"][0]["end"] = {
        "status": "UNKNOWN",
        "instant": None,
        "reason": "No bound",
    }
    result = compare_authored_claims(report.packet, ExtractedCatalog.model_validate(data))
    assert result.rows[0].status == "DEFERRED"
    data = report.current_extraction.model_dump()
    data["claims"][0]["entity"] = "other"
    result = compare_authored_claims(report.packet, ExtractedCatalog.model_validate(data))
    assert result.rows[0].status == "DEFERRED" and result.rows[-1].status == "DEFERRED"


def test_bad_citation_and_unchecked_packet_copies_fail():
    report = base()
    data = report.current_extraction.model_dump()
    data["claims"][0]["citations"][0]["quote"] = "FAKE"
    with pytest.raises(ValueError):
        compare_authored_claims(report.packet, ExtractedCatalog.model_validate(data))
    bad = report.packet.model_copy(
        update={"prior_inventory_complete": True, "inventory_reason": "bad"}
    )
    with pytest.raises(ValueError):
        compare_authored_claims(bad, report.current_extraction)


def test_real_material_is_not_admitted_and_inputs_are_not_mutated():
    report = base()
    original = report.model_dump_json()
    packet = ResearchPacket.model_validate(
        {**report.packet.model_dump(), "material_kind": "REGISTERED_DEVELOPMENT"}
    )
    with pytest.raises(ValueError, match="cannot admit"):
        compare_authored_claims(packet, report.current_extraction)
    compare_authored_claims(report.packet, report.current_extraction)
    assert report.model_dump_json() == original


def test_existing_target_id_cannot_be_swapped_to_a_different_scoped_claim():
    report = base()
    data = report.current_extraction.model_dump()
    left, right = data["claims"]
    left["claim_id"], right["claim_id"] = right["claim_id"], left["claim_id"]
    result = compare_authored_claims(report.packet, ExtractedCatalog.model_validate(data))
    assert all(row.status == "DEFERRED" and "different prior" in row.reason for row in result.rows)


def test_cross_provider_correspondence_is_not_established_by_identical_fields():
    report = base()
    packet = report.packet.model_dump(mode="json")
    current = report.current_extraction.model_dump(mode="json")
    original_current = packet["context"]["current_source"]

    def change_provider(value):
        if isinstance(value, dict):
            if value == original_current:
                value["provider_id"] = "other-provider"
            for nested in value.values():
                change_provider(nested)
        elif isinstance(value, list):
            for nested in value:
                change_provider(nested)

    # Keep an independent original identity: mutating a shared lookup would change matches.
    original_current = copy.deepcopy(original_current)
    change_provider(packet)
    change_provider(current)
    result = compare_authored_claims(
        ResearchPacket.model_validate(packet), ExtractedCatalog.model_validate(current)
    )
    assert all(row.status == "DEFERRED" and "namespace" in row.reason for row in result.rows)


def test_unmatched_new_claim_is_only_a_candidate_and_time_changes_are_explicit():
    report = base()
    data = report.current_extraction.model_dump()
    added = copy.deepcopy(data["claims"][0])
    added.update(claim_id="authored-additional", predicate="additional-assertion")
    data["claims"].append(added)
    data["claims"][0]["validity_periods"][0]["end"]["instant"] = "2026-10-18T00:00:00Z"
    result = compare_authored_claims(report.packet, ExtractedCatalog.model_validate(data))
    assert result.rows[0].changed_fields == ["value", "validity_periods"]
    assert result.rows[-1].status == "NEW_CANDIDATE"
    assert result.execution_authorized is False
