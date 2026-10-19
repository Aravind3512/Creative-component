"""Four-field mapping and conservative ordering; deterministic tests, no LLM judgments."""

from datetime import UTC, datetime

import pytest
from test_wzdx_feature_view import inputs
from test_wzdx_policy import envelope

from saferev.research_contract import validate_quotes
from saferev.source_views.domain import DomainInput, compare_domain_views, extract_domain
from saferev.source_views.wzdx import project_wzdx_feature
from saferev.wzdx_policy import WzdxContext


def make(update="2026-10-13T00:00:00Z", capture_hour=4, mutate=None):
    e = envelope(update)
    e["features"][0]["properties"]["event_status"] = "planned"
    if mutate:
        mutate(e)
    parent, binding = inputs(e)
    view = project_wzdx_feature(parent, binding)
    return DomainInput(
        view=view,
        context=WzdxContext(
            publisher=binding.publisher,
            stream_id="AUTHORED-WZDX-DOMAIN",
            endpoint="https://example.org/offline-wzdx",
            raw_path="derived-view:" + view.derived_sha256,
            raw_sha256=view.derived_sha256,
            capture_id="AUTHORED-" + str(capture_hour),
            retrieved_at=datetime(2026, 10, 13, capture_hour, tzinfo=UTC),
            receipt_bound=True,
            truncated=False,
            response_status=200,
        ),
    )


def test_four_scoped_claims_have_exact_quotes_accuracy_and_unknown_applicability():
    domain = extract_domain(make())
    assert len(domain.claims) == 4 and not domain.deferred
    for claim in domain.claims:
        validate_quotes(claim, [domain.source_document])
        assert claim.geography.status == "KNOWN"
        assert all(b.status == "UNKNOWN" for p in claim.validity_periods for b in [p.start, p.end])
    dates = [c for c in domain.claims if c.predicate.startswith("scheduled_")]
    assert all('"accuracy":"estimated"' in c.value for c in dates)
    assert not domain.execution_authorized


def test_changed_impact_and_preserved_schedule_are_bound_candidates():
    first = make()

    def change(e):
        e["features"][0]["properties"]["vehicle_impact"] = "all-lanes-closed"

    second = make("2026-10-13T01:00:00Z", 5, change)
    result = compare_domain_views(second, first)
    assert result.ordering == "CHANGED_OBSERVATION"
    assert [r.status for r in result.rows] == [
        "CHANGED_CANDIDATE",
        "PRESERVED_CANDIDATE",
        "PRESERVED_CANDIDATE",
        "PRESERVED_CANDIDATE",
    ]
    assert result.observations[0].source_view_sha256 == first.view.derived_sha256
    assert result.older_context_status == "UNKNOWN" and result.real_pair_quota_credit == 0
    assert result.policy_input_scope == "SELECTED_FEATURE_DERIVATIONS"


def test_missing_status_never_inferred_from_schedule_or_description():
    def missing(e):
        del e["features"][0]["properties"]["event_status"]
        e["features"][0]["properties"]["core_details"]["description"] = (
            "Work in progress, reopen soon"
        )

    result = compare_domain_views(make(mutate=missing), make("2026-10-13T01:00:00Z", 5, missing))
    row = next(r for r in result.rows if r.predicate == "event_status")
    assert row.status == "DEFERRED" and row.prior is row.current is None
    assert all(
        r.status == "PRESERVED_CANDIDATE" for r in result.rows if r.predicate != "event_status"
    )


@pytest.mark.parametrize("change", ["geometry", "direction", "namespace"])
def test_changed_scope_or_namespace_defers_correspondence(change):
    first = make()

    def mutate(e):
        if change == "geometry":
            e["features"][0]["geometry"]["coordinates"][0][0] = 2
        else:
            e["features"][0]["properties"]["core_details"]["direction"] = "westbound"

    second = make("2026-10-13T01:00:00Z", 5, mutate if change != "namespace" else None)
    if change == "namespace":
        second.context.endpoint = "https://example.org/other"
    result = compare_domain_views(first, second)
    assert all(r.status == "DEFERRED" for r in result.rows)


