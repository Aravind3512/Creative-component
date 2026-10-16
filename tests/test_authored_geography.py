"""Authored machine-selector metadata, not reference claims or semantic proof."""

import copy
import hashlib
import json
from pathlib import Path

import pytest

import saferev.authored_geography as module
import saferev.authored_structure as structure_module
from saferev.authored_geography import GeographyMapping, compare_authored_geography
from saferev.authored_json import derive_authored_json
from saferev.authored_structure import derive_authored_structure
from saferev.scoped_packet import AuthoredScopedPacket, freeze_authored_packet

ABSENT = object()


def sha(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def known(namespace: str = "authored-zone") -> dict[str, object]:
    return dict(
        status="KNOWN",
        identifiers=[
            dict(namespace=namespace, identifier="A", kind="geography"),
            dict(namespace=namespace, identifier="B", kind="geography"),
        ],
        description=None,
        reason=None,
    )


def fixture(
    geographies: tuple[object, ...], relation: str = "UPDATE"
) -> tuple[bytes, bytes, bytes, tuple[bytes, ...]]:
    packet = json.loads(
        Path("outputs/scoped_packet_prerequisite_v1/AUTHORED_PACKET.json").read_bytes()
    )
    if len(geographies) == 3:
        doc = copy.deepcopy(packet["documents"][1])
        doc["source"]["message_id"] = "another-parent"
        doc["source"]["raw_sha256"] = "c" * 64
        packet["documents"].append(doc)
        packet["context"]["available_direct_predecessors"].append(copy.deepcopy(doc["source"]))
        packet["context"]["declared_predecessors"].append(
            {**doc["source"], "identity_reason": None}
        )
    packet["context"]["relation"] = relation
    sources = []
    raws = []
    replacements = {}
    for doc, geo in zip(packet["documents"], geographies, strict=True):
        payload = {"fields": [field["text"] for field in doc["fields"]]}
        if geo is not ABSENT:
            payload["geo"] = geo
        raw = json.dumps({"schema_version": "authored-json-fields-v1", "payload": payload}).encode()
        replacements[doc["source"]["raw_sha256"]] = sha(raw)
        raws.append(raw)
        locators = []

        def walk(
            value: object,
            path: list[str | int],
            *,
            fields: list[dict[str, object]] = doc["fields"],
            output: list[dict[str, object]] = locators,
        ) -> None:
            if isinstance(value, dict):
                for key, child in value.items():
                    walk(child, [*path, key])
            elif isinstance(value, list):
                for index, child in enumerate(value):
                    walk(child, [*path, index])
            else:
                address = None
                if path[0] == "fields":
                    field = fields[path[1]]
                    address = {
                        "field_path": field["field_path"],
                        "field_index": field["field_index"],
                    }
                output.append(
                    {
                        "path": path,
                        "scalar_type": {
                            str: "string",
                            int: "integer",
                            float: "number",
                            bool: "boolean",
                            type(None): "null",
                        }[type(value)],
                        "normalized_field": address,
                    }
                )

        walk(payload, [])
        sources.append({"source": doc["source"], "locators": locators})

    def replace(node: object) -> None:
        if isinstance(node, dict):
            if "raw_sha256" in node:
                node["raw_sha256"] = replacements[node["raw_sha256"]]
            for value in node.values():
                replace(value)
        elif isinstance(node, list):
            for value in node:
                replace(value)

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
        "derivation_sha256": sha(Path("src/saferev/authored_json.py").read_bytes()),
        "sources": sources,
        "execution_authorized": False,
    }
    encoded = json.dumps(manifest).encode()
    raw_tuple = tuple(raws)
    pins = dict(
        expected_manifest_sha256=sha(encoded),
        expected_packet_sha256=frozen.sha256,
        expected_transform_sha256=manifest["transform_sha256"],
        expected_derivation_sha256=manifest["derivation_sha256"],
    )
    scalar = derive_authored_json(encoded, frozen.payload, raw_tuple, **pins)
    structure_pin = sha(Path(structure_module.__file__).read_bytes())
    structure = derive_authored_structure(
        encoded,
        frozen.payload,
        raw_tuple,
        **pins,
        expected_scalar_result_sha256=scalar.sha256,
        expected_structure_sha256=structure_pin,
    )
    mapping = {
        "mapping_version": "authored-geography-mapping-v1",
        "material_kind": "AUTHORED_FIXTURE",
        **{k.removeprefix("expected_"): v for k, v in pins.items()},
        "scalar_result_sha256": scalar.sha256,
        "structure_sha256": structure_pin,
        "structure_result_sha256": structure.sha256,
        "comparator_sha256": sha(Path(module.__file__).read_bytes()),
        "roots": [{"source": d["source"], "path": ["geo"]} for d in packet["documents"]],
        "execution_authorized": False,
    }
    return json.dumps(mapping).encode(), encoded, frozen.payload, raw_tuple


def run(data: tuple[bytes, bytes, bytes, tuple[bytes, ...]]) -> dict[str, object]:
    result = compare_authored_geography(*data, expected_mapping_sha256=sha(data[0]))
    assert result.sha256 == sha(result.payload)
    return json.loads(result.payload)


