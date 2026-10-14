"""Source-aware GTFS service-alert snapshots and conservative adjacent candidates.

Raw bytes, all selectors/periods/translations and rejected observations survive.
No inferred continuity authenticates lineage or restores service after disappearance.
"""

import hashlib
import json
from collections import Counter, defaultdict
from collections.abc import Sequence
from datetime import UTC, datetime
from typing import Annotated, Literal

from google.protobuf.json_format import MessageToDict
from google.protobuf.message import DecodeError, Message
from google.transit import gtfs_realtime_pb2 as gtfs
from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, StrictBytes

from saferev.cap_policy import Digest, Text


class Model(BaseModel):
    model_config = ConfigDict(extra="forbid")


class StaticScope(Model):
    dataset_id: Text
    feed_version: Text
    zip_sha256: Digest
    context_receipt_sha256: Digest
    realtime_endpoint: Text
    valid_from: AwareDatetime
    valid_until: AwareDatetime
    proof: Literal["PUBLISHER_DECLARED_LINKAGE", "REALTIME_VERSION_MATCH"]


class GtfsContext(Model):
    publisher: Text
    stream_id: Text
    endpoint: Text
    raw_path: Text
    raw_sha256: Digest
    capture_id: Text | None = None
    retrieved_at: AwareDatetime | None = None
    receipt_bound: bool = Field(default=False, strict=True)
    truncated: bool | None = Field(default=None, strict=True)
    response_status: int | None = Field(default=None, strict=True, ge=100, le=599)
    static: StaticScope | None = None


class GtfsSource(Model):
    data: Annotated[StrictBytes, Field(max_length=20_000_000)]
    context: GtfsContext


class GtfsEntity(Model):
    path: str
    entity_id: str
    retained_fields: dict[str, object]
    content_sha256: str
    alert: dict[str, object] | None
    issues: list[str] = Field(default_factory=list)
    ignored_display_period_issues: list[str] = Field(default_factory=list)
    period_basis: Literal["DISPLAY_ONLY", "COMMUNICATION_IMPACT", "WHILE_PRESENT", "NOT_ALERT"]
    selector_semantics: Literal["OR_OF_COMPLETE_CONJUNCTIONS"] = "OR_OF_COMPLETE_CONJUNCTIONS"
    service_restored: Literal["NOT_ASSESSED"] = "NOT_ASSESSED"


class GtfsSnapshot(Model):
    context: GtfsContext
    observed_sha256: str
    source_timestamp: AwareDatetime | None = None
    retained_header: dict[str, object] = Field(default_factory=dict)
    entities: list[GtfsEntity] = Field(default_factory=list)
    issues: list[str] = Field(default_factory=list)
    context_gaps: list[str] = Field(default_factory=list)
    complete_bound_feed: bool = False
    known_period_fields: list[str] = Field(default_factory=list)


class GtfsCandidate(Model):
    namespace: str
    entity_id: str
    parent_snapshot: str
    child_snapshot: str
    parent_content: str | None = None
    child_content: str | None = None
    kind: Literal[
        "CHANGED_OBSERVATION",
        "REPEAT",
        "ABSENT_FROM_BOUND_FEED",
        "CLOCK_CONFLICT",
        "STALE_OBSERVATION",
    ]
    source_order_eligible: bool = False
    issues: list[str] = Field(default_factory=list)
    semantic_status: Literal["NOT_ASSESSED"] = "NOT_ASSESSED"
    removal_reason: Literal["UNKNOWN"] = "UNKNOWN"
    authenticated_lineage: Literal[False] = False


class GtfsInspection(Model):
    snapshots: list[GtfsSnapshot]
    candidates: list[GtfsCandidate]
    benchmark_eligibility: Literal["NOT_ASSESSED"] = "NOT_ASSESSED"


def _json_hash(value: object) -> str:
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def _unknown_fields(message: Message) -> bool:
    copied = type(message)()
    copied.CopyFrom(message)
    before = copied.SerializeToString(deterministic=True)
    copied.DiscardUnknownFields()
    return bool(before != copied.SerializeToString(deterministic=True))


