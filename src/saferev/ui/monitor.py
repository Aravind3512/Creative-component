"""Public monitoring history: read-only and distinct from research state."""
from datetime import UTC, datetime
from pathlib import Path
import os
import re

import httpx
import streamlit as st

from saferev.bounded_http import read_response
from saferev.monitor import FAMILIES, MAX_BYTES, STALE, cap_predecessors, current_observation, differences, empty, label, read, timestamp
from saferev.public_sources import ENDPOINTS, STATES
from saferev.ui.source_browser import NAMES, LINKS

URL = "https://raw.githubusercontent.com/Aravind3512/Creative-component/saferev-observations/monitor.json"
ROOT = Path(__file__).resolve().parents[3]
BOOTSTRAP = ROOT / "deploy" / "public_monitor_bootstrap.json"
WORKFLOW = "https://github.com/Aravind3512/Creative-component/actions/workflows/saferev-monitor.yml"
DATA_PAGE = "https://github.com/Aravind3512/Creative-component/blob/saferev-observations/monitor.json"
WORKLOG = "https://github.com/Aravind3512/Creative-component/blob/codex/recovery-dec07-review/docs/project/MONITOR_WORKLOG.md"
ACTIVE_LABELS = {"Source reports active", "Within declared source window", "In latest active-index sample",
                 "Alert present (no declared display period)"}


@st.cache_data(ttl=60, max_entries=2, show_spinner=False)
def load_monitor(path):
    if path:
        with Path(path).open("rb") as f:
            return read(f.read(MAX_BYTES + 1)), "Operator-configured file", False
    try:
        with httpx.Client(timeout=8, follow_redirects=False, trust_env=False) as c:
            state = read(read_response(c, "GET", URL, max_bytes=MAX_BYTES, timeout=8,
                                       headers={"Cache-Control": "no-cache"}))
        if not state["generated_at"]:
            raise ValueError("Collector has not published")
        return state, "GitHub observations branch", False
    except (httpx.HTTPError, ValueError, OSError, TypeError, KeyError) as exc:
        # This is a previously published public snapshot, never fabricated data.
        # Fallback must never claim live availability or current activity.
        with BOOTSTRAP.open("rb") as f:
            return read(f.read(MAX_BYTES + 1)), "Dated bundled public snapshot (" + type(exc).__name__ + ")", True


def _text(value):
    return str(value) if value is not None else "Not available"


def observation_status(v, state, now, degraded):
    if degraded and v["family"] != "IPAWS":
        return "Status unknown / stale"
    return label(v, state, now)


def _context(state, origin, degraded):
    st.caption("Data origin: " + origin + " · Snapshot generated (UTC): " + _text(state["generated_at"]))
    run_ids = {str(h.get("workflow_run_id", "")) for h in state["health"].values()}
    if len(run_ids) == 1:
        run_id = next(iter(run_ids))
        if re.fullmatch(r"[0-9]{1,30}", run_id):
            st.link_button("Collection run " + run_id,
                           "https://github.com/Aravind3512/Creative-component/actions/runs/" + run_id)
    if degraded:
        st.warning("Live snapshot could not be retrieved. Showing a dated historical fallback; current conditions are unknown.")
    elif not state["generated_at"] or datetime.now(UTC) - timestamp(state["generated_at"]) > STALE:
        st.warning("Collector heartbeat is stale or not established. Do not interpret these records as current conditions.")


def _read_view():
    try:
        return load_monitor(os.environ.get("SAFEREV_MONITOR_FILE", ""))
    except Exception:
        st.warning("Monitoring snapshot unavailable. Use Explore sources or check the collection workflow.")
        st.link_button("Check collector runs", WORKFLOW)
        return None


@st.fragment(run_every="60s")
def render_monitor_summary():
    st.subheader("Source observations")
    st.caption("Scheduled source observations · not qualified AI results or a count of all current hazards.")
    view = _read_view()
    if view is None:
        return
    state, origin, degraded = view
    _context(state, origin, degraded)
    cols = st.columns(2)
    for i, family in enumerate(FAMILIES):
        with cols[i % 2]:
            with st.container(border=True):
                st.markdown("**" + NAMES[family] + "**")
                versions = [v for v in state["versions"] if v["family"] == family]
                health = state["health"].get(family, {})
                st.metric("Retained observations", len(versions))
                st.caption("Last collection: " + health.get("status", "NOT_REQUESTED") + (" · safety ceiling reached" if health.get("truncated") else ""))
                st.caption("Last check (UTC): " + _text(health.get("checked_at")))
                if versions:
                    newest = max(versions, key=lambda v: timestamp(v["last_seen"]))
                    st.text(newest["record"]["headline"])
                st.link_button("Agency source", LINKS[family])
    st.caption("Open Source monitoring to inspect records, history and status filters.")


