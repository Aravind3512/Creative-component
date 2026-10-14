"""Pinned offline source schemas cannot fetch hints or conceal invalid structures."""

import hashlib
import shutil
from pathlib import Path

import pytest

from saferev import source_schema
from saferev.cap_policy import CapCaptureContext, CapSource
from saferev.source_schema import validate_cap_schema, validate_wzdx_schema
from saferev.wzdx_policy import WzdxContext, WzdxSource

CAP = (
    '<alert xmlns="urn:oasis:names:tc:emergency:cap:1.2"><identifier>fixture</identifier>'
    "<sender>issuer</sender><sent>2026-10-13T00:00:00-00:00</sent><status>Actual</status>"
    "<msgType>Cancel</msgType><scope>Public</scope></alert>"
)


def cap(data: str) -> CapSource:
    body = data.encode()
    return CapSource(
        data=body,
        context=CapCaptureContext(
            family="IPAWS",
            carrier="fixture",
            stream_id="fixture",
            raw_path="fixture",
            raw_sha256=hashlib.sha256(body).hexdigest(),
        ),
    )


def test_header_only_cancel_and_lax_signature_syntax_are_not_authentication():
    data = CAP.replace(
        "</alert>",
        '<Signature xmlns="http://www.w3.org/2000/09/xmldsig#"><anything/></Signature></alert>',
    )
    r = validate_cap_schema(cap(data))
    assert r.status == "VALID_SYNTAX" and r.cap.record is not None
    assert r.authentication == "NOT_AUTHENTICATED" and r.benchmark_eligibility == "NOT_ASSESSED"


def test_xsd_rejects_invalid_enums_nested_content_and_unknown_extensions():
    for data in (
        CAP.replace("Actual", "invented"),
        CAP.replace("</alert>", "<foreign/></alert>"),
        CAP.replace("<scope>Public</scope>", "<scope><nested/></scope>"),
    ):
        r = validate_cap_schema(cap(data))
        assert r.status in ("INVALID_SYNTAX", "NOT_RUN") and r.issues


def test_dtd_stops_before_schema_parser():
    r = validate_cap_schema(cap('<!DOCTYPE alert [<!ENTITY x "fixture">]>' + CAP))
    assert r.status == "NOT_RUN" and r.cap.failures


def test_remote_schema_hint_is_ignored(monkeypatch):
    import urllib.request

    monkeypatch.setattr(
        urllib.request, "urlopen", lambda *args, **kwargs: pytest.fail("remote schema request")
    )
    data = CAP.replace(
        "<alert ",
        '<alert xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
        'xsi:schemaLocation="urn:oasis:names:tc:emergency:cap:1.2 '
        'https://example.org/untrusted.xsd" ',
    )
    assert validate_cap_schema(cap(data)).status == "VALID_SYNTAX"


def test_manifest_and_asset_tamper_detected_even_after_cache_use(tmp_path, monkeypatch):
    validate_cap_schema(cap(CAP))
    folder = tmp_path / "specs"
    shutil.copytree(source_schema.ASSETS, folder)
    monkeypatch.setattr(source_schema, "ASSETS", folder)
    (folder / "CAP-v1.2.xsd").write_bytes(b"changed")
    with pytest.raises(ValueError, match="asset changed"):
        validate_cap_schema(cap(CAP))
    (folder / "manifest.json").write_bytes(b"changed")
    with pytest.raises(ValueError, match="manifest changed"):
        validate_cap_schema(cap(CAP))


def test_versioned_wzdx_schema_validates_original_exposed_fixture():
    path = next(Path("data/raw").glob("wzdx-*.json"))
    data = path.read_bytes()
    s = WzdxSource(
        data=data,
        context=WzdxContext(
            publisher="Iowa DOT",
            stream_id="legacy",
            endpoint="https://example.org",
            raw_path=str(path),
            raw_sha256=hashlib.sha256(data).hexdigest(),
        ),
    )
    r = validate_wzdx_schema(s)
    assert r.status == "VALID_SYNTAX" and r.wzdx.raw_envelope is not None
    assert "CAPTURE_RECEIPT_UNBOUND" in r.wzdx.context_gaps


def test_wzdx_wrong_version_not_validated_with_4_0_schema():
    data = b'{"type":"FeatureCollection","road_event_feed_info":{"version":"4.2"},"features":[]}'
    s = WzdxSource(
        data=data,
        context=WzdxContext(
            publisher="fixture",
            stream_id="fixture",
            endpoint="https://example.org",
            raw_path="fixture",
            raw_sha256=hashlib.sha256(data).hexdigest(),
        ),
    )
    assert validate_wzdx_schema(s).status == "NOT_RUN"


def test_unbundled_reference_has_no_network_fallback():
    from referencing import Registry
    from referencing.exceptions import NoSuchResource

    with pytest.raises(NoSuchResource):
        Registry().get_or_retrieve("https://example.org/not-bundled")
