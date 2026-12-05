"""Four-family source projection and conservative host assessment, without inference."""

import hashlib
from datetime import UTC, datetime
from typing import cast
from urllib.parse import urlparse
from xml.etree import ElementTree as ET

from saferev.operations.contracts import (
    FIELDS,
    Annotation,
    Family,
    Lifecycle,
    Observation,
    WorkItem,
)
from saferev.research_contract import canonical, digest
from saferev.schemas import NormalizedMessage


def native_key(family: Family, provider: str, identifier: str, sent: datetime | None) -> str:
    return digest(
        [family, provider, identifier, sent.astimezone(UTC).isoformat() if sent else None]
    )


def project_message(
    message: NormalizedMessage, raw: bytes, collected_at: datetime, *, authored: bool = False
) -> Observation:
    if len(raw) > 20_000_000:
        raise ValueError("Operational source bound exceeded")
    message = NormalizedMessage.model_validate(message.model_dump())
    if message.source not in FIELDS:
        raise ValueError("Unknown operational source family")
    family: Family = message.source
    fields: dict[str, str] = {}
    scope: dict[str, str] = {}
    blockers: list[str] = []
    predecessors: list[str] = []
    endpoint = message.source_url or ""
    parsed = urlparse(endpoint)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("Public source URL must be HTTPS without credentials")
    provider = parsed.hostname
    lifecycle: Lifecycle = "SNAPSHOT"
    structured = message.structured_fields
    if family in {"NWS", "IPAWS"}:
        from saferev.cap import parse_cap_xml

        checked = parse_cap_xml(raw, message.raw_path, source=family)
        if checked.model_dump(exclude={"source_url", "archived"}) != message.model_dump(
            exclude={"source_url", "archived"}
        ):
            raise ValueError("CAP normalized fields differ from retained source")
        # The existing CAP parser validates XML first. Read only the declared scope;
        # never treat area text alone as authenticated geographic correspondence.
        if len(raw) > 5_000_000 or b"<!DOCTYPE" in raw.upper() or b"<!ENTITY" in raw.upper():
            raise ValueError("Unsafe or oversized CAP source")
        root = ET.fromstring(raw)
        ns = "{urn:oasis:names:tc:emergency:cap:1.2}"
        sender = root.findtext(ns + "sender")
        if not sender or sender != structured.get("sender"):
            raise ValueError("CAP provider identity differs")
        provider = sender
        if root.findtext(ns + "identifier") != message.message_id:
            raise ValueError("CAP record identity differs")
        if message.message_type not in {"Alert", "Update", "Cancel"}:
            blockers.append("Unsupported CAP lifecycle")
        lifecycle = (
            cast(Lifecycle, message.message_type.upper())
            if message.message_type in {"Alert", "Update", "Cancel"}
            else "SNAPSHOT"
        )
        infos = root.findall(ns + "info")
        info = next(
            (i for i in infos if (i.findtext(ns + "language") or "en").startswith("en")),
            infos[0] if infos else None,
        )
        if info is not None:
            areas = [ET.tostring(area, encoding="unicode") for area in info.findall(ns + "area")]
            if areas:
                scope["areas"] = canonical(areas).decode()
        fields = {
            key: value
            for key, value in {
                "event": message.event_type if info is not None else None,
                "severity": message.severity,
                "urgency": message.urgency,
                "certainty": message.certainty,
                "effective": message.effective_at.isoformat() if message.effective_at else None,
                "expires": message.expires_at.isoformat() if message.expires_at else None,
            }.items()
            if value
        }
        for reference in message.references:
            parts = reference.split(",")
            if len(parts) != 3:
                blockers.append("Malformed declared predecessor")
                continue
            try:
                sent = datetime.fromisoformat(parts[2].replace("Z", "+00:00"))
                if sent.tzinfo is None:
                    raise ValueError("Naive reference clock")
                predecessors.append(native_key(family, parts[0], parts[1], sent))
                if parts[0] != provider:
                    blockers.append("Changed predecessor provider")
            except ValueError:
                blockers.append("Invalid declared predecessor clock")
        if message.message_type in {"Update", "Cancel"} and len(predecessors) != 1:
            blockers.append("CAP update requires one unambiguous retained predecessor")
        if message.message_type == "Cancel":
            blockers.append("Cancellation changes lifecycle, not incident truth or all-clear")
        if structured.get("status") != "Actual" or structured.get("scope") != "Public":
            blockers.append("CAP is not an Actual Public source record")
    elif family == "GTFS":
        from saferev.transit import parse_transit

        decoded, _ = parse_transit(raw, message.raw_path, endpoint, 10_000)
        matches_transit = [m for m in decoded if m.message_id == message.message_id]
        if len(matches_transit) != 1 or matches_transit[0] != message:
            raise ValueError("GTFS selected alert differs from retained source")
        entities = structured.get("informed_entity")
        if isinstance(entities, list) and entities:
            scope["informed_entity"] = canonical(entities).decode()
        for key in FIELDS[family]:
            value = structured.get(key)
            if value is not None and value not in ([], "UNKNOWN_CAUSE", "UNKNOWN_EFFECT"):
                fields[key] = value if isinstance(value, str) else canonical(value).decode()
    else:
        core = structured.get("core_details")
        if isinstance(core, dict):
            for key in ("direction", "road_names"):
                value = core.get(key)
                if value:
                    scope[key] = value if isinstance(value, str) else canonical(value).decode()
        # Geometry is not retained by the legacy normalized message. Bind it from
        # the selected raw feature, never from a nearby or protected sibling.
        from saferev.research_model import parse_json

        envelope = parse_json(raw.decode())
        if not isinstance(envelope, dict) or not isinstance(envelope.get("features"), list):
            raise ValueError("WZDx envelope required")
        matches = [
            f
            for f in envelope["features"]
            if isinstance(f, dict) and str(f.get("id")) == message.message_id
        ]
        if len(matches) != 1 or matches[0].get("properties") != structured:
            raise ValueError("WZDx selected feature binding differs")
        from saferev.sources import SourceBatch, _Feature, _wzdx_message

        checked_road = _wzdx_message(
            _Feature.model_validate(matches[0]),
            SourceBatch(
                source="WZDX",
                fetched_at=collected_at,
                endpoint=endpoint,
                raw_path=message.raw_path,
            ),
        )
        if checked_road != message:
            raise ValueError("WZDx normalized metadata differs from retained source")
        geometry = matches[0].get("geometry")
        if isinstance(geometry, dict) and geometry.get("coordinates"):
            scope["geometry"] = canonical(geometry).decode()
        if set(scope) != {"geometry", "direction", "road_names"}:
            blockers.append("Road geometry/direction/scope incomplete")
        for key in FIELDS[family]:
            value = structured.get(key)
            if isinstance(value, str) and value:
                fields[key] = value
    if not scope:
        blockers.append("Source scope is unknown")
    if len(raw) > 20_000_000:
        raise ValueError("Operational source bound exceeded")
    return Observation(
        family=family,
        provider=provider,
        native_id=message.message_id,
        native_key=native_key(
            family,
            provider,
            message.message_id,
            message.sent_at if family in {"NWS", "IPAWS"} else None,
        ),
        scope=scope,
        fields=fields,
        lifecycle=lifecycle,
        predecessors=predecessors,
        blockers=blockers,
        headline=message.headline or message.event_type,
        source_url=endpoint,
        source_time=message.sent_at,
        collected_at=collected_at,
        raw_sha256=hashlib.sha256(raw).hexdigest(),
        archived=message.archived,
        material="AUTHORED" if authored else "OPERATIONAL_CAPTURE",
    )


