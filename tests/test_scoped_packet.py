"""Authored fixtures only; no real/reserved material, labels, inference or execution."""

import copy
import hashlib
import json
from pathlib import Path

import pytest
from pydantic import ValidationError

import saferev.scoped_packet as module
from saferev.scoped_packet import (
    AuthoredScopedPacket,
    freeze_authored_packet,
    read_authored_packet,
)


def transform_pin() -> str:
    return hashlib.sha256(Path(module.__file__).read_bytes()).hexdigest()


def packet_data(family: str = "WZDX") -> dict[str, object]:
    def source(message: str) -> dict[str, str]:
        return dict(
            family=family,
            provider_id="authored-provider",
            message_id=message,
            version_id="1",
            raw_sha256=("a" if message == "current" else "b") * 64,
        )

    current, old = source("current"), source("old")
    return {
        "packet_version": "authored-scoped-input-v1",
        "material_kind": "AUTHORED_FIXTURE",
        "task_id": "authored-task",
        "transform_sha256": transform_pin(),
        "context": {
            "relation": "UPDATE",
            "current_source": current,
            "header_only": False,
            "declared_predecessors": [{**old, "identity_reason": None}],
            "available_direct_predecessors": [old],
            "missing_direct_predecessors": [],
            "missing_older_predecessors": [],
            "older_context_status": "UNKNOWN",
            "context_reason": "Authored older history is not asserted complete",
        },
        "documents": [
            {
                "source": current,
                "fields": [{"field_path": "status", "field_index": 0, "text": "Open"}],
            },
            {
                "source": old,
                "fields": [{"field_path": "status", "field_index": 0, "text": "Closed"}],
            },
        ],
        "bounded_older_context": [],
        "prior_claims": [
            {
                "contract_version": "scoped-claim-v1",
                "claim_id": "authored-road",
                "entity": "Authored Road",
                "predicate": "access",
                "value": "CLOSED",
                "active": True,
                "geography": {
                    "status": "UNKNOWN",
                    "identifiers": [],
                    "description": None,
                    "reason": "Authored source omits geography",
                },
                "affected_scope": {
                    "status": "UNKNOWN",
                    "identifiers": [],
                    "reason": "Authored source omits lane/direction",
                },
                "validity_periods": [
                    {
                        "start": {"status": "UNKNOWN", "instant": None, "reason": "Start omitted"},
                        "end": {"status": "UNBOUNDED", "instant": None, "reason": "No end"},
                    }
                ],
                "source": old,
                "citations": [
                    {
                        "source": old,
                        "field_path": "status",
                        "field_index": 0,
                        "start": 0,
                        "end": 6,
                        "quote": "Closed",
                    }
                ],
            }
        ],
        "prior_inventory": "PARTIAL",
        "prior_inventory_reason": "Authored partial catalog",
        "source_derivation": "SUPPLIED_AUTHORED_FIELDS_NOT_RAW_VALIDATED",
        "execution_authorized": False,
    }


def packet() -> AuthoredScopedPacket:
    return AuthoredScopedPacket.model_validate(packet_data())


@pytest.mark.parametrize("family", ["NWS", "IPAWS", "GTFS_RT", "WZDX"])
def test_roundtrip_preserves_unknowns_and_original_input(family: str) -> None:
    data = packet_data(family)
    original = copy.deepcopy(data)
    checked = AuthoredScopedPacket.model_validate(data)
    frozen = freeze_authored_packet(checked, expected_transform_sha256=transform_pin())
    restored = read_authored_packet(
        frozen.payload, expected_sha256=frozen.sha256, expected_transform_sha256=transform_pin()
    )
    assert data == original
    assert restored == checked
    assert restored.prior_claims[0].geography.status == "UNKNOWN"
    assert restored.prior_claims[0].validity_periods[0].end.status == "UNBOUNDED"
    assert restored.context.older_context_status == "UNKNOWN"
    assert restored.prior_inventory == "PARTIAL"
    assert restored.execution_authorized is False


