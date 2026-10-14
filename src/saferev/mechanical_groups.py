"""Preregistered metadata-only grouping and complete exposed-raw bootstrap.

Native identity, exact bytes and explicit series clues only; no labels, predictions,
language interpretation, numerical ID ordering or preferred split enters grouping.
"""

import hashlib
import json
import re
from collections import defaultdict
from pathlib import Path
from urllib.parse import unquote, urlparse

from pydantic import BaseModel, ConfigDict, Field

from saferev.cap_carrier import _invalid_constant, _unique_object
from saferev.cap_policy import NS, CapCaptureContext, _reference, decode_cap
from saferev.group_registry import LinkEvidence, VersionRecord
from saferev.gtfs_policy import GtfsContext, GtfsSource, decode_gtfs
from saferev.wzdx_policy import WzdxContext, WzdxSource, decode_wzdx


class MetadataNode(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    version: VersionRecord
    copy_keys: list[str] = Field(default_factory=list)
    native_version_keys: list[str] = Field(default_factory=list)
    series_keys: list[str] = Field(default_factory=list)
    possible_keys: list[str] = Field(default_factory=list)
    parent_keys: list[str] = Field(default_factory=list)
    unknown_scope: bool = True
    scope_key: str | None = None


def token(domain: str, *values: str) -> str:
    value = json.dumps([domain, *values], ensure_ascii=False, separators=(",", ":")).encode()
    return domain + ":" + hashlib.sha256(value).hexdigest()


def screen_links(nodes: list[MetadataNode]) -> list[LinkEvidence]:
    """Conservatively join all prescribed matches before any initial assignment.

    Unknown-scope ID matches are suspected mirrors, not proven identity. Declared
    references are grouping evidence only and never manufacture a revision pair.
    """
    if len(nodes) > 100_000 or len({n.version.record_id for n in nodes}) != len(nodes):
        raise ValueError("Grouping node bound or duplicate record IDs")
    checked = [MetadataNode.model_validate(n.model_dump()) for n in nodes]
    buckets: dict[tuple[str, str], list[MetadataNode]] = defaultdict(list)
    native: dict[str, list[MetadataNode]] = defaultdict(list)
    result: dict[tuple[str, str, str, str], LinkEvidence] = {}

    def add(
        a: MetadataNode,
        b: MetadataNode,
        kind: str,
        evidence: str,
        resolved: bool,
        blocked: bool = False,
    ) -> None:
        if a.version.record_id == b.version.record_id:
            return
        left, right = sorted((a.version.record_id, b.version.record_id))
        edge = LinkEvidence.model_validate(
            {
                "left": left,
                "right": right,
                "kind": kind,
                "evidence": evidence,
                "resolved": resolved,
                "blocks_reservation": blocked,
            }
        )
        result[(left, right, kind, evidence)] = edge

    for node in checked:
        for name in ("copy_keys", "native_version_keys", "series_keys", "possible_keys"):
            for key in getattr(node, name):
                buckets[(name, key)].append(node)
        for key in node.native_version_keys:
            native[key].append(node)
    for (kind, evidence), matches in buckets.items():
        if kind == "possible_keys":
            matches = sorted(matches, key=lambda node: not node.unknown_scope)
        first = matches[0]
        # Star edges suffice for connectivity, except native conflicts: compare
        # each body with the anchor so conflicting alternatives remain explicit.
        for other in matches[1:]:
            if kind == "copy_keys":
                add(first, other, "EXACT_COPY", evidence, True)
            elif kind == "series_keys":
                add(first, other, "SERIES", evidence, True)
            elif kind == "native_version_keys":
                exact = bool(set(first.copy_keys) & set(other.copy_keys))
                add(
                    first,
                    other,
                    "EXACT_COPY" if exact else "POSSIBLE_MIRROR",
                    evidence,
                    exact,
                    not exact and first.version.fields.family == other.version.fields.family,
                )
            elif first.unknown_scope or other.unknown_scope:
                add(first, other, "POSSIBLE_MIRROR", evidence, False)
    scope_buckets: dict[str, list[MetadataNode]] = defaultdict(list)
    for node in checked:
        if node.scope_key:
            scope_buckets[node.scope_key].append(node)
    for evidence, matches in scope_buckets.items():
        # Exact complete structural scope is only a suspected mirror clue. It
        # deliberately overgroups until identity evidence resolves ambiguity.
        for other in matches[1:]:
            add(matches[0], other, "POSSIBLE_MIRROR", evidence, False)
    for child in checked:
        for key in child.parent_keys:
            for parent in native.get(key, []):
                add(child, parent, "DECLARED_REFERENCE", key, True)
    return sorted(result.values(), key=lambda e: (e.left, e.right, e.kind))


def _legacy_record(
    path: Path,
    field_path: str,
    family: str,
    digest: str,
    identity: tuple[str, ...] | None,
    spec: str | None,
) -> VersionRecord:
    # Never invent missing old publisher, stream, static or capture provenance.
    return VersionRecord.model_validate(
        {
            "record_id": token("legacy-record", str(path), field_path),
            "fields": {
                "family": family,
                "publisher": None,
                "stream": None,
                "source_spec": spec,
                "static_feed_version": None if family == "GTFS_RT" else "NOT_APPLICABLE",
                "source_identity": identity,
                "raw_sha256": digest,
            },
            "raw_path": str(path) + ("#" + field_path if field_path else ""),
            "origin": "EXPOSED_LEGACY",
            "exposure": "SEMANTIC",
            "source_policy_ready": False,
            "unresolved_membership": True,
            "reasons": ["FROZEN_PROTOCOL_EXPOSED_LEGACY_CAPTURE_CONTEXT_UNKNOWN"],
        }
    )


def _cap_node(data: bytes, path: Path, pointer: str, family: str) -> MetadataNode:
    digest = hashlib.sha256(data).hexdigest()
    context = CapCaptureContext.model_validate(
        {
            "family": family,
            "carrier": "legacy filename/envelope hint",
            "stream_id": "legacy-" + family,
            "raw_path": str(path),
            "raw_sha256": digest,
        }
    )
    decoded = decode_cap(data, context)
    record = decoded.record
    identity = (
        None if record is None else (record.sender, record.identifier, record.sent.lexical or "")
    )
    node = MetadataNode(
        version=_legacy_record(path, pointer, family, digest, identity, "1.2" if record else None),
        copy_keys=[token("CAP_BYTES", digest)],
    )
    if record is None or record.sent.utc is None:
        return node
    node.native_version_keys.append(
        token("CAP_TUPLE", record.sender, record.identifier, record.sent.utc.isoformat())
    )
    if family == "NWS":
        node.possible_keys.append(token("NWS_OPAQUE_ID", record.identifier))
    for reference in record.reference_tokens:
        parsed = _reference(reference, record)
        if parsed is not None:
            node.parent_keys.append(token("CAP_TUPLE", parsed[2], parsed[3], parsed[4].isoformat()))
    by_path = {item.path: item for item in record.nodes}
    for item in record.nodes:
        if item.tag == f"{{{NS}}}incidents" and item.text:
            for incident in item.text.split():
                node.series_keys.append(token("CAP_INCIDENT", record.sender, incident))
        parent_path = item.path.rsplit("/", 1)[0]
        vtec_parameter = (
            any(
                sibling.path.rsplit("/", 1)[0] == parent_path
                and sibling.tag == f"{{{NS}}}valueName"
                and sibling.text == "VTEC"
                for sibling in record.nodes
            )
            if item.tag == f"{{{NS}}}value"
            else False
        )
        parent = by_path.get(parent_path)
        if (
            parent is not None
            and parent.tag == f"{{{NS}}}parameter"
            and vtec_parameter
            and item.text
        ):
            # Complete VTEC office/phenomenon/significance/ETN/year, never ETN alone.
            for match in re.finditer(
                r"/[A-Z]\.[A-Z]{3}\.([A-Z0-9]{4})\.([A-Z]{2})\.([A-Z])\.(\d{4})\.", item.text
            ):
                node.series_keys.append(
                    token(
                        "CAP_VTEC_SERIES", record.sender, str(record.sent.utc.year), *match.groups()
                    )
                )
    return node


def build_legacy_nodes(
    raw_dir: Path = Path("data/raw"),
) -> tuple[list[MetadataNode], dict[str, str], list[dict[str, str]]]:
    if raw_dir.resolve() != Path("data/raw").resolve():
        raise ValueError("Legacy bootstrap restricted to the exposed original raw folder")
    nodes: list[MetadataNode] = []
    material_hashes: dict[str, str] = {}
    failures: list[dict[str, str]] = []
    for path in sorted(raw_dir.iterdir()):
        if not path.is_file() or path.name == ".gitkeep":
            continue
        if path.is_symlink() or path.stat().st_size > 20_000_000:
            raise ValueError("Unsafe/oversize legacy material")
        data = path.read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        material_hashes[str(path)] = digest
        family = (
            "IPAWS"
            if path.name.startswith("ipaws-")
            else (
                "GTFS_RT"
                if path.suffix == ".pb"
                else ("WZDX" if path.name.startswith("wzdx-") else "NWS")
            )
        )
        try:
            if path.suffix == ".xml":
                nodes.append(_cap_node(data, path, "", family))
            elif path.suffix == ".pb":
                result = decode_gtfs(
                    GtfsSource(
                        data=data,
                        context=GtfsContext(
                            publisher="legacy unknown",
                            stream_id="legacy-GTFS_RT",
                            endpoint="https://cdn.mbta.com/realtime/Alerts.pb",
                            raw_path=str(path),
                            raw_sha256=digest,
                        ),
                    )
                )
                for entity in result.entities:
                    nodes.append(
                        MetadataNode(
                            version=_legacy_record(
                                path,
                                entity.path,
                                family,
                                digest,
                                (entity.entity_id, entity.content_sha256),
                                "2.0",
                            ),
                            possible_keys=[token("GTFS_ENTITY_POSSIBLE", entity.entity_id)],
                            scope_key=token(
                                "GTFS_COMPLETE_SELECTORS_UNKNOWN_STATIC",
                                json.dumps(
                                    entity.alert["informed_entity"],
                                    sort_keys=True,
                                    separators=(",", ":"),
                                ),
                            )
                            if entity.alert and entity.alert.get("informed_entity")
                            else None,
                        )
                    )
            elif family == "WZDX":
                result_road = decode_wzdx(
                    WzdxSource(
                        data=data,
                        context=WzdxContext(
                            publisher="Iowa DOT",
                            stream_id="legacy-WZDX",
                            endpoint="https://iowa-atms.cloud-q-free.com/api/rest/dataprism/wzdx/wzdxfeed",
                            raw_path=str(path),
                            raw_sha256=digest,
                        ),
                    )
                )
                for feature in result_road.features:
                    node = MetadataNode(
                        version=_legacy_record(
                            path,
                            feature.path,
                            family,
                            digest,
                            None
                            if feature.event_id is None
                            else (feature.event_id, feature.content_sha256),
                            "4.0",
                        )
                    )
                    spatial_scope = {
                        key: feature.scope.get(key)
                        for key in ("road_names", "direction", "geometry")
                    }
                    if all(spatial_scope.values()):
                        node.scope_key = token(
                            "WZDX_EXACT_SPATIAL_SCOPE",
                            json.dumps(spatial_scope, sort_keys=True, separators=(",", ":")),
                        )
                    if feature.event_id and feature.data_source_id and feature.source_organization:
                        node.series_keys.append(
                            token(
                                "WZDX_DECLARED_SERIES",
                                "Iowa DOT",
                                feature.source_organization,
                                feature.data_source_id,
                                feature.event_id,
                            )
                        )
                        if feature.event_update:
                            node.native_version_keys.append(
                                token(
                                    "WZDX_EVENT_CLOCK",
                                    "Iowa DOT",
                                    feature.data_source_id,
                                    feature.event_id,
                                    feature.event_update.isoformat(),
                                )
                            )
                        node.copy_keys.append(
                            token("WZDX_CANONICAL_FEATURE", feature.content_sha256)
                        )
                    nodes.append(node)
            else:
                value = json.loads(
                    data, object_pairs_hook=_unique_object, parse_constant=_invalid_constant
                )
                if not isinstance(value, dict):
                    raise ValueError("Carrier root is not an object")
                if family == "IPAWS":
                    rows = value.get("IpawsArchivedAlerts", [])
                    if not isinstance(rows, list) or len(rows) > 10_000:
                        raise ValueError("Invalid/oversize archive rows")
                    for index, row in enumerate(rows):
                        message = row.get("originalMessage") if isinstance(row, dict) else None
                        try:
                            if not isinstance(message, str):
                                raise ValueError("Missing/invalid originalMessage")
                            derived = message.encode("utf-8")
                            declaration = re.match(rb"^(?:\xef\xbb\xbf)?<\?xml\s+[^?]*\?>", derived)
                            encoding = (
                                re.search(rb"encoding\s*=\s*['\"]([^'\"]+)['\"]", declaration[0])
                                if declaration
                                else None
                            )
                            if encoding and encoding[1].lower() not in (b"utf-8", b"utf8"):
                                raise ValueError("Conflicting embedded XML encoding")
                            nodes.append(
                                _cap_node(
                                    derived,
                                    path,
                                    f"/IpawsArchivedAlerts/{index}/originalMessage",
                                    family,
                                )
                            )
                        except (ValueError, UnicodeError) as error:
                            failures.append(
                                {
                                    "path": f"{path}#/IpawsArchivedAlerts/{index}",
                                    "sha256": digest,
                                    "reason": str(error),
                                }
                            )
                else:
                    rows = value.get("features", [])
                    if not isinstance(rows, list) or len(rows) > 10_000:
                        raise ValueError("Invalid/oversize index rows")
                    for index, feature in enumerate(rows):
                        identifier = feature.get("id") if isinstance(feature, dict) else None
                        node = MetadataNode(
                            version=_legacy_record(
                                path, f"/features/{index}", family, digest, None, None
                            )
                        )
                        if isinstance(identifier, str):
                            uri = urlparse(identifier)
                            if uri.netloc == "api.weather.gov" and uri.path.startswith("/alerts/"):
                                node.possible_keys.append(
                                    token(
                                        "NWS_OPAQUE_ID", unquote(uri.path.removeprefix("/alerts/"))
                                    )
                                )
                        nodes.append(node)
        except (ValueError, TypeError, AttributeError, OverflowError) as error:
            failures.append(
                {"path": str(path), "sha256": digest, "reason": f"{type(error).__name__}: {error}"}
            )
        # Even an empty/failed carrier remains an exposed material record.
        nodes.append(
            MetadataNode(version=_legacy_record(path, "/RAW_MATERIAL", family, digest, None, None))
        )
    return nodes, material_hashes, failures
