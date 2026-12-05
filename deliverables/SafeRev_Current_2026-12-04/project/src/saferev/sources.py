"""Public alert feeds normalized into one inspectable message format."""

import hashlib
import re
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlparse

import httpx
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from saferev.bounded_http import read_response
from saferev.cap import CapIngestError, parse_cap_xml, save_raw_cap
from saferev.schemas import NormalizedMessage


@dataclass(frozen=True)
class SourceSpec:
    key: str
    title: str
    category: str
    endpoint: str
    note: str


SOURCES = (
    SourceSpec(
        "NWS",
        "National Weather Service",
        "Weather",
        "https://api.weather.gov/alerts/active",
        "Active US weather alerts • optional state",
    ),
    SourceSpec(
        "IPAWS",
        "FEMA IPAWS",
        "Emergency",
        "https://www.fema.gov/api/open/v1/IpawsArchivedAlerts",
        "Archived CAP alerts • delayed publication, not a live warning feed",
    ),
    SourceSpec(
        "GTFS",
        "GTFS-Realtime · MBTA",
        "Transit",
        "https://cdn.mbta.com/realtime/Alerts.pb",
        "Boston transit • configurable agency feed",
    ),
    SourceSpec(
        "WZDX",
        "WZDx · Iowa DOT",
        "Roads",
        "https://iowa-atms.cloud-q-free.com/api/rest/dataprism/wzdx/wzdxfeed",
        "Iowa work zones • configurable agency feed",
    ),
)


class SourceError(RuntimeError):
    """Fetch or normalization failure suitable for the UI."""


class SourceBatch(BaseModel):
    model_config = ConfigDict(extra="forbid")
    source: str
    fetched_at: datetime
    endpoint: str
    raw_path: Path
    messages: list[NormalizedMessage] = Field(default_factory=list, max_length=20)
    warnings: list[str] = Field(default_factory=list, max_length=50)
    inspected: int = 0


