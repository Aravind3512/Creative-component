"""Readable reports retain evidence, uncertainty and current source-gate behavior."""

import pytest
from test_wzdx_domain import make

from saferev.source_views.domain import compare_domain_views
from saferev.source_views.report import build_change_report


def test_changed_and_preserved_fields_keep_accuracy_and_nonexecution_labels():
    def change(e):
        e["features"][0]["properties"]["vehicle_impact"] = "all-lanes-closed"

    comparison = compare_domain_views(make(), make("2026-10-13T01:00:00Z", 5, change))
    report = build_change_report(comparison)
    assert "Possible changes: 1" in report
    assert "Same supported field values: 3" in report
    assert "Vehicle impact | some-lanes-closed | all-lanes-closed | Possible change" in report
    assert "\\(estimated\\)" in report
    assert "Execution: not authorized" in report
    assert "Separate LLM verification: not included" in report
    assert comparison.observations[0].parent_capture_sha256 in report
    assert "Comparison SHA-256" in report
    assert report == build_change_report(comparison)


def test_missing_status_is_not_presented_as_unchanged_or_inferred_reopening():
    def missing(e):
        del e["features"][0]["properties"]["event_status"]

    comparison = compare_domain_views(
        make(mutate=missing), make("2026-10-13T01:00:00Z", 5, missing)
    )
    report = build_change_report(comparison)
    assert "Cannot decide: 1" in report
    assert "Event status | Not available" in report
    assert "Scheduled dates do not establish observed reopening" in report


@pytest.mark.parametrize("tamper", ["row", "status", "scope", "citation", "inventory", "flag"])
def test_inconsistent_or_unchecked_comparisons_are_rejected(tamper):
    comparison = compare_domain_views(make(), make("2026-10-13T01:00:00Z", 5))
    if tamper == "row":
        comparison.rows[0].prior = comparison.rows[1].prior
    elif tamper == "status":
        comparison.rows[0].status = "CHANGED_CANDIDATE"
    elif tamper == "scope":
        comparison.observations[1].claims[0].entity = "OTHER"
    elif tamper == "citation":
        comparison.observations[0].claims[0].citations[0].quote = "UNSUPPORTED"
    elif tamper == "inventory":
        comparison.rows.pop()
    else:
        comparison = comparison.model_copy(update={"execution_authorized": True})
    with pytest.raises(ValueError):
        build_change_report(comparison)


def test_source_html_links_and_markdown_are_literal_and_full_envelope_is_omitted():
    def extra(e):
        e["features"][0]["properties"]["core_details"]["description"] = "UNRELATED_SENTINEL"

    comparison = compare_domain_views(make(mutate=extra), make("2026-10-13T01:00:00Z", 5, extra))
    comparison.rows[
        0
    ].reason = "<script>x</script> [link](https://untrusted.example) | injected\n# title"
    report = build_change_report(comparison)
    assert "<script>" not in report
    assert "[link](" not in report
    assert "\\| injected<br>\\# title" in report
    assert "UNRELATED_SENTINEL" not in report


def test_report_never_silently_truncates_large_evidence():
    comparison = compare_domain_views(make(), make("2026-10-13T01:00:00Z", 5))
    comparison.rows[0].reason = "a" * 200_001
    with pytest.raises(ValueError, match="export bound"):
        build_change_report(comparison)
