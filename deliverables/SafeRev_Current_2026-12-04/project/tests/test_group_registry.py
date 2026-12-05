"""Synthetic metadata exercises v1 bytes/inheritance; no production quota records."""

import hashlib
import json

import pytest
from pydantic import ValidationError

from saferev.group_registry import (
    DOMAIN,
    SALT,
    Access,
    GroupRegistry,
    LinkEvidence,
    VersionFields,
    VersionRecord,
    component_bytes,
    encode_version,
    split_for_key,
)


def fields(identity="fixture", **updates):
    data = {
        "family": "NWS",
        "publisher": "publisher",
        "stream": "stream",
        "source_spec": "CAP1.2",
        "static_feed_version": "NOT_APPLICABLE",
        "source_identity": (identity,),
        "raw_sha256": "a" * 64,
    } | updates
    return VersionFields.model_validate(data)


def version(record_id, **updates):
    # Simulate the trusted capture branch with synthetic metadata in temp files only.
    data = {
        "record_id": record_id,
        "fields": fields(record_id),
        "raw_path": "synthetic fixture",
        "origin": "REAL_PUBLIC_CAPTURE",
        "exposure": "STRUCTURAL",
        "source_policy_ready": True,
        "unresolved_membership": False,
    } | updates
    return VersionRecord.model_validate(data)


def ingest(registry, versions=(), links=()):
    return registry.ingest(
        versions, links, actor="test", role="synthetic_fixture", session="test-only"
    )


def link(a, b, kind="SERIES", resolved=True):
    return LinkEvidence(
        left=a, right=b, kind=kind, evidence="synthetic metadata", resolved=resolved
    )


def for_split(wanted, start=0):
    # Deliberately cover parity branches with synthetic inputs, never rebalance data.
    for i in range(start, start + 100):
        v = version("fixture-" + str(i))
        key = hashlib.sha256(component_bytes([encode_version(v.fields)])).hexdigest()
        if split_for_key(key) == wanted:
            return v
    pytest.fail("synthetic branch fixture unavailable")


def test_exact_length_prefix_utf8_domain_and_salt():
    f = fields("é", publisher="é")
    values = ["NWS", "é", "stream", "CAP1.2", "NOT_APPLICABLE", '["é"]', "a" * 64]
    expected = b"".join(len(v.encode()).to_bytes(8, "big") + v.encode() for v in values)
    assert encode_version(f) == expected
    assert (
        component_bytes([expected, expected])
        == b"saferev-component-v1\0"
        + (1).to_bytes(8, "big")
        + len(expected).to_bytes(8, "big")
        + expected
    )
    assert SALT == b"saferev-evaluation-v1|2026-10-12|split-01"
    assert DOMAIN.endswith(b"\x00") and not SALT.endswith(b"\n")
    key = hashlib.sha256(component_bytes([expected])).hexdigest()
    parity = int(hashlib.sha256(SALT + b"\n" + key.encode()).hexdigest()[:2], 16) % 2
    assert split_for_key(key) == ("development" if parity else "reserved")


def test_unique_unsigned_sort_and_no_unicode_normalization():
    a = encode_version(fields("é"))
    b = encode_version(fields("e\u0301"))
    assert a != b
    assert component_bytes([b, a, a]) == component_bytes([a, b])
    with pytest.raises(ValueError):
        component_bytes([])


@pytest.mark.parametrize(
    "updates",
    [
        {"publisher": None},
        {"source_spec": ""},
        {"source_identity": ()},
        {"source_identity": ("",)},
        {"family": "GTFS_RT", "static_feed_version": None},
        {"family": "GTFS_RT", "static_feed_version": "NOT_APPLICABLE"},
        {"static_feed_version": "unknown"},
    ],
)
def test_missing_identity_and_static_context_block_encoding(updates):
    with pytest.raises(ValueError):
        encode_version(fields(**updates))


def test_initial_freeze_and_later_version_inherit_without_rerandomizing(tmp_path):
    r = GroupRegistry(tmp_path / "events.jsonl")
    first = ingest(r, [version("a")])[0]
    assert first.proposed_assignment is None and len(first.assignment_keys) == 1
    later = ingest(r, [version("b")], [link("a", "b")])[0]
    assert later.assignment_keys == first.assignment_keys and later.status == first.status
    assert later.membership_sha256 != first.membership_sha256
    assert later.membership_encoding == "V1_VERSION_KEYS"
    assert sum(e.kind == "ASSIGNMENT" for e in r.events()) == 1


def test_repeat_capture_retained_without_new_key_or_membership(tmp_path):
    r = GroupRegistry(tmp_path / "events.jsonl")
    a = version("a")
    first = ingest(r, [a])[0]
    repeat = version("another-receipt", fields=a.fields)
    later = ingest(r, [repeat], [link("a", "another-receipt", kind="EXACT_COPY")])[0]
    assert later.membership_sha256 == first.membership_sha256
    assert len(later.record_ids) == 2 and later.assignment_keys == first.assignment_keys


