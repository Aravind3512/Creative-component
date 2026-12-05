"""Additive offline CAP decoding/strict-reference checkpoint for Step 2.3.

All XML nodes and associated info/area paths are retained. This is a bounded
structural implementation, not XSD/profile validation, authenticity, semantics,
benchmark eligibility or execution. Legacy modules remain unchanged.
"""

import argparse
import hashlib
import json
import re
from collections import Counter, defaultdict
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import Annotated, Literal
from xml.etree import ElementTree as ET

from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    StrictBool,
    StrictBytes,
    StringConstraints,
)

NS = "urn:oasis:names:tc:emergency:cap:1.2"
MAX_BYTES = 5_000_000
MAX_NODES = 50_000
MAX_DEPTH = 64
Text = Annotated[str, StringConstraints(strict=True, min_length=1, pattern=r"\S")]
Digest = Annotated[str, StringConstraints(strict=True, pattern=r"^[0-9a-f]{64}$")]
NUMERIC_TIME = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?[+-]\d{2}:\d{2}$")


class PolicyModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class CapCaptureContext(PolicyModel):
    family: Literal["NWS", "IPAWS"]
    carrier: Text
    stream_id: Text
    raw_path: Text
    raw_sha256: Digest
    capture_id: Text | None = None
    retrieved_at: AwareDatetime | None = None
    endpoint: Text | None = None
    response_status: Annotated[int, Field(strict=True, ge=100, le=599)] | None = None
    truncated: StrictBool | None = None
    stream_bound_to_capture: StrictBool = False

    def gaps(self) -> list[str]:
        gaps = [
            f"MISSING_{name.upper()}"
            for name in ("capture_id", "retrieved_at", "endpoint", "response_status")
            if getattr(self, name) is None
        ]
        if not self.stream_bound_to_capture:
            gaps.append("STREAM_BINDING_UNVERIFIED")
        if self.truncated is None:
            gaps.append("CAPTURE_TRUNCATION_UNKNOWN")
        elif self.truncated:
            gaps.append("CAPTURE_TRUNCATED")
        if self.response_status is not None and not 200 <= self.response_status < 300:
            gaps.append("HTTP_NOT_SUCCESS")
        return gaps


class CapSource(PolicyModel):
    data: Annotated[StrictBytes, Field(max_length=20_000_000)]
    context: CapCaptureContext


class XmlNode(PolicyModel):
    path: Text
    tag: Text
    attributes: dict[str, str]
    text: str | None
    tail: str | None


class CapTime(PolicyModel):
    lexical: str | None
    utc: AwareDatetime | None
    origin: Literal["EXPLICIT", "SPEC_DEFAULT_SENT", "UNKNOWN", "INVALID"]
    cap_time_conformant: StrictBool = False


class CapInfo(PolicyModel):
    path: Text
    language_lexical: str | None
    language: Text
    language_defaulted: StrictBool
    effective: CapTime
    onset: CapTime
    expires: CapTime
    area_paths: list[str]
    response_types: list[str]


class CapRecord(PolicyModel):
    context: CapCaptureContext
    version_key: Text
    identifier: Text
    sender: Text
    sent: CapTime
    status: Text
    message_type: Text
    scope: Text
    reference_tokens: list[str]
    profile_codes: list[str]
    infos: list[CapInfo]
    nodes: list[XmlNode]
    diagnostics: list[str]
    semantic_status: Literal["NOT_ASSESSED"] = "NOT_ASSESSED"
    authenticity: Literal["NOT_AUTHENTICATED"] = "NOT_AUTHENTICATED"
    execution_enabled: Literal[False] = False


class CapDecode(PolicyModel):
    context: CapCaptureContext
    observed_sha256: Digest
    record: CapRecord | None
    retained_nodes_on_failure: list[XmlNode] = Field(default_factory=list)
    failures: list[str] = Field(default_factory=list)


