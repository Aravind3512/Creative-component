"""Readable export of a verified four-field comparison; no I/O or execution authority."""

import html
import json
from collections import Counter

from saferev.claim_contract import ScopedClaim
from saferev.research_contract import digest, validate_quotes
from saferev.source_views.domain import PREDICATES, DomainComparison

LABELS = {
    "vehicle_impact": "Vehicle impact",
    "event_status": "Event status",
    "scheduled_start": "Scheduled start",
    "scheduled_end": "Scheduled end",
}
OUTCOMES = {
    "CHANGED_CANDIDATE": "Possible change",
    "PRESERVED_CANDIDATE": "Same supported field value",
    "DEFERRED": "Cannot decide",
}


def _text(value: str) -> str:
    """Untrusted evidence stays literal when a Markdown viewer renders the report."""
    escaped = html.escape(value, quote=True)
    for char in ("\\", "`", "*", "_", "{", "}", "[", "]", "(", ")", "#", "!", "|", "~"):
        escaped = escaped.replace(char, "\\" + char)
    return escaped.replace("\r\n", "\n").replace("\r", "\n").replace("\n", "<br>")


def _value(claim: ScopedClaim | None) -> str:
    if claim is None:
        return "Not available — do not infer a value"
    if claim.predicate in {"scheduled_start", "scheduled_end"}:
        # Keep accuracy next to the instant. A schedule is never observed reopening.
        try:
            value = json.loads(claim.value)
        except ValueError:
            return _text(claim.value)
        if isinstance(value, dict) and set(value) == {"instant", "accuracy"}:
            return _text(f"{value['instant']} ({value['accuracy']})")
    return _text(claim.value)


def build_change_report(comparison: DomainComparison) -> str:
    """Caller must first verify custody; this only checks internal report bindings.

    No source admission, model call, database read or quota promotion occurs here.
    The output intentionally omits complete source envelopes and filesystem paths.
    """
    checked = DomainComparison.model_validate(comparison)
    if len(checked.observations) != 2 or tuple(r.predicate for r in checked.rows) != PREDICATES:
        raise ValueError("Report needs exactly two observations and the four ordered predicates")
    inventories = []
    for snapshot in checked.observations:
        claims = {c.predicate: c for c in snapshot.claims}
        if (
            len(claims) != len(snapshot.claims)
            or set(claims) - set(PREDICATES)
            or set(snapshot.deferred) - set(PREDICATES)
            or set(claims) & set(snapshot.deferred)
            or set(claims) | set(snapshot.deferred) != set(PREDICATES)
        ):
            raise ValueError("Report claim/deferred inventory differs from the bounded domain")
        for claim in snapshot.claims:
            if claim.source != snapshot.source_document.source:
                raise ValueError("Report claim source differs from observation")
            validate_quotes(claim, [snapshot.source_document])
        inventories.append(claims)
    for row in checked.rows:
        a, b = inventories[0].get(row.predicate), inventories[1].get(row.predicate)
        if row.prior != a or row.current != b:
            raise ValueError("Report row differs from observation inventory")
        if row.status != "DEFERRED" and (
            a is None
            or b is None
            or a.entity != b.entity
            or a.geography != b.geography
            or a.affected_scope != b.affected_scope
            or checked.ordering == "DEFERRED"
            or any(row.predicate in s.deferred for s in checked.observations)
            or (row.status == "PRESERVED_CANDIDATE") != (a.value == b.value)
        ):
            raise ValueError("Report must retain deferred correspondence or field difference")
    counts = Counter(r.status for r in checked.rows)
    lines = [
        "# Source change report",
        "",
        "This compares two source observations. It does not decide whether the model "
        "understands the change.",
        "",
        f"- Possible changes: {counts['CHANGED_CANDIDATE']}",
        f"- Same supported field values: {counts['PRESERVED_CANDIDATE']}",
        f"- Cannot decide: {counts['DEFERRED']}",
        "",
        "## What changed and what stayed the same",
        "",
        "| Field | Before | After | Finding |",
        "| --- | --- | --- | --- |",
    ]
    for row in checked.rows:
        lines.append(
            f"| {LABELS[row.predicate]} | {_value(row.prior)} | {_value(row.current)} "
            f"| {OUTCOMES[row.status]} |"
        )
    lines += ["", "## Why these findings are limited", ""]
    for row in checked.rows:
        lines.append(f"- **{LABELS[row.predicate]}:** {_text(row.reason)}")
    lines += [
        "",
        "- Only vehicle impact, event status, scheduled start and scheduled end are covered.",
        "- Older ancestry, intermediate observations and assertion applicability remain unknown.",
        "- Scheduled dates do not establish observed reopening or inferred event status.",
        "- Source quotations prove presence, not semantic correctness.",
        "- LLM annotation: not included in this source-only report.",
        "- Separate LLM verification: not included in this source-only report.",
        "- Execution: not authorized. The report applies no catalog changes.",
        "- Global benchmark quota credit: zero.",
        "",
        "## Source identity and evidence",
        "",
        f"Observation relationship: {_text(checked.ordering)}.",
        "",
    ]
    for label, snapshot in zip(("Before", "After"), checked.observations, strict=True):
        source = snapshot.source_document.source
        lines += [
            f"### {label} observation",
            "",
            f"- Publisher: {_text(source.provider_id)}",
            f"- Event identity: {_text(source.message_id)}",
            f"- Version: {_text(source.version_id)}",
            f"- Selected-view SHA-256: {snapshot.source_view_sha256}",
            f"- Parent capture SHA-256: {snapshot.parent_capture_sha256}",
            f"- Mapping SHA-256: {snapshot.mapping_sha256}",
            "",
        ]
        for claim in snapshot.claims:
            lines += [f"**{LABELS[claim.predicate]} — quoted evidence**", ""]
            for citation in claim.citations:
                lines.append(f"- {_text(citation.field_path)}: {_text(citation.quote)}")
            lines.append("")
    lines += [
        "## Report binding",
        "",
        "Format: saferev-source-change-report-v1.",
        f"Comparison SHA-256: {digest(checked.model_dump(mode='json'))}.",
        "This hash binds the saved comparison; it does not renew source eligibility.",
        "",
    ]
    report = "\n".join(lines)
    if len(report.encode()) > 200_000:
        raise ValueError("Readable report exceeds its export bound")
    return report