def test_same_split_merge_retains_both_keys_and_lexical_primary(tmp_path):
    r = GroupRegistry(tmp_path / "events.jsonl")
    a = for_split("reserved")
    b = for_split("reserved", 20)
    before = ingest(r, [a, b])
    keys = sorted(c.assignment_keys[0] for c in before)
    after = ingest(r, links=[link(a.record_id, b.record_id)])[0]
    assert after.status == "reserved" and after.assignment_keys == keys
    assert after.administrative_primary == min(keys)


def test_opposing_split_merge_is_quarantined_and_keeps_initial_keys(tmp_path):
    r = GroupRegistry(tmp_path / "events.jsonl")
    a = for_split("reserved")
    b = for_split("development")
    before = ingest(r, [a, b])
    after = ingest(r, links=[link(a.record_id, b.record_id)])[0]
    assert after.status == "quarantined"
    assert len(after.assignment_keys) == 2 and after.reasons == [
        "PROHIBITED_SPLIT_OR_EXPOSURE_MERGE_LEAKAGE"
    ]
    assert len(before) == 2


def test_exposed_fixture_and_uncertain_exposure_are_development_only(tmp_path):
    r = GroupRegistry(tmp_path / "events.jsonl")
    records = [
        version("legacy", origin="EXPOSED_LEGACY", exposure="SEMANTIC"),
        version("fixture", origin="FIXTURE"),
        version("uncertain", exposure="UNVERIFIED"),
    ]
    components = ingest(r, records)
    assert all(c.status == "development" and not c.assignment_keys for c in components)


def test_unresolved_mirror_to_exposed_and_missing_context_quarantined(tmp_path):
    r = GroupRegistry(tmp_path / "events.jsonl")
    old = version("old", origin="EXPOSED_LEGACY", exposure="SEMANTIC")
    fresh = version("fresh")
    c = ingest(r, [old, fresh], [link("old", "fresh", kind="POSSIBLE_MIRROR", resolved=False)])[0]
    assert c.status == "quarantined" and any("UNRESOLVED_PLAUSIBLE" in x for x in c.reasons)
    q = ingest(r, [version("no-static", fields=fields(family="GTFS_RT", static_feed_version=None))])
    assert next(c for c in q if c.record_ids == ["no-static"]).status == "quarantined"


def test_unresolved_membership_and_source_policy_not_ready_block_reservation(tmp_path):
    r = GroupRegistry(tmp_path / "events.jsonl")
    c = ingest(
        r, [version("a", unresolved_membership=True), version("b", source_policy_ready=False)]
    )
    assert all(x.status == "quarantined" for x in c)
    assert not any(e.kind == "ASSIGNMENT" for e in r.events())


def test_semantic_access_to_reserved_denied_and_denial_retained(tmp_path):
    r = GroupRegistry(tmp_path / "events.jsonl")
    a = for_split("reserved")
    ingest(r, [a])
    request = Access(
        record_ids=[a.record_id],
        material_paths_hashes={"fixture": "a" * 64},
        kind="SEMANTIC",
        purpose="test boundary",
        allowed_split="pretend allowed",
        decision="ALLOWED",
    )
    with pytest.raises(PermissionError):
        r.record_access(request, actor="test", role="reference1", session="test")
    last = r.events()[-1]
    assert last.kind == "ACCESS" and last.data["decision"] == "DENIED"
    assert r.components()[0].status == "reserved"


def test_development_access_logged_and_empty_semantic_inventory_cannot_bypass(tmp_path):
    r = GroupRegistry(tmp_path / "events.jsonl")
    a = for_split("development")
    ingest(r, [a])
    request = Access(
        record_ids=[a.record_id],
        material_paths_hashes={"fixture": "a" * 64},
        kind="SEMANTIC",
        purpose="test boundary",
        allowed_split="wrong",
        decision="DENIED",
    )
    r.record_access(request, actor="test", role="developer", session="test")
    assert r.events()[-1].data["decision"] == "ALLOWED"
    assert r.events()[-1].data["allowed_split"] == "development"
    empty = request.model_copy(update={"record_ids": []})
    with pytest.raises(PermissionError):
        r.record_access(empty, actor="test", role="developer", session="test")


def test_duplicate_id_conflict_unknown_links_and_hash_tamper_fail_closed(tmp_path):
    r = GroupRegistry(tmp_path / "events.jsonl")
    a = version("a")
    ingest(r, [a])
    before = r.path.read_bytes()
    with pytest.raises(ValueError):
        ingest(r, [a.model_copy(update={"raw_path": "changed"})])
    with pytest.raises(ValueError):
        ingest(r, links=[link("a", "missing")])
    assert r.path.read_bytes() == before
    rows = before.splitlines()
    obj = json.loads(rows[0])
    obj["event"]["actor"] = "changed"
    r.path.write_bytes(json.dumps(obj).encode() + b"\n" + b"\n".join(rows[1:]) + b"\n")
    with pytest.raises(ValueError, match="hash changed"):
        r.events()


