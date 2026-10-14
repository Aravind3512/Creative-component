"""Negative and preservation checks for the additive CAP structural checkpoint."""

import hashlib
from datetime import UTC, datetime
from typing import Literal

import pytest
from pydantic import ValidationError

from saferev.cap_policy import CapCaptureContext, CapInspection, CapSource, decode_cap, inspect_cap

NS = "urn:oasis:names:tc:emergency:cap:1.2"
INFO = (
    "<info><event>fixture</event><headline>closed</headline>"
    "<area><areaDesc>A</areaDesc></area></info>"
)


def xml(
    identifier: str,
    sent: str = "2026-10-13T10:00:00-05:00",
    *,
    kind: str = "Alert",
    references: str = "",
    info: str = INFO,
    sender: str = "issuer",
    extra: str = "",
    status: str = "Actual",
    scope: str = "Public",
) -> bytes:
    return (
        f'<alert xmlns="{NS}"><identifier>{identifier}</identifier><sender>{sender}</sender>'
        f"<sent>{sent}</sent><status>{status}</status><msgType>{kind}</msgType>"
        f"<scope>{scope}</scope><references>{references}</references>{extra}{info}</alert>"
    ).encode()


def source(
    data: bytes,
    *,
    family: Literal["NWS", "IPAWS"] = "NWS",
    stream: str = "fixture",
    receipt: bool = False,
) -> CapSource:
    return CapSource(
        data=data,
        context=CapCaptureContext(
            family=family,
            carrier="fixture carrier",
            stream_id=stream,
            raw_path="fixture.xml",
            raw_sha256=hashlib.sha256(data).hexdigest(),
            capture_id="fixture-capture" if receipt else None,
            retrieved_at=datetime(2026, 10, 13, tzinfo=UTC) if receipt else None,
            endpoint="https://example.org" if receipt else None,
            response_status=200 if receipt else None,
            truncated=False if receipt else None,
            stream_bound_to_capture=receipt,
        ),
    )


def test_all_languages_areas_geometry_and_extensions_retained() -> None:
    info = (
        '<info><language>fr-FR</language><description xml:lang="fr">premier</description>'
        "<area><areaDesc>A</areaDesc><polygon>1,2 3,4 1,2</polygon>"
        "<geocode><valueName>X</valueName><value>Y</value></geocode>"
        "<altitude>100</altitude><ceiling>200</ceiling></area>"
        "<area><areaDesc>B</areaDesc><circle>1,2 10</circle></area></info>"
        "<info><language>en-US</language><description>second</description>"
        "<area><areaDesc>C</areaDesc></area></info>"
    )
    data = xml("a", info=info, extra='<extension xmlns="urn:extra" attr="value">raw</extension>')
    item = source(data)
    decoded = decode_cap(item.data, item.context)
    assert decoded.record is not None
    record = decoded.record
    assert [i.language for i in record.infos] == ["fr-FR", "en-US"]
    assert [len(i.area_paths) for i in record.infos] == [2, 1]
    fields = {n.path: n for n in record.nodes}
    assert fields["alert/info[1]/description[1]"].text == "premier"
    assert fields["alert/info[1]/description[1]"].attributes == {
        "{http://www.w3.org/XML/1998/namespace}lang": "fr"
    }
    assert fields["alert/info[1]/area[1]/altitude[1]"].text == "100"
    assert fields["alert/info[1]/area[1]/ceiling[1]"].text == "200"
    assert fields["alert/info[1]/area[2]/circle[1]"].text == "1,2 10"
    assert fields["alert/{urn:extra}extension[1]"].attributes == {"attr": "value"}
    assert hashlib.sha256(item.data).hexdigest() == decoded.observed_sha256


def test_defaults_distinguish_missing_and_explicit_blank_time() -> None:
    data = xml("a", info="<info><language/><effective/><area><areaDesc>A</areaDesc></area></info>")
    item = source(data)
    decoded = decode_cap(item.data, item.context)
    assert decoded.record is not None
    info = decoded.record.infos[0]
    assert info.language_defaulted and info.language == "en-US"
    # Explicit empty effective is malformed, not an absent-field default.
    assert info.effective.origin == "INVALID"
    assert info.onset.origin == "UNKNOWN" and info.expires.origin == "UNKNOWN"


def test_absent_effective_defaults_to_sent_without_inventing_onset_expiry() -> None:
    item = source(xml("a"))
    decoded = decode_cap(item.data, item.context)
    assert decoded.record is not None
    info = decoded.record.infos[0]
    assert info.effective.origin == "SPEC_DEFAULT_SENT"
    assert info.effective.utc == decoded.record.sent.utc and info.effective.lexical is None
    assert info.onset.utc is None and info.expires.utc is None


def test_malformed_reference_never_falls_back_to_identifier() -> None:
    parent = source(xml("parent"))
    child = source(xml("child", "2026-10-13T11:00:00-05:00", kind="Update", references="parent"))
    report = inspect_cap([parent, child])
    assert report.candidates[0].disposition == "MALFORMED_REFERENCE"
    assert not report.candidates[0].source_order_eligible