def test_identifier_order_is_lossless_without_semantic_operations() -> None:
    reversed_geo = known()
    reversed_geo["identifiers"] = list(reversed(reversed_geo["identifiers"]))
    result = run(fixture((known(), reversed_geo)))
    assert result["relationships"][0]["identifier_observation"] == "IDENTIFIERS_EQUAL"
    assert result["intended_mutations"] == [] and result["claim_decision"] == "DEFER"
    assert result["prior_state_sha256"] == result["intended_state_sha256"]
    assert result["actual_execution"] == "NOT_EXECUTED"


def test_namespaces_are_not_aliased_and_all_parents_are_retained() -> None:
    result = run(fixture((known(), known("other-publisher"), known())))
    assert [r["identifier_observation"] for r in result["relationships"]] == [
        "IDENTIFIERS_DIFFERENT",
        "IDENTIFIERS_EQUAL",
    ]


@pytest.mark.parametrize(
    ("value", "status"),
    [
        (ABSENT, "UNMAPPED_ROOT_ABSENT"),
        (None, "UNMAPPED_TYPED_GEOGRAPHY"),
        (
            {
                "status": "UNKNOWN",
                "identifiers": [],
                "description": None,
                "reason": "Authored unknown",
            },
            "DECLARED_UNKNOWN",
        ),
        (
            {"status": "UNKNOWN", "description": None, "reason": "List absent"},
            "UNMAPPED_TYPED_GEOGRAPHY",
        ),
        (
            {
                "status": "KNOWN",
                "identifiers": [],
                "description": "Zone described in prose",
                "reason": None,
            },
            "UNMAPPED_DESCRIPTION_ONLY",
        ),
    ],
)
def test_unmapped_unknown_and_description_only_do_not_become_global(
    value: object, status: str
) -> None:
    result = run(fixture((value, known())))
    assert result["observations"][0]["status"] == status
    assert result["relationships"][0]["identifier_observation"] == "UNASSESSED"


def test_cancel_metadata_is_not_an_all_clear() -> None:
    result = run(fixture((known(), known()), relation="CANCEL"))
    assert result["claim_decision"] == "NOT_ASSESSED" and result["intended_mutations"] == []


@pytest.mark.parametrize(
    "pin",
    [
        "manifest",
        "packet",
        "transform",
        "derivation",
        "scalar_result",
        "structure",
        "structure_result",
        "comparator",
    ],
)
def test_mapping_dependency_pin_drift_is_rejected(pin: str) -> None:
    mapping, *rest = fixture((known(), known()))
    value = json.loads(mapping)
    value[pin + "_sha256"] = "0" * 64
    with pytest.raises(ValueError):
        run((json.dumps(value).encode(), *rest))


def test_external_mapping_pin_duplicates_roots_and_unchecked_extras_fail() -> None:
    data = fixture((known(), known()))
    with pytest.raises(ValueError):
        compare_authored_geography(*data, expected_mapping_sha256="0" * 64)
    mapping = json.loads(data[0])
    mapping["roots"].pop()
    with pytest.raises(ValueError, match="every direct parent"):
        run((json.dumps(mapping).encode(), *data[1:]))
    mapping = json.loads(data[0])
    mapping["roots"][1] = copy.deepcopy(mapping["roots"][0])
    with pytest.raises(ValueError, match="uniquely cover"):
        run((json.dumps(mapping).encode(), *data[1:]))
    checked = GeographyMapping.model_validate(json.loads(data[0]))
    checked.roots[0] = checked.roots[0].model_copy(update={"reference_answers": "reject"})
    with pytest.raises(ValueError):
        GeographyMapping.model_validate(checked)


def test_description_changes_do_not_drive_machine_identifier_observation() -> None:
    current = known()
    current["description"] = "All roads open, an authored unsupported assertion"
    result = run(fixture((current, known())))
    assert result["relationships"][0]["identifier_observation"] == "IDENTIFIERS_EQUAL"
    assert result["claim_decision"] == "DEFER" and result["intended_mutations"] == []
    assert result["context"]["older_context_status"] == "UNKNOWN"
    assert result["context"]["context_reason"]


@pytest.mark.parametrize("bad", ["duplicate_identifier", "non_geography_kind"])
def test_invalid_selector_shape_stays_unmapped(bad: str) -> None:
    current = known()
    identifiers = current["identifiers"]
    if bad == "duplicate_identifier":
        identifiers.append(copy.deepcopy(identifiers[0]))
    else:
        identifiers[0]["kind"] = "route"
    result = run(fixture((current, known())))
    assert result["observations"][0]["status"] == "UNMAPPED_TYPED_GEOGRAPHY"
    assert result["relationships"][0]["identifier_observation"] == "UNASSESSED"


def test_duplicate_mapping_keys_and_oversized_mapping_are_rejected() -> None:
    data = fixture((known(), known()))
    duplicate = data[0][:-1] + b',"material_kind":"AUTHORED_FIXTURE"}'
    with pytest.raises(ValueError, match="Duplicate JSON"):
        run((duplicate, *data[1:]))
    large = b" " * (module.MAX_PACKET_BYTES + 1)
    with pytest.raises(ValueError, match="bounded immutable"):
        run((large, *data[1:]))
