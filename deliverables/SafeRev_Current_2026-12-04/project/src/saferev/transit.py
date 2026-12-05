"""Decode GTFS-Realtime service alerts, retaining routes, stops and time windows."""

from datetime import UTC, datetime
from pathlib import Path

from google.protobuf.json_format import MessageToDict
from google.protobuf.message import DecodeError
from google.transit import gtfs_realtime_pb2
from pydantic import BaseModel, ConfigDict, Field

from saferev.schemas import NormalizedMessage


class _Translation(BaseModel):
    model_config = ConfigDict(extra="ignore")
    text: str = Field(max_length=100_000)
    language: str = ""


class _Text(BaseModel):
    model_config = ConfigDict(extra="ignore")
    translation: list[_Translation] = Field(default_factory=list, max_length=50)

    def english(self) -> str | None:
        if not self.translation:
            return None
        return next(
            (t.text for t in self.translation if t.language.startswith("en")),
            self.translation[0].text,
        )


class _Alert(BaseModel):
    model_config = ConfigDict(extra="ignore")
    header_text: _Text = Field(default_factory=_Text)
    description_text: _Text = Field(default_factory=_Text)
    active_period: list[dict[str, str]] = Field(default_factory=list, max_length=1000)
    informed_entity: list[dict[str, object]] = Field(default_factory=list, max_length=1000)
    cause: str = "UNKNOWN_CAUSE"
    effect: str = "UNKNOWN_EFFECT"
    severity_level: str | None = None


def _time(value: str | None) -> datetime | None:
    return datetime.fromtimestamp(int(value), UTC) if value is not None else None


def parse_transit(
    payload: bytes,
    raw_path: Path,
    endpoint: str,
    limit: int,
) -> tuple[list[NormalizedMessage], int]:
    """Read complete snapshots only; differential feeds require a separate state machine."""
    feed = gtfs_realtime_pb2.FeedMessage()
    try:
        feed.ParseFromString(payload)
    except DecodeError as error:
        raise ValueError("Invalid GTFS-Realtime protobuf") from error
    if not feed.IsInitialized() or not feed.header.HasField("timestamp"):
        raise ValueError("GTFS feed is missing required fields or its source timestamp")
    if feed.header.incrementality != gtfs_realtime_pb2.FeedHeader.FULL_DATASET:
        raise ValueError("Differential GTFS feeds are not supported")
    if len(feed.entity) > 10_000:
        raise ValueError("GTFS feed exceeds 10,000 entities")
    sent = datetime.fromtimestamp(feed.header.timestamp, UTC)
    messages: list[NormalizedMessage] = []
    inspected = 0
    for entity in feed.entity:
        inspected += 1
        if not entity.HasField("alert") or entity.is_deleted:
            continue
        data = MessageToDict(entity.alert, preserving_proto_field_name=True)
        alert = _Alert.model_validate(data)
        period = alert.active_period[0] if len(alert.active_period) == 1 else {}
        messages.append(
            NormalizedMessage(
                message_id=entity.id,
                source="GTFS",
                message_type="Service alert",
                sent_at=sent,
                effective_at=_time(period.get("start")),
                expires_at=_time(period.get("end")),
                event_type=alert.effect,
                headline=alert.header_text.english(),
                description=alert.description_text.english(),
                severity=alert.severity_level,
                raw_path=raw_path,
                source_url=endpoint,
                structured_fields={
                    "informed_entity": alert.informed_entity,
                    "active_period": alert.active_period,
                    "cause": alert.cause,
                    "effect": alert.effect,
                    "timestamp_kind": "feed timestamp (not alert publication time)",
                },
            )
        )
        if len(messages) >= limit:
            break
    return messages, inspected