class CapReferenceCandidate(PolicyModel):
    child_version: Text
    reference: Text
    parent_version: str | None = None
    disposition: Literal[
        "RESOLVED_CANDIDATE",
        "MALFORMED_REFERENCE",
        "MISSING_PARENT",
        "AMBIGUOUS_PARENT",
        "AMBIGUOUS_CHILD",
        "SELF_REFERENCE",
        "NON_PRECEDING_PARENT",
        "UNSUPPORTED_CHILD",
        "IDENTITY_NONCONFORMANT",
        "CYCLIC_DECLARATION",
    ]
    source_order_eligible: StrictBool = False
    capture_metadata_complete: StrictBool = False
    benchmark_eligibility: Literal["NOT_ASSESSED"] = "NOT_ASSESSED"
    semantic_status: Literal["NOT_ASSESSED"] = "NOT_ASSESSED"
    lifecycle_only: StrictBool = False
    issues: list[str] = Field(default_factory=list)


class CapAncestry(PolicyModel):
    version_key: Text
    direct_context_gap: StrictBool
    older_context_gap: StrictBool


class CapInspection(PolicyModel):
    decoded: list[CapDecode]
    candidates: list[CapReferenceCandidate]
    ancestry: list[CapAncestry]
    duplicate_capture_count: Annotated[int, Field(strict=True, ge=0)]
    execution_enabled: Literal[False] = False


def _label(tag: str) -> str:
    return tag.removeprefix(f"{{{NS}}}") if tag.startswith(f"{{{NS}}}") else tag


def _parse_tree(data: bytes) -> ET.Element:
    if not data or len(data) > MAX_BYTES:
        raise ValueError("CAP body must contain 1 to 5,000,000 bytes")
    # Also detect declaration tokens in UTF-16/32 input before entity expansion.
    ascii_view = data.replace(b"\x00", b"").upper()
    if b"<!DOCTYPE" in ascii_view or b"<!ENTITY" in ascii_view:
        raise ValueError("DTD and entity declarations are unsupported")
    parser: ET.XMLPullParser[ET.Element] = ET.XMLPullParser(events=("start", "end"))
    root: ET.Element | None = None
    count = depth = 0
    for offset in range(0, len(data), 65536):
        parser.feed(data[offset : offset + 65536])
        for item in parser.read_events():
            if not isinstance(item, tuple) or len(item) != 2:
                raise ValueError("Unexpected XML parser event")
            event, node = item
            if not isinstance(node, ET.Element):
                raise ValueError("Unexpected XML parser node")
            if event == "start":
                count += 1
                depth += 1
                if root is None:
                    root = node
                    if root.tag != f"{{{NS}}}alert":
                        raise ValueError("Root is not CAP 1.2 alert")
                if count > MAX_NODES or depth > MAX_DEPTH:
                    raise ValueError("CAP node/depth resource limit")
            else:
                depth -= 1
    parser.close()
    if root is None:
        raise ValueError("CAP root is absent")
    return root


def _flatten(root: ET.Element) -> list[XmlNode]:
    result: list[XmlNode] = []

    def visit(node: ET.Element, path: str) -> None:
        result.append(
            XmlNode(
                path=path,
                tag=node.tag,
                attributes=dict(node.attrib),
                text=node.text,
                tail=node.tail,
            )
        )
        counts: Counter[str] = Counter()
        for child in node:
            counts[child.tag] += 1
            visit(child, f"{path}/{_label(child.tag)}[{counts[child.tag]}]")

    visit(root, "alert")
    return result


def _one(parent: ET.Element, name: str, *, required: bool = False) -> str | None:
    nodes = parent.findall(f"{{{NS}}}{name}")
    if len(nodes) > 1:
        raise ValueError(f"Duplicate singleton field {name}")
    if nodes and len(nodes[0]):
        raise ValueError(f"Nested content in singleton field {name}")
    value = (nodes[0].text or "") if nodes else None
    if required and (value is None or not value.strip()):
        raise ValueError(f"Missing required {name}")
    return value


def _time(value: str | None, *, default: CapTime | None = None) -> CapTime:
    if value is None:
        if default is not None:
            return CapTime(
                lexical=None,
                utc=default.utc,
                origin="SPEC_DEFAULT_SENT",
                cap_time_conformant=default.cap_time_conformant,
            )
        return CapTime(lexical=None, utc=None, origin="UNKNOWN")
    try:
        instant = datetime.fromisoformat(value)
        if instant.tzinfo is None or instant.utcoffset() is None:
            raise ValueError("CAP time requires an offset")
    except ValueError:
        return CapTime(lexical=value, utc=None, origin="INVALID")
    conformant = bool(NUMERIC_TIME.fullmatch(value))
    offset = instant.utcoffset()
    if offset is not None and offset.total_seconds() == 0:
        conformant = conformant and value.endswith("-00:00")
    return CapTime(
        lexical=value,
        utc=instant.astimezone(UTC),
        origin="EXPLICIT",
        cap_time_conformant=conformant,
    )


