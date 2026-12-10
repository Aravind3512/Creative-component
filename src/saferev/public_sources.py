"""Bounded public source browsing. No model, private capture or publication authority."""
from datetime import UTC, datetime
from hashlib import sha256
import json
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree

import httpx

from saferev.bounded_http import read_response
from saferev.cap import parse_cap_xml
from saferev.sources import SOURCES, SourceBatch, _Feature, _wzdx_message
from saferev.transit import parse_transit

FAMILIES = tuple(s.key for s in SOURCES)
ENDPOINTS = {s.key: s.endpoint for s in SOURCES}
STATES = tuple("AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY AS GU MP PR VI".split())
COVERAGE = {"GTFS": "MA", "WZDX": "IA"}
LIMIT = 5
BROAD_LIMITS = {"NWS": 1000, "GTFS": 1000, "WZDX": 1000, "IPAWS": 100}
NS = "{urn:oasis:names:tc:emergency:cap:1.2}"


def _download(client, url, maximum=20_000_000, params=None, accept="application/json"):
    return read_response(client, "GET", url, max_bytes=maximum, timeout=8,
                         params=params, headers={"User-Agent": "SafeRev academic research source browser",
                                                "Accept": accept})


def _rows(data, name, maximum):
    obj = json.loads(data)
    if not isinstance(obj, dict) or not isinstance(obj.get(name), list) or len(obj[name]) > maximum:
        raise ValueError("Unexpected feed envelope")
    return obj[name]


def _cap(raw, family, url):
    # Do not pass alternate encodings, DTDs or entity declarations to the XML parser.
    decoded = raw.decode("utf-8-sig")
    if "\x00" in decoded or "<!DOCTYPE" in decoded.upper() or "<!ENTITY" in decoded.upper():
        raise ValueError("Unsupported CAP XML")
    root = ElementTree.fromstring(decoded)
    if root.findtext(NS + "scope") != "Public" or root.findtext(NS + "status") != "Actual":
        return None, []
    states = set()
    import re
    for node in root.findall(".//" + NS + "geocode"):
        v = (node.findtext(NS + "value") or "").upper()
        if (node.findtext(NS + "valueName") or "").upper() == "UGC" and re.fullmatch(r"[A-Z]{2}[CZ][0-9]{3}", v):
            if v[:2] in STATES:
                states.add(v[:2])
    m = parse_cap_xml(raw, Path("PUBLIC_CAP"), source=family)
    return m.model_copy(update={"source_url": url, "archived": family == "IPAWS"}), sorted(states)


def _record(m, raw, regions):
    f = m.structured_fields
    if m.source == "WZDX":
        fields = {k: f[k] for k in ("vehicle_impact", "event_status", "start_date", "end_date") if k in f}
        core = f.get("core_details", {})
        if isinstance(core, dict):
            fields.update({k: core[k] for k in ("road_names", "direction", "update_date") if k in core})
    elif m.source == "GTFS":
        fields = {k: f[k] for k in ("informed_entity", "active_period", "cause", "effect", "timestamp_kind") if k in f}
    else:
        fields = {k: v for k, v in {"severity": m.severity, "urgency": m.urgency,
                  "certainty": m.certainty, "status": f.get("status"), "scope": f.get("scope")}.items() if v is not None}
    return {"id": m.message_id, "identity_namespace": sha256(str(f.get("sender") or m.source).encode()).hexdigest(),
            "headline": m.headline or m.event_type, "event": m.event_type,
            "type": m.message_type, "source_time": m.sent_at.isoformat(),
            "time_kind": "Feed timestamp, not alert issue time" if m.source == "GTFS" else "Source message/event time",
            "effective": m.effective_at.isoformat() if m.effective_at else None,
            "expires": m.expires_at.isoformat() if m.expires_at else None,
            "area": m.area_description, "regions": regions, "archived": m.archived,
            "description": (m.description or "")[:12000] if m.source != "IPAWS" else "",
            "instruction": (m.instruction or "")[:12000] if m.source == "NWS" else "",
            "fields": fields, "references": m.references, "source_url": m.source_url,
            "sha256": sha256(raw).hexdigest()}


def _index_weather(row):
    """Public NWS index feature, not an exact CAP XML capture."""
    import re
    p = row["properties"]
    if not isinstance(p, dict):
        raise ValueError("Invalid NWS index feature")
    if p.get("status") != "Actual" or p.get("scope", "Public") != "Public":
        return None
    url = row["id"]
    u = urlsplit(url)
    if u.scheme != "https" or u.netloc != "api.weather.gov" or not u.path.startswith("/alerts/") or u.query or u.fragment:
        raise ValueError("Unexpected NWS index identifier")
    if not all(isinstance(p.get(k), str) and p[k] for k in ("id", "sender", "sent", "messageType", "event")):
        raise ValueError("Missing NWS index identity")
    for k in ("sent", "effective", "expires", "ends"):
        if p.get(k):
            t = datetime.fromisoformat(p[k].replace("Z","+00:00"))
            if t.tzinfo is None:
                raise ValueError("Missing source timezone")
    ugc = (p.get("geocode") or {}).get("UGC", [])
    regions = sorted({x[:2] for x in ugc if isinstance(x,str) and re.fullmatch(r"[A-Z]{2}[CZ][0-9]{3}",x) and x[:2] in STATES})
    refs = []
    for r in p.get("references") or []:
        if isinstance(r,dict) and all(isinstance(r.get(k),str) for k in ("sender","identifier","sent")):
            refs.append(",".join(r[k] for k in ("sender","identifier","sent")))
    fields = {k:p[k] for k in ("severity","urgency","certainty","status","ends") if p.get(k) is not None}
    return {"id":p["id"], "identity_namespace":sha256(p["sender"].encode()).hexdigest(),
            "headline":p.get("headline") or p["event"],"event":p["event"],"type":p["messageType"],
            "source_time":p["sent"],"time_kind":"NWS index message time","effective":p.get("effective"),
            "expires":p.get("expires"),"area":p.get("areaDesc"),"regions":regions,"archived":False,
            "description":str(p.get("description") or "")[:12000],"instruction":str(p.get("instruction") or "")[:12000],
            "fields":fields,"references":refs,"source_url":url,"representation":"NWS_JSON_INDEX",
            "sha256":sha256(json.dumps(row,sort_keys=True,separators=(",",":"),ensure_ascii=True).encode()).hexdigest()}


