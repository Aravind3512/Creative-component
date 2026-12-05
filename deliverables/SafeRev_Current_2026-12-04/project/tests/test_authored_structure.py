"""Authored container evidence only; no semantic selector mapping."""

import hashlib
import json
from pathlib import Path

import pytest

import saferev.authored_structure as module
from saferev.authored_json import derive_authored_json
from saferev.authored_structure import derive_authored_structure

ROOT = Path("outputs/selector_interface_preflight_v1")


def inputs(case: str = "explicit_empty_list") -> tuple[bytes, bytes, tuple[bytes, ...]]:
    folder = ROOT / case
    return (
        (folder / "AUTHORED_MANIFEST.json").read_bytes(),
        (folder / "AUTHORED_PACKET.json").read_bytes(),
        tuple(p.read_bytes() for p in sorted(folder.glob("AUTHORED_RAW_*.json"))),
    )


def run(
    data: tuple[bytes, bytes, tuple[bytes, ...]], **updates: str
) -> module.AuthoredStructureResult:
    manifest, packet, raws = data
    spec = json.loads(manifest)
    args = dict(
        expected_manifest_sha256=hashlib.sha256(manifest).hexdigest(),
        expected_packet_sha256=spec["packet_sha256"],
        expected_transform_sha256=spec["transform_sha256"],
        expected_derivation_sha256=spec["derivation_sha256"],
    )
    scalar = derive_authored_json(manifest, packet, raws, **args)
    return derive_authored_structure(
        manifest,
        packet,
        raws,
        **{
            **args,
            "expected_scalar_result_sha256": scalar.sha256,
            "expected_structure_sha256": hashlib.sha256(
                Path(module.__file__).read_bytes()
            ).hexdigest(),
            **updates,
        },
    )


def test_explicit_empty_and_absent_are_distinct_without_semantic_judgment() -> None:
    empty = json.loads(run(inputs()).payload)
    missing = json.loads(run(inputs("missing_list")).payload)
    path = ["selector", "identifiers"]
    rows = [r for r in empty["containers"] if r["payload_path"] == path]
    assert len(rows) == 1
    assert rows[0]["kind"] == "ARRAY" and rows[0]["length"] == 0
    assert rows[0]["index_domain"] == {"start": 0, "end_exclusive": 0}
    assert not any(r["payload_path"] == path for r in missing["containers"])
    for result in (empty, missing):
        assert result["actual_execution"] == "NOT_EXECUTED"
        assert result["semantic_support"] == "NOT_VERIFIED"
        assert "decision" not in result


@pytest.mark.parametrize(
    "pin", ["manifest", "packet", "transform", "derivation", "scalar_result", "structure"]
)
def test_all_external_pins_reject_drift(pin: str) -> None:
    with pytest.raises(ValueError):
        run(inputs(), **{f"expected_{pin}_sha256": "0" * 64})


def test_raw_tampering_duplicate_keys_and_omitted_source_fail() -> None:
    manifest, packet, raws = inputs()
    for bad in (raws[0] + b" ", b'{"payload":{},"payload":{}}'):
        with pytest.raises(ValueError):
            run((manifest, packet, (bad, raws[1])))
    with pytest.raises(ValueError):
        run((manifest, packet, raws[:1]))


def test_prior_scalar_receipt_reproduces_exactly_and_result_is_immutable() -> None:
    for case in ("explicit_empty_list", "missing_list"):
        result = run(inputs(case))
        saved = (ROOT / case / "AUTHORED_RESULT.json").read_bytes()
        assert (
            json.loads(result.payload)["scalar_result_sha256"] == hashlib.sha256(saved).hexdigest()
        )
        assert hashlib.sha256(result.payload).hexdigest() == result.sha256
        assert isinstance(result.payload, bytes)


@pytest.mark.parametrize("value", [[], {}, None, {"0": [{}, [], {"flag": True}]}])
def test_container_types_and_typed_paths_remain_distinct(value: object) -> None:
    from test_authored_json import fixture

    initial = json.loads(inputs()[2][0])
    initial["payload"]["selector"] = {"identifiers": value}
    manifest, packet, raws = fixture(json.dumps(initial).encode())
    sources = manifest["sources"]
    assert isinstance(sources, list)
    if value is None:
        sources[0]["locators"].append(
            {"path": ["selector", "identifiers"], "scalar_type": "null", "normalized_field": None}
        )
    elif isinstance(value, dict) and value:
        sources[0]["locators"].append(
            {
                "path": ["selector", "identifiers", "0", 2, "flag"],
                "scalar_type": "boolean",
                "normalized_field": None,
            }
        )
    result = json.loads(run((json.dumps(manifest).encode(), packet, raws)).payload)
    rows = {tuple(r["payload_path"]): r for r in result["containers"]}
    root = rows[("selector",)]
    assert root["keys"] == ["identifiers"]
    if value is None:
        assert ("selector", "identifiers") not in rows
    else:
        assert rows[("selector", "identifiers")]["kind"] == (
            "ARRAY" if isinstance(value, list) else "OBJECT"
        )
    if isinstance(value, dict) and value:
        assert rows[("selector", "identifiers", "0")]["length"] == 3
        assert rows[("selector", "identifiers", "0", 0)]["kind"] == "OBJECT"
        assert rows[("selector", "identifiers", "0", 1)]["kind"] == "ARRAY"
        assert rows[("selector", "identifiers", "0", 2)]["keys"] == ["flag"]


def test_many_empty_containers_cannot_expand_receipts_without_bound() -> None:
    from test_authored_json import fixture

    initial = json.loads(inputs()[2][0])
    initial["payload"].pop("selector")
    initial["payload"]["many"] = [[] for _ in range(4000)]
    manifest, packet, raws = fixture(json.dumps(initial).encode())
    assert sum(map(len, raws)) < 20_000
    with pytest.raises(ValueError, match="Combined authored receipts"):
        run((json.dumps(manifest).encode(), packet, raws))


def test_mutable_input_cannot_change_between_bound_passes() -> None:
    manifest, packet, raws = inputs()
    with pytest.raises(ValueError, match="immutable bytes"):
        run((bytearray(manifest), packet, raws))
    with pytest.raises(ValueError, match="immutable bytes"):
        run((manifest, packet, (bytearray(raws[0]), raws[1])))


@pytest.mark.parametrize("bad", ["deep", "wide", "oversized"])
def test_existing_node_depth_and_input_caps_remain_enforced(bad: str) -> None:
    from test_authored_json import fixture

    if bad == "oversized":
        manifest, packet, raws = inputs()
        with pytest.raises(ValueError):
            run((manifest, packet, (b" " * (module.MAX_PACKET_BYTES + 1), raws[1])))
        return
    initial = json.loads(inputs()[2][0])
    initial["payload"].pop("selector")
    value: object = []
    if bad == "deep":
        for _ in range(33):
            value = [value]
    else:
        value = [[] for _ in range(4097)]
    initial["payload"]["resource_case"] = value
    manifest, packet, raws = fixture(json.dumps(initial).encode())
    with pytest.raises(ValueError, match="node/depth"):
        run((json.dumps(manifest).encode(), packet, raws))