def test_frozen_bytes_detach_from_mutable_model() -> None:
    checked = packet()
    frozen = freeze_authored_packet(checked, expected_transform_sha256=transform_pin())
    checked.documents[0].fields[0].text = "Changed after freeze"
    restored = read_authored_packet(
        frozen.payload, expected_sha256=frozen.sha256, expected_transform_sha256=transform_pin()
    )
    assert restored.documents[0].fields[0].text == "Open"


def test_unchecked_nested_copy_revalidated() -> None:
    checked = packet()
    checked.prior_claims[0].citations[0].end = 999
    with pytest.raises(ValueError):
        freeze_authored_packet(checked, expected_transform_sha256=transform_pin())


def test_unchecked_top_level_copy_revalidated() -> None:
    checked = packet().model_copy(update={"execution_authorized": True})
    with pytest.raises(ValueError):
        freeze_authored_packet(checked, expected_transform_sha256=transform_pin())


@pytest.mark.parametrize("nested", [False, True])
def test_unchecked_copy_cannot_silently_drop_extra_answer_field(nested: bool) -> None:
    checked = packet()
    if nested:
        checked.documents[0] = checked.documents[0].model_copy(
            update={"reference_answers": ["hidden"]}
        )
    else:
        checked = checked.model_copy(update={"reference_answers": ["hidden"]})
    with pytest.raises(ValidationError, match="Extra inputs"):
        freeze_authored_packet(checked, expected_transform_sha256=transform_pin())


@pytest.mark.parametrize("change", ["duplicate", "missing", "extra", "native_conflict"])
def test_ambiguous_or_unbound_document_set_refused(change: str) -> None:
    checked = packet()
    if change == "duplicate":
        checked.documents.append(checked.documents[0])
    elif change == "missing":
        checked.documents.pop()
    else:
        doc = checked.documents[0].model_copy(deep=True)
        if change == "extra":
            doc.source.message_id = "unrelated"
        else:
            doc.source.raw_sha256 = "c" * 64
        checked.documents.append(doc)
    with pytest.raises(ValueError):
        freeze_authored_packet(checked, expected_transform_sha256=transform_pin())


def test_prior_duplicate_id_and_bad_quote_refused() -> None:
    checked = packet()
    checked.prior_claims.append(checked.prior_claims[0])
    with pytest.raises(ValueError, match="Duplicate prior claim"):
        freeze_authored_packet(checked, expected_transform_sha256=transform_pin())
    checked = packet()
    checked.documents[1].fields[0].text = "Closed?"[1:]
    with pytest.raises(ValueError, match="quotation"):
        freeze_authored_packet(checked, expected_transform_sha256=transform_pin())


def test_missing_predecessor_cannot_hide_in_prior_provenance() -> None:
    checked = packet()
    checked.context.missing_direct_predecessors = checked.context.declared_predecessors.copy()
    checked.context.available_direct_predecessors.clear()
    with pytest.raises(ValueError, match="missing predecessor"):
        freeze_authored_packet(checked, expected_transform_sha256=transform_pin())


@pytest.mark.parametrize(
    "status,reason", [("PARTIAL", None), ("UNKNOWN", None), ("COMPLETE", "Not complete")]
)
def test_inventory_unknown_is_not_empty_complete(status: str, reason: str | None) -> None:
    data = packet_data()
    data.update(prior_inventory=status, prior_inventory_reason=reason)
    with pytest.raises(ValidationError, match="prior inventory"):
        AuthoredScopedPacket.model_validate(data)


def test_prior_hash_includes_inventory_and_full_scope() -> None:
    checked = packet()
    first = freeze_authored_packet(checked, expected_transform_sha256=transform_pin())
    checked.prior_inventory_reason = "Different uncertainty"
    second = freeze_authored_packet(checked, expected_transform_sha256=transform_pin())
    checked.prior_claims[0].affected_scope.reason = "Another unknown"
    third = freeze_authored_packet(checked, expected_transform_sha256=transform_pin())
    assert len({first.prior_state_sha256, second.prior_state_sha256, third.prior_state_sha256}) == 3