def test_utc_normalized_reference_matches_preserving_original_clock_spelling() -> None:
    parent = source(xml("parent", "2026-10-13T10:00:00-05:00"), receipt=True)
    child = source(
        xml(
            "child",
            "2026-10-13T11:00:00-05:00",
            kind="Update",
            references="issuer,parent,2026-10-13T15:00:00-00:00",
        ),
        receipt=True,
    )
    report = inspect_cap([parent, child])
    candidate = report.candidates[0]
    assert candidate.source_order_eligible and candidate.capture_metadata_complete
    assert candidate.benchmark_eligibility == "NOT_ASSESSED"
    assert report.decoded[0].record.sent.lexical == "2026-10-13T10:00:00-05:00"


@pytest.mark.parametrize("scope", ["stream", "family"])
def test_namespace_does_not_cross_streams_or_families(scope: str) -> None:
    parent = source(
        xml("parent"),
        stream="other" if scope == "stream" else "fixture",
        family="IPAWS" if scope == "family" else "NWS",
    )
    child = source(
        xml(
            "child",
            "2026-10-13T11:00:00-05:00",
            kind="Update",
            references="issuer,parent,2026-10-13T10:00:00-05:00",
        )
    )
    assert inspect_cap([parent, child]).candidates[0].disposition == "MISSING_PARENT"


def test_conflicting_identity_alternatives_cannot_select_parent_or_child() -> None:
    a = source(xml("parent"))
    alternative = source(xml("parent", info=INFO.replace("closed", "open")))
    child = source(
        xml(
            "child",
            "2026-10-13T11:00:00-05:00",
            kind="Update",
            references="issuer,parent,2026-10-13T10:00:00-05:00",
        )
    )
    assert inspect_cap([a, alternative, child]).candidates[0].disposition == "AMBIGUOUS_PARENT"
    other_child = source(
        xml(
            "child",
            "2026-10-13T11:00:00-05:00",
            kind="Update",
            references="issuer,parent,2026-10-13T10:00:00-05:00",
            info=INFO.replace("closed", "open"),
        )
    )
    assert all(
        c.disposition == "AMBIGUOUS_CHILD" for c in inspect_cap([a, child, other_child]).candidates
    )


@pytest.mark.parametrize(
    "sent,reason",
    [
        ("2026-10-13T10:00:00-05:00", "SELF_REFERENCE"),
        ("2026-10-13T11:00:00-05:00", "NON_PRECEDING_PARENT"),
        ("2026-10-13T12:00:00-05:00", "NON_PRECEDING_PARENT"),
    ],
)
def test_self_tied_and_future_references_rejected(sent: str, reason: str) -> None:
    child = source(
        xml("same", "2026-10-13T10:00:00-05:00", kind="Update", references=f"issuer,same,{sent}")
    )
    parents = [] if reason == "SELF_REFERENCE" else [source(xml("same", sent))]
    assert inspect_cap([*parents, child]).candidates[0].disposition == reason


def test_multiple_parents_and_missing_older_ancestry_are_distinct() -> None:
    parent = source(
        xml("parent", kind="Update", references="issuer,missing,2026-10-13T09:00:00-05:00")
    )
    second = source(xml("second", "2026-10-13T10:30:00-05:00"))
    child = source(
        xml(
            "child",
            "2026-10-13T11:00:00-05:00",
            kind="Update",
            references=(
                "issuer,parent,2026-10-13T10:00:00-05:00 issuer,second,2026-10-13T10:30:00-05:00"
            ),
        )
    )
    report = inspect_cap([parent, second, child])
    assert sum(c.source_order_eligible for c in report.candidates) == 2
    key = report.decoded[-1].record.version_key
    state = next(s for s in report.ancestry if s.version_key == key)
    assert not state.direct_context_gap and state.older_context_gap


def test_header_only_cancel_does_not_retract_claims_or_invent_all_clear() -> None:
    parent = source(xml("parent"))
    cancel = source(
        xml(
            "cancel",
            "2026-10-13T11:00:00-05:00",
            kind="Cancel",
            info="",
            references="issuer,parent,2026-10-13T10:00:00-05:00",
        )
    )
    report = inspect_cap([parent, cancel])
    assert report.candidates[0].lifecycle_only
    assert report.candidates[0].semantic_status == "NOT_ASSESSED"
    assert report.decoded[1].record.infos == []
    assert report.execution_enabled is False


def test_duplicate_captures_retain_receipts_without_last_write_provenance() -> None:
    raw = xml("parent")
    child = source(
        xml(
            "child",
            "2026-10-13T11:00:00-05:00",
            kind="Update",
            references="issuer,parent,2026-10-13T10:00:00-05:00",
        ),
        receipt=True,
    )
    report = inspect_cap([source(raw), source(raw, receipt=True), child])
    assert len(report.decoded) == 3 and report.duplicate_capture_count == 1
    assert not report.candidates[0].capture_metadata_complete
    assert "MISSING_CAPTURE_ID" in report.candidates[0].issues


