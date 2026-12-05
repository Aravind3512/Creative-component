"""Read-only mechanical audit of exposed local captures; stdout JSON only.

Run from the repository root. No network, saved report overwrite or quota eligibility
is supplied. Local filename families and adjacent observations are candidate cues.
"""

import hashlib
import json
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

from google.protobuf.message import DecodeError
from google.transit import gtfs_realtime_pb2
from pydantic import BaseModel, ConfigDict, JsonValue, TypeAdapter

from saferev.corpus_audit import audit_saved_cap
from saferev.source_manifest import build_source_manifest

JSON_OBJECT = TypeAdapter(dict[str, JsonValue])


class Snapshot(BaseModel):
    model_config = ConfigDict(extra="forbid")
    path: str
    family: str
    clock: int
    content: dict[str, str]
    event_clocks: dict[str, str] = {}
    metadata: dict[str, JsonValue] = {}


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def object_field(value: JsonValue) -> dict[str, JsonValue]:
    if not isinstance(value, dict):
        raise ValueError("Expected a JSON object")
    return value


def required_text(value: JsonValue) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Required text is absent")
    return value


def utc_second(value: JsonValue) -> int:
    instant = datetime.fromisoformat(required_text(value))
    if instant.tzinfo is None or instant.utcoffset() is None:
        raise ValueError("Source clock lacks an offset")
    return int(instant.timestamp())


def decode_snapshot(path: Path) -> Snapshot:
    data = path.read_bytes()
    if path.suffix == ".pb":
        feed = gtfs_realtime_pb2.FeedMessage()
        feed.ParseFromString(data)
        if not feed.IsInitialized() or not feed.header.HasField("timestamp"):
            raise ValueError("Uninitialized GTFS or missing source clock")
        content: dict[str, str] = {}
        for entity in feed.entity:
            if entity.HasField("alert"):
                if not entity.id or entity.id in content:
                    raise ValueError("Missing or duplicate alert entity ID")
                serialized = entity.SerializeToString(deterministic=True)
                if not isinstance(serialized, bytes):
                    raise TypeError("Protobuf serialization must yield bytes")
                content[entity.id] = sha(serialized)
        static = str(feed.header.feed_version) if feed.header.HasField("feed_version") else None
        return Snapshot(
            path=str(path), family="GTFS_RT", clock=int(feed.header.timestamp),
            content=content, metadata={
                "spec_version": str(feed.header.gtfs_realtime_version),
                "full_dataset_declared": feed.header.incrementality == 0,
                "static_feed_version": static,
                "entity_count": len(feed.entity),
                "communication_period_records": sum(
                    entity.HasField("alert") and bool(entity.alert.communication_period)
                    for entity in feed.entity
                ),
                "impact_period_records": sum(
                    entity.HasField("alert") and bool(entity.alert.impact_period)
                    for entity in feed.entity
                ),
                "publisher_stream": "UNVERIFIED: local filename family only",
            },
        )
    envelope = JSON_OBJECT.validate_json(data)
    header = object_field(envelope.get("road_event_feed_info"))
    features = envelope.get("features")
    if not isinstance(features, list):
        raise ValueError("WZDx features are absent")
    content = {}
    event_clocks: dict[str, str] = {}
    publisher = required_text(header.get("publisher"))
    for raw in features:
        feature = object_field(raw)
        properties = object_field(feature.get("properties"))
        core = object_field(properties.get("core_details"))
        identifier = feature.get("id")
        if isinstance(identifier, bool) or not isinstance(identifier, (str, int)):
            raise ValueError("Missing or invalid WZDx event ID")
        source_id = required_text(core.get("data_source_id"))
        key = json.dumps([publisher, source_id, str(identifier)], separators=(",", ":"))
        if key in content:
            raise ValueError("Duplicate WZDx scoped event ID")
        content[key] = sha(json.dumps(feature, sort_keys=True, separators=(",", ":"),
                                      ensure_ascii=False).encode())
        clock = core.get("update_date") or properties.get("update_date")
        if isinstance(clock, str):
            event_clocks[key] = clock
    return Snapshot(
        path=str(path), family="WZDX", clock=utc_second(header.get("update_date")),
        content=content, event_clocks=event_clocks,
        metadata={"publisher": publisher, "spec_version": header.get("version"),
                  "data_sources": header.get("data_sources"),
                  "stream_identity": "UNVERIFIED: endpoint/capture metadata absent"},
    )


