"""Pinned index and complete old/fresh screening, using temporary synthetic records."""

import hashlib
from pathlib import Path

import pytest

from saferev.group_registry import GroupRegistry
from saferev.mechanical_groups import _cap_node
from saferev.metadata_index import load_registered_index, screen_registered_intake


def fixture(tmp_path):
    node = _cap_node(b"<invalid/>", Path("synthetic.xml"), "", "NWS")
    registry = GroupRegistry(tmp_path / "registry.jsonl")
    registry.ingest([node.version], [], actor="test", role="fixture", session="temp")
    path = tmp_path / "index.jsonl"
    path.write_bytes(node.model_dump_json().encode() + b"\n")
    return registry, node, path


def load(registry, path, digest=None):
    return load_registered_index(
        path,
        expected_sha256=digest or hashlib.sha256(path.read_bytes()).hexdigest(),
        registry=registry,
        actor="test",
        session="temp",
    )


def test_pinned_index_exact_coverage_and_logged_access(tmp_path):
    registry, node, path = fixture(tmp_path)
    assert load(registry, path) == [node]
    assert registry.events()[-1].kind == "ACCESS"


def test_hash_mismatch_is_logged_and_fails(tmp_path):
    registry, _, path = fixture(tmp_path)
    with pytest.raises(ValueError, match="external pin"):
        load(registry, path, "a" * 64)
    assert registry.events()[-1].kind == "ACCESS"


@pytest.mark.parametrize("contents", [b"", b"{}", b"{}\n"])
def test_empty_truncated_or_invalid_index_never_skips_records(tmp_path, contents):
    registry, _, path = fixture(tmp_path)
    path.write_bytes(contents)
    with pytest.raises(ValueError):
        load(registry, path)


def test_duplicate_index_records_rejected(tmp_path):
    registry, _, path = fixture(tmp_path)
    path.write_bytes(path.read_bytes() * 2)
    with pytest.raises(ValueError, match="duplicate"):
        load(registry, path)


def test_symlink_index_rejected(tmp_path):
    registry, _, path = fixture(tmp_path)
    linked = tmp_path / "linked"
    linked.symlink_to(path)
    with pytest.raises(ValueError, match="symlink"):
        load(registry, linked)


def test_partial_existing_index_cannot_screen_fresh(tmp_path):
    registry, _, _ = fixture(tmp_path)
    with pytest.raises(ValueError, match="Full current registry"):
        screen_registered_intake([], [], registry=registry)


def test_fresh_metadata_screen_does_not_assign_or_hide_exposed_overlap(tmp_path):
    registry, node, _ = fixture(tmp_path)
    incoming = _cap_node(b"<invalid/>", Path("fresh.xml"), "", "NWS")
    incoming.version.origin = "REAL_PUBLIC_CAPTURE"
    incoming.version.exposure = "STRUCTURAL"
    before = registry.events()
    edges = screen_registered_intake([node], [incoming], registry=registry)
    assert any(e.kind == "EXACT_COPY" for e in edges)
    assert registry.events() == before
    assert not any(e.kind == "ASSIGNMENT" for e in before)


def test_exposed_or_reused_incoming_ids_rejected(tmp_path):
    registry, node, _ = fixture(tmp_path)
    with pytest.raises(ValueError, match="not fresh structural"):
        screen_registered_intake([node], [node], registry=registry)
    node.version.origin = "REAL_PUBLIC_CAPTURE"
    node.version.exposure = "STRUCTURAL"
    # Complete baseline must remain the original registered version.
    old = _cap_node(b"<invalid/>", Path("synthetic.xml"), "", "NWS")
    with pytest.raises(ValueError, match="already exist"):
        screen_registered_intake([old], [node], registry=registry)
