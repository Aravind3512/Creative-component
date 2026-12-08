"""Source-only monitoring; no operational or model admission."""
import hashlib
import json
from datetime import UTC, datetime, timedelta
from pathlib import Path

FAMILIES = ("NWS", "IPAWS", "GTFS", "WZDX")
MAX_BYTES = 4_000_000
MAX_PER_FAMILY = 200
MAX_PER_ID = 8
RETENTION = timedelta(days=14)
STALE = timedelta(minutes=90)
STATUSES = {"SUCCESS", "EMPTY_SAMPLE", "PARTIAL", "ERROR", "OUTSIDE_COVERAGE", "NOT_REQUESTED"}


def timestamp(value):
    if not isinstance(value, str):
        raise ValueError("Expected timestamp")
    t = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if t.tzinfo is None:
        raise ValueError("Expected timezone")
    return t.astimezone(UTC)


def stamp(t):
    return t.astimezone(UTC).isoformat()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def empty():
    return {"version": 1, "generated_at": None, "health": {}, "versions": []}


def validate(state):
    if not isinstance(state, dict) or state.get("version") != 1:
        raise ValueError("Invalid monitor version")
    if set(state) != {"version", "generated_at", "health", "versions"}:
        raise ValueError("Invalid monitor keys")
    if state["generated_at"] is not None:
        timestamp(state["generated_at"])
    if not isinstance(state["health"], dict) or not set(state["health"]) <= set(FAMILIES):
        raise ValueError("Invalid health")
    for h in state["health"].values():
        if h["status"] not in STATUSES:
            raise ValueError("Invalid status")
        timestamp(h["checked_at"])
        if h["last_success"] is not None:
            timestamp(h["last_success"])
    if not isinstance(state["versions"], list) or len(state["versions"]) > len(FAMILIES) * MAX_PER_FAMILY:
        raise ValueError("Invalid version count")
    for v in state["versions"]:
        if v["family"] not in FAMILIES or not isinstance(v["record"], dict):
            raise ValueError("Invalid record")
        if timestamp(v["first_seen"]) > timestamp(v["last_seen"]):
            raise ValueError("Invalid observation order")
        timestamp(v["record"]["source_time"])
        if not isinstance(v["entity"], str) or v["fingerprint"] != digest(content(v["family"], v["record"])):
            raise ValueError("Invalid fingerprint")
    return state


def read(raw):
    if len(raw) > MAX_BYTES:
        raise ValueError("Monitor exceeds byte bound")
    return validate(json.loads(raw, parse_constant=lambda _: (_ for _ in ()).throw(ValueError("Invalid JSON constant"))))


def content(family, r):
    # GTFS feed clock and full carrier hash are not semantic revision evidence.
    return {k: v for k, v in r.items() if k not in {"sha256", "source_url"} and not (family == "GTFS" and k == "source_time")}


def project(family, r):
    # Keep a limited source projection, not raw source bodies or model outputs.
    timestamp(r["source_time"])
    for k in ("effective", "expires"):
        if r.get(k):
            timestamp(r[k])
    fields = r.get("fields", {})
    if not isinstance(fields, dict):
        raise ValueError("Invalid fields")
    fields = {k: v for k, v in fields.items() if k in {"severity", "urgency", "certainty", "status", "scope", "vehicle_impact", "event_status", "start_date", "end_date", "road_names", "direction", "update_date", "informed_entity", "active_period", "cause", "effect", "timestamp_kind"}}
    # Exclude archive free text; the browser can link to the authoritative archive.
    result = {"id": str(r["id"])[:500], "identity_namespace": str(r.get("identity_namespace", ""))[:64],
              "headline": str(r.get("event") if family == "IPAWS" else r.get("headline") or r.get("event"))[:1000],
              "event": str(r.get("event", "Unknown"))[:200], "type": str(r.get("type", ""))[:100],
              "source_time": r["source_time"], "effective": r.get("effective"), "expires": r.get("expires"),
              "regions": sorted(set(x for x in r.get("regions", []) if isinstance(x, str) and len(x) == 2)),
              "area": None if family == "IPAWS" else str(r.get("area") or "")[:500],
              "fields": fields, "sha256": str(r.get("sha256", ""))[:64]}
    if len(json.dumps(result, allow_nan=False).encode()) > 3_500:
        raise ValueError("Oversized projected observation")
    return result