def _periods(
    alert: gtfs.Alert, name: str, issues: list[str]
) -> list[tuple[int | None, int | None]]:
    periods: list[tuple[int | None, int | None]] = []
    if name not in alert.DESCRIPTOR.fields_by_name:
        issues.append(f"UNSUPPORTED_BINDING_FIELD_{name}")
        return periods
    for index, period in enumerate(getattr(alert, name)):
        start = int(period.start) if period.HasField("start") else None
        end = int(period.end) if period.HasField("end") else None
        periods.append((start, end))
        if (start is None and end is None) or (
            start is not None and end is not None and end <= start
        ):
            issues.append(f"{name}[{index}]/INVALID_INTERVAL")
        for endpoint in (start, end):
            if endpoint is not None:
                try:
                    datetime.fromtimestamp(endpoint, UTC)
                except (OverflowError, OSError, ValueError):
                    issues.append(f"{name}[{index}]/UNREPRESENTABLE_CLOCK")
    return periods


def _entity(entity: gtfs.FeedEntity, index: int) -> GtfsEntity:
    if entity.HasField("alert") and (
        len(entity.alert.informed_entity) > 1000
        or any(
            len(getattr(entity.alert, name)) > 1000
            for name in ("active_period", "communication_period", "impact_period")
        )
        or any(
            len(getattr(entity.alert, name).translation) > 50
            or any(len(t.text) > 100_000 for t in getattr(entity.alert, name).translation)
            for name in (
                "header_text",
                "description_text",
                "url",
                "tts_header_text",
                "tts_description_text",
            )
        )
    ):
        return GtfsEntity(
            path=f"entity[{index}]",
            entity_id=entity.id,
            retained_fields={"id": entity.id, "raw_retention": "BOUND_SNAPSHOT"},
            content_sha256=hashlib.sha256(entity.SerializeToString(deterministic=True)).hexdigest(),
            alert=None,
            issues=["ENTITY_RESOURCE_BOUND_EXCEEDED"],
            period_basis="NOT_ALERT",
        )
    retained = MessageToDict(entity, preserving_proto_field_name=True)
    issues: list[str] = []
    ignored: list[str] = []
    if not entity.id:
        issues.append("EMPTY_ENTITY_ID")
    if entity.HasField("is_deleted"):
        issues.append("DELETION_FLAG_IN_FULL_DATASET")
    fields = [
        f.name
        for f in entity.DESCRIPTOR.fields
        if f.message_type is not None and entity.HasField(f.name)
    ]
    if len(fields) != 1:
        issues.append("ENTITY_PAYLOAD_CARDINALITY")
    alert: dict[str, object] | None = None
    basis: Literal["DISPLAY_ONLY", "COMMUNICATION_IMPACT", "WHILE_PRESENT", "NOT_ALERT"] = (
        "NOT_ALERT"
    )
    if entity.HasField("alert"):
        alert = MessageToDict(entity.alert, preserving_proto_field_name=True)
        periods = {
            n: _periods(entity.alert, n, issues) for n in ("communication_period", "impact_period")
        }
        newer = bool(periods["communication_period"] or periods["impact_period"])
        periods["active_period"] = _periods(
            entity.alert, "active_period", ignored if newer else issues
        )
        basis = (
            "COMMUNICATION_IMPACT"
            if periods["communication_period"] or periods["impact_period"]
            else ("DISPLAY_ONLY" if periods["active_period"] else "WHILE_PRESENT")
        )
        for start, end in periods["impact_period"]:
            if periods["communication_period"] and not any(
                (cs is None or (start is not None and start >= cs))
                and (ce is None or (end is not None and end <= ce))
                for cs, ce in periods["communication_period"]
            ):
                issues.append("IMPACT_OUTSIDE_COMMUNICATION_PERIOD")
        if not entity.alert.informed_entity:
            issues.append("NO_INFORMED_SELECTORS")
        for index_selector, selector in enumerate(entity.alert.informed_entity):
            if not selector.ListFields():
                issues.append(f"selector[{index_selector}]/EMPTY_SELECTOR")
            for name in ("agency_id", "route_id", "stop_id"):
                if selector.HasField(name) and not getattr(selector, name):
                    issues.append(f"selector[{index_selector}]/EMPTY_{name.upper()}")
            if selector.HasField("direction_id") and (
                selector.direction_id not in (0, 1) or not selector.HasField("route_id")
            ):
                issues.append(f"selector[{index_selector}]/DIRECTION_CONTEXT_INVALID")
            if selector.HasField("trip"):
                trip = selector.trip
                if not trip.trip_id and not (
                    trip.route_id and trip.HasField("start_date") and trip.HasField("start_time")
                ):
                    issues.append(f"selector[{index_selector}]/TRIP_CONTEXT_INCOMPLETE")
        for field in (
            "header_text",
            "description_text",
            "url",
            "tts_header_text",
            "tts_description_text",
        ):
            translated = getattr(entity.alert, field)
            if field in ("header_text", "description_text") and not translated.translation:
                issues.append(f"{field}/REQUIRED_TRANSLATION_MISSING")
            languages = [
                t.language if t.HasField("language") else "" for t in translated.translation
            ]
            if any(count > 1 for count in Counter(languages).values()):
                issues.append(f"{field}/DUPLICATE_TRANSLATION_LANGUAGE")
    if _unknown_fields(entity):
        issues.append("UNSUPPORTED_PROTOBUF_FIELDS_RETAINED_IN_RAW")
    # Canonicalize only unordered alternatives/periods for repeat detection. Raw
    # retained fields remain in publisher order; no selector cross-product is made.
    comparison = dict(alert) if alert is not None else dict(retained)
    for field in ("informed_entity", "active_period", "communication_period", "impact_period"):
        values = comparison.get(field)
        if isinstance(values, list):
            comparison[field] = sorted(values, key=lambda v: json.dumps(v, sort_keys=True))
    return GtfsEntity(
        path=f"entity[{index}]",
        entity_id=entity.id,
        retained_fields=retained,
        content_sha256=_json_hash(comparison),
        alert=alert,
        issues=issues,
        ignored_display_period_issues=ignored,
        period_basis=basis,
    )


