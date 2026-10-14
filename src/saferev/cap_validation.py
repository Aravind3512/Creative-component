"""Conservative CAP field checks beside the immutable structural decoder.

These are explicit field/profile checks, not XML signature authentication or a
full XSD conformance certificate. Original bytes/fields stay in the decode result.
Unsupported extensions and conditional profile context defer eligibility.
"""

import math
import re
from collections import Counter
from decimal import Decimal, InvalidOperation
from typing import Literal
from xml.etree import ElementTree as ET

from pydantic import BaseModel, ConfigDict, Field

from saferev.cap_policy import NS, CapDecode, CapSource, decode_cap

# Ordered child names, minimum occurrence, maximum (None denotes repetition).
RULES: dict[str, list[tuple[str, int, int | None]]] = {
    "alert": [
        (
            n,
            int(n in {"identifier", "sender", "sent", "status", "msgType", "scope"}),
            None if n in {"code", "info"} else 1,
        )
        for n in [
            "identifier",
            "sender",
            "sent",
            "status",
            "msgType",
            "source",
            "scope",
            "restriction",
            "addresses",
            "code",
            "note",
            "references",
            "incidents",
            "info",
        ]
    ],
    "info": [
        (
            n,
            int(n in {"category", "event", "urgency", "severity", "certainty"}),
            None
            if n in {"category", "responseType", "eventCode", "parameter", "resource", "area"}
            else 1,
        )
        for n in [
            "language",
            "category",
            "event",
            "responseType",
            "urgency",
            "severity",
            "certainty",
            "audience",
            "eventCode",
            "effective",
            "onset",
            "expires",
            "senderName",
            "headline",
            "description",
            "instruction",
            "web",
            "contact",
            "parameter",
            "resource",
            "area",
        ]
    ],
    "area": [
        (n, int(n == "areaDesc"), None if n in {"polygon", "circle", "geocode"} else 1)
        for n in ["areaDesc", "polygon", "circle", "geocode", "altitude", "ceiling"]
    ],
    "resource": [
        (n, int(n in {"resourceDesc", "mimeType"}), 1)
        for n in ["resourceDesc", "mimeType", "size", "uri", "derefUri", "digest"]
    ],
    **{n: [("valueName", 1, 1), ("value", 1, 1)] for n in ("eventCode", "parameter", "geocode")},
}
ENUMS = {
    "status": set(["Actual", "Exercise", "System", "Test", "Draft"]),
    "msgType": set(["Alert", "Update", "Cancel", "Ack", "Error"]),
    "scope": set(["Public", "Restricted", "Private"]),
    "category": set(
        [
            "Geo",
            "Met",
            "Safety",
            "Security",
            "Rescue",
            "Fire",
            "Health",
            "Env",
            "Transport",
            "Infra",
            "CBRNE",
            "Other",
        ]
    ),
    "responseType": set(
        [
            "Shelter",
            "Evacuate",
            "Prepare",
            "Execute",
            "Avoid",
            "Monitor",
            "Assess",
            "AllClear",
            "None",
        ]
    ),
    "urgency": set(["Immediate", "Expected", "Future", "Past", "Unknown"]),
    "severity": set(["Extreme", "Severe", "Moderate", "Minor", "Unknown"]),
    "certainty": set(["Observed", "Likely", "Possible", "Unlikely", "Unknown"]),
}