def fetch_current(family, state="", *, client=None, limit=LIMIT, broad=False):
    """Fetch a small sample from one fixed source. Errors are isolated per record/feed."""
    if type(limit) is not int or not 1 <= limit <= (BROAD_LIMITS.get(family, 20) if broad else 20):
        raise ValueError("Invalid record limit")
    if family not in FAMILIES or (state and state not in STATES):
        raise ValueError("Invalid source or state")
    result = {"family": family, "state": state, "checked_at": datetime.now(UTC).isoformat(),
              "status": "NOT_REQUESTED", "records": [], "inspected": 0, "rejected": 0,
              "excluded": 0, "notes": [], "rejection_reasons": {}, "truncated": False}
    if state and family in COVERAGE and state != COVERAGE[family]:
        result.update(status="OUTSIDE_COVERAGE", notes=["Agency feed does not cover the selected state."])
        return result
    url = ENDPOINTS[family]
    owned = client is None
    active = client or httpx.Client(timeout=8, follow_redirects=False, trust_env=False)
    try:
        params = {"area": state} if family == "NWS" and state else (
            {"$top": str(limit), "$orderby": "sent desc"} if family == "IPAWS" else None)
        accept = "application/x-protobuf" if family == "GTFS" else "application/geo+json, application/json"
        raw = _download(active, url, params=params, accept=accept)
        result["carrier_sha256"] = sha256(raw).hexdigest()
        if family == "GTFS":
            messages, inspected = parse_transit(raw, Path("PUBLIC_FEED"), url, limit)
            result["inspected"] = inspected
            result["records"] = [_record(m, raw, ["MA"]) for m in messages]
            result["truncated"] = len(messages) == limit
        else:
            rows = _rows(raw, "IpawsArchivedAlerts" if family == "IPAWS" else "features", 100 if family == "IPAWS" else 10000)
            result["envelope_count"] = len(rows)
            result["inspected"] = min(limit, len(rows))
            result["truncated"] = len(rows) > limit or (family == "IPAWS" and len(rows) == limit)
            for row in rows[:limit]:
                try:
                    if family == "NWS" and broad:
                        record = _index_weather(row)
                        if record is None:
                            result["excluded"] += 1
                        else:
                            result["records"].append(record)
                        continue
                    if family == "NWS":
                        child = row["id"]
                        p = urlsplit(child)
                        if p.scheme != "https" or p.netloc != "api.weather.gov" or not p.path.startswith("/alerts/") or p.query or p.fragment:
                            raise ValueError("Unexpected CAP endpoint")
                        body = _download(active, child, 5_000_000, accept="application/cap+xml")
                        m, regions = _cap(body, family, child)
                    elif family == "IPAWS":
                        body = (row.get("originalMessage") or row.get("originalmessage") or "").encode("utf-8")
                        if not body or len(body) > 5_000_000:
                            raise ValueError("Invalid archive CAP")
                        m, regions = _cap(body, family, url)
                    else:
                        body = json.dumps(row,sort_keys=True,separators=(",",":"),ensure_ascii=True).encode() if broad else raw
                        batch = SourceBatch(source=family, fetched_at=datetime.now(UTC),
                                            endpoint=url, raw_path=Path("PUBLIC_FEED"))
                        m = _wzdx_message(_Feature.model_validate(row), batch)
                        regions = ["IA"]
                    if m is None or (family == "IPAWS" and state and state not in regions):
                        result["excluded"] += 1
                        continue
                    result["records"].append(_record(m, body, regions))
                except Exception as exc:
                    result["rejected"] += 1
                    reason = type(exc).__name__
                    reasons = result["rejection_reasons"]
                    reasons[reason] = reasons.get(reason, 0) + 1
        result["status"] = "PARTIAL" if result["rejected"] else ("SUCCESS" if result["records"] else "EMPTY_SAMPLE")
        result["notes"].append("Safety ceiling or upstream page may limit coverage; absence is not proof of resolution." if broad else "Bounded sample; absence is not evidence that no alerts exist.")
        if family == "NWS" and broad:
            result["notes"].append("NWS public GeoJSON index observations, not retained original CAP XML.")
        if family == "IPAWS":
            result["notes"].append("Delayed archive; state filter uses explicit UGC codes in the returned sample only. Archive descriptions are not reproduced.")
        if family == "WZDX":
            result["notes"].append("May include planned, active or expired work zones.")
    except Exception as exc:
        result.update(status="ERROR", records=[], notes=["Source retrieval failed: " + type(exc).__name__ +
                      (f" (HTTP {exc.response.status_code})" if isinstance(exc, httpx.HTTPStatusError) else "")])
    finally:
        if owned:
            active.close()
    result["checked_at"] = datetime.now(UTC).isoformat()
    return result