@pytest.mark.parametrize(
    "kind", ["tie_content", "regressed_clock", "capture_tie", "missing_capture"]
)
def test_unresolved_order_or_conflict_never_becomes_a_change(kind):
    first = make()

    def mutate(e):
        e["features"][0]["properties"]["vehicle_impact"] = "all-lanes-closed"

    second = make(
        "2026-10-13T00:00:00Z"
        if kind == "tie_content"
        else "2026-10-12T23:00:00Z"
        if kind == "regressed_clock"
        else "2026-10-13T01:00:00Z",
        5,
        mutate,
    )
    if kind == "capture_tie":
        second.context.retrieved_at = first.context.retrieved_at
    if kind == "missing_capture":
        second.context.retrieved_at = None
    assert all(r.status == "DEFERRED" for r in compare_domain_views(first, second).rows)


def test_equivalent_utc_spelling_is_preserved_but_accuracy_change_is_visible():
    first = make()

    def alternate(e):
        e["features"][0]["properties"]["start_date"] = "2026-10-14T00:00:00+00:00"

    second = make("2026-10-13T01:00:00Z", 5, alternate)
    assert (
        next(
            r for r in compare_domain_views(first, second).rows if r.predicate == "scheduled_start"
        ).status
        == "PRESERVED_CANDIDATE"
    )

    def verified(e):
        e["features"][0]["properties"]["start_date_accuracy"] = "verified"

    second = make("2026-10-13T01:00:00Z", 5, verified)
    assert (
        next(
            r for r in compare_domain_views(first, second).rows if r.predicate == "scheduled_start"
        ).status
        == "CHANGED_CANDIDATE"
    )


def test_unknown_impact_invalid_clock_and_unchecked_view_tamper_fail_conservatively():
    def unknown(e):
        e["features"][0]["properties"]["vehicle_impact"] = "unknown"

    assert "vehicle_impact" in extract_domain(make(mutate=unknown)).deferred

    def invalid(e):
        e["features"][0]["properties"]["start_date"] = "2026-10-14T00:00:00"

    assert extract_domain(make(mutate=invalid)).issues

    def malformed_scope(e):
        e["features"][0]["properties"]["core_details"]["direction"] = []

    assert extract_domain(make(mutate=malformed_scope)).deferred
    a = make()
    bad = a.view.model_copy(update={"data": b"{}"})
    with pytest.raises(ValueError):
        extract_domain(a.model_copy(update={"view": bad}))
    bad = a.view.model_copy(
        update={"binding": a.view.binding.model_copy(update={"source_organization": "wrong"})}
    )
    with pytest.raises(ValueError):
        extract_domain(a.model_copy(update={"view": bad}))


def test_cancellation_is_only_a_status_assertion_without_reopening_or_deactivation():
    def cancel(e):
        e["features"][0]["properties"]["event_status"] = "cancelled"

    result = compare_domain_views(make(), make("2026-10-13T01:00:00Z", 5, cancel))
    assert (
        next(r for r in result.rows if r.predicate == "event_status").status == "CHANGED_CANDIDATE"
    )
    assert (
        next(r for r in result.rows if r.predicate == "vehicle_impact").status
        == "PRESERVED_CANDIDATE"
    )
    assert all(c.active for s in result.observations for c in s.claims)
    assert result.execution_authorized is False


def test_admitted_wrapper_uses_pinned_receipt_and_never_reopens_parent(tmp_path, monkeypatch):
    import sqlite3
    from pathlib import Path

    from test_view_admission import setup

    from saferev.source_views.admission import admit_wzdx_view
    from saferev.source_views.domain import input_from_admitted

    _, proof, _, _ = setup(tmp_path)
    admitted = admit_wzdx_view(proof)
    monkeypatch.setattr(
        "saferev.source_views.admission.bind_capture",
        lambda *a, **k: pytest.fail("unexpected parent reopen"),
    )
    mapped = input_from_admitted(admitted)
    assert mapped.context.raw_sha256 == admitted.view.derived_sha256
    assert mapped.context.capture_id == proof.capture_id
    assert mapped.context.retrieved_at is not None
    assert mapped.view.binding.parent_sha256 == proof.binding.parent_sha256
    with sqlite3.connect(Path(proof.capture_store) / "captures.sqlite") as db:
        db.execute(
            "UPDATE attempts SET finished=? WHERE id=?",
            ("2026-10-14T00:00:00+00:00", proof.capture_id),
        )
    with pytest.raises(ValueError, match="Original capture receipt changed"):
        input_from_admitted(admitted)