def test_external_hash_and_transform_pins_required() -> None:
    checked = packet()
    frozen = freeze_authored_packet(checked, expected_transform_sha256=transform_pin())
    with pytest.raises(ValueError, match="digest"):
        read_authored_packet(
            frozen.payload, expected_sha256="0" * 64, expected_transform_sha256=transform_pin()
        )
    with pytest.raises(ValueError, match="implementation"):
        freeze_authored_packet(checked, expected_transform_sha256="0" * 64)
    checked.transform_sha256 = "0" * 64
    with pytest.raises(ValueError, match="externally"):
        freeze_authored_packet(checked, expected_transform_sha256=transform_pin())


@pytest.mark.parametrize("kind", ["whitespace", "duplicate_key"])
def test_noncanonical_json_refused_even_with_matching_digest(kind: str) -> None:
    frozen = freeze_authored_packet(packet(), expected_transform_sha256=transform_pin())
    payload = (
        frozen.payload + b"\n"
        if kind == "whitespace"
        else (b'{"task_id":"hidden",' + frozen.payload[1:])
    )
    with pytest.raises(ValueError, match="canonical"):
        read_authored_packet(
            payload,
            expected_sha256=hashlib.sha256(payload).hexdigest(),
            expected_transform_sha256=transform_pin(),
        )


def test_reserved_material_and_answer_fields_rejected() -> None:
    data = packet_data()
    data["material_kind"] = "REAL_RESERVED"
    with pytest.raises(ValidationError):
        AuthoredScopedPacket.model_validate(data)
    data = packet_data()
    data["reference_answers"] = []
    with pytest.raises(ValidationError):
        AuthoredScopedPacket.model_validate(data)


def test_bounded_payload_and_text() -> None:
    oversized = b" " * (module.MAX_PACKET_BYTES + 1)
    with pytest.raises(ValueError, match="byte bound"):
        read_authored_packet(
            oversized, expected_sha256="0" * 64, expected_transform_sha256=transform_pin()
        )
    checked = packet()
    checked.documents[0].fields[0].text = "a" * 100_000
    with pytest.raises(ValueError, match="bounded packet"):
        freeze_authored_packet(checked, expected_transform_sha256=transform_pin())


def test_bound_checked_during_serialization(monkeypatch: pytest.MonkeyPatch) -> None:
    checked = packet()
    monkeypatch.setattr(module, "MAX_PACKET_BYTES", 16)
    with pytest.raises(ValueError, match="serialized byte bound"):
        freeze_authored_packet(checked, expected_transform_sha256=transform_pin())


def test_prior_state_cannot_leak_current_version() -> None:
    checked = packet()
    claim = checked.prior_claims[0]
    claim.source = checked.context.current_source.model_copy(deep=True)
    claim.citations[0].source = claim.source.model_copy(deep=True)
    with pytest.raises(ValueError, match="Prior state"):
        freeze_authored_packet(checked, expected_transform_sha256=transform_pin())


@pytest.mark.parametrize("value", [0, "false", None, True])
def test_execution_flag_requires_literal_false(value: object) -> None:
    checked = packet().model_copy(update={"execution_authorized": value})
    with pytest.raises(ValueError):
        freeze_authored_packet(checked, expected_transform_sha256=transform_pin())


def test_empty_complete_prior_remains_a_deliberate_assertion() -> None:
    checked = packet()
    checked.prior_claims.clear()
    checked.prior_inventory = "COMPLETE"
    checked.prior_inventory_reason = None
    frozen = freeze_authored_packet(checked, expected_transform_sha256=transform_pin())
    restored = read_authored_packet(
        frozen.payload, expected_sha256=frozen.sha256, expected_transform_sha256=transform_pin()
    )
    assert restored.prior_claims == [] and restored.prior_inventory == "COMPLETE"
    assert restored.context.available_direct_predecessors


def test_canonical_wire_format_has_no_answer_fields_and_execution_disabled() -> None:
    frozen = freeze_authored_packet(packet(), expected_transform_sha256=transform_pin())
    data = json.loads(frozen.payload)
    assert data["material_kind"] == "AUTHORED_FIXTURE"
    assert data["source_derivation"] == "SUPPLIED_AUTHORED_FIELDS_NOT_RAW_VALIDATED"
    assert data["execution_authorized"] is False
    assert not {"labels", "reference_answers", "predictions", "expected_after"} & data.keys()