def _required(parent: ET.Element, name: str) -> str:
    value = _one(parent, name, required=True)
    assert value is not None
    return value


def decode_cap(data: bytes, context: CapCaptureContext) -> CapDecode:
    """Decode original bytes; preserve failures and keep carrier distinct from issuer."""
    checked = CapCaptureContext.model_validate(context.model_dump())
    if not isinstance(data, bytes):
        raise TypeError("CAP input must be bytes")
    digest = hashlib.sha256(data).hexdigest()
    result = CapDecode(context=checked, observed_sha256=digest, record=None)
    if digest != checked.raw_sha256:
        result.failures.append("RAW_HASH_MISMATCH")
        return result
    nodes: list[XmlNode] = []
    try:
        root = _parse_tree(data)
        nodes = _flatten(root)
        identifier, sender = _required(root, "identifier"), _required(root, "sender")
        sent = _time(_required(root, "sent"))
        status, kind, scope = (_required(root, name) for name in ("status", "msgType", "scope"))
        diagnostics = checked.gaps()
        for name, header_value in (("identifier", identifier), ("sender", sender)):
            if any(char.isspace() for char in header_value) or "," in header_value:
                diagnostics.append(f"NONCONFORMANT_{name.upper()}")
        if sent.utc is None or not sent.cap_time_conformant:
            diagnostics.append("SENT_NONCONFORMANT")
        infos: list[CapInfo] = []
        for index, info in enumerate(root.findall(f"{{{NS}}}info"), 1):
            path = f"alert/info[{index}]"
            language = _one(info, "language")
            effective, onset, expires = (
                _time(_one(info, "effective"), default=sent),
                _time(_one(info, "onset")),
                _time(_one(info, "expires")),
            )
            for name, value in (("effective", effective), ("onset", onset), ("expires", expires)):
                if value.origin == "INVALID" or (
                    value.origin == "EXPLICIT" and not value.cap_time_conformant
                ):
                    diagnostics.append(f"{path}/{name.upper()}_NONCONFORMANT")
            infos.append(
                CapInfo(
                    path=path,
                    language_lexical=language,
                    language=language if language is not None and language.strip() else "en-US",
                    language_defaulted=language is None or not language.strip(),
                    effective=effective,
                    onset=onset,
                    expires=expires,
                    area_paths=[
                        f"{path}/area[{n}]"
                        for n in range(1, len(info.findall(f"{{{NS}}}area")) + 1)
                    ],
                    response_types=[
                        item.text or "" for item in info.findall(f"{{{NS}}}responseType")
                    ],
                )
            )
        if not infos and kind != "Cancel":
            diagnostics.append("BODY_ABSENT_NON_CANCEL")
        if status != "Actual" or scope != "Public":
            diagnostics.append("ORDINARY_PUBLIC_CLAIM_CONTEXT_UNSUPPORTED")
        codes = [item.text or "" for item in root.findall(f"{{{NS}}}code")]
        if checked.family == "IPAWS":
            diagnostics.append("IPAWS_PROFILE_VALIDATION_NOT_IMPLEMENTED")
        tokens = (_one(root, "references") or "").split()
        if len(tokens) > 1000:
            raise ValueError("CAP reference resource limit")
        result.record = CapRecord(
            context=checked,
            version_key=json.dumps(
                [checked.family, checked.stream_id, digest], separators=(",", ":")
            ),
            identifier=identifier,
            sender=sender,
            sent=sent,
            status=status,
            message_type=kind,
            scope=scope,
            reference_tokens=tokens,
            profile_codes=codes,
            infos=infos,
            nodes=nodes,
            diagnostics=diagnostics,
        )
    except (ValueError, LookupError, ET.ParseError) as error:
        result.failures.append(f"{type(error).__name__}: {error}")
        result.retained_nodes_on_failure = nodes
    return result


Identity = tuple[str, str, str, str, datetime]