@pytest.mark.parametrize(
    "sent", ["2026-10-13T15:00:00Z", "2026-10-13T15:00:00+00:00", "2026-10-13T15:00:00", "bad"]
)
def test_nonconformant_times_retained_without_eligible_identity(sent: str) -> None:
    data = xml("child", sent, kind="Update", references="issuer,parent,2026-10-13T10:00:00-05:00")
    item = source(data)
    report = inspect_cap([item])
    assert report.decoded[0].record.sent.lexical == sent
    assert "SENT_NONCONFORMANT" in report.decoded[0].record.diagnostics
    assert report.candidates[0].disposition == "IDENTITY_NONCONFORMANT"


@pytest.mark.parametrize("encoding", ["utf-8", "utf-16", "utf-32"])
def test_entity_declarations_fail_before_expansion(encoding: str) -> None:
    data = '<!DOCTYPE alert [<!ENTITY x "expanded">]><alert>&x;</alert>'.encode(encoding)
    item = source(data)
    report = decode_cap(item.data, item.context)
    assert report.record is None and "declarations" in report.failures[0]
    assert report.observed_sha256 == hashlib.sha256(data).hexdigest()


def test_failed_duplicate_singleton_retains_nodes_and_hash() -> None:
    item = source(xml("a", extra="<identifier>b</identifier>"))
    result = decode_cap(item.data, item.context)
    assert result.record is None and "Duplicate singleton" in result.failures[0]
    assert len([n for n in result.retained_nodes_on_failure if "/identifier[" in n.path]) == 2


def test_unchecked_context_or_data_hash_change_fails_explicitly() -> None:
    item = source(xml("a"))
    corrupt = item.model_copy(
        update={"context": item.context.model_copy(update={"family": "wrong"})}
    )
    with pytest.raises(ValidationError):
        inspect_cap([corrupt])
    changed = item.model_copy(update={"data": xml("different")})
    assert inspect_cap([changed]).decoded[0].failures == ["RAW_HASH_MISMATCH"]


def test_record_roundtrip_does_not_enable_execution() -> None:
    result = inspect_cap([source(xml("a"))])
    roundtrip = CapInspection.model_validate_json(result.model_dump_json())
    assert roundtrip == result and roundtrip.execution_enabled is False


def test_mutual_declared_cycle_cannot_be_repaired_by_dropping_future_edge() -> None:
    older = source(xml("a", kind="Update", references="issuer,b,2026-10-13T11:00:00-05:00"))
    newer = source(
        xml(
            "b",
            "2026-10-13T11:00:00-05:00",
            kind="Update",
            references="issuer,a,2026-10-13T10:00:00-05:00",
        )
    )
    report = inspect_cap([older, newer])
    assert not any(c.source_order_eligible for c in report.candidates)
    assert {c.disposition for c in report.candidates} == {
        "NON_PRECEDING_PARENT",
        "CYCLIC_DECLARATION",
    }
    assert all("DECLARED_REFERENCE_CYCLE" in c.issues for c in report.candidates)


def test_resource_failure_retains_input_identity(monkeypatch) -> None:
    item = source(xml("a"))
    monkeypatch.setattr("saferev.cap_policy.MAX_NODES", 3)
    result = decode_cap(item.data, item.context)
    assert result.record is None and "resource limit" in result.failures[0]
    assert result.context.raw_sha256 == hashlib.sha256(item.data).hexdigest()


def test_bodyless_update_and_nonpublic_context_are_explicit_gaps() -> None:
    item = source(xml("a", kind="Update", info="", status="Test", scope="Restricted"))
    result = decode_cap(item.data, item.context)
    assert result.record is not None
    assert "BODY_ABSENT_NON_CANCEL" in result.record.diagnostics
    assert "ORDINARY_PUBLIC_CLAIM_CONTEXT_UNSUPPORTED" in result.record.diagnostics
    assert result.record.semantic_status == "NOT_ASSESSED"


def test_profile_code_is_retained_without_asserting_ipaws_conformance() -> None:
    item = source(xml("a", extra="<code>IPAWSv1.0</code>"), family="IPAWS")
    result = decode_cap(item.data, item.context)
    assert result.record is not None and result.record.profile_codes == ["IPAWSv1.0"]
    assert "IPAWS_PROFILE_VALIDATION_NOT_IMPLEMENTED" in result.record.diagnostics
    assert result.record.authenticity == "NOT_AUTHENTICATED"


def test_unsupported_xml_encoding_is_a_retained_failure_not_batch_abort() -> None:
    data = b'<?xml version="1.0" encoding="UNKNOWN-ENCODING"?>' + xml("a")
    broken = source(data)
    good = source(xml("good"))
    report = inspect_cap([broken, good])
    assert report.decoded[0].record is None
    assert "LookupError" in report.decoded[0].failures[0]
    assert report.decoded[0].observed_sha256 == hashlib.sha256(data).hexdigest()
    assert report.decoded[1].record is not None
