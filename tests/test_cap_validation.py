"""CAP field/profile diagnostics retain evidence and avoid conformance claims."""

import hashlib

import pytest

from saferev.cap_policy import CapSource
from saferev.cap_validation import validate_cap_fields

INFO = (
    "<info><category>Met</category><event>fixture event</event><urgency>Expected</urgency>"
    "<severity>Severe</severity><certainty>Likely</certainty>"
    "<eventCode><valueName>SAME</valueName><value>TOR</value></eventCode>"
    "<expires>2026-10-14T00:00:00-00:00</expires><area><areaDesc>A</areaDesc>"
    "<polygon>0,0 0,1 1,1 0,0</polygon><circle>0,0 1</circle></area></info>"
)


def check(
    info: str = INFO,
    *,
    headers: str = "",
    kind: str = "Alert",
    scope: str = "Public",
    family: str = "NWS",
    status: str = "Actual",
):
    data = (
        '<alert xmlns="urn:oasis:names:tc:emergency:cap:1.2">'
        "<identifier>fixture</identifier><sender>issuer</sender>"
        f"<sent>2026-10-13T00:00:00-00:00</sent><status>{status}</status>"
        f"<msgType>{kind}</msgType><scope>{scope}</scope>{headers}{info}</alert>"
    ).encode()
    source = CapSource.model_validate(
        {
            "data": data,
            "context": {
                "family": family,
                "carrier": "fixture",
                "stream_id": "fixture",
                "raw_path": "fixture",
                "raw_sha256": hashlib.sha256(data).hexdigest(),
            },
        }
    )
    return validate_cap_fields(source)


def test_retention_and_explicit_limits() -> None:
    result = check()
    assert not result.issues
    assert result.decoded.record is not None
    assert result.xsd_conformance == "NOT_CERTIFIED"
    assert result.benchmark_eligibility == "NOT_ASSESSED"
    assert "MISSING_CAPTURE_ID" in result.policy_gaps


@pytest.mark.parametrize("replacement", ["Urgent", "", "Expected<fake/>"])
def test_enum_and_scalar_failure(replacement: str) -> None:
    result = check(INFO.replace("Expected", replacement))
    assert result.issues
    assert result.decoded.record is not None


def test_required_body_field_and_order() -> None:
    result = check(INFO.replace("<category>Met</category>", ""))
    assert any(i.reason == "CARDINALITY" for i in result.issues)
    result = check(
        INFO.replace("<event>fixture event</event>", "").replace(
            "</certainty>", "</certainty><event>fixture event</event>"
        )
    )
    assert any(i.reason == "ELEMENT_ORDER" for i in result.issues)


@pytest.mark.parametrize(
    "scope,field",
    [("Private", "PRIVATE_ADDRESSES_MISSING"), ("Restricted", "RESTRICTED_CONTEXT_MISSING")],
)
def test_distribution_conditions(scope: str, field: str) -> None:
    result = check(scope=scope)
    assert any(i.reason == field for i in result.issues)
    assert "ORDINARY_PUBLIC_CONTEXT_UNSUPPORTED" in result.policy_gaps


@pytest.mark.parametrize(
    "polygon", ["0,0 0,1 1,1", "0,0 0,1 1,1 0,2", "91,0 0,1 1,1 91,0", "nan,0 0,1 1,1 nan,0"]
)
def test_polygon_geometry_failure(polygon: str) -> None:
    result = check(INFO.replace("0,0 0,1 1,1 0,0", polygon))
    assert any("/polygon" in i.path for i in result.issues)


@pytest.mark.parametrize("circle", ["0,0 -1", "0,0 nan", "181,0 1", "0,0"])
def test_circle_geometry_failure(circle: str) -> None:
    result = check(INFO.replace("0,0 1</circle>", circle + "</circle>"))
    assert any("/circle" in i.path for i in result.issues)


@pytest.mark.parametrize(
    "altitude,reason",
    [
        ("<ceiling>3</ceiling>", "CEILING_WITHOUT_ALTITUDE"),
        ("<altitude>4</altitude><ceiling>3</ceiling>", "REVERSED_ALTITUDE_RANGE"),
        ("<altitude>NaN</altitude>", "INVALID_DECIMAL"),
        ("<altitude>1e3</altitude>", "INVALID_DECIMAL"),
    ],
)
def test_altitude_conditions(altitude: str, reason: str) -> None:
    result = check(INFO.replace("</area>", altitude + "</area>"))
    assert any(i.reason == reason for i in result.issues)


def test_time_unknown_and_reversed_validity() -> None:
    result = check(INFO.replace("2026-10-14T00:00:00-00:00", "2026-10-12T00:00:00-00:00"))
    assert any(i.reason == "NONPOSITIVE_INFORMATION_VALIDITY" for i in result.issues)
    result = check(INFO.replace("2026-10-14T00:00:00-00:00", "2026-10-14T00:00:00Z"))
    assert any("NONCONFORMANT" in i for i in result.policy_gaps)


def test_declared_profile_checks_do_not_certify_conditional_context() -> None:
    result = check(headers="<code>IPAWSv1.0</code>", family="IPAWS")
    assert result.declared_ipaws and not result.issues
    assert "IPAWS_DISSEMINATION_CONTEXT_REQUIRED" in result.policy_gaps
    result = check(
        INFO.replace("<expires>2026-10-14T00:00:00-00:00</expires>", ""),
        headers="<code>IPAWSv1.0</code>",
        family="IPAWS",
    )
    assert any(i.reason == "IPAWS_EXPIRY_REQUIRED" for i in result.issues)
    result = check(family="IPAWS")
    assert "IPAWS_PROFILE_NOT_DECLARED" in result.policy_gaps


def test_profile_blocks_with_distinct_codes_are_retained() -> None:
    result = check(
        INFO + INFO.replace("<value>TOR</value>", "<value>SVR</value>"),
        headers="<code>IPAWSv1.0</code>",
        family="IPAWS",
    )
    assert any(i.reason == "IPAWS_CATEGORY_EVENT_CODE_MISMATCH" for i in result.issues)
    assert len(result.decoded.record.infos) == 2
    assert "SAME_LANGUAGE_OVERLAP_REQUIRES_REVIEW" in result.policy_gaps


def test_public_test_and_header_cancel_remain_unassessed() -> None:
    result = check(INFO.replace("<value>TOR</value>", "<value>RWT</value>"))
    assert any("PUBLIC_TEST_EVENT_CODE" in i for i in result.policy_gaps)
    result = check("", kind="Cancel", headers="<code>IPAWSv1.0</code>")
    assert "NO_BODY_LIFECYCLE_ONLY" in result.policy_gaps
    assert "IPAWS_RELATED_UNEXPIRED_REFERENCE_SET_UNVERIFIED" in result.policy_gaps


def test_unknown_extension_duplicate_and_mixed_text() -> None:
    result = check(
        INFO.replace(
            "<event>fixture event</event>",
            '<event>fixture event</event><event>second</event><ext xmlns="urn:foreign">kept</ext>',
        )
    )
    assert any(i.reason == "CARDINALITY" for i in result.issues)
    assert any(i.reason == "UNSUPPORTED_ELEMENT_OR_NAMESPACE" for i in result.issues)
    result = check(INFO.replace("<area>", "<area>unexpected"))
    assert any(i.reason == "MIXED_CONTAINER_TEXT" for i in result.issues)