class FieldIssue(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    path: str
    reason: str


class CapFieldValidation(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    decoded: CapDecode
    issues: list[FieldIssue] = Field(default_factory=list)
    policy_gaps: list[str] = Field(default_factory=list)
    declared_ipaws: bool = False
    xsd_conformance: Literal["NOT_CERTIFIED"] = "NOT_CERTIFIED"
    authentication: Literal["NOT_AUTHENTICATED"] = "NOT_AUTHENTICATED"
    benchmark_eligibility: Literal["NOT_ASSESSED"] = "NOT_ASSESSED"


def _text(element: ET.Element, name: str) -> str | None:
    child = element.find(f"{{{NS}}}{name}")
    return None if child is None else child.text or ""


def _coordinate(value: str) -> tuple[float, float]:
    parts = value.split(",")
    if len(parts) != 2:
        raise ValueError("Expected latitude,longitude")
    lat, lon = map(float, parts)
    if (
        not math.isfinite(lat)
        or not math.isfinite(lon)
        or not -90 <= lat <= 90
        or not -180 <= lon <= 180
    ):
        raise ValueError("Coordinate outside finite WGS84 range")
    return lat, lon


def _walk(element: ET.Element, path: str, issues: list[FieldIssue]) -> None:
    name = element.tag.removeprefix(f"{{{NS}}}")
    if element.attrib:
        issues.append(FieldIssue(path=path, reason="UNSUPPORTED_ATTRIBUTES"))
    if name not in RULES:
        if len(element):
            issues.append(FieldIssue(path=path, reason="NESTED_SCALAR_CONTENT"))
        if name in ENUMS and (element.text or "") not in ENUMS[name]:
            issues.append(FieldIssue(path=path, reason="INVALID_ENUM"))
        return
    rules = RULES[name]
    rank = {n: i for i, (n, _, _) in enumerate(rules)}
    counts: Counter[str] = Counter()
    last = -1
    for child in element:
        child_name = child.tag.removeprefix(f"{{{NS}}}")
        counts[child_name] += 1
        child_path = f"{path}/{child_name}[{counts[child_name]}]"
        if child_name not in rank:
            issues.append(FieldIssue(path=child_path, reason="UNSUPPORTED_ELEMENT_OR_NAMESPACE"))
            continue
        if rank[child_name] < last:
            issues.append(FieldIssue(path=child_path, reason="ELEMENT_ORDER"))
        last = max(last, rank[child_name])
        _walk(child, child_path, issues)
    for child_name, minimum, maximum in rules:
        if counts[child_name] < minimum or (maximum is not None and counts[child_name] > maximum):
            issues.append(FieldIssue(path=f"{path}/{child_name}", reason="CARDINALITY"))
    if element.text and element.text.strip():
        issues.append(FieldIssue(path=path, reason="MIXED_CONTAINER_TEXT"))
    if any(c.tail and c.tail.strip() for c in element):
        issues.append(FieldIssue(path=path, reason="MIXED_CONTAINER_TAIL"))


def _area(area: ET.Element, path: str, issues: list[FieldIssue]) -> None:
    for name in ("polygon", "circle"):
        for index, item in enumerate(area.findall(f"{{{NS}}}{name}"), 1):
            try:
                values = (item.text or "").split()
                if name == "polygon":
                    points = [_coordinate(v) for v in values]
                    if len(points) < 4 or points[0] != points[-1]:
                        raise ValueError("Polygon requires four points with closed endpoints")
                else:
                    if len(values) != 2:
                        raise ValueError("Circle requires center and radius")
                    _coordinate(values[0])
                    radius = float(values[1])
                    if not math.isfinite(radius) or radius < 0:
                        raise ValueError("Invalid circle radius")
            except ValueError as error:
                issues.append(FieldIssue(path=f"{path}/{name}[{index}]", reason=str(error)))
    altitudes: dict[str, Decimal] = {}
    for name in ("altitude", "ceiling"):
        text = _text(area, name)
        if text is not None:
            try:
                if re.fullmatch(r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)", text) is None:
                    raise ValueError("Non-decimal altitude")
                altitudes[name] = Decimal(text)
            except (InvalidOperation, ValueError):
                issues.append(FieldIssue(path=f"{path}/{name}", reason="INVALID_DECIMAL"))
    if _text(area, "ceiling") is not None and _text(area, "altitude") is None:
        issues.append(FieldIssue(path=path, reason="CEILING_WITHOUT_ALTITUDE"))
    if (
        "ceiling" in altitudes
        and "altitude" in altitudes
        and altitudes["ceiling"] < altitudes["altitude"]
    ):
        issues.append(FieldIssue(path=path, reason="REVERSED_ALTITUDE_RANGE"))


def validate_cap_fields(source: CapSource) -> CapFieldValidation:
    """Revalidate original source bytes, retaining all decoder and field failures."""
    checked = CapSource.model_validate(source.model_dump())
    decoded = decode_cap(checked.data, checked.context)
    result = CapFieldValidation(decoded=decoded, policy_gaps=checked.context.gaps())
    record = decoded.record
    if record is None:
        result.policy_gaps.append("CAP_DECODE_FAILED")
        return result
    root = ET.fromstring(checked.data)  # decoder already bounded/rejected DTD/entities
    _walk(root, "alert", result.issues)
    for name, value in (("identifier", record.identifier), ("sender", record.sender)):
        if any(c in value for c in "<&,") or any(c.isspace() for c in value):
            result.issues.append(FieldIssue(path=f"alert/{name}", reason="INVALID_IDENTIFIER"))
    if record.scope == "Restricted" and not (_text(root, "restriction") or "").strip():
        result.issues.append(
            FieldIssue(path="alert/restriction", reason="RESTRICTED_CONTEXT_MISSING")
        )
    if record.scope == "Private" and not (_text(root, "addresses") or "").strip():
        result.issues.append(FieldIssue(path="alert/addresses", reason="PRIVATE_ADDRESSES_MISSING"))
    if record.status != "Actual" or record.scope != "Public":
        result.policy_gaps.append("ORDINARY_PUBLIC_CONTEXT_UNSUPPORTED")
    if record.message_type not in ("Alert", "Update", "Cancel"):
        result.policy_gaps.append("UNSUPPORTED_CLAIM_MESSAGE_TYPE")
    if not record.infos:
        result.policy_gaps.append(
            "NO_BODY_LIFECYCLE_ONLY" if record.message_type == "Cancel" else "NO_BODY"
        )
    result.policy_gaps.extend(i for i in record.diagnostics if "NONCONFORMANT" in i)
    result.declared_ipaws = any("IPAWSv1.0" in code for code in record.profile_codes)
    if checked.context.family == "IPAWS" and not result.declared_ipaws:
        result.policy_gaps.append("IPAWS_PROFILE_NOT_DECLARED")
    if result.declared_ipaws:
        # Conditional dissemination and all-related-message completeness cannot be
        # inferred from a profile code, isolated body or arbitrary carrier row.
        result.policy_gaps.append("IPAWS_DISSEMINATION_CONTEXT_REQUIRED")
        if record.message_type in ("Update", "Cancel"):
            result.policy_gaps.append("IPAWS_RELATED_UNEXPIRED_REFERENCE_SET_UNVERIFIED")
    info_shapes: list[tuple[list[str], list[tuple[str | None, str | None]]]] = []
    languages: Counter[str] = Counter()
    for element, info in zip(root.findall(f"{{{NS}}}info"), record.infos, strict=True):
        languages[info.language] += 1
        path = info.path
        if not (_text(element, "event") or "").strip():
            result.policy_gaps.append(f"{path}/EVENT_UNKNOWN")
        if (
            info.expires.utc is not None
            and info.effective.utc is not None
            and info.expires.utc <= info.effective.utc
        ):
            result.issues.append(FieldIssue(path=path, reason="NONPOSITIVE_INFORMATION_VALIDITY"))
        event_codes = [
            (_text(c, "valueName"), _text(c, "value"))
            for c in element.findall(f"{{{NS}}}eventCode")
        ]
        info_shapes.append(
            ([c.text or "" for c in element.findall(f"{{{NS}}}category")], event_codes)
        )
        if any(
            name == "SAME" and value in ("RWT", "RMT", "DMO", "NPT") for name, value in event_codes
        ):
            result.policy_gaps.append(f"{path}/PUBLIC_TEST_EVENT_CODE")
        areas = element.findall(f"{{{NS}}}area")
        for index, area in enumerate(areas, 1):
            _area(area, f"{path}/area[{index}]", result.issues)
            if not (_text(area, "areaDesc") or "").strip():
                result.policy_gaps.append(f"{path}/area[{index}]/AREA_DESCRIPTION_UNKNOWN")
        if result.declared_ipaws:
            for label, present in (
                ("EXPIRY_REQUIRED", info.expires.utc is not None),
                ("EVENT_CODE_REQUIRED", bool(event_codes)),
                ("AREA_REQUIRED", bool(areas)),
            ):
                if not present:
                    result.issues.append(FieldIssue(path=path, reason=f"IPAWS_{label}"))
    if result.declared_ipaws and any(shape != info_shapes[0] for shape in info_shapes[1:]):
        result.issues.append(
            FieldIssue(path="alert/info", reason="IPAWS_CATEGORY_EVENT_CODE_MISMATCH")
        )
    if any(count > 1 for count in languages.values()):
        result.policy_gaps.append("SAME_LANGUAGE_OVERLAP_REQUIRES_REVIEW")
    return result
