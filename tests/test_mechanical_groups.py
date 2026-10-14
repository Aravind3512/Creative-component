"""Structural grouping fixtures never contribute to real benchmark coverage."""

import json
from pathlib import Path

import pytest

from saferev.group_registry import GroupRegistry
from saferev.mechanical_groups import (
    MetadataNode,
    _cap_node,
    build_legacy_nodes,
    screen_links,
)


def cap(identifier="id", references="", info="", extra=""):
    return (
        '<alert xmlns="urn:oasis:names:tc:emergency:cap:1.2">'
        f"<identifier>{identifier}</identifier><sender>issuer</sender>"
        "<sent>2026-10-13T10:00:00-05:00</sent><status>Actual</status>"
        f"<msgType>Alert</msgType><scope>Public</scope><references>{references}</references>"
        f"{extra}{info}</alert>"
    ).encode()


def node(identifier="id", path=None, family="NWS", **updates):
    n = _cap_node(cap(identifier), Path(path or identifier + ".xml"), "", family)
    return MetadataNode.model_validate(n.model_dump() | updates)


def test_exact_copy_across_cap_carriers_is_grouped():
    edges = screen_links([node(), node(path="b.xml", family="IPAWS")])
    assert any(e.kind == "EXACT_COPY" and e.resolved for e in edges)
    assert not any(e.blocks_reservation for e in edges)


def test_conflicting_native_version_blocks_reservation():
    a = node()
    b = _cap_node(cap(info="<info><event>different</event></info>"), Path("b.xml"), "", "NWS")
    edges = screen_links([a, b])
    assert any(e.blocks_reservation for e in edges)


def test_unknown_scope_anchor_connects_all_known_scopes():
    nodes = [
        node(str(i), path=f"{i}.xml", possible_keys=["same"], unknown_scope=i == 2)
        for i in range(3)
    ]
    edges = screen_links(nodes)
    ids = {n.version.record_id for n in nodes}
    assert {r for edge in edges for r in (edge.left, edge.right)} == ids
    assert len(edges) == 2


def test_known_scope_opaque_id_alone_does_not_assert_mirror():
    assert (
        screen_links(
            [
                node("a", possible_keys=["same"], unknown_scope=False),
                node("b", possible_keys=["same"], unknown_scope=False),
            ]
        )
        == []
    )


def test_exact_complete_scope_is_unresolved_not_lineage():
    edges = screen_links(
        [node("a", scope_key="complete-scope"), node("b", scope_key="complete-scope")]
    )
    assert len(edges) == 1 and edges[0].kind == "POSSIBLE_MIRROR" and not edges[0].resolved


@pytest.mark.parametrize(
    "reference",
    [
        "id",
        "issuer,id",
        "issuer,id,2026-10-13T15:00:00Z",
        "issuer,id,2026-10-13",
        "issuer,,2026-10-13T10:00:00-05:00",
    ],
)
def test_malformed_or_non_numeric_offset_references_never_link(reference):
    n = _cap_node(cap("child", reference), Path("child.xml"), "", "NWS")
    assert not n.parent_keys


def test_explicit_reference_links_exact_tuple_without_pair_claim():
    parent = node()
    child = _cap_node(
        cap("child", "issuer,id,2026-10-13T10:00:00-05:00"), Path("child.xml"), "", "NWS"
    )
    assert any(e.kind == "DECLARED_REFERENCE" for e in screen_links([parent, child]))


def test_vtec_only_from_named_parameter():
    value = "/O.NEW.KDMX.TO.W.0001.261013T1500Z-261013T1600Z/"
    wrong = _cap_node(
        cap(
            info=f"<info><parameter><valueName>OTHER</valueName><value>{value}</value></parameter></info>"
        ),
        Path("a.xml"),
        "",
        "NWS",
    )
    right = _cap_node(
        cap(
            info=f"<info><parameter><valueName>VTEC</valueName><value>{value}</value></parameter></info>"
        ),
        Path("b.xml"),
        "",
        "NWS",
    )
    assert not wrong.series_keys
    assert len(right.series_keys) == 1


def setup_raw(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    folder = Path("data/raw")
    folder.mkdir(parents=True)
    return folder


def test_legacy_bootstrap_accounts_failures_empty_and_good_material(tmp_path, monkeypatch):
    folder = setup_raw(tmp_path, monkeypatch)
    (folder / "one.xml").write_bytes(cap())
    (folder / "bad.json").write_bytes(b'{"features":[],"features":[]}')
    (folder / "empty.json").write_bytes(b'{"features":[]}')
    (folder / ".gitkeep").touch()
    nodes, hashes, failures = build_legacy_nodes()
    assert len(hashes) == 3 and len(failures) == 1
    assert sum(n.version.raw_path.endswith("#/RAW_MATERIAL") for n in nodes) == 3
    assert all(
        n.version.exposure == "SEMANTIC" and not n.version.source_policy_ready for n in nodes
    )


def test_bad_archive_row_retained_and_next_row_decoded(tmp_path, monkeypatch):
    folder = setup_raw(tmp_path, monkeypatch)
    rows = [{"originalMessage": "\ud800"}, {"originalMessage": cap().decode()}]
    (folder / "ipaws-test.json").write_text(json.dumps({"IpawsArchivedAlerts": rows}))
    nodes, _, failures = build_legacy_nodes()
    assert len(failures) == 1
    assert any(n.version.fields.source_identity for n in nodes)


def test_embedded_encoding_conflict_not_reinterpreted(tmp_path, monkeypatch):
    folder = setup_raw(tmp_path, monkeypatch)
    message = '<?xml version="1.0" encoding="ISO-8859-1"?>' + cap().decode()
    (folder / "ipaws-test.json").write_text(
        json.dumps({"IpawsArchivedAlerts": [{"originalMessage": message}]})
    )
    nodes, _, failures = build_legacy_nodes()
    assert len(failures) == 1 and len(nodes) == 1


def test_fresh_folder_cannot_be_bootstrapped_as_legacy(tmp_path):
    with pytest.raises(ValueError, match="exposed original"):
        build_legacy_nodes(tmp_path)


def test_unknown_mirror_between_fresh_records_never_assigned(tmp_path):
    a, b = node("a", scope_key="scope"), node("b", scope_key="scope")
    for n in (a, b):
        n.version.origin = "REAL_PUBLIC_CAPTURE"
        n.version.exposure = "STRUCTURAL"
    registry = GroupRegistry(tmp_path / "events.jsonl")
    components = registry.ingest(
        [a.version, b.version], screen_links([a, b]), actor="test", role="fixture", session="temp"
    )
    assert all(c.status == "quarantined" and not c.assignment_keys for c in components)
