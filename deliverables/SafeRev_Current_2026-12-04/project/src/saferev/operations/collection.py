"""Pure bounded feed preparation and private immutable bundles; never fetches a URL.

Input bytes must already be admitted by the caller's capture/exposure policy. A
prepared observation or advertisement grants no model, execution or research access.
"""

import hashlib
import json
import os
import re
from collections import Counter
from dataclasses import dataclass
from datetime import datetime
from itertools import islice
from pathlib import Path
from typing import Literal
from urllib.parse import unquote, urlsplit

from pydantic import AwareDatetime, Field, StrictBytes, StrictInt, field_validator

from saferev.cap import CapIngestError, parse_cap_xml
from saferev.cap_carrier import MAX_RECORDS as MAX_CAP_CARRIER_ROWS
from saferev.cap_carrier import _invalid_constant, _unique_object
from saferev.claim_contract import ContractModel
from saferev.nws_body import validate_body_url
from saferev.operations.contracts import Family, Observation
from saferev.operations.domain import project_message
from saferev.operations.vault import BlobRef
from saferev.sources import SOURCES, SourceBatch, _Feature, _wzdx_message
from saferev.transit import parse_transit

MAX_BYTES = 20_000_000
MAX_MANIFEST_BYTES = 5_000_000


class NwsBody(ContractModel):
    url: str
    raw: StrictBytes = Field(max_length=5_000_000)
    collected_at: AwareDatetime

    @field_validator("url")
    @classmethod
    def advertised_url(cls, value: str) -> str:
        return validate_body_url(value)


class PreparedRow(ContractModel):
    selector: str
    status: Literal["PREPARED", "CONTEXT_REQUIRED", "REJECTED"]
    transform: Literal["IDENTITY", "JSON_STRING_TO_UTF8", "ADVERTISED_CAP_BODY"]
    source_url: str | None = None
    raw: BlobRef | None = None
    observation: Observation | None = None
    issue: str | None = None


class NwsBodyRef(ContractModel):
    url: str
    raw: BlobRef
    collected_at: AwareDatetime


class BatchManifest(ContractModel):
    version: Literal["operational-feed-bundle-v1"] = "operational-feed-bundle-v1"
    family: Family
    endpoint: str
    collected_at: AwareDatetime
    material: Literal["AUTHORED", "OPERATIONAL_CAPTURE"]
    carrier: BlobRef
    supplied_bodies: list[NwsBodyRef] = Field(max_length=20)
    selection_limit: StrictInt = Field(ge=1, le=20)
    envelope_records: StrictInt = Field(ge=0, le=10_000)
    candidate_records: StrictInt = Field(ge=0, le=10_000)
    omitted_records: StrictInt = Field(ge=0, le=10_000)
    rows: list[PreparedRow] = Field(max_length=20)
    issues: list[str] = Field(max_length=25)
    interpretation: Literal["SOURCE_PROJECTION_ONLY"] = "SOURCE_PROJECTION_ONLY"
    model_calls: Literal[0] = 0
    execution_authorized: Literal[False] = False


@dataclass(frozen=True)
class PreparedBatch:
    carrier: bytes
    bodies: tuple[NwsBody, ...]
    manifest: BatchManifest
    objects: dict[str, bytes]


def _ref(raw: bytes) -> BlobRef:
    return BlobRef(sha256=hashlib.sha256(raw).hexdigest(), size=len(raw))


def _json(raw: bytes) -> object:
    value: object = json.loads(
        raw.decode("utf-8"), object_pairs_hook=_unique_object, parse_constant=_invalid_constant
    )
    return value


def _envelope(raw: bytes, name: str) -> list[object]:
    value = _json(raw)
    if not isinstance(value, dict) or not isinstance(value.get(name), list):
        raise ValueError("Expected bounded feed envelope")
    rows: list[object] = value[name]
    if len(rows) > (MAX_CAP_CARRIER_ROWS if name == "IpawsArchivedAlerts" else 10_000):
        raise ValueError("Feed record bound exceeded")
    return rows


