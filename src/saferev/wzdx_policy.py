"""Version-specific WZDx 4.0 raw-envelope recovery and event-clock diagnostics.

No 4.2 fields/defaults are imposed on 4.0. Complete geometry, lane/source objects,
relationships and distinct clocks stay retained. Absence/end dates never imply clear.
"""

import hashlib
import json
import math
import re
from collections import Counter, defaultdict
from collections.abc import Sequence
from datetime import UTC, datetime
from typing import Annotated, Literal

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, StrictBytes

from saferev.cap_carrier import _invalid_constant, _unique_object
from saferev.cap_policy import Digest, Text


class Model(BaseModel):
    model_config = ConfigDict(extra="forbid")


class WzdxContext(Model):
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


class WzdxSource(Model):
    data: Annotated[StrictBytes, Field(max_length=20_000_000)]
    context: WzdxContext


class WzdxFeature(Model):
    path: str
    event_id: str | None
    data_source_id: str | None = None
    source_organization: str | None = None
    raw_feature: object
    content_sha256: str
    semantic_content_sha256: str
    event_update: AwareDatetime | None = None
    event_creation: AwareDatetime | None = None
    event_start: AwareDatetime | None = None
    event_end: AwareDatetime | None = None
    source_update: AwareDatetime | None = None
    issues: list[str] = Field(default_factory=list)
    scope: dict[str, object] = Field(default_factory=dict)
    lane_coverage: Literal["NOT_INDEPENDENTLY_VERIFIED"] = "NOT_INDEPENDENTLY_VERIFIED"
    lifecycle: Literal["NOT_ASSESSED"] = "NOT_ASSESSED"


class WzdxSnapshot(Model):
    context: WzdxContext
    observed_sha256: str
    raw_envelope: dict[str, object] | None = None
    declared_version: str | None = None
    feed_generated: AwareDatetime | None = None
    features: list[WzdxFeature] = Field(default_factory=list)
    issues: list[str] = Field(default_factory=list)
    context_gaps: list[str] = Field(default_factory=list)


class WzdxCandidate(Model):
    namespace: str
    event_id: str
    parent_snapshot: str
    child_snapshot: str
    parent_feature: str
    child_feature: str
    disposition: Literal[
        "CHANGED_OBSERVATION",
        "REPEAT",
        "CLOCK_ONLY_OBSERVATION",
        "CLOCK_CONTENT_CONFLICT",
        "REGRESSED_CLOCK",
        "SCOPE_DRIFT",
    ]
    source_order_eligible: bool = False
    issues: list[str] = Field(default_factory=list)
    authenticated_lineage: Literal[False] = False
    semantic_status: Literal["NOT_ASSESSED"] = "NOT_ASSESSED"


class WzdxInspection(Model):
    snapshots: list[WzdxSnapshot]
    candidates: list[WzdxCandidate]
    benchmark_eligibility: Literal["NOT_ASSESSED"] = "NOT_ASSESSED"


def _hash(value: object) -> str:
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()
    ).hexdigest()


def _utc_time(
    value: object, label: str, issues: list[str], *, required: bool = False
) -> datetime | None:
    if value is None and not required:
        return None
    try:
        if (
            not isinstance(value, str)
            or re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?(?:Z|[+-]00:00)", value)
            is None
        ):
            raise ValueError("Expected explicit RFC3339 UTC")
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        offset = parsed.utcoffset()
        if offset is None or offset.total_seconds() != 0:
            raise ValueError("Clock is not UTC")
        return parsed.astimezone(UTC)
    except ValueError:
        issues.append(f"{label}/INVALID_OR_MISSING_UTC_CLOCK")
        return None


