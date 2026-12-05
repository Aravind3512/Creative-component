"""Receipt-bound CAP carrier inspection; no requests, claims or eligibility decision.

IPAWS JSON strings produce explicitly derived UTF-8 bytes, never alleged wire XML.
NWS GeoJSON indices retain metadata but cannot substitute for captured CAP bodies.
Use only after the applicable fresh-data exposure gate; this module does not assign
groups or authorize semantic access. Failures retain the original bound envelope.
"""

import hashlib
import json
import re
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from saferev.cap_policy import MAX_BYTES, CapCaptureContext, CapDecode, decode_cap
from saferev.capture_binding import ReceiptBinding, bind_capture

MAX_RECORDS = 1000


class CarrierModel(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class EmbeddedCap(CarrierModel):
    field_path: str
    envelope_sha256: str
    derived_sha256: str
    derived_bytes: bytes
    transform: Literal["JSON_STRING_TO_UTF8"] = "JSON_STRING_TO_UTF8"
    cap: CapDecode | None


class CarrierIssue(CarrierModel):
    field_path: str
    reason: str


class CarrierInspection(CarrierModel):
    binding: ReceiptBinding
    envelope: dict[str, object] | None = None
    embedded_caps: list[EmbeddedCap] = Field(default_factory=list)
    issues: list[CarrierIssue] = Field(default_factory=list)
    benchmark_eligibility: Literal["NOT_ASSESSED"] = "NOT_ASSESSED"
    authentication: Literal["NOT_AUTHENTICATED"] = "NOT_AUTHENTICATED"


def _unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    value: dict[str, object] = {}
    for key, item in pairs:
        if key in value:
            raise ValueError(f"Duplicate JSON key: {key}")
        value[key] = item
    return value


def _invalid_constant(value: str) -> object:
    raise ValueError(f"Non-JSON numeric constant: {value}")


def inspect_cap_carrier(
    store: Path, attempt_id: str, *, expected_config_sha256: str
) -> CarrierInspection:
    """Rebind from the store, rather than trusting caller-supplied model copies.

    All original envelope bytes remain in the binding/store. Parsed unknown fields
    and invalid rows stay in the envelope. Each derived record retains its JSON
    pointer, parent hash and independent body hash. A failure in one row cannot
    silently erase the next row. Nothing is written to the store or legacy outputs.
    """
    binding = bind_capture(store, attempt_id, expected_config_sha256=expected_config_sha256)
    result = CarrierInspection(binding=binding)
    receipt, body = binding.receipt, binding.body
    if not binding.capture_usable or receipt is None or body is None:
        result.issues.append(CarrierIssue(field_path="", reason="CAPTURE_NOT_USABLE"))
        return result
    if receipt.family not in ("NWS", "IPAWS"):
        result.issues.append(CarrierIssue(field_path="", reason="UNSUPPORTED_CAP_CARRIER"))
        return result
    try:
        envelope = json.loads(
            body.decode("utf-8"),
            object_pairs_hook=_unique_object,
            parse_constant=_invalid_constant,
        )
        if not isinstance(envelope, dict):
            raise ValueError("Carrier root must be a JSON object")
        result.envelope = envelope
    except (ValueError, RecursionError) as error:
        result.issues.append(
            CarrierIssue(field_path="", reason=f"INVALID_ENVELOPE: {type(error).__name__}: {error}")
        )
        return result

    field = "IpawsArchivedAlerts" if receipt.family == "IPAWS" else "features"
    rows = envelope.get(field)
    if not isinstance(rows, list) or len(rows) > MAX_RECORDS:
        result.issues.append(
            CarrierIssue(field_path=f"/{field}", reason="INVALID_OR_OVERSIZE_ROWS")
        )
        return result
    if receipt.family == "NWS":
        if envelope.get("type") != "FeatureCollection":
            result.issues.append(CarrierIssue(field_path="/type", reason="UNKNOWN_NWS_INDEX_SHAPE"))
        # Neither feature IDs nor their properties authenticate or supply CAP XML.
        result.issues.append(
            CarrierIssue(field_path="/features", reason="CAP_BODY_RECEIPTS_REQUIRED")
        )
        return result

    envelope_hash = hashlib.sha256(body).hexdigest()
    for index, row in enumerate(rows):
        path = f"/IpawsArchivedAlerts/{index}/originalMessage"
        original = row.get("originalMessage") if isinstance(row, dict) else None
        if not isinstance(original, str) or not original.strip():
            result.issues.append(
                CarrierIssue(field_path=path, reason="MISSING_OR_INVALID_CAP_STRING")
            )
            continue
        try:
            derived = original.encode("utf-8")
        except UnicodeError as error:
            result.issues.append(
                CarrierIssue(field_path=path, reason=f"INVALID_UTF8_TRANSFORM: {error}")
            )
            continue
        derived_hash = hashlib.sha256(derived).hexdigest()
        if len(derived) > MAX_BYTES:
            result.issues.append(
                CarrierIssue(field_path=path, reason="CAP_BODY_EXCEEDS_DECODER_BOUND")
            )
            continue
        declaration = re.match(rb"^(?:\xef\xbb\xbf)?<\?xml\s+[^?]*\?>", derived)
        encoding = (
            re.search(rb"encoding\s*=\s*['\"]([^'\"]+)['\"]", declaration[0])
            if declaration is not None
            else None
        )
        if encoding is not None and encoding[1].lower() not in (b"utf-8", b"utf8"):
            # Keep the exact derivative; do not rewrite its declaration or let an
            # incompatible byte decoder turn a source character into another one.
            result.issues.append(CarrierIssue(field_path=path, reason="DERIVED_ENCODING_CONFLICT"))
            result.embedded_caps.append(
                EmbeddedCap(
                    field_path=path,
                    envelope_sha256=envelope_hash,
                    derived_sha256=derived_hash,
                    derived_bytes=derived,
                    cap=None,
                )
            )
            continue
        context = CapCaptureContext(
            family="IPAWS",
            carrier="IPAWS_JSON_ENVELOPE_DERIVED_UTF8",
            stream_id=receipt.stream,
            raw_path=f"{receipt.raw_path}#{path}",
            raw_sha256=derived_hash,
            capture_id=receipt.id,
            retrieved_at=receipt.finished,
            endpoint=receipt.endpoint,
            response_status=receipt.http_status,
            truncated=bool(receipt.truncated),
            stream_bound_to_capture=True,
        )
        result.embedded_caps.append(
            EmbeddedCap(
                field_path=path,
                envelope_sha256=envelope_hash,
                derived_sha256=derived_hash,
                derived_bytes=derived,
                cap=decode_cap(derived, context),
            )
        )
    return result