def _cap(raw: bytes, family: Family, endpoint: str, at: datetime, authored: bool) -> Observation:
    if len(raw) > 5_000_000:
        raise ValueError("CAP byte bound exceeded")
    message = parse_cap_xml(raw, Path("PREPARED_CAP_BODY"), source=family).model_copy(
        update={"source_url": endpoint, "archived": family == "IPAWS"}
    )
    return project_message(message, raw, at, authored=authored)


def _derived_cap(raw: bytes) -> None:
    declaration = re.match(rb"^(?:\xef\xbb\xbf)?<\?xml\s+[^?]*\?>", raw)
    encoding = (
        re.search(rb"encoding\s*=\s*['\"]([^'\"]+)['\"]", declaration[0])
        if declaration is not None
        else None
    )
    if encoding is not None and encoding[1].lower() not in {b"utf-8", b"utf8"}:
        raise ValueError("Derived UTF-8 conflicts with declared XML encoding")


def prepare_batch(
    family: Family,
    raw: bytes,
    collected_at: datetime,
    *,
    limit: int = 20,
    nws_bodies: tuple[NwsBody, ...] = (),
    authored: bool = False,
) -> PreparedBatch:
    """Prepare a source-order prefix, retaining invalid/missing/omitted accounting.

    NWS is its root index plus separately supplied advertised current CAP bodies.
    IPAWS XML is explicitly derived from its JSON string, with the carrier retained.
    GTFS/WZDx observations bind the complete snapshot, not an extracted sibling row.
    Empty/failed feeds never synthesize a cancellation or remove catalog state.
    """
    if family not in {"NWS", "IPAWS", "GTFS", "WZDX"}:
        raise ValueError("Unknown source family")
    if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 20:
        raise ValueError("Select one to twenty source records")
    if not isinstance(raw, bytes) or not isinstance(authored, bool) or len(raw) > MAX_BYTES:
        raise ValueError("Invalid material type or oversized carrier")
    if collected_at.tzinfo is None or collected_at.utcoffset() is None:
        raise ValueError("Aware collection clock required")
    bodies = tuple(NwsBody.model_validate(body) for body in nws_bodies)
    if (family != "NWS" and bodies) or len(bodies) > limit:
        raise ValueError("Unexpected or oversized NWS body inputs")
    if len({body.url for body in bodies}) != len(bodies):
        raise ValueError("Duplicate supplied NWS body URLs")
    if sum(len(body.raw) for body in bodies) > MAX_BYTES:
        raise ValueError("Aggregate supplied NWS body byte bound exceeded")
    endpoint = next(source.endpoint for source in SOURCES if source.key == family)
    carrier = _ref(raw)
    manifest = BatchManifest(
        family=family,
        endpoint=endpoint,
        collected_at=collected_at,
        material="AUTHORED" if authored else "OPERATIONAL_CAPTURE",
        carrier=carrier,
        supplied_bodies=[
            NwsBodyRef(url=b.url, raw=_ref(b.raw), collected_at=b.collected_at) for b in bodies
        ],
        selection_limit=limit,
        envelope_records=0,
        candidate_records=0,
        omitted_records=0,
        rows=[],
        issues=[],
    )
    objects = {carrier.sha256: raw, **{_ref(body.raw).sha256: body.raw for body in bodies}}
    result = PreparedBatch(raw, bodies, manifest, objects)
    try:
        if family == "GTFS":
            messages, inspected = parse_transit(raw, Path("PREPARED_FEED"), endpoint, 10_000)
            manifest.envelope_records = inspected
            from google.transit import gtfs_realtime_pb2

            feed = gtfs_realtime_pb2.FeedMessage()
            feed.ParseFromString(raw)
            transit_indices = [
                i
                for i, entity in enumerate(feed.entity)
                if entity.HasField("alert") and not entity.is_deleted
            ]
            candidates: list[object] = list(messages)
        else:
            candidates = _envelope(raw, "IpawsArchivedAlerts" if family == "IPAWS" else "features")
            manifest.envelope_records = len(candidates)
            if family == "NWS":
                if len(candidates) > MAX_CAP_CARRIER_ROWS:
                    raise ValueError("NWS carrier record bound exceeded")
                value = _json(raw)
                if not isinstance(value, dict) or value.get("type") != "FeatureCollection":
                    raise ValueError("NWS FeatureCollection required")
        manifest.candidate_records = len(candidates)
        manifest.omitted_records = max(0, len(candidates) - limit)
    except (ValueError, RecursionError, OverflowError, OSError) as error:
        manifest.issues.append("FEED_REJECTED:" + type(error).__name__)
        return result
    # A duplicate outside the selected prefix still makes a selected identity ambiguous.
    identities = Counter(
        str(candidate.get("id")) for candidate in candidates if isinstance(candidate, dict)
    )
    if family == "NWS":
        selected_urls = {
            str(candidate.get("id"))
            for candidate in candidates[:limit]
            if isinstance(candidate, dict)
        }
        if any(body.url not in selected_urls for body in bodies):
            raise ValueError("Supplied NWS body is not advertised in the selected prefix")
    by_url = {body.url: body for body in bodies}
    for index, candidate in enumerate(candidates[:limit]):
        selector = (
            f"/IpawsArchivedAlerts/{index}/originalMessage"
            if family == "IPAWS"
            else f"/features/{index}"
        )
        if family == "GTFS":
            selector = f"/entity/{transit_indices[index]}/alert"
        transform: Literal["IDENTITY", "JSON_STRING_TO_UTF8", "ADVERTISED_CAP_BODY"] = (
            "JSON_STRING_TO_UTF8"
            if family == "IPAWS"
            else "ADVERTISED_CAP_BODY"
            if family == "NWS"
            else "IDENTITY"
        )
        row = PreparedRow(selector=selector, status="REJECTED", transform=transform)
        manifest.rows.append(row)
        if transform == "IDENTITY":
            row.raw = carrier
        try:
            body_raw = raw
            if family == "NWS":
                if not isinstance(candidate, dict) or identities[str(candidate.get("id"))] != 1:
                    raise ValueError("Ambiguous or malformed NWS advertisement")
                url = validate_body_url(str(candidate.get("id")))
                row.source_url = url
                body = by_url.get(url)
                if body is None:
                    row.status, row.issue = "CONTEXT_REQUIRED", "ADVERTISED_CAP_BODY_REQUIRED"
                    continue
                if body.collected_at < collected_at:
                    raise ValueError("NWS body precedes its advertising collection")
                body_raw = body.raw
                row.raw = _ref(body_raw)
                observation = _cap(body_raw, family, url, body.collected_at, authored)
                if observation.native_id != unquote(urlsplit(url).path.removeprefix("/alerts/")):
                    raise ValueError("Advertised URL differs from CAP identifier")
                properties = candidate.get("properties", {})
                if not isinstance(properties, dict):
                    raise ValueError("Invalid NWS index properties")
                for key, expected in (
                    ("id", observation.native_id),
                    ("sender", observation.provider),
                ):
                    if key in properties and properties[key] != expected:
                        raise ValueError("NWS index/body identity differs")
                if "sent" in properties and (
                    not isinstance(properties["sent"], str)
                    or datetime.fromisoformat(properties["sent"].replace("Z", "+00:00"))
                    != observation.source_time
                ):
                    raise ValueError("NWS index/body source clock differs")
            elif family == "IPAWS":
                value = candidate.get("originalMessage") if isinstance(candidate, dict) else None
                if not isinstance(value, str) or not value.strip():
                    raise ValueError("Missing original CAP string")
                body_raw = value.encode("utf-8")
                objects[_ref(body_raw).sha256] = body_raw
                row.raw = _ref(body_raw)
                _derived_cap(body_raw)
                observation = _cap(body_raw, family, endpoint, collected_at, authored)
            elif family == "WZDX":
                if not isinstance(candidate, dict) or identities[str(candidate.get("id"))] != 1:
                    raise ValueError("Ambiguous or malformed road feature")
                message = _wzdx_message(
                    _Feature.model_validate(candidate),
                    SourceBatch(
                        source=family,
                        fetched_at=collected_at,
                        endpoint=endpoint,
                        raw_path=Path("PREPARED_FEED"),
                    ),
                )
                observation = project_message(message, raw, collected_at, authored=authored)
            else:
                from saferev.schemas import NormalizedMessage

                if not isinstance(candidate, NormalizedMessage):
                    raise ValueError("Invalid selected transit message")
                observation = project_message(candidate, raw, collected_at, authored=authored)
            row.raw = _ref(body_raw)
            row.observation, row.status = observation, "PREPARED"
        except (ValueError, CapIngestError, RecursionError, OverflowError) as error:
            row.issue = "RECORD_REJECTED:" + type(error).__name__
    return result