def compare_snapshots(snapshots: list[Snapshot]) -> dict[str, object]:
    checked = [Snapshot.model_validate(item.model_dump()) for item in snapshots]
    ordered = sorted(checked, key=lambda item: (item.clock, item.path))
    rows: list[dict[str, object]] = []
    seen: dict[str, set[str]] = defaultdict(set)
    for snapshot in ordered:
        for key, content in snapshot.content.items():
            seen[key].add(content)
    total_changed = 0
    for before, after in zip(ordered, ordered[1:], strict=False):
        common = before.content.keys() & after.content.keys()
        changed = sorted(key for key in common if before.content[key] != after.content[key])
        total_changed += len(changed)
        tied_event = 0
        unknown_event = 0
        regressed_event = 0
        for key in changed:
            first, second = before.event_clocks.get(key), after.event_clocks.get(key)
            if before.family != "WZDX":
                continue
            if first is None or second is None:
                unknown_event += 1
            else:
                try:
                    old, new = utc_second(first), utc_second(second)
                except ValueError:
                    unknown_event += 1
                    continue
                tied_event += old == new
                regressed_event += old > new
        rows.append({
            "before": before.path, "after": after.path,
            "feed_clock_strictly_increases": before.clock < after.clock,
            "comparable_source_identity": "UNVERIFIED",
            "shared_records": len(common), "changed_records": len(changed),
            "unchanged_records": len(common) - len(changed),
            "absent_from_next_observation": len(before.content.keys() - after.content.keys()),
            "new_in_next_observation": len(after.content.keys() - before.content.keys()),
            "changed_with_tied_event_clock": tied_event,
            "changed_with_unknown_event_clock": unknown_event,
            "changed_with_regressed_event_clock": regressed_event,
            "quota_eligibility": "NOT_ASSESSED", "incident_resolution": "NOT_ASSESSED",
        })
    return {
        "snapshots": [{"path": s.path, "feed_clock": s.clock,
                       "record_count": len(s.content), "metadata": s.metadata} for s in ordered],
        "adjacent_observation_comparisons": rows,
        "mechanical_changed_record_observations": total_changed,
        "ids_with_at_least_three_distinct_contents": sum(len(v) >= 3 for v in seen.values()),
        "sequence_eligibility": "NOT_ASSESSED: distinct contents do not establish ordered lineage",
    }


def build_report(root: Path) -> dict[str, object]:
    if root.resolve() != Path.cwd().resolve():
        raise ValueError("Run from the selected repository root")
    paths = sorted(p for p in Path("data/raw").iterdir() if p.is_file() and p.name != ".gitkeep")
    inventory = [{"path": str(p), "bytes": p.stat().st_size, "sha256": sha(p.read_bytes()),
                  "exposure": "EXPOSED_DEVELOPMENT_ONLY"} for p in paths]
    duplicates: dict[str, list[str]] = defaultdict(list)
    for item in inventory:
        duplicates[str(item["sha256"])].append(str(item["path"]))
    cap, messages = audit_saved_cap(Path("data/raw"))
    saved_cap = JSON_OBJECT.validate_json(Path("outputs/CAP_cancellation_audit.json").read_bytes())
    if cap != saved_cap:
        raise ValueError("Saved CAP audit does not reproduce")
    manifest = build_source_manifest(messages)
    manifest["source_audit_sha256"] = sha(Path("outputs/CAP_cancellation_audit.json").read_bytes())
    saved_manifest = JSON_OBJECT.validate_json(
        Path("outputs/CAP_source_completeness_groups.json").read_bytes()
    )
    if manifest != saved_manifest:
        raise ValueError("Saved CAP source manifest does not reproduce")
    snapshots: dict[str, list[Snapshot]] = {"GTFS_RT": [], "WZDX": []}
    failures: list[dict[str, str]] = []
    envelopes: list[dict[str, object]] = []
    for p in paths:
        try:
            if p.suffix == ".pb" or p.name.startswith("wzdx-"):
                snapshot = decode_snapshot(p)
                snapshots[snapshot.family].append(snapshot)
            elif p.suffix == ".json":
                data = JSON_OBJECT.validate_json(p.read_bytes())
                field = "IpawsArchivedAlerts" if p.name.startswith("ipaws-") else "features"
                records = data.get(field)
                if not isinstance(records, list):
                    raise ValueError(f"Envelope lacks {field} list")
                envelopes.append({"path": str(p), "family_hint": p.name.split("-")[0],
                                  "records": len(records), "top_level_keys": sorted(data),
                                  "capture_provenance": "UNKNOWN: no durable capture journal"})
        except (ValueError, TypeError, DecodeError) as error:
            failures.append({"path": str(p), "error": f"{type(error).__name__}: {error}"})
    return {
        "audit_version": "existing-capture-audit-v1", "date_local": "2026-10-13",
        "scope": "Step 2.1 exposed local evidence audit; no collection or semantic labeling",
        "raw_content_files": len(paths), "excluded_sentinel": "data/raw/.gitkeep",
        "file_types": dict(sorted(Counter(p.suffix for p in paths).items())),
        "inventory": inventory,
        "byte_duplicate_groups": [v for v in duplicates.values() if len(v) > 1],
        "cap_legacy_audit_reproduced": True, "cap_legacy_summary": {
            key: cap[key] for key in ("parsed", "source_counts", "header_only_cancellation_count",
                                      "candidate_reference_link_count")
        }, "cap_context_summary": manifest["summary"],
        "carrier_envelopes": envelopes,
        "snapshot_candidates": {family: compare_snapshots(items)
                                for family, items in snapshots.items()},
        "decode_failures": failures,
        "benchmark_eligible_pairs": "NOT_ASSESSED: policy linker and capture provenance incomplete",
        "fresh_reserved_groups": 0,
        "collection_readiness": "BLOCKED_PENDING_MANIFEST_AND_IMPLEMENTATION",
        "missing_capture_fields": ["retrieval time", "endpoint/filters", "response status",
                                   "pagination/completeness", "decoder/spec binding",
                                   "GTFS static-feed binding", "durable failure journal"],
        "limits": ["Filename family is not authenticated origin or verified stream continuity",
                   "Filesystem modification times cannot reconstruct retrieval provenance",
                   "Feed absence is not incident resolution; ties do not establish revision order",
                   "Existing split is exposed exploratory evidence, not clean reserved evaluation",
                   "Legacy CAP candidates do not certify the stricter frozen source policy"],
    }


if __name__ == "__main__":
    print(json.dumps(build_report(Path.cwd()), sort_keys=True, indent=2, ensure_ascii=False))
