"""Conditional IPAWS requirements require explicit context, not inferred channels."""

import hashlib

import pytest
from pydantic import ValidationError

from saferev.cap_policy import CapCaptureContext, CapSource
from saferev.ipaws_context import IpawsUseContext, check_ipaws_context


def source(event="<value>TOR</value>", params="", resource=""):
    data = (
        '<alert xmlns="urn:oasis:names:tc:emergency:cap:1.2"><identifier>fixture</identifier>'
        "<sender>issuer</sender><sent>2026-10-13T00:00:00-00:00</sent><status>Actual</status>"
        "<msgType>Alert</msgType><scope>Public</scope><code>IPAWSv1.0</code>"
        "<info><category>Met</category><event>fixture</event><urgency>Expected</urgency>"
        "<severity>Severe</severity><certainty>Likely</certainty>"
        "<eventCode><valueName>SAME</valueName>" + event + "</eventCode>"
        "<expires>2026-10-15T00:00:00-00:00</expires>"
        + params
        + resource
        + "<area><areaDesc>fixture</areaDesc></area></info></alert>"
    ).encode()
    return CapSource(
        data=data,
        context=CapCaptureContext(
            family="IPAWS",
            carrier="fixture",
            stream_id="fixture",
            raw_path="fixture",
            raw_sha256=hashlib.sha256(data).hexdigest(),
        ),
    )


def param(name, value):
    return f"<parameter><valueName>{name}</valueName><value>{value}</value></parameter>"


def context(**updates):
    return IpawsUseContext(
        channels=("EAS",), source_context_provenance="authored fixture context", **updates
    )


def test_unknown_channels_remain_unknown_no_profile_defaults():
    r = check_ipaws_context(source())
    assert "DISSEMINATION_CHANNELS_UNKNOWN" in r.unresolved
    assert r.semantic_conformance == "NOT_VERIFIED" and r.authentication == "NOT_AUTHENTICATED"
    assert r.use_context.channels is None


def test_conditional_assertion_without_provenance_and_unchecked_copy_rejected():
    with pytest.raises(ValidationError):
        IpawsUseContext(channels=("EAS",))
    forged = IpawsUseContext().model_copy(update={"channels": ("EAS",)})
    with pytest.raises(ValidationError):
        check_ipaws_context(source(), forged)


def test_eas_originator_requirement_and_expected_correspondence():
    r = check_ipaws_context(source(), context())
    assert any(i.reason == "SAME_ORIGINATOR_PARAMETER_REQUIRED" for i in r.issues)
    s = source(params=param("EAS-ORG", "CIV"))
    r = check_ipaws_context(s, context(expected_originator_same_code="CIV"))
    assert not r.issues and r.unresolved
    assert any(
        i.reason == "ORIGINATOR_CODE_CONTEXT_MISMATCH"
        for i in check_ipaws_context(s, context(expected_originator_same_code="WXR")).issues
    )


def test_event_code_conditional_cardinality_and_format():
    r = check_ipaws_context(source(event="<value>long</value>"), context())
    assert any(i.reason == "SINGLE_SAME_THREE_LETTER_EVENT_REQUIRED" for i in r.issues)


def test_gubernatorial_parameter_and_cmamtext_bounds():
    r = check_ipaws_context(
        source(params=param("CMAMtext", "x" * 91)), context(gubernatorial_must_carry=True)
    )
    assert {"GUBERNATORIAL_TRUE_PARAMETER_REQUIRED", "CMAMTEXT_EXCEEDS_90_CHARACTERS"} <= {
        i.reason for i in r.issues
    }
    r = check_ipaws_context(
        source(params=param("EAS-ORG", "CIV") + param("EAS-Must-Carry", "TRUE")),
        context(gubernatorial_must_carry=True, expected_originator_same_code="CIV"),
    )
    assert not r.issues


def test_broadcast_type_does_not_assert_audio_text_agreement():
    resource = (
        "<resource><resourceDesc>EAS Broadcast Content</resourceDesc>"
        "<mimeType>audio/plain</mimeType></resource>"
    )
    r = check_ipaws_context(source(resource=resource), context())
    assert any(i.reason == "IPAWS_BROADCAST_MIME_REQUIRED" for i in r.issues)
    assert any("BROADCAST_TEXT_AGREEMENT_UNVERIFIED" in i for i in r.unresolved)