def _identity(record: CapRecord) -> Identity | None:
    if record.sent.utc is None or any(
        issue in record.diagnostics
        for issue in ("SENT_NONCONFORMANT", "NONCONFORMANT_IDENTIFIER", "NONCONFORMANT_SENDER")
    ):
        return None
    return (
        record.context.family,
        record.context.stream_id,
        record.sender,
        record.identifier,
        record.sent.utc,
    )


def _reference(token: str, child: CapRecord) -> Identity | None:
    parts = token.split(",")
    if len(parts) != 3 or any(not part or any(c.isspace() for c in part) for part in parts):
        return None
    sent = _time(parts[2])
    if sent.utc is None or not sent.cap_time_conformant:
        return None
    return (child.context.family, child.context.stream_id, parts[0], parts[1], sent.utc)


def inspect_cap(sources: Sequence[CapSource]) -> CapInspection:
    """Re-decode revalidated byte inputs; never trust an edited decoded record."""
    if len(sources) > 500:
        raise ValueError("CAP inspection exceeds 500 inputs")
    checked = [CapSource.model_validate(source.model_dump()) for source in sources]
    if sum(len(source.data) for source in checked) > 50_000_000:
        raise ValueError("CAP inspection exceeds 50 MB input budget")
    decoded = [decode_cap(source.data, source.context) for source in checked]
    records = [item.record for item in decoded if item.record is not None]
    captures_by_version: dict[str, list[CapRecord]] = defaultdict(list)
    for record in records:
        captures_by_version[record.version_key].append(record)
    unique = {key: copies[0] for key, copies in captures_by_version.items()}
    version_issues = {
        key: sorted({issue for record in copies for issue in record.diagnostics})
        for key, copies in captures_by_version.items()
    }
    metadata_complete = {
        key: all(not record.context.gaps() for record in copies)
        for key, copies in captures_by_version.items()
    }
    by_identity: dict[Identity, list[CapRecord]] = defaultdict(list)
    for record in unique.values():
        identity = _identity(record)
        if identity is not None:
            by_identity[identity].append(record)
    candidates: list[CapReferenceCandidate] = []
    for child in sorted(unique.values(), key=lambda record: record.version_key):
        identity = _identity(child)
        for token in child.reference_tokens:
            reference = _reference(token, child)
            candidate = CapReferenceCandidate(
                child_version=child.version_key, reference=token, disposition="MISSING_PARENT"
            )
            if reference is None:
                candidate.disposition = "MALFORMED_REFERENCE"
            elif identity is None:
                candidate.disposition = "IDENTITY_NONCONFORMANT"
            elif len(by_identity[identity]) > 1:
                candidate.disposition = "AMBIGUOUS_CHILD"
            elif child.message_type not in {"Update", "Cancel"}:
                candidate.disposition = "UNSUPPORTED_CHILD"
            elif len(by_identity.get(reference, [])) > 1:
                candidate.disposition = "AMBIGUOUS_PARENT"
            elif reference in by_identity:
                parent = by_identity[reference][0]
                candidate.parent_version = parent.version_key
                if reference == identity:
                    candidate.disposition = "SELF_REFERENCE"
                elif reference[-1] >= identity[-1]:
                    candidate.disposition = "NON_PRECEDING_PARENT"
                else:
                    candidate.disposition = "RESOLVED_CANDIDATE"
                    candidate.source_order_eligible = True
                    candidate.capture_metadata_complete = (
                        metadata_complete[parent.version_key]
                        and metadata_complete[child.version_key]
                    )
                    candidate.lifecycle_only = child.message_type == "Cancel" and not child.infos
                    candidate.issues = sorted(
                        set(version_issues[parent.version_key] + version_issues[child.version_key])
                    )
            candidates.append(candidate)
    declared_graph: dict[str, set[str]] = defaultdict(set)
    for candidate in candidates:
        if candidate.parent_version is not None:
            declared_graph[candidate.child_version].add(candidate.parent_version)
    for candidate in candidates:
        if candidate.parent_version is None:
            continue
        pending_versions = [candidate.parent_version]
        visited_versions: set[str] = set()
        while pending_versions:
            version = pending_versions.pop()
            if version == candidate.child_version:
                candidate.issues.append("DECLARED_REFERENCE_CYCLE")
                if candidate.source_order_eligible:
                    candidate.disposition = "CYCLIC_DECLARATION"
                    candidate.source_order_eligible = False
                    candidate.capture_metadata_complete = False
                break
            if version not in visited_versions:
                visited_versions.add(version)
                pending_versions.extend(declared_graph[version])
    by_child: dict[str, list[CapReferenceCandidate]] = defaultdict(list)
    for candidate in candidates:
        by_child[candidate.child_version].append(candidate)
    direct_gaps = {
        key: any(c.disposition != "RESOLVED_CANDIDATE" for c in by_child[key])
        or (record.message_type in {"Update", "Cancel"} and not record.reference_tokens)
        for key, record in unique.items()
    }
    ancestry: list[CapAncestry] = []
    for key in sorted(unique):
        pending = [c.parent_version for c in by_child[key] if c.source_order_eligible]
        visited: set[str] = set()
        older_gap = False
        while pending:
            ancestor = pending.pop()
            if ancestor is None or ancestor in visited:
                continue
            visited.add(ancestor)
            older_gap |= direct_gaps[ancestor]
            pending.extend(c.parent_version for c in by_child[ancestor] if c.source_order_eligible)
        ancestry.append(
            CapAncestry(
                version_key=key, direct_context_gap=direct_gaps[key], older_context_gap=older_gap
            )
        )
    return CapInspection(
        decoded=decoded,
        candidates=candidates,
        ancestry=ancestry,
        duplicate_capture_count=len(records) - len(unique),
    )


