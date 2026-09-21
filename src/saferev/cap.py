"""Bounded, immutable NWS CAP 1.2 ingestion."""

import hashlib
import re
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import unquote, urlparse
from xml.etree import ElementTree

import httpx
from pydantic import ValidationError

from saferev.schemas import NormalizedMessage, RawMessage

NWS_ACTIVE_URL = "https://api.weather.gov/alerts/active"
NWS_USER_AGENT = "SafeRev-Demo1/0.1 (local public-safety research demo)"
CAP_NAMESPACE = "urn:oasis:names:tc:emergency:cap:1.2"
MAX_INDEX_BYTES = 10_000_000
MAX_CAP_BYTES = 5_000_000
MAX_FEATURES_INSPECTED = 100


class CapIngestError(RuntimeError):
    """A safe, user-displayable CAP ingestion failure."""


def _text(parent: ElementTree.Element, name: str) -> str | None:
    node = parent.find(f"{{{CAP_NAMESPACE}}}{name}")
    if node is None or node.text is None:
        return None
    value = node.text.strip()
    return value or None


def _required_text(parent: ElementTree.Element, name: str) -> str:
    value = _text(parent, name)
    if value is None:
        raise CapIngestError(f"CAP message is missing {name}")
    return value


def _datetime(parent: ElementTree.Element, name: str) -> datetime | None:
    value = _text(parent, name)
    if value is None:
        return None
    try:
        return datetime.fromisoformat(value)
    except ValueError as error:
        raise CapIngestError(f"CAP {name} is not an ISO-8601 timestamp") from error


def _required_datetime(parent: ElementTree.Element, name: str) -> datetime:
    value = _datetime(parent, name)
    if value is None:
        raise CapIngestError(f"CAP message is missing {name}")
    return value


def parse_cap_xml(xml_bytes: bytes, raw_path: Path) -> NormalizedMessage:
    """Normalize the required fields from bounded CAP 1.2 XML bytes."""
    if not xml_bytes or len(xml_bytes) > MAX_CAP_BYTES:
        raise CapIngestError(f"CAP XML must contain 1 to {MAX_CAP_BYTES} bytes")
    try:
        root = ElementTree.fromstring(xml_bytes)
    except ElementTree.ParseError as error:
        raise CapIngestError(f"invalid CAP XML: {error}") from error
    if root.tag != f"{{{CAP_NAMESPACE}}}alert":
        raise CapIngestError("XML root is not a CAP 1.2 alert")
    info = root.find(f"{{{CAP_NAMESPACE}}}info")
    if info is None:
        raise CapIngestError("CAP message has no info block")
    area = info.find(f"{{{CAP_NAMESPACE}}}area")
    references_text = _text(root, "references")
    references = references_text.split()[:100] if references_text else []
    try:
        return NormalizedMessage(
            message_id=_required_text(root, "identifier"),
            source="NWS",
            message_type=_required_text(root, "msgType"),
            sent_at=_required_datetime(root, "sent"),
            effective_at=_datetime(info, "effective"),
            expires_at=_datetime(info, "expires"),
            references=references,
            headline=_text(info, "headline"),
            description=_text(info, "description"),
            instruction=_text(info, "instruction"),
            area_description=_text(area, "areaDesc") if area is not None else None,
            severity=_text(info, "severity"),
            urgency=_text(info, "urgency"),
            certainty=_text(info, "certainty"),
            raw_path=raw_path,
        )
    except ValidationError as error:
        raise CapIngestError(f"CAP field validation failed: {error}") from error


def save_raw_cap(xml_bytes: bytes, raw_dir: Path, source_message_id: str) -> tuple[Path, str]:
    """Write exact CAP bytes once and refuse conflicting immutable content."""
    if not xml_bytes or len(xml_bytes) > MAX_CAP_BYTES:
        raise CapIngestError(f"CAP XML must contain 1 to {MAX_CAP_BYTES} bytes")
    checksum = hashlib.sha256(xml_bytes).hexdigest()
    safe_id = re.sub(r"[^A-Za-z0-9._-]+", "-", source_message_id).strip("-._")[:100]
    if not safe_id:
        safe_id = "nws-alert"
    raw_dir.mkdir(parents=True, exist_ok=True)
    path = raw_dir / f"{safe_id}-{checksum[:12]}.xml"
    try:
        with path.open("xb") as destination:
            destination.write(xml_bytes)
    except FileExistsError:
        if path.read_bytes() != xml_bytes:
            raise CapIngestError(f"immutable raw CAP collision at {path}") from None
    return path, checksum


def _alert_url(index_json: object) -> str:
    if not isinstance(index_json, dict):
        raise CapIngestError("NWS alert index is not an object")
    features = index_json.get("features")
    if not isinstance(features, list) or not features:
        raise CapIngestError("NWS returned no active alerts for this filter")
    for feature in features[:MAX_FEATURES_INSPECTED]:
        if isinstance(feature, dict):
            candidate = feature.get("id")
            if not isinstance(candidate, str):
                continue
            parsed = urlparse(candidate)
            if parsed.scheme == "https" and parsed.hostname == "api.weather.gov":
                return candidate
    raise CapIngestError("NWS index contained no valid alert URL in the inspection bound")


def _request(
    client: httpx.Client,
    url: str,
    accept: str,
    params: dict[str, str] | None = None,
) -> httpx.Response:
    try:
        response = client.get(
            url,
            params=params,
            headers={"Accept": accept, "User-Agent": NWS_USER_AGENT},
        )
        response.raise_for_status()
        return response
    except httpx.HTTPError as error:
        raise CapIngestError(f"NWS request failed: {error}") from error


def fetch_live_cap(
    raw_dir: Path,
    state_code: str = "",
    *,
    timeout_seconds: float = 20.0,
    client: httpx.Client | None = None,
) -> tuple[RawMessage, NormalizedMessage]:
    """Fetch one active NWS alert, save exact XML, then normalize it."""
    normalized_state = state_code.strip().upper()
    if normalized_state and re.fullmatch(r"[A-Z]{2}", normalized_state) is None:
        raise CapIngestError("state code must be blank or exactly two letters")
    owns_client = client is None
    active_client = client or httpx.Client(timeout=timeout_seconds, follow_redirects=False)
    try:
        params = {"area": normalized_state} if normalized_state else None
        index_response = _request(active_client, NWS_ACTIVE_URL, "application/geo+json", params)
        if len(index_response.content) > MAX_INDEX_BYTES:
            raise CapIngestError("NWS alert index exceeded the size bound")
        alert_url = _alert_url(index_response.json())
        cap_response = _request(active_client, alert_url, "application/cap+xml")
        alert_id = unquote(urlparse(alert_url).path.rstrip("/").split("/")[-1])
        raw_path, checksum = save_raw_cap(cap_response.content, raw_dir, alert_id)
        raw = RawMessage(
            source="NWS",
            source_message_id=alert_id,
            fetched_at=datetime.now(UTC),
            content_type=cap_response.headers.get("content-type", "application/cap+xml"),
            raw_path=raw_path,
            checksum_sha256=checksum,
        )
        return raw, parse_cap_xml(cap_response.content, raw_path)
    except (ValueError, ValidationError) as error:
        raise CapIngestError(f"NWS response validation failed: {error}") from error
    finally:
        if owns_client:
            active_client.close()
