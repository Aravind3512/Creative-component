"""Synthetic presence/provenance boundaries, never semantic evaluation."""

import copy
import hashlib
import json
from pathlib import Path

import pytest

import saferev.authored_json as module
from saferev.authored_json import AuthoredJsonManifest, derive_authored_json
from saferev.scoped_packet import AuthoredScopedPacket, freeze_authored_packet


def sha(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def fixture(current_raw: bytes | None = None) -> tuple[dict[str, object], bytes, tuple[bytes, ...]]:
    root = Path("outputs/scoped_packet_prerequisite_v1")
    packet = json.loads((root / "AUTHORED_PACKET.json").read_bytes())
    sources = []
    raws = []
    replacements = {}
    for index, doc in enumerate(packet["documents"]):
        raw = json.dumps(
            {
                "schema_version": "authored-json-fields-v1",
                "payload": {"fields": [field["text"] for field in doc["fields"]]},
            }
        ).encode()
        if index == 0 and current_raw is not None:
            raw = current_raw
        replacements[doc["source"]["raw_sha256"]] = sha(raw)
        raws.append(raw)
        sources.append(
            {
                "source": doc["source"],
                "locators": [
                    {
                        "path": ["fields", i],
                        "scalar_type": "string",
                        "normalized_field": {
                            "field_path": field["field_path"],
                            "field_index": field["field_index"],
                        },
                    }
                    for i, field in enumerate(doc["fields"])
                ],
            }
        )

    def replace(node: object) -> None:
        if isinstance(node, dict):
            if "raw_sha256" in node:
                node["raw_sha256"] = replacements[node["raw_sha256"]]
            for child in node.values():
                replace(child)
        elif isinstance(node, list):
            for child in node:
                replace(child)

    replace(packet)
    frozen = freeze_authored_packet(
        AuthoredScopedPacket.model_validate(packet),
        expected_transform_sha256=packet["transform_sha256"],
    )
    manifest = {
        "manifest_version": "authored-json-locators-v1",
        "raw_schema": "authored-json-fields-v1",
        "material_kind": "AUTHORED_FIXTURE",
        "packet_sha256": frozen.sha256,
        "transform_sha256": packet["transform_sha256"],
        "derivation_sha256": sha(Path(module.__file__).read_bytes()),
        "sources": sources,
        "execution_authorized": False,
    }
    return manifest, frozen.payload, tuple(raws)


def run(
    data: tuple[dict[str, object], bytes, tuple[bytes, ...]],
    *,
    manifest_override: bytes | None = None,
    **pin_updates: str,
) -> module.AuthoredJsonResult:
    manifest, packet, raws = data
    encoded = json.dumps(manifest).encode() if manifest_override is None else manifest_override
    args = {
        "expected_manifest_sha256": sha(encoded),
        "expected_packet_sha256": str(manifest["packet_sha256"]),
        "expected_transform_sha256": str(manifest["transform_sha256"]),
        "expected_derivation_sha256": str(manifest["derivation_sha256"]),
        **pin_updates,
    }
    return derive_authored_json(encoded, packet, raws, **args)


def test_exact_fixture_presence_is_not_semantics_or_execution() -> None:
    result = run(fixture())
    decoded = json.loads(result.payload)
    assert sha(result.payload) == result.sha256
    assert len(decoded["observations"]) == 2
    assert decoded["semantic_support"] == decoded["source_authenticity"] == "NOT_VERIFIED"
    assert decoded["actual_execution"] == "NOT_EXECUTED"
    assert decoded["execution_authorized"] is False
    assert "decision" not in decoded


@pytest.mark.parametrize("pin", ["manifest", "packet", "transform", "derivation"])
def test_external_pins_reject_drift(pin: str) -> None:
    with pytest.raises(ValueError):
        run(fixture(), **{f"expected_{pin}_sha256": "0" * 64})


@pytest.mark.parametrize(
    "bad",
    [
        b'{"schema_version":"authored-json-fields-v1","payload":{"x":1,"x":2}}',
        b'{"schema_version":"authored-json-fields-v1","payload":{"x":NaN}}',
        b'{"schema_version":"authored-json-fields-v1","payload":{"x":1e999}}',
        b'{"schema_version":"other","payload":{}}',
        b"\xff",
        b'{"schema_version":"authored-json-fields-v1","payload":{"fields":["wrong text"]}}',
    ],
)
def test_raw_failure_is_retained_as_failure_without_repair(bad: bytes) -> None:
    with pytest.raises(ValueError):
        run(fixture(bad))


def test_changed_raw_or_packet_bytes_rejected() -> None:
    manifest, packet, raws = fixture()
    with pytest.raises(ValueError, match="Raw fixture"):
        run((manifest, packet, (raws[0] + b" ", *raws[1:])))
    with pytest.raises(ValueError):
        run((manifest, packet + b" ", raws))


@pytest.mark.parametrize(
    "change",
    [
        "wrong_index",
        "bool_index",
        "duplicate_path",
        "missing_field",
        "duplicate_source",
        "wrong_type",
        "unbound_field",
    ],
)
def test_locator_and_source_ambiguity_rejected(change: str) -> None:
    manifest, packet, raws = fixture()
    sources = manifest["sources"]
    assert isinstance(sources, list)
    locator = sources[0]["locators"][0]
    if change == "wrong_index":
        locator["path"] = ["fields", 99]
    elif change == "bool_index":
        locator["path"] = ["fields", False]
    elif change == "duplicate_path":
        sources[0]["locators"].append(copy.deepcopy(locator))
    elif change == "missing_field":
        locator["normalized_field"]["field_path"] = "absent"
    elif change == "duplicate_source":
        sources.append(copy.deepcopy(sources[0]))
    elif change == "wrong_type":
        locator["scalar_type"] = "integer"
    elif change == "unbound_field":
        locator["normalized_field"] = None
    with pytest.raises(ValueError):
        run((manifest, packet, raws))


def test_manifest_duplicate_keys_and_unchecked_nested_extras_rejected() -> None:
    data = fixture()
    encoded = json.dumps(data[0]).encode()
    with pytest.raises(ValueError, match="Duplicate JSON"):
        run(data, manifest_override=encoded[:-1] + b',"material_kind":"AUTHORED_FIXTURE"}')
    checked = AuthoredJsonManifest.model_validate(data[0])
    checked.sources[0].locators[0] = (
        checked.sources[0]
        .locators[0]
        .model_copy(update={"reference_answers": "must not disappear through serialization"})
    )
    with pytest.raises(ValueError):
        AuthoredJsonManifest.model_validate(checked)


def test_input_bounds_fail_before_parsing() -> None:
    data = fixture()
    with pytest.raises(ValueError, match="byte bound"):
        run(data, manifest_override=b" " * (module.MAX_PACKET_BYTES + 1))
    manifest, packet, raws = data
    with pytest.raises(ValueError, match="aggregate byte"):
        run((manifest, packet, (b" " * (module.MAX_PACKET_BYTES + 1), raws[1])))


@pytest.mark.parametrize(
    ("value", "declared", "accepted"),
    [
        (True, "boolean", True),
        (True, "integer", False),
        (1, "integer", True),
        (1, "boolean", False),
        (1.0, "number", True),
        (1.0, "integer", False),
        (None, "null", True),
        ("1", "integer", False),
    ],
)
def test_scalar_types_do_not_coerce(value: object, declared: str, accepted: bool) -> None:
    data = fixture()
    raw = json.loads(data[2][0])
    raw["payload"]["typed"] = value
    manifest, packet, raws = fixture(json.dumps(raw).encode())
    sources = manifest["sources"]
    assert isinstance(sources, list)
    sources[0]["locators"].append(
        {"path": ["typed"], "scalar_type": declared, "normalized_field": None}
    )
    if accepted:
        result = json.loads(run((manifest, packet, raws)).payload)
        assert result["observations"][1]["value"] == value
        assert result["observations"][1]["scalar_type"] == declared
    else:
        with pytest.raises(ValueError, match="scalar type"):
            run((manifest, packet, raws))


def test_duplicate_normalized_binding_and_missing_source_rejected() -> None:
    data = fixture()
    raw = json.loads(data[2][0])
    raw["payload"]["copy"] = raw["payload"]["fields"][0]
    manifest, packet, raws = fixture(json.dumps(raw).encode())
    sources = manifest["sources"]
    assert isinstance(sources, list)
    duplicate = copy.deepcopy(sources[0]["locators"][0])
    duplicate["path"] = ["copy"]
    sources[0]["locators"].append(duplicate)
    with pytest.raises(ValueError, match="duplicate, missing"):
        run((manifest, packet, raws))
    manifest, packet, raws = fixture()
    sources = manifest["sources"]
    assert isinstance(sources, list)
    sources.pop()
    with pytest.raises(ValueError, match="exactly cover"):
        run((manifest, packet, raws[:1]))


@pytest.mark.parametrize(
    "payload",
    [
        b'{"schema_version":"authored-json-fields-v1","payload":{"nested":'
        + b"[" * 33
        + b"0"
        + b"]" * 33
        + b"}}",
        json.dumps(
            {"schema_version": "authored-json-fields-v1", "payload": {"wide": [0] * 4097}}
        ).encode(),
    ],
)
def test_node_and_depth_bounds(payload: bytes) -> None:
    with pytest.raises(ValueError, match="node/depth"):
        run(fixture(payload))


def test_escaped_text_presence_retains_original_raw_bytes() -> None:
    data = fixture()
    original = data[2][0]
    # Escape one decoded character without changing its field content.
    raw = original.replace(b'"fields"', b'"fiel\\u0064s"')
    manifest, packet, raws = fixture(raw)
    result = run((manifest, packet, raws))
    assert raws[0] == raw != original
    assert json.loads(result.payload)["provenance"].endswith("NOT_RAW_BYTE_OFFSETS")


def test_result_expansion_is_bounded_even_with_small_raw_input() -> None:
    data = fixture()
    raw = json.loads(data[2][0])
    raw["payload"]["many"] = [0] * 4000
    manifest, packet, raws = fixture(json.dumps(raw).encode())
    sources = manifest["sources"]
    assert isinstance(sources, list)
    sources[0]["locators"].extend(
        {"path": ["many", i], "scalar_type": "integer", "normalized_field": None}
        for i in range(4000)
    )
    assert sum(map(len, raws)) < 20_000
    with pytest.raises(ValueError, match="result exceeds byte bound"):
        run((manifest, packet, raws))