def _geometry(value: object, issues: list[str]) -> None:
    if not isinstance(value, dict) or value.get("type") not in ("LineString", "MultiPoint"):
        issues.append("GEOMETRY_TYPE_UNSUPPORTED_4_0")
        return
    coordinates = value.get("coordinates")
    if not isinstance(coordinates, list) or not 2 <= len(coordinates) <= 100_000:
        issues.append("GEOMETRY_COORDINATE_BOUND")
        return
    for point in coordinates:
        if (
            not isinstance(point, list)
            or len(point) not in (2, 3)
            or any(type(v) not in (int, float) or not math.isfinite(v) for v in point)
            or not -180 <= point[0] <= 180
            or not -90 <= point[1] <= 90
        ):
            issues.append("INVALID_WGS84_LONGITUDE_LATITUDE")
            return


def _feature(value: object, index: int, sources: dict[str, dict[str, object]]) -> WzdxFeature:
    issues: list[str] = []
    result = WzdxFeature(
        path=f"/features/{index}",
        event_id=None,
        raw_feature=value,
        content_sha256=_hash(value),
        semantic_content_sha256=_hash(value),
    )
    if not isinstance(value, dict):
        result.issues.append("FEATURE_NOT_OBJECT")
        return result
    event_id = value.get("id")
    if not isinstance(event_id, str) or not event_id.strip():
        issues.append("EVENT_ID_MISSING_OR_NOT_STRING")
    else:
        result.event_id = event_id
    if value.get("type") != "Feature":
        issues.append("FEATURE_TYPE_INVALID")
    properties = value.get("properties")
    geometry = value.get("geometry")
    _geometry(geometry, issues)
    if not isinstance(properties, dict) or not isinstance(properties.get("core_details"), dict):
        result.issues = [*issues, "CORE_DETAILS_MISSING"]
        return result
    core = properties["core_details"]
    if core.get("event_type") != "work-zone":
        issues.append("EVENT_TYPE_UNSUPPORTED_4_0")
    source_id = core.get("data_source_id")
    if not isinstance(source_id, str) or source_id not in sources:
        issues.append("SOURCE_ID_NOT_IN_SAME_ENVELOPE")
    else:
        result.data_source_id = source_id
        source = sources[source_id]
        organization = source.get("organization_name")
        if not isinstance(organization, str) or not organization:
            issues.append("SOURCE_ORGANIZATION_UNKNOWN")
        else:
            result.source_organization = organization
        result.source_update = _utc_time(source.get("update_date"), "source/update_date", issues)
    road_names = core.get("road_names")
    if (
        not isinstance(road_names, list)
        or not road_names
        or any(not isinstance(n, str) or not n.strip() for n in road_names)
    ):
        issues.append("ROAD_NAMES_INVALID")
    if core.get("direction") not in {
        "northbound",
        "southbound",
        "eastbound",
        "westbound",
    }:
        issues.append("DIRECTION_UNSUPPORTED")
    result.scope = {
        "road_names": road_names,
        "direction": core.get("direction"),
        "geometry": geometry,
        "lanes": properties.get("lanes"),
        "vehicle_impact": properties.get("vehicle_impact"),
    }
    result.event_update = _utc_time(
        core.get("update_date"), "event/update_date", issues, required=True
    )
    result.event_creation = _utc_time(core.get("creation_date"), "event/creation_date", issues)
    result.event_start = _utc_time(
        properties.get("start_date"), "event/start_date", issues, required=True
    )
    result.event_end = _utc_time(
        properties.get("end_date"), "event/end_date", issues, required=True
    )
    if (
        result.event_start is not None
        and result.event_end is not None
        and result.event_end < result.event_start
    ):
        issues.append("EVENT_INTERVAL_REVERSED")
    if (
        result.event_creation is not None
        and result.event_update is not None
        and result.event_creation > result.event_update
    ):
        issues.append("EVENT_CREATION_AFTER_UPDATE")
    for field in ("start_date_accuracy", "end_date_accuracy"):
        if properties.get(field) not in ("estimated", "verified"):
            issues.append(f"{field}/ACCURACY_ENUM_INVALID")
    for field in ("beginning_accuracy", "ending_accuracy", "location_method", "vehicle_impact"):
        if not isinstance(properties.get(field), str) or not properties[field]:
            issues.append(f"{field}/REQUIRED_4_0_FIELD_MISSING")
    for field in ("beginning_accuracy", "ending_accuracy"):
        if properties.get(field) not in ("estimated", "verified"):
            issues.append(f"{field}/SPATIAL_ACCURACY_ENUM_INVALID")
    if properties.get("location_method") not in (
        "channel-device-method",
        "sign-method",
        "junction-method",
        "other",
        "unknown",
    ):
        issues.append("LOCATION_METHOD_ENUM_INVALID")
    if properties.get("vehicle_impact") not in {
        "all-lanes-closed",
        "some-lanes-closed",
        "all-lanes-open",
        "alternating-one-way",
        "some-lanes-closed-merge-left",
        "some-lanes-closed-merge-right",
        "all-lanes-open-shift-left",
        "all-lanes-open-shift-right",
        "some-lanes-closed-split",
        "flagging",
        "temporary-traffic-signal",
        "unknown",
    }:
        issues.append("VEHICLE_IMPACT_ENUM_INVALID")
    lanes = properties.get("lanes")
    if lanes is not None:
        if not isinstance(lanes, list) or len(lanes) > 1000:
            issues.append("LANE_ARRAY_INVALID_OR_OVERSIZE")
        else:
            orders: list[int] = []
            for lane in lanes:
                if (
                    not isinstance(lane, dict)
                    or type(lane.get("order")) is not int
                    or lane["order"] < 1
                    or any(
                        not isinstance(lane.get(f), str) or not lane[f] for f in ("type", "status")
                    )
                ):
                    issues.append("LANE_REQUIRED_FIELDS_INVALID")
                else:
                    orders.append(lane["order"])
                    if lane["status"] not in (
                        "open",
                        "closed",
                        "shift-left",
                        "shift-right",
                        "merge-left",
                        "merge-right",
                        "alternating-flow",
                    ):
                        issues.append("LANE_STATUS_ENUM_INVALID")
                    if lane["type"] not in (
                        "general",
                        "exit-lane",
                        "exit-ramp",
                        "entrance-lane",
                        "entrance-ramp",
                        "sidewalk",
                        "bike-lane",
                        "shoulder",
                        "parking",
                        "median",
                        "center-left-turn-lane",
                    ):
                        issues.append("LANE_TYPE_ENUM_INVALID")
            if sorted(orders) != list(range(1, len(lanes) + 1)):
                issues.append("LANE_ORDER_NOT_CONTIGUOUS_UNIQUE")
    # Compare source content without treating the observation clock as new meaning.
    content = dict(value)
    content["properties"] = dict(properties)
    content["properties"]["core_details"] = {k: v for k, v in core.items() if k != "update_date"}
    result.semantic_content_sha256 = _hash(content)
    result.issues = issues
    return result