class _Feature(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str | int
    properties: dict[str, object] = Field(default_factory=dict)


class _Index(BaseModel):
    model_config = ConfigDict(extra="ignore")
    features: list[_Feature] = Field(max_length=10_000)
    road_event_feed_info: dict[str, object] = Field(default_factory=dict)


class _FemaAlert(BaseModel):
    model_config = ConfigDict(extra="ignore")
    originalMessage: str = Field(min_length=1, max_length=5_000_000)


class _FemaIndex(BaseModel):
    model_config = ConfigDict(extra="ignore")
    IpawsArchivedAlerts: list[_FemaAlert] = Field(max_length=100)


def validate_feed_url(url: str) -> str:
    """Require an explicit HTTPS endpoint; never forward credentials or redirects."""
    parsed = urlparse(url)
    if (
        parsed.scheme != "https"
        or not parsed.hostname
        or parsed.username
        or parsed.password
        or parsed.fragment
    ):
        raise SourceError("Feed URL must be HTTPS without embedded credentials or a fragment.")
    return url


def save_payload(payload: bytes, folder: Path, source: str, suffix: str) -> Path:
    """Preserve source bytes with a full content hash before parsing."""
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{source.lower()}-{hashlib.sha256(payload).hexdigest()}.{suffix}"
    try:
        with path.open("xb") as handle:
            handle.write(payload)
    except FileExistsError:
        if path.read_bytes() != payload:
            raise SourceError("Raw data checksum collision") from None
    return path


def _download(client: httpx.Client, url: str, params: dict[str, str] | None = None) -> bytes:
    return read_response(
        client,
        "GET",
        validate_feed_url(url),
        max_bytes=20_000_000,
        params=params,
        headers={
            "User-Agent": "SafeRev/0.2 (local public-safety research)",
            "Accept": "application/json, application/x-protobuf, application/cap+xml",
        },
    )


def _nws_messages(client: httpx.Client, batch: SourceBatch, payload: bytes, limit: int) -> None:
    index = _Index.model_validate_json(payload)
    for feature in index.features[:limit]:
        batch.inspected += 1
        try:
            url = str(feature.id)
            parsed = urlparse(url)
            if parsed.netloc != "api.weather.gov" or not parsed.path.startswith("/alerts/"):
                raise SourceError("Unexpected NWS alert URL")
            xml = read_response(
                client,
                "GET",
                validate_feed_url(url),
                max_bytes=5_000_000,
                headers={"Accept": "application/cap+xml", "User-Agent": "SafeRev/0.2 research"},
            )
            path, _ = save_raw_cap(xml, batch.raw_path.parent, parsed.path.split("/")[-1])
            message = parse_cap_xml(xml, path)
            batch.messages.append(message.model_copy(update={"source_url": url}))
        except (ValueError, OSError, httpx.HTTPError, CapIngestError, SourceError) as error:
            batch.warnings.append(f"NWS record {feature.id}: {type(error).__name__}")


def _fema_messages(batch: SourceBatch, payload: bytes, limit: int) -> None:
    index = _FemaIndex.model_validate_json(payload)
    for record in index.IpawsArchivedAlerts[:limit]:
        batch.inspected += 1
        try:
            xml = record.originalMessage.encode("utf-8")
            path = save_payload(xml, batch.raw_path.parent, "ipaws", "xml")
            message = parse_cap_xml(xml, path, source="IPAWS")
            batch.messages.append(
                message.model_copy(
                    update={
                        "archived": True,
                        "source_url": batch.endpoint,
                    }
                )
            )
        except (ValueError, OSError, CapIngestError, SourceError) as error:
            batch.warnings.append(f"IPAWS record rejected: {type(error).__name__}")


def _wzdx_message(feature: _Feature, batch: SourceBatch) -> NormalizedMessage:
    fields = feature.properties
    core = fields.get("core_details")
    if not isinstance(core, dict):
        raise ValueError("missing WZDx core_details")
    roads = core.get("road_names")
    if not isinstance(roads, list) or not all(isinstance(r, str) for r in roads):
        raise ValueError("invalid WZDx road_names")
    # Preserve lane/direction/time metadata verbatim rather than asking the LLM to infer it.
    return NormalizedMessage.model_validate(
        {
            "message_id": str(feature.id),
            "source": "WZDX",
            "message_type": "Road event",
            "event_type": core.get("event_type", "work-zone"),
            "sent_at": core.get("update_date") or fields.get("update_date"),
            "effective_at": fields.get("start_date"),
            "expires_at": fields.get("end_date"),
            "headline": f"{', '.join(roads)} · {core.get('direction', 'unspecified direction')}",
            "description": core.get("description"),
            "area_description": ", ".join(roads),
            "raw_path": batch.raw_path,
            "source_url": batch.endpoint,
            "structured_fields": fields,
        }
    )


def _wzdx_messages(batch: SourceBatch, payload: bytes, limit: int) -> None:
    index = _Index.model_validate_json(payload)
    batch.warnings.append("WZDx may include planned or expired work. Check the source time window.")
    for feature in index.features[:limit]:
        batch.inspected += 1
        try:
            batch.messages.append(_wzdx_message(feature, batch))
        except ValueError as error:
            batch.warnings.append(f"Road record {feature.id}: {type(error).__name__}")


def fetch_source(
    source: str,
    raw_dir: Path,
    *,
    endpoint: str | None = None,
    state_code: str = "",
    limit: int = 5,
    client: httpx.Client | None = None,
) -> SourceBatch:
    """Fetch a bounded snapshot; isolate record failures and never invent records."""
    spec = next((s for s in SOURCES if s.key == source), None)
    if spec is None or not 1 <= limit <= 20:
        raise SourceError("Choose a known source and a batch size from 1 to 20")
    url = validate_feed_url(endpoint or spec.endpoint)
    params: dict[str, str] = {}
    if source == "NWS" and state_code.strip():
        state = state_code.strip().upper()
        if not re.fullmatch(r"[A-Z]{2}", state):
            raise SourceError("State must be a two-letter code")
        params["area"] = state
    if source == "IPAWS":
        params = {"$top": str(limit), "$orderby": "sent desc"}
    active = client or httpx.Client(timeout=20.0)
    try:
        payload = _download(active, url, params)
        path = save_payload(payload, raw_dir, source, "pb" if source == "GTFS" else "json")
        batch = SourceBatch(
            source=source, fetched_at=datetime.now(UTC), endpoint=url, raw_path=path
        )
        if source == "NWS":
            _nws_messages(active, batch, payload, limit)
        elif source == "IPAWS":
            _fema_messages(batch, payload, limit)
        elif source == "WZDX":
            _wzdx_messages(batch, payload, limit)
        else:
            from saferev.transit import parse_transit

            batch.messages, batch.inspected = parse_transit(payload, path, url, limit)
        if not batch.messages:
            batch.warnings.append(
                "No usable alerts returned. Empty feeds do not cancel earlier alerts."
            )
        return batch
    except (OSError, ValueError, httpx.HTTPError, ValidationError) as error:
        raise SourceError(f"{source} fetch failed ({type(error).__name__}): {error}") from error
    finally:
        if client is None:
            active.close()