def validate_batch(batch: PreparedBatch) -> PreparedBatch:
    manifest = BatchManifest.model_validate(batch.manifest)
    rebuilt = prepare_batch(
        manifest.family,
        batch.carrier,
        manifest.collected_at,
        limit=manifest.selection_limit,
        nws_bodies=batch.bodies,
        authored=manifest.material == "AUTHORED",
    )
    if rebuilt != batch:
        raise ValueError("Prepared feed bundle differs from exact source projection")
    return rebuilt


def write_bundle(batch: PreparedBatch, destination: Path) -> Path:
    """Create an immutable private bundle, retaining a partial directory on failure."""
    batch = validate_batch(batch)
    data = batch.manifest.model_dump_json(indent=2).encode()
    if len(data) > MAX_MANIFEST_BYTES:
        raise ValueError("Prepared manifest byte bound exceeded")
    destination.mkdir(parents=True, exist_ok=False)
    raw_dir = destination / "raw"
    raw_dir.mkdir()
    with (destination / "PENDING").open("xb") as handle:
        handle.write(b"Private feed bundle write started; manifest.json marks completion\n")
    for sha, raw in batch.objects.items():
        if hashlib.sha256(raw).hexdigest() != sha:
            raise ValueError("Prepared object hash differs")
        with (raw_dir / sha).open("xb") as handle:
            handle.write(raw)
            handle.flush()
            os.fsync(handle.fileno())
    path = destination / "manifest.json"
    with path.open("xb") as handle:
        handle.write(data)
        handle.flush()
        os.fsync(handle.fileno())
    return path


