"""Authored protocol adapter checks; links are not semantic accuracy evidence."""

import hashlib

import pytest

from saferev.cap_policy import CapCaptureContext, CapSource
from saferev.revision.cap_adapter import inspect_authored_cap


def source(identifier, hour, kind="Alert", references="", body="fixture", family="NWS"):
    raw = (
        f'<alert xmlns="urn:oasis:names:tc:emergency:cap:1.2">'
        f"<identifier>{identifier}</identifier><sender>issuer</sender>"
        f"<sent>2026-10-18T{hour:02}:00:00-00:00</sent><status>Actual</status>"
        f"<msgType>{kind}</msgType><scope>Public</scope>"
        f"<references>{references}</references>"
        + (f"<info><event>{body}</event></info>" if body else "")
        + "</alert>"
    ).encode()
    return CapSource(
        data=raw,
        context=CapCaptureContext(
            family=family,
            carrier="authored protocol fixture",
            stream_id="AUTHORED-CAP",
            raw_path="authored.xml",
            raw_sha256=hashlib.sha256(raw).hexdigest(),
        ),
    )


@pytest.mark.parametrize("family", ["NWS", "IPAWS"])
def test_declared_update_and_header_cancel_reach_chain_without_semantic_inference(family):
    root = source("a", 1, family=family)
    update = source("b", 2, "Update", "issuer,a,2026-10-18T01:00:00-00:00", family=family)
    cancel = source("c", 3, "Cancel", "issuer,b,2026-10-18T02:00:00-00:00", "", family)
    result = inspect_authored_cap([root, update, cancel])
    assert len(result.chain.links) == 2
    assert result.chain.contexts[-1].relation == "CANCEL"
    assert result.chain.contexts[-1].header_only
    assert result.real_sequence_quota_credit == 0 and result.execution_authorized is False
    assert result.semantic_status == "NOT_EVALUATED"
    assert not result.unadapted_versions
    assert all(c.older_context_status == "UNKNOWN" for c in result.chain.contexts)


def test_missing_parent_is_a_gap_not_available_evidence():
    update = source("b", 2, "Update", "issuer,a,2026-10-18T01:00:00-00:00")
    result = inspect_authored_cap([update])
    assert not result.chain.links
    assert result.chain.contexts[0].missing_direct_predecessors[0].raw_sha256 is None
    assert "MISSING_DIRECT_CONTEXT" in {i.code for i in result.chain.issues}


def test_conflicting_parent_and_malformed_reference_remain_unadapted():
    root = source("a", 1)
    conflicting = source("a", 1, body="different bytes")
    update = source("b", 2, "Update", "issuer,a,2026-10-18T01:00:00-00:00")
    malformed = source("c", 3, "Update", "bad-token")
    result = inspect_authored_cap([root, conflicting, update, malformed])
    assert not result.chain.links
    reasons = {r for values in result.unadapted_versions.values() for r in values}
    assert reasons == {"AMBIGUOUS_PARENT", "MALFORMED_REFERENCE"}
    assert "CONFLICTING_VERSION_BYTES" in {i.code for i in result.chain.issues}
    assert len(result.policy.decoded) == 4


def test_invalid_hash_and_unlabelled_stream_never_become_links():
    root = source("a", 1)
    root.context.raw_sha256 = "a" * 64
    result = inspect_authored_cap([root])
    assert result.chain is None
    assert result.policy.decoded[0].failures == ["RAW_HASH_MISMATCH"]
    root.context.stream_id = "REAL"
    with pytest.raises(ValueError, match="AUTHORED"):
        inspect_authored_cap([root])


def test_self_reference_and_unbound_update_remain_explicitly_unadapted():
    self_ref = source("self", 2, "Update", "issuer,self,2026-10-18T02:00:00-00:00")
    no_ref = source("empty", 3, "Update")
    result = inspect_authored_cap([self_ref, no_ref])
    assert result.chain is None
    assert {r for rs in result.unadapted_versions.values() for r in rs} == {
        "SELF_REFERENCE",
        "UPDATE_OR_CANCEL_WITHOUT_REFERENCES",
    }


def test_existing_policy_nonconformant_time_stays_rejected():
    item = source("a", 1)
    item.data = item.data.replace(b"-00:00", b"+00:00")
    item.context.raw_sha256 = hashlib.sha256(item.data).hexdigest()
    result = inspect_authored_cap([item])
    assert result.chain is None
    assert list(result.unadapted_versions.values()) == [["SENT_NONCONFORMANT"]]


def test_missing_reference_offset_is_normalized_consistently():
    item = source("b", 8, "Update", "issuer,a,2026-10-18T01:00:00-05:00")
    result = inspect_authored_cap([item])
    assert result.chain.contexts[0].missing_direct_predecessors[0].version_id == (
        "2026-10-18T06:00:00+00:00"
    )


def test_cap_batch_bound_precedes_projection():
    with pytest.raises(ValueError, match="input bound"):
        inspect_authored_cap([source("a", 1)] * 501)