def expected_partition(item: WorkItem) -> Annotation:
    """Authored/offline control only. Never a fallback for failed model inference."""
    keys = set(FIELDS[item.observation.family])
    if item.blockers:
        return Annotation(deferred=sorted(keys), reason="; ".join(item.blockers)[:400])
    return Annotation(
        changed=sorted(
            k
            for k in keys
            if k in item.observation.fields and item.prior.get(k) != item.observation.fields[k]
        ),
        preserved=sorted(
            k
            for k in keys
            if k in item.observation.fields and item.prior.get(k) == item.observation.fields[k]
        ),
        deferred=sorted(keys - set(item.observation.fields)),
        reason="Authored exact-field control; not a model result or semantic accuracy",
    )


def check_annotation(item: WorkItem, annotation: Annotation) -> None:
    item = WorkItem.model_validate(item)
    annotation = Annotation.model_validate(annotation)
    if set(annotation.changed + annotation.preserved + annotation.deferred) != (
        set(FIELDS[item.observation.family])
    ):
        raise ValueError("Every declared field must be accounted for")
    for key in annotation.changed:
        if (
            key not in item.observation.fields
            or item.prior.get(key) == item.observation.fields[key]
        ):
            raise ValueError("Unsupported or unchanged field proposed as change")
    for key in annotation.preserved:
        if key not in item.prior or item.prior[key] != item.observation.fields.get(key):
            raise ValueError("Changed or missing field cannot be credited as preserved")
    if item.blockers and (annotation.changed or annotation.preserved):
        raise ValueError("Unresolved context/scope requires deferral")


def verify_raw_observation(observation: Observation, raw: bytes) -> Observation:
    """Rebuild the selected observation from exact raw bytes before durable intake.

    This proves parser/source binding only. Collection/research admission and model
    execution permissions are separate, external prerequisites.
    """
    from pathlib import Path

    observation = Observation.model_validate(observation)
    if len(raw) > 20_000_000 or hashlib.sha256(raw).hexdigest() != observation.raw_sha256:
        raise ValueError("Intake raw bytes differ from the selected observation")
    path = Path("OPERATIONAL_RAW_REVALIDATION")
    if observation.family in {"NWS", "IPAWS"}:
        from saferev.cap import parse_cap_xml

        message = parse_cap_xml(raw, path, source=observation.family).model_copy(
            update={
                "source_url": observation.source_url,
                "archived": observation.archived,
            }
        )
    elif observation.family == "GTFS":
        from saferev.transit import parse_transit

        messages, _ = parse_transit(raw, path, observation.source_url, 10_000)
        selected = [m for m in messages if m.message_id == observation.native_id]
        if len(selected) != 1:
            raise ValueError("Intake selected transit identity is missing or ambiguous")
        message = selected[0]
    else:
        from saferev.research_model import parse_json
        from saferev.sources import SourceBatch, _Feature, _wzdx_message

        envelope = parse_json(raw.decode())
        if not isinstance(envelope, dict) or not isinstance(envelope.get("features"), list):
            raise ValueError("Intake requires a WZDx feature envelope")
        matches = [
            f
            for f in envelope["features"]
            if isinstance(f, dict) and str(f.get("id")) == observation.native_id
        ]
        if len(matches) != 1:
            raise ValueError("Intake selected road identity is missing or ambiguous")
        message = _wzdx_message(
            _Feature.model_validate(matches[0]),
            SourceBatch(
                source="WZDX",
                fetched_at=observation.collected_at,
                endpoint=observation.source_url,
                raw_path=path,
            ),
        )
    rebuilt = project_message(
        message, raw, observation.collected_at, authored=observation.material == "AUTHORED"
    )
    if rebuilt != observation:
        raise ValueError("Intake normalized observation differs from retained source")
    return rebuilt