def decode_wzdx(source: WzdxSource) -> WzdxSnapshot:
    checked = WzdxSource.model_validate(source.model_dump())
    context = checked.context
    digest = hashlib.sha256(checked.data).hexdigest()
    result = WzdxSnapshot(context=context, observed_sha256=digest)
    if digest != context.raw_sha256:
        result.issues.append("RAW_HASH_MISMATCH")
        return result
    if not context.receipt_bound or context.capture_id is None or context.retrieved_at is None:
        result.context_gaps.append("CAPTURE_RECEIPT_UNBOUND")
    if (
        context.truncated is not False
        or context.response_status is None
        or not 200 <= context.response_status < 300
    ):
        result.context_gaps.append("CAPTURE_COMPLETENESS_UNVERIFIED")
    try:
        value = json.loads(
            checked.data.decode("utf-8"),
            object_pairs_hook=_unique_object,
            parse_constant=_invalid_constant,
        )
        if not isinstance(value, dict):
            raise ValueError("WZDx root must be an object")
        result.raw_envelope = value
        header = value.get("road_event_feed_info")
        features = value.get("features")
        if (
            value.get("type") != "FeatureCollection"
            or not isinstance(header, dict)
            or not isinstance(features, list)
        ):
            raise ValueError("WZDx envelope/header/features invalid")
        version = header.get("version")
        result.declared_version = version if isinstance(version, str) else None
        if version != "4.0":
            result.issues.append("UNSUPPORTED_WZDX_VERSION")
            return result
        if header.get("publisher") != context.publisher:
            result.context_gaps.append("PUBLISHER_BINDING_MISMATCH")
        result.feed_generated = _utc_time(
            header.get("update_date"), "feed/update_date", result.issues, required=True
        )
        if (
            result.feed_generated is not None
            and context.retrieved_at is not None
            and result.feed_generated > context.retrieved_at
        ):
            result.issues.append("FEED_CLOCK_AFTER_RETRIEVAL")
        declared_sources = header.get("data_sources")
        if not isinstance(declared_sources, list) or not 1 <= len(declared_sources) <= 1000:
            raise ValueError("Source list invalid or oversize")
        sources: dict[str, dict[str, object]] = {}
        for item in declared_sources:
            if (
                not isinstance(item, dict)
                or not isinstance(item.get("data_source_id"), str)
                or not item["data_source_id"]
            ):
                raise ValueError("Data source identity invalid")
            source_id = item["data_source_id"]
            if source_id in sources:
                raise ValueError("Duplicate source identities")
            sources[source_id] = item
        if len(features) > 10_000:
            raise ValueError("Feature count bound exceeded")
        for index, feature_value in enumerate(features):
            try:
                result.features.append(_feature(feature_value, index, sources))
            except (ValueError, TypeError, OverflowError) as error:
                result.features.append(
                    WzdxFeature(
                        path=f"/features/{index}",
                        event_id=None,
                        raw_feature=feature_value,
                        content_sha256=_hash(feature_value),
                        semantic_content_sha256=_hash(feature_value),
                        issues=[f"INVALID_FEATURE: {type(error).__name__}: {error}"],
                    )
                )
        if any(
            count > 1
            for count in Counter(
                f.event_id for f in result.features if f.event_id is not None
            ).values()
        ):
            result.issues.append("DUPLICATE_EVENT_IDS")
        for feature in result.features:
            if (
                feature.event_update is not None
                and result.feed_generated is not None
                and feature.event_update > result.feed_generated
            ):
                feature.issues.append("EVENT_UPDATE_AFTER_FEED_GENERATION")
    except (ValueError, RecursionError, OverflowError) as error:
        result.issues.append(f"INVALID_WZDX: {type(error).__name__}: {error}")
    return result