def render_worklog():
    st.subheader("Collector worklog")
    view = _read_view()
    if view is not None:
        state, origin, degraded = view
        _context(state, origin, degraded)
        st.dataframe([{"Source": NAMES[f], "Last attempt": _text(h.get("checked_at")),
                       "Result": h.get("status", "NOT_REQUESTED"),
                       "Inspected": h.get("inspected"), "Retained this attempt": h.get("visible"),
                       "Rejected": h.get("rejected"), "Excluded": h.get("excluded"),
                       "Compact scope": h.get("compacted")}
                      for f in FAMILIES for h in [state["health"].get(f, {})]],
                     hide_index=True, width="stretch")
    a,b,c = st.columns(3)
    a.link_button("GitHub workflow runs", WORKFLOW)
    b.link_button("Published observation file", DATA_PAGE)
    c.link_button("Engineering worklog", WORKLOG)
    st.caption("These are source-collection diagnostics, not raw private logs or live model-job status.")


@st.fragment(run_every="60s")
def render_monitor():
    st.title("Source monitoring")
    st.write("Scheduled observations and retained version history from the four original public feeds.")
    st.caption("Collector safety ceilings: 1,000 per current feed; 100 per FEMA archive page. Display paging does not limit collection.")
    st.caption("Research prototype · bounded samples, not complete coverage or official emergency monitoring. No model analysis is implied.")
    if st.button("Refresh retained observations", key="monitor_refresh"):
        load_monitor.clear()
    view = _read_view()
    if view is None:
        return
    state, origin, degraded = view
    now = datetime.now(UTC)
    _context(state, origin, degraded)
    with st.expander("Source health and coverage", expanded=False):
        for f in FAMILIES:
            h = state["health"].get(f, {})
            with st.container(border=True):
                st.markdown("**" + NAMES[f] + "**")
                stale = not h or now - timestamp(h["checked_at"]) > STALE
                st.text(("STALE / NOT CHECKED · " if stale else "") + h.get("status", "NOT_REQUESTED"))
                st.caption("Last checked: " + _text(h.get("checked_at")) + " · Last successful check: " + _text(h.get("last_success")))
                st.caption("Last usable observation: " + _text(h.get("last_usable")))
                st.caption("Inspected: " + _text(h.get("inspected")) + " · Visible: " + _text(h.get("visible")) + " · Rejected: " + _text(h.get("rejected")))
                if h.get("compacted"):
                    st.caption(str(h["compacted"]) + " alert(s) retained with compact affected-entity previews; full scope is not shown.")
                if h.get("rejection_reasons"):
                    st.caption("Rejection categories: " + ", ".join(str(k) + "=" + str(v) for k,v in h["rejection_reasons"].items()))
                if h.get("truncated"):
                    st.warning("Safety ceiling or archive page reached; coverage incomplete.")
                if h.get("envelope_count") is not None:
                    st.caption("Feed envelope records: " + str(h["envelope_count"]) + " (not a count of active issues)")
                st.link_button("Official " + NAMES[f], LINKS[f])
    a,b,c = st.columns(3)
    families = a.multiselect("Source families", FAMILIES, default=list(FAMILIES), format_func=lambda f: NAMES[f], key="monitor_sources")
    region = b.selectbox("State / territory", ["All", "Unknown", *STATES], key="monitor_state")
    query = c.text_input("Search observations", key="monitor_query").strip().casefold()
    groups = {}
    for v in sorted(state["versions"], key=lambda v: timestamp(v["last_seen"]), reverse=True):
        groups.setdefault(v["entity"], []).append(v)
    latest = [vs[0] for vs in groups.values()]
    def matches(v):
        r = v["record"]
        return v["family"] in families and (region == "All" or (region == "Unknown" and not r["regions"]) or region in r["regions"]) and (not query or query in (r["headline"] + " " + r["id"]).casefold())
    current = [v for v in latest if matches(v)]
    observed = [v for v in current if v["last_seen"] == state["health"].get(v["family"], {}).get("checked_at")]
    active = [v for v in current if not degraded and current_observation(v,state,now)]
    changed = [v for v in current if len(groups[v["entity"]]) > 1]
    older = [v for v in state["versions"] if matches(v)]
    a,b,c,d = st.columns(4)
    a.metric("Last collection records", len(observed))
    b.metric("Source reports / display window", "Unknown" if degraded else len(active))
    c.metric("Identities with versions", len(changed))
    d.metric("Retained versions", len(older))
    st.caption("Current view includes fresh NWS active-index membership even when a message refresh is due. Transit display periods and declared work windows do not prove a hazard is ongoing.")
    modes = ["Latest retained", "Latest sample", "Active / in window", "Upcoming",
             "Declared window expired", "Previously observed / absent", "Historical archive",
             "Unknown / stale", "Message refresh due", "Cancellation messages", "Outside transit display periods",
             "Earlier versions", "Changed identities", "All retained"]
    mode = st.selectbox("Observation status / history", modes, key="monitor_view")
    if mode == "Earlier versions":
        rows = [v for v in older if v is not groups[v["entity"]][0]]
    else:
        by_label = {
            "Upcoming": "Upcoming source window",
            "Declared window expired": "Declared window expired",
            "Previously observed / absent": "Not seen in latest sample",
            "Historical archive": "Historical archive",
            "Unknown / stale": "Status unknown / stale",
            "Message refresh due": "Message refresh due (not hazard end)",
            "Cancellation messages": "Cancellation message (not hazard resolution)",
            "Outside transit display periods": "Outside declared display periods",
        }
        if mode in by_label:
            rows = [v for v in current if observation_status(v, state, now, degraded) == by_label[mode]]
        else:
            rows = {"Latest retained": current, "Latest sample": observed,
                    "Active / in window": active, "Changed identities": changed,
                    "All retained": older}[mode]
    if not rows:
        st.info("No matching retained observations. This is not a statement that no real-world issues exist.")
        return
    def status(v):
        if v is not groups[v["entity"]][0]:
            return "Earlier retained version"
        return observation_status(v,state,now,degraded)
    page_size=st.selectbox("Rows per page", [25,50,100,200], key="monitor_page_size")
    page_count=(len(rows)+page_size-1)//page_size
    if st.session_state.get("monitor_page",1) not in range(1,page_count+1):
        st.session_state["monitor_page"]=1
    page=st.selectbox("Results page",list(range(1,page_count+1)),key="monitor_page") if page_count>1 else 1
    st.caption(f"{len(rows)} matching observations · showing {(page-1)*page_size+1}–{min(page*page_size,len(rows))}")
    rows=rows[(page-1)*page_size:page*page_size]
    st.dataframe([{"Source":NAMES[v["family"]],"Title":v["record"]["headline"],"Status":status(v),"Source time":v["record"]["source_time"],"Last observed":v["last_seen"],"State":", ".join(v["record"]["regions"]) or "Unknown"} for v in rows], hide_index=True,width="stretch")
    choices = {v["entity"] + ":" + v["first_seen"] + ":" + v["fingerprint"]: v for v in rows}
    if st.session_state.get("monitor_record_id") not in choices:
        st.session_state["monitor_record_id"] = next(iter(choices))
    selected = st.selectbox("Inspect observation", list(choices),
                            format_func=lambda k: NAMES[choices[k]["family"]] + " · " + choices[k]["record"]["headline"],
                            key="monitor_record_id")
    v = choices[selected]
    r = v["record"]
    st.text(r["headline"])
    st.caption(status(v) + " · First seen: " + v["first_seen"] + " · Last seen: " + v["last_seen"])
    if r.get("representation") == "NWS_JSON_INDEX":
        st.caption("NWS GeoJSON index observation, not an exact CAP XML capture.")
    st.text("Source ID: " + r["id"])
    st.caption("Source window: " + _text(r["effective"]) + " — " + _text(r["expires"]))
    st.link_button("Open agency source", LINKS[v["family"]])
    if r["fields"].get("scope_compacted"):
        st.warning("Affected-entity scope is a bounded preview, not the complete set. Consult the original agency for full coverage.")
    st.dataframe([{"Field": k.replace("_", " ").title(), "Source value": _text(value)} for k,value in r["fields"].items()], hide_index=True, width="stretch")
    if r.get("cap_reference_count"):
        st.subheader("Explicit CAP predecessor references")
        predecessors = cap_predecessors(v,state)
        st.caption(str(r["cap_reference_count"]) + " valid explicit references; " + str(len(predecessors)) + " retained matching message versions. Reference previews may be bounded.")
        if predecessors:
            st.dataframe([{"Message":p["record"]["headline"],"Source time":p["record"]["source_time"],
                           "Message ID":p["record"]["id"]} for p in predecessors], hide_index=True, width="stretch")
        else:
            st.caption("No exact referenced predecessor is retained in this sample.")
        st.caption("A source reference establishes message linkage, not hazard resolution or a cross-source event merge.")
    with st.expander("Structured source evidence"):
        st.json(r["fields"])
        st.caption("Source / carrier digest: " + r.get("sha256", "Not supplied"))
    versions = groups[v["entity"]]
    st.subheader("Retained timeline — same source identity")
    st.dataframe([{"First seen":x["first_seen"],"Last seen":x["last_seen"],"Source time":x["record"]["source_time"],"Fingerprint":x["fingerprint"][:12]} for x in versions],hide_index=True,width="stretch")
    pos = versions.index(v)
    if pos + 1 < len(versions):
        st.subheader("Observed structured-field differences")
        diff = differences(versions[pos+1],v)
        if diff:
            st.dataframe([{"Field":x["Field"],"Earlier":_text(x["Earlier"]),"Later":_text(x["Later"]),"Observation":x["Observation"]} for x in diff],hide_index=True,width="stretch")
        else:
            st.caption("No comparable structured-field differences; other projected metadata may differ.")
    st.caption("Explicit CAP links are displayed when available; no cross-identifier event merge is inferred. Feed disappearance is not cancellation or resolution. Up to 14 days, eight versions per identity and 1,500 versions per source in this projection. Retention may be shorter when the cap is reached.")