def read_bundle(destination: Path, *, expected_manifest_sha256: str) -> PreparedBatch:
    """Read/reparse an admitted private bundle; reject partial, changed or extra objects."""
    manifest_path, raw_dir = destination / "manifest.json", destination / "raw"
    if destination.is_symlink() or manifest_path.is_symlink() or raw_dir.is_symlink():
        raise ValueError("Private bundle paths cannot be symlinks")
    with manifest_path.open("rb") as handle:
        data = handle.read(MAX_MANIFEST_BYTES + 1)
    if len(data) > MAX_MANIFEST_BYTES:
        raise ValueError("Prepared manifest byte bound exceeded")
    if (
        not re.fullmatch(r"[0-9a-f]{64}", expected_manifest_sha256)
        or hashlib.sha256(data).hexdigest() != expected_manifest_sha256
    ):
        raise ValueError("Private bundle differs from its external manifest pin")
    manifest = BatchManifest.model_validate(_json(data))

    def read_object(ref: BlobRef) -> bytes:
        path = raw_dir / ref.sha256
        if path.is_symlink() or not path.is_file():
            raise ValueError("Missing or symlinked private bundle object")
        with path.open("rb") as handle:
            raw = handle.read(ref.size + 1)
        if _ref(raw) != ref:
            raise ValueError("Private bundle object hash/length differs")
        return raw

    bodies = tuple(
        NwsBody(url=ref.url, raw=read_object(ref.raw), collected_at=ref.collected_at)
        for ref in manifest.supplied_bodies
    )
    rebuilt = prepare_batch(
        manifest.family,
        read_object(manifest.carrier),
        manifest.collected_at,
        limit=manifest.selection_limit,
        nws_bodies=bodies,
        authored=manifest.material == "AUTHORED",
    )
    if rebuilt.manifest != manifest or {path.name for path in islice(raw_dir.iterdir(), 22)} != set(
        rebuilt.objects
    ):
        raise ValueError("Private bundle manifest or object inventory differs")
    for raw in rebuilt.objects.values():
        if read_object(_ref(raw)) != raw:
            raise ValueError("Private bundle content differs")
    return rebuilt