def inspect_wzdx(sources: Sequence[WzdxSource]) -> WzdxInspection:
    if len(sources) > 500 or sum(len(s.data) for s in sources) > 50_000_000:
        raise ValueError("WZDx inspection input bound exceeded")
    snapshots = [decode_wzdx(s) for s in sources]
    clock_contents: dict[tuple[str, datetime], set[str]] = defaultdict(set)

    def feature_key(snapshot: WzdxSnapshot, feature: WzdxFeature) -> str:
        context = snapshot.context
        prefix = json.dumps(
            [context.publisher, context.stream_id, context.endpoint, snapshot.declared_version],
            separators=(",", ":"),
        )
        return (
            prefix
            + "|"
            + json.dumps(
                [feature.source_organization, feature.data_source_id, feature.event_id],
                separators=(",", ":"),
            )
        )

    for snapshot in snapshots:
        for feature in snapshot.features:
            if feature.event_update is not None and feature.event_id is not None:
                clock_contents[(feature_key(snapshot, feature), feature.event_update)].add(
                    feature.semantic_content_sha256
                )
    for snapshot in snapshots:
        for feature in snapshot.features:
            if (
                feature.event_update is not None
                and len(clock_contents[(feature_key(snapshot, feature), feature.event_update)]) > 1
            ):
                feature.issues.append("TIED_EVENT_CLOCK_DIFFERENT_CONTENT")
    history: dict[str, tuple[WzdxSnapshot, WzdxFeature]] = {}
    conflicted: dict[tuple[str, datetime], tuple[WzdxSnapshot, WzdxFeature]] = {}
    observation_gaps: set[str] = set()
    candidates: list[WzdxCandidate] = []
    for snapshot in snapshots:
        context = snapshot.context
        prefix = json.dumps(
            [context.publisher, context.stream_id, context.endpoint, snapshot.declared_version],
            separators=(",", ":"),
        )
        if snapshot.issues or snapshot.context_gaps:
            history = {k: v for k, v in history.items() if not k.startswith(prefix + "|")}
            continue
        present = {feature_key(snapshot, feature) for feature in snapshot.features}
        observation_gaps.update(
            k for k in history if k.startswith(prefix + "|") and k not in present
        )
        for feature in snapshot.features:
            key = feature_key(snapshot, feature)
            if (
                "TIED_EVENT_CLOCK_DIFFERENT_CONTENT" in feature.issues
                and feature.event_update is not None
            ):
                pair = (key, feature.event_update)
                prior_conflict = conflicted.get(pair)
                if prior_conflict is not None and feature.event_id is not None:
                    old_snapshot, old_feature = prior_conflict
                    candidates.append(
                        WzdxCandidate(
                            namespace=key,
                            event_id=feature.event_id,
                            parent_snapshot=old_snapshot.observed_sha256,
                            child_snapshot=snapshot.observed_sha256,
                            parent_feature=old_feature.content_sha256,
                            child_feature=feature.content_sha256,
                            disposition="CLOCK_CONTENT_CONFLICT",
                            issues=["TIED_EVENT_CLOCK_DIFFERENT_CONTENT"],
                        )
                    )
                conflicted[pair] = (snapshot, feature)
            if feature.issues or feature.event_id is None or feature.event_update is None:
                history.pop(key, None)
                continue
            prior = history.get(key)
            if prior is not None:
                parent, old = prior
                same = feature.semantic_content_sha256 == old.semantic_content_sha256
                disposition: Literal[
                    "CHANGED_OBSERVATION",
                    "REPEAT",
                    "CLOCK_ONLY_OBSERVATION",
                    "CLOCK_CONTENT_CONFLICT",
                    "REGRESSED_CLOCK",
                    "SCOPE_DRIFT",
                ]
                if old.event_update is None or feature.event_update < old.event_update:
                    disposition = "REGRESSED_CLOCK"
                elif feature.event_update == old.event_update:
                    disposition = "REPEAT" if same else "CLOCK_CONTENT_CONFLICT"
                elif same:
                    disposition = "CLOCK_ONLY_OBSERVATION"
                elif feature.scope.get("direction") != old.scope.get(
                    "direction"
                ) or feature.scope.get("road_names") != old.scope.get("road_names"):
                    disposition = "SCOPE_DRIFT"
                else:
                    disposition = "CHANGED_OBSERVATION"
                candidates.append(
                    WzdxCandidate(
                        namespace=key,
                        event_id=feature.event_id,
                        parent_snapshot=parent.observed_sha256,
                        child_snapshot=snapshot.observed_sha256,
                        parent_feature=old.content_sha256,
                        child_feature=feature.content_sha256,
                        disposition=disposition,
                        source_order_eligible=disposition == "CHANGED_OBSERVATION",
                        issues=["OBSERVATION_GAP_PRESENT_NO_REMOVAL_INFERENCE"]
                        if key in observation_gaps
                        else [],
                    )
                )
                if disposition in ("CLOCK_CONTENT_CONFLICT", "SCOPE_DRIFT"):
                    history.pop(key, None)
                    continue
                if disposition in ("REPEAT", "CLOCK_ONLY_OBSERVATION", "REGRESSED_CLOCK"):
                    continue
            history[key] = (snapshot, feature)
    return WzdxInspection(snapshots=snapshots, candidates=candidates)