def decode_gtfs(source: GtfsSource) -> GtfsSnapshot:
    checked = GtfsSource.model_validate(source.model_dump())
    context = checked.context
    digest = hashlib.sha256(checked.data).hexdigest()
    result = GtfsSnapshot(
        context=context,
        observed_sha256=digest,
        known_period_fields=[
            n
            for n in ("active_period", "communication_period", "impact_period")
            if n in gtfs.Alert.DESCRIPTOR.fields_by_name
        ],
    )
    if digest != context.raw_sha256:
        result.issues.append("RAW_HASH_MISMATCH")
        return result
    if not context.receipt_bound or not context.capture_id or context.retrieved_at is None:
        result.context_gaps.append("CAPTURE_RECEIPT_UNBOUND")
    if (
        context.truncated is not False
        or context.response_status is None
        or not 200 <= context.response_status < 300
    ):
        result.context_gaps.append("CAPTURE_COMPLETENESS_UNVERIFIED")
    if context.static is None:
        result.context_gaps.append("STATIC_CONTEXT_UNKNOWN")
    elif (
        context.static.realtime_endpoint != context.endpoint
        or context.retrieved_at is None
        or not context.static.valid_from <= context.retrieved_at < context.static.valid_until
    ):
        result.context_gaps.append("STATIC_CONTEXT_ENDPOINT_OR_WINDOW_MISMATCH")
    feed = gtfs.FeedMessage()
    try:
        feed.ParseFromString(checked.data)
        if not feed.IsInitialized():
            result.issues.append("REQUIRED_PROTOBUF_FIELDS_MISSING")
            return result
        result.retained_header = MessageToDict(feed.header, preserving_proto_field_name=True)
        if feed.header.gtfs_realtime_version != "2.0":
            result.issues.append("UNSUPPORTED_SPEC_VERSION")
        if feed.header.incrementality != gtfs.FeedHeader.FULL_DATASET:
            result.issues.append("DIFFERENTIAL_UNSUPPORTED")
        if not feed.header.HasField("timestamp"):
            result.issues.append("SOURCE_TIMESTAMP_MISSING")
        else:
            result.source_timestamp = datetime.fromtimestamp(feed.header.timestamp, UTC)
            if context.retrieved_at is not None and result.source_timestamp > context.retrieved_at:
                result.issues.append("SOURCE_CLOCK_AFTER_RETRIEVAL")
        if (
            context.static is not None
            and feed.header.HasField("feed_version")
            and feed.header.feed_version != context.static.feed_version
        ):
            result.context_gaps.append("STATIC_VERSION_MISMATCH")
        if (
            context.static is not None
            and context.static.proof == "REALTIME_VERSION_MATCH"
            and not feed.header.HasField("feed_version")
        ):
            result.context_gaps.append("REALTIME_VERSION_PROOF_UNSATISFIED")
        if _unknown_fields(feed):
            result.issues.append("UNSUPPORTED_PROTOBUF_FIELDS_RETAINED_IN_RAW")
        if len(feed.entity) > 10_000:
            result.issues.append("ENTITY_COUNT_BOUND_EXCEEDED")
            return result
        result.entities = [_entity(e, index) for index, e in enumerate(feed.entity)]
        if any(count > 1 for count in Counter(e.entity_id for e in result.entities).values()):
            result.issues.append("DUPLICATE_ENTITY_IDS")
        result.complete_bound_feed = (
            not result.issues
            and not result.context_gaps
            and not any(e.issues for e in result.entities)
        )
    except (DecodeError, ValueError, OverflowError, OSError) as error:
        result.issues.append(f"INVALID_PROTOBUF_OR_CLOCK: {error}")
    return result


