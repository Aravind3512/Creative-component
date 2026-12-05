"""Authored captures only: advertisement attachments cannot bypass quarantine."""

import hashlib
import json
from datetime import timedelta
from pathlib import Path

import httpx
import pytest
from test_fresh_intake import NOW, cohort
from test_nws_body import setup, sha

import saferev.nws_attachment as attachment
from saferev.fresh_intake import inspect_fresh_capture
from saferev.group_registry import Access, GroupRegistry
from saferev.nws_body import NWS_BODY_DEPENDENCIES, IndexPin, capture_bodies, prepare_card
from saferev.static_acceptance import FilePin

CAP = (
    b'<alert xmlns="urn:oasis:names:tc:emergency:cap:1.2"><identifier>fixture0</identifier>'
    b"<sender>issuer</sender><sent>2026-10-13T18:00:00-05:00</sent>"
    b"<status>Actual</status><msgType>Alert</msgType><scope>Public</scope>"
    b"<info><category>Met</category><event>authored event</event>"
    b"<urgency>Expected</urgency><severity>Minor</severity><certainty>Likely</certainty>"
    b"<description>SEALED_AUTHORED_SENTINEL</description>"
    b"<area><areaDesc>authored area</areaDesc></area></info></alert>"
)


def reference_card(tmp_path):
    data = json.dumps(
        {
            "type": "FeatureCollection",
            "features": [
                {
                    "id": "https://api.weather.gov/alerts/advertiser",
                    "properties": {
                        "references": [
                            {
                                "@id": "https://api.weather.gov/alerts/fixture0",
                            }
                        ]
                    },
                }
            ],
        }
    ).encode()
    store, attempt, config_sha, registry = cohort(tmp_path / "parent", body=data)
    manifest = tmp_path / "manifest.json"
    manifest.write_text(
        json.dumps(
            {
                "dependency_hashes": {p: sha(Path(p)) for p in NWS_BODY_DEPENDENCIES},
            }
        )
    )
    card = prepare_card(
        IndexPin(
            store=str(store),
            attempt_id=attempt,
            config_sha256=config_sha,
            body_sha256=hashlib.sha256(data).hexdigest(),
        ),
        starts_at=NOW - timedelta(minutes=1),
        ends_at=NOW + timedelta(hours=1),
        card_id="fixture",
        collection_manifest=FilePin(path=str(manifest), sha256=sha(manifest)),
        registry=registry,
        actor="test",
        session="fixture",
        capture_store=tmp_path / "bodies",
    )
    value = card.model_dump(mode="json")
    value.update(status="APPROVED", parent_proposal_sha256="a" * 64)
    path = tmp_path / "card.json"
    path.write_text(json.dumps(value))
    return path


def fixture(tmp_path, body=CAP, status=200, omit_stub=False, reference=False):
    card_path = reference_card(tmp_path) if reference else setup(tmp_path, approved=True)
    card = json.loads(card_path.read_bytes())
    registry = GroupRegistry(tmp_path / "events.jsonl")
    intake = inspect_fresh_capture(
        Path(card["index"]["store"]),
        card["index"]["attempt_id"],
        expected_config_sha256=card["index"]["config_sha256"],
        registry=registry,
        actor="test",
        session="fixture",
    )
    if omit_stub:
        intake.nodes = [n for n in intake.nodes if "/features/" not in n.version.raw_path]
    registry.ingest(
        [n.version for n in intake.nodes], [], actor="test", role="fixture", session="fixture"
    )
    index = tmp_path / "index.jsonl"
    index.write_text("".join(n.model_dump_json() + "\n" for n in intake.nodes))
    store = tmp_path / "bodies"
    with httpx.Client(
        transport=httpx.MockTransport(
            lambda r: httpx.Response(
                status,
                headers={"content-type": "application/cap+xml"},
                stream=httpx.ByteStream(body),
            ),
        )
    ) as client:
        result = capture_bodies(
            card_path,
            expected_card_sha256=sha(card_path),
            store=store,
            client=client,
            clock=lambda: NOW,
        )
    return store, result["attempts"][0]["id"], sha(card_path), registry, index


def assess(f):
    return attachment.assess_nws_attachment(
        f[0],
        f[1],
        expected_card_sha256=f[2],
        registry=f[3],
        registry_index=FilePin(path=str(f[4]), sha256=sha(f[4])),
        actor="test",
        session="fixture",
    )


def test_separate_body_retains_stubs_and_conservative_mirror_link(tmp_path):
    f = fixture(tmp_path)
    versions_before = f[3]._state()[0]
    before = {str(p): sha(p) for p in f[0].rglob("*") if p.is_file()}
    result = assess(f)
    assert len(result.attachments) == 1
    stub = result.attachments[0].advertising_record_id
    assert result.node is not None and result.node.version.record_id != stub
    assert any(
        {e.left, e.right} == {stub, result.node.version.record_id} and e.kind == "POSSIBLE_MIRROR"
        for e in result.candidate_links
    )
    assert result.node.version.source_policy_ready is False
    assert result.node.version.unresolved_membership
    assert f[3]._state()[0] == versions_before
    assert result.membership == "NOT_COMMITTED" and result.eligible_real_pairs == 0
    assert "SEALED_AUTHORED_SENTINEL" not in result.model_dump_json()
    assert before == {str(p): sha(p) for p in f[0].rglob("*") if p.is_file()}