def merge(state, batches, now):
    state = json.loads(json.dumps(validate(state)))
    if state["generated_at"] and timestamp(state["generated_at"]) > now:
        raise ValueError("Out-of-order collection")
    for batch in batches:
        family = batch["family"]
        if family not in FAMILIES or batch["status"] not in STATUSES:
            raise ValueError("Invalid batch")
        checked = batch["checked_at"]
        at = timestamp(checked)
        previous = state["health"].get(family, {})
        if previous and at < timestamp(previous["checked_at"]):
            raise ValueError("Out-of-order source result")
        status = batch["status"]
        rows = []
        rejected = int(batch.get("rejected", 0))
        reasons = dict(batch.get("rejection_reasons", {}))
        if status in {"SUCCESS", "EMPTY_SAMPLE", "PARTIAL"}:
            for r in batch.get("records", []):
                try:
                    rows.append(project(family, r))
                except (ValueError, TypeError, KeyError) as exc:
                    rejected += 1
                    reason = "projection_size_limit" if str(exc) == "Oversized projected observation" else "invalid_projection"
                    reasons[reason] = reasons.get(reason, 0) + 1
        if rejected and status != "ERROR":
            status = "PARTIAL"
        last_success = checked if status in {"SUCCESS", "EMPTY_SAMPLE"} else previous.get("last_success")
        # An error never removes history or advances the last usable observation.
        h = {"status": status, "checked_at": checked, "last_success": last_success,
             "last_usable": checked if rows or status == "EMPTY_SAMPLE" else previous.get("last_usable"),
             "visible": len(rows), "rejected": rejected, "inspected": int(batch.get("inspected", 0)),
             "excluded": int(batch.get("excluded", 0)), "envelope_count": batch.get("envelope_count"),
             "rejection_reasons": reasons}
        state["health"][family] = h
        for r in rows:
            entity = digest([family, r["identity_namespace"], r["id"]])
            fp = digest(content(family, r))
            history = [v for v in state["versions"] if v["entity"] == entity]
            latest = max(history, key=lambda v: timestamp(v["last_seen"]), default=None)
            if latest and latest["fingerprint"] == fp:
                latest.update(last_seen=checked, record=r)
            else:
                state["versions"].append({"family": family, "entity": entity, "fingerprint": fp,
                                          "first_seen": checked, "last_seen": checked, "record": r})
    retained = []
    for family in FAMILIES:
        counts = {}
        versions = sorted((v for v in state["versions"] if v["family"] == family and timestamp(v["last_seen"]) >= now - RETENTION), key=lambda v: timestamp(v["last_seen"]), reverse=True)
        for v in versions:
            n = counts.get(v["entity"], 0)
            if n < MAX_PER_ID:
                counts[v["entity"]] = n + 1
                retained.append(v)
                if sum(x["family"] == family for x in retained) == MAX_PER_FAMILY:
                    break
    state.update(generated_at=stamp(now), versions=retained)
    return validate(state)


def label(v, state, now):
    """Source-message/display-window status, not independent hazard resolution."""
    r, family = v["record"], v["family"]
    if family == "IPAWS":
        return "Historical archive"
    if r["type"].lower() == "cancel":
        return "Cancellation message (not hazard resolution)"
    h = state["health"].get(family, {})
    try:
        if family == "NWS" and r.get("expires") and timestamp(r["expires"]) <= now:
            return "Message refresh due (not hazard end)"
        if family == "WZDX" and r.get("expires") and timestamp(r["expires"]) <= now:
            return "Declared window expired"
        if not h or h["status"] not in {"SUCCESS", "PARTIAL", "EMPTY_SAMPLE"} or now - timestamp(h["checked_at"]) > STALE:
            return "Status unknown / stale"
        if v["last_seen"] != h.get("checked_at"):
            return "Not seen in latest sample"
        if family == "GTFS":
            if now - timestamp(r["source_time"]) > timedelta(minutes=10) or timestamp(r["source_time"]) > now + timedelta(minutes=5):
                return "Status unknown / stale"
            periods = r["fields"].get("active_period", [])
            if not periods:
                return "Alert present (no declared display period)"
            if any((not p.get("start") or int(p["start"]) <= now.timestamp()) and
                   (not p.get("end") or int(p["end"]) > now.timestamp()) for p in periods):
                return "Within declared source window"
            if any(p.get("start") and int(p["start"]) > now.timestamp() for p in periods):
                return "Upcoming source window"
            return "Outside declared display periods"
        if r.get("effective") and timestamp(r["effective"]) > now:
            return "Upcoming source window"
        if family == "WZDX":
            status = r["fields"].get("event_status")
            if status == "active":
                return "Source reports active"
            if status:
                return "Source reports " + str(status)
            if r.get("effective") and r.get("expires") and timestamp(r["effective"]) <= now < timestamp(r["expires"]):
                return "Within declared source window"
        if family == "NWS":
            return "In latest active-index sample"
    except (ValueError, TypeError, KeyError, OverflowError):
        return "Status unknown / stale"
    return "Latest observed (status not established)"


def differences(before, after):
    a, b = before["record"], after["record"]
    if before["entity"] != after["entity"]:
        raise ValueError("Different source identities")
    x, y = a["fields"], b["fields"]
    return [{"Field": k, "Earlier": x.get(k), "Later": y.get(k),
             "Observation": "Not comparable" if k not in x or k not in y else "Observed difference"}
            for k in sorted(x.keys() | y.keys()) if k not in x or k not in y or x[k] != y[k]]


def collect(path):
    from saferev.public_sources import fetch_current
    path = Path(path)
    previous = read(path.read_bytes()) if path.exists() else empty()
    batches = [fetch_current(f, limit=20) for f in FAMILIES]
    state = merge(previous, batches, datetime.now(UTC))
    raw = json.dumps(state, ensure_ascii=True, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    read(raw)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".tmp")
    temp.write_bytes(raw)
    temp.replace(path)
    for f, h in state["health"].items():
        print(f, h["status"], h["visible"])


if __name__ == "__main__":
    import sys
    collect(sys.argv[1])