def _namespace(context: GtfsContext) -> str:
    static = context.static
    return json.dumps(
        [
            context.publisher,
            context.stream_id,
            context.endpoint,
            None if static is None else [static.dataset_id, static.feed_version, static.zip_sha256],
        ],
        separators=(",", ":"),
    )


def inspect_gtfs(sources: Sequence[GtfsSource]) -> GtfsInspection:
    if len(sources) > 500 or sum(len(s.data) for s in sources) > 50_000_000:
        raise ValueError("GTFS inspection input bound exceeded")
    snapshots = [decode_gtfs(s) for s in sources]
    groups: dict[str, list[GtfsSnapshot]] = defaultdict(list)
    for snapshot in snapshots:
        groups[_namespace(snapshot.context)].append(snapshot)
    candidates: list[GtfsCandidate] = []
    for namespace, observations in groups.items():
        previous: GtfsSnapshot | None = None
        last_changed: dict[str, tuple[GtfsSnapshot, GtfsEntity]] = {}
        tied: dict[datetime, set[str]] = defaultdict(set)
        for snapshot in observations:
            if snapshot.source_timestamp is not None:
                tied[snapshot.source_timestamp].add(
                    _json_hash(sorted((e.entity_id, e.content_sha256) for e in snapshot.entities))
                )
        for snapshot in observations:  # receipt order, never hash-sort ties into precedence
            current = {e.entity_id: e for e in snapshot.entities if e.alert is not None}
            conflicts = (
                snapshot.source_timestamp is not None and len(tied[snapshot.source_timestamp]) > 1
            )
            if snapshot.complete_bound_feed and not conflicts:
                if (
                    previous is not None
                    and previous.source_timestamp is not None
                    and snapshot.source_timestamp is not None
                    and snapshot.source_timestamp < previous.source_timestamp
                ):
                    candidates.append(
                        GtfsCandidate(
                            namespace=namespace,
                            entity_id="*",
                            parent_snapshot=previous.observed_sha256,
                            child_snapshot=snapshot.observed_sha256,
                            kind="STALE_OBSERVATION",
                            issues=["SOURCE_CLOCK_REGRESSION"],
                        )
                    )
                    continue
                for entity_id, entity in current.items():
                    prior = last_changed.get(entity_id)
                    if prior is not None:
                        parent, old = prior
                        repeat = old.content_sha256 == entity.content_sha256
                        candidates.append(
                            GtfsCandidate(
                                namespace=namespace,
                                entity_id=entity_id,
                                parent_snapshot=parent.observed_sha256,
                                child_snapshot=snapshot.observed_sha256,
                                parent_content=old.content_sha256,
                                child_content=entity.content_sha256,
                                kind="REPEAT" if repeat else "CHANGED_OBSERVATION",
                                source_order_eligible=not repeat
                                and parent.source_timestamp is not None
                                and snapshot.source_timestamp is not None
                                and parent.source_timestamp < snapshot.source_timestamp,
                            )
                        )
                        if repeat:
                            continue
                    last_changed[entity_id] = (snapshot, entity)
                if previous is not None:
                    for entity_id in {
                        e.entity_id for e in previous.entities if e.alert is not None
                    } - current.keys():
                        candidates.append(
                            GtfsCandidate(
                                namespace=namespace,
                                entity_id=entity_id,
                                parent_snapshot=previous.observed_sha256,
                                child_snapshot=snapshot.observed_sha256,
                                kind="ABSENT_FROM_BOUND_FEED",
                                issues=["FEED_PRESENCE_ONLY_NOT_SERVICE_RESTORATION"],
                            )
                        )
                        last_changed.pop(entity_id, None)
                previous = snapshot
            else:
                if conflicts:
                    candidates.append(
                        GtfsCandidate(
                            namespace=namespace,
                            entity_id="*",
                            parent_snapshot=snapshot.observed_sha256,
                            child_snapshot=snapshot.observed_sha256,
                            kind="CLOCK_CONFLICT",
                            issues=["TIED_SOURCE_CLOCK_CONFLICT"],
                        )
                    )
                # Never bridge failed/ambiguous/gapped snapshots into a clean pair.
                previous = None
                last_changed.clear()
    return GtfsInspection(snapshots=snapshots, candidates=candidates)