@pytest.mark.parametrize(
    "body,issue",
    [
        (b"<broken/>", "CAP_RECORD_UNAVAILABLE"),
        (CAP.replace(b"fixture0", b"another"), "ADVERTISED_IDENTIFIER_MISMATCH"),
        (CAP.replace(b"Actual", b"Test"), "SOURCE_NOT_ACTUAL_PUBLIC"),
        (
            CAP.replace(b"2026-10-13T18:00:00-05:00", b"2026-10-15T18:00:00-05:00"),
            "SOURCE_CLOCK_INVALID",
        ),
    ],
)
def test_bad_or_mismatched_cap_never_gains_readiness(tmp_path, body, issue):
    result = assess(fixture(tmp_path, body))
    assert issue in result.issues
    assert result.node is None or not result.node.version.source_policy_ready
    if result.node is not None:
        assert result.candidate_links  # advertised identity retained even on mismatch


def test_failed_http_does_not_decode_or_attach(tmp_path):
    result = assess(fixture(tmp_path, status=503))
    assert result.node is None and not result.attachments
    assert "FAILED_CAPTURE_RETAINED" in result.issues


def test_incomplete_current_index_rejected(tmp_path):
    f = fixture(tmp_path)
    f[4].write_text("")
    with pytest.raises(ValueError, match="exactly cover"):
        assess(f)


def test_complete_index_without_advertising_stub_is_not_an_attachment(tmp_path):
    with pytest.raises(ValueError, match="Advertising index stub is absent"):
        assess(fixture(tmp_path, omit_stub=True))


def test_reference_advertisement_does_not_imply_same_version(tmp_path):
    f = fixture(tmp_path, reference=True)
    summary = json.loads((f[0] / "result.json").read_bytes())
    f = (f[0], summary["attempts"][1]["id"], *f[2:])
    result = assess(f)
    assert result.attachments[0].advertised_field_path.endswith("/references/0/@id")
    assert result.attachments[0].relation == "NON_VERSION_ADVERTISEMENT"
    assert result.node is not None and not result.candidate_links
    assert result.node.version.source_policy_ready is False


def test_concurrent_writer_invalidates_readonly_screen_snapshot(tmp_path, monkeypatch):
    f = fixture(tmp_path)
    original = attachment.screen_registered_intake

    def interleave(*args, **kwargs):
        edges = original(*args, **kwargs)
        f[3].record_access(
            Access(
                record_ids=[],
                material_paths_hashes={"synthetic": "a" * 64},
                kind="STRUCTURAL",
                purpose="concurrent authored access",
                allowed_split="structural",
                decision="ALLOWED",
            ),
            actor="other",
            role="fixture",
            session="other",
        )
        return edges

    monkeypatch.setattr(attachment, "screen_registered_intake", interleave)
    with pytest.raises(ValueError, match="Registry changed"):
        assess(f)


@pytest.mark.parametrize("mismatch", [False, True])
def test_pending_context_is_removable_but_identity_failures_are_not(tmp_path, mismatch):
    from saferev.group_registry import ContextResolution, VersionRecord, _canonical, _resolve

    result = assess(fixture(tmp_path, CAP.replace(b"fixture0", b"another") if mismatch else CAP))
    assert result.node is not None
    old = result.node.version
    assert "MEMBERSHIP_CHECK_PENDING: COMPLETE_COHORT_ACCEPTANCE_REQUIRED" in old.reasons
    values = old.model_dump()
    remaining = [r for r in old.reasons if not r.startswith("MEMBERSHIP_CHECK_PENDING:")]
    if mismatch:
        assert "ADVERTISED_IDENTIFIER_MISMATCH" in remaining
        remaining = []  # A caller must not erase this real failure as pending context.
    values.update(
        reasons=remaining, source_policy_ready=not remaining, unresolved_membership=bool(remaining)
    )
    resolution = ContextResolution(
        previous_record_sha256=hashlib.sha256(_canonical(old.model_dump(mode="json"))).hexdigest(),
        replacement=VersionRecord.model_validate(values),
        proof_paths_hashes={"authored": "a" * 64},
        reason="Authored test of the existing context-resolution boundary",
    )
    if mismatch:
        with pytest.raises(ValueError, match="cannot erase non-context failures"):
            _resolve(old, resolution, False)
    else:
        assert _resolve(old, resolution, False).reasons == remaining


def test_typed_policy_gaps_do_not_become_permanent_or_hide_unsupported_context(tmp_path):
    body = CAP.replace(b"<scope>Public</scope>", b"<scope>Public</scope><code>IPAWSv1.0</code>")
    body = body.replace(b"<status>Actual</status>", b"<status>System</status>")
    result = assess(fixture(tmp_path, body))
    assert result.node is not None
    assert "IPAWS_DISSEMINATION_CONTEXT_REQUIRED" in result.context_gaps
    assert "IPAWS_DISSEMINATION_CONTEXT_REQUIRED" not in result.issues
    assert (
        "MEMBERSHIP_CHECK_PENDING: CAP_POLICY_CONTEXT: IPAWS_DISSEMINATION_CONTEXT_REQUIRED"
        in result.node.version.reasons
    )
    assert "SOURCE_NOT_ACTUAL_PUBLIC" in result.issues
    assert "SOURCE_NOT_ACTUAL_PUBLIC" in result.node.version.reasons
    assert "ORDINARY_PUBLIC_CLAIM_CONTEXT_UNSUPPORTED" in result.issues
    assert "ORDINARY_PUBLIC_CLAIM_CONTEXT_UNSUPPORTED" in result.node.version.reasons
    assert not result.node.version.source_policy_ready