def build_legacy_cap_report(raw_dir: Path = Path("data/raw")) -> dict[str, object]:
    """Inspect previously exposed XML only; no fresh-store or report writes."""
    if raw_dir.resolve() != Path("data/raw").resolve():
        raise ValueError("Legacy audit requires the existing exposed data/raw directory")
    sources: list[CapSource] = []
    for path in sorted(raw_dir.glob("*.xml")):
        data = path.read_bytes()
        family: Literal["NWS", "IPAWS"] = "IPAWS" if path.name.startswith("ipaws-") else "NWS"
        context = CapCaptureContext(
            family=family,
            carrier="legacy filename convention: " + family,
            stream_id="legacy-" + family,
            raw_path=str(path),
            raw_sha256=hashlib.sha256(data).hexdigest(),
        )
        sources.append(CapSource(data=data, context=context))
    inspection = inspect_cap(sources)
    rows: list[dict[str, object]] = []
    for item in inspection.decoded:
        record = item.record
        rows.append(
            {
                "path": item.context.raw_path,
                "raw_sha256": item.observed_sha256,
                "family_hint": item.context.family,
                "failures": item.failures,
                "element_count": len(record.nodes)
                if record
                else len(item.retained_nodes_on_failure),
                "sender": record.sender if record else None,
                "identifier": record.identifier if record else None,
                "message_type": record.message_type if record else None,
                "sent": record.sent.model_dump(mode="json") if record else None,
                "info": [info.model_dump(mode="json") for info in record.infos] if record else [],
                "diagnostics": record.diagnostics if record else [],
                "version_key": record.version_key if record else None,
            }
        )
    return {
        "checkpoint": "Step2.3 CAP structural checkpoint; full four-source gate remains open",
        "date_local": "2026-10-13",
        "input_method": "Old exposed XML; family/stream are local filename hints, "
        "not verified provenance",
        "files": len(sources),
        "decoded": sum(item.record is not None for item in inspection.decoded),
        "failed": sum(item.record is None for item in inspection.decoded),
        "dispositions": dict(sorted(Counter(c.disposition for c in inspection.candidates).items())),
        "source_order_candidates": sum(c.source_order_eligible for c in inspection.candidates),
        "complete_capture_metadata_pairs": sum(
            c.capture_metadata_complete for c in inspection.candidates
        ),
        "rows": rows,
        "candidates": [c.model_dump(mode="json") for c in inspection.candidates],
        "ancestry": [item.model_dump(mode="json") for item in inspection.ancestry],
        "semantic_status": "NOT_ASSESSED",
        "benchmark_eligibility": "NOT_ASSESSED",
        "fresh_reserved_groups": 0,
        "source_calls": False,
        "model_calls": False,
        "execution_enabled": False,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    print(json.dumps(build_legacy_cap_report(), indent=2, sort_keys=True, ensure_ascii=False))


if __name__ == "__main__":
    main()