def test_interrupted_log_tail_is_preserved_not_ignored(tmp_path):
    r = GroupRegistry(tmp_path / "events.jsonl")
    r.path.write_bytes(b"{partial")
    with pytest.raises(ValueError, match="Incomplete registry tail"):
        ingest(r, [version("a")])
    assert r.path.read_bytes() == b"{partial"


def test_unchecked_bad_input_and_uppercase_digest_rejected(tmp_path):
    r = GroupRegistry(tmp_path / "events.jsonl")
    a = version("a").model_copy(update={"source_policy_ready": "true"})
    with (
        pytest.warns(UserWarning, match="serializer warnings"),
        pytest.raises(ValidationError),
    ):
        ingest(r, [a])
    with pytest.raises(ValidationError):
        fields(raw_sha256="A" * 64)


def test_explicit_static_context_resolution_is_additive_and_preserves_identity(tmp_path):
    from saferev.group_registry import ContextResolution, _canonical

    r = GroupRegistry(tmp_path / "events.jsonl")
    old = version(
        "unknown",
        fields=fields(family="GTFS_RT", static_feed_version=None),
        source_policy_ready=False,
        reasons=["STATIC_CONTEXT_UNKNOWN"],
    )
    assert ingest(r, [old])[0].status == "quarantined"
    replacement = old.model_copy(
        update={
            "fields": old.fields.model_copy(update={"static_feed_version": "fixture-v1"}),
            "source_policy_ready": True,
            "reasons": [],
        }
    )
    resolution = ContextResolution(
        previous_record_sha256=hashlib.sha256(_canonical(old.model_dump(mode="json"))).hexdigest(),
        replacement=replacement,
        proof_paths_hashes={"static-context-receipt": "b" * 64},
        reason="synthetic exact version proof",
    )
    components = r.resolve_context(resolution, actor="test", role="fixture", session="test")
    assert components[0].status in ("reserved", "development")
    assert [e.kind for e in r.events()] == ["VERSION", "CONTEXT", "ASSIGNMENT"]
    assert r.events()[0].data["fields"]["static_feed_version"] is None


def test_context_cannot_promote_legacy_or_erase_clock_conflict(tmp_path):
    from saferev.group_registry import ContextResolution, _canonical

    r = GroupRegistry(tmp_path / "events.jsonl")
    old = version(
        "clock", source_policy_ready=False, reasons=["TIED_EVENT_CLOCK_DIFFERENT_CONTENT"]
    )
    ingest(r, [old])
    replacement = old.model_copy(update={"source_policy_ready": True, "reasons": []})
    resolution = ContextResolution(
        previous_record_sha256=hashlib.sha256(_canonical(old.model_dump(mode="json"))).hexdigest(),
        replacement=replacement,
        proof_paths_hashes={"proof": "b" * 64},
        reason="cannot repair clock by context",
    )
    with pytest.raises(ValueError, match="non-context failures"):
        r.resolve_context(resolution, actor="test", role="fixture", session="test")
    assert len(r.events()) == 1 and r.components()[0].status == "quarantined"


def test_resolving_mirror_keeps_original_failure_evidence(tmp_path):
    r = GroupRegistry(tmp_path / "events.jsonl")
    a = version("a", origin="EXPOSED_LEGACY", exposure="SEMANTIC")
    b = version("b")
    assert (
        ingest(r, [a, b], [link("a", "b", kind="POSSIBLE_MIRROR", resolved=False)])[0].status
        == "quarantined"
    )
    after = ingest(r, links=[link("a", "b", kind="POSSIBLE_MIRROR", resolved=True)])[0]
    assert after.status == "development" and not after.assignment_keys
    assert len([e for e in r.events() if e.kind == "LINK"]) == 2
    assert next(e for e in r.events() if e.kind == "LINK").data["resolved"] is False


@pytest.mark.parametrize("overlap", ["parent_path", "copied_hash"])
def test_development_access_cannot_release_shared_protected_parent(tmp_path, overlap):
    r = GroupRegistry(tmp_path / "events.jsonl")
    dev = for_split("development")
    shared = str(tmp_path / "aggregate-feed.json")
    dev.raw_path = shared + "#/features/development"
    sealed = version(
        "sealed",
        raw_path=(shared if overlap == "parent_path" else "other") + "#/features/protected",
        fields=fields("sealed", raw_sha256=("b" if overlap == "parent_path" else "a") * 64),
        source_policy_ready=False,
    )
    ingest(r, [dev, sealed])
    material_path = (
        shared + "#/features/development" if overlap == "parent_path" else "copied-feed.json"
    )
    request = Access(
        record_ids=[dev.record_id],
        material_paths_hashes={material_path: "a" * 64},
        kind="SEMANTIC",
        purpose="dev entity request cannot deliver aggregate protected material",
        allowed_split="development",
        decision="ALLOWED",
    )
    with pytest.raises(PermissionError):
        r.record_access(request, actor="test", role="developer", session="test")
    assert r.events()[-1].data["decision"] == "DENIED"
