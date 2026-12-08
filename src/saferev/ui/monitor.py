"""Public monitoring history: read-only and distinct from research state."""
from datetime import UTC, datetime
from pathlib import Path
import os

import httpx
import streamlit as st

from saferev.bounded_http import read_response
from saferev.monitor import FAMILIES, MAX_BYTES, STALE, differences, empty, label, read, timestamp
from saferev.public_sources import ENDPOINTS, STATES
from saferev.ui.source_browser import NAMES, LINKS

URL = "https://raw.githubusercontent.com/Aravind3512/Creative-component/saferev-observations/monitor.json"


@st.cache_data(ttl=60, max_entries=2, show_spinner=False)
def load_monitor(path):
    if path:
        with Path(path).open("rb") as f:
            return read(f.read(MAX_BYTES + 1))
    with httpx.Client(timeout=8, follow_redirects=False, trust_env=False) as c:
        return read(read_response(c, "GET", URL, max_bytes=MAX_BYTES, timeout=8,
                                  headers={"Cache-Control": "no-cache"}))


def _text(value):
    return str(value) if value is not None else "Not available"


@st.fragment(run_every="60s")
def render_monitor():
    st.title("Source monitoring")
    st.write("Scheduled observations and retained version history from the four original public feeds.")
    st.caption("Research prototype · bounded samples, not complete coverage or official emergency monitoring. No model analysis is implied.")
    if st.button("Refresh retained observations", key="monitor_refresh"):
        load_monitor.clear()
    try:
        state = load_monitor(os.environ.get("SAFEREV_MONITOR_FILE", ""))
    except Exception:
        st.warning("No readable scheduled snapshot. Collection may not have started, or the snapshot is unavailable. Original source browsing remains available.")
        return
    now = datetime.now(UTC)
    st.caption("Last generated (UTC): " + _text(state["generated_at"]))
    if not state["generated_at"] or now - timestamp(state["generated_at"]) > STALE:
        st.warning("No recent collector heartbeat. Current source conditions are not established.")
    with st.expander("Source health and coverage", expanded=True):
        for f in FAMILIES:
            h = state["health"].get(f, {})
            with st.container(border=True):
                st.markdown("**" + NAMES[f] + "**")
                stale = not h or now - timestamp(h["checked_at"]) > STALE
                st.text(("STALE / NOT CHECKED · " if stale else "") + h.get("status", "NOT_REQUESTED"))
                st.caption("Last checked: " + _text(h.get("checked_at")) + " · Last successful check: " + _text(h.get("last_success")))
                st.caption("Last usable observation: " + _text(h.get("last_usable")))
                st.caption("Inspected: " + _text(h.get("inspected")) + " · Visible: " + _text(h.get("visible")) + " · Rejected: " + _text(h.get("rejected")))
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
    active = [v for v in current if label(v,state,now) in {"Source reports active", "Within declared source window", "In latest active-index sample"}]
    changed = [v for v in current if len(groups[v["entity"]]) > 1]
    older = [v for v in state["versions"] if matches(v)]
    a,b,c,d = st.columns(4)
    a.metric("Latest sample records", len(observed))
    b.metric("Source active / in window", len(active))
    c.metric("Identities with versions", len(changed))
    d.metric("Retained versions", len(older))
    st.caption("Current status is source-reported. A bounded sample cannot establish that an absent issue has ended.")
    modes = ["Latest retained", "Latest sample", "Active / in window", "Upcoming",
             "Declared window expired", "Previously observed / absent", "Historical archive",
             "Unknown / stale", "Earlier versions", "Changed identities", "All retained"]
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
        }
        if mode in by_label:
            rows = [v for v in current if label(v, state, now) == by_label[mode]]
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
        return label(v,state,now)
    st.dataframe([{"Source":NAMES[v["family"]],"Title":v["record"]["headline"],"Status":status(v),"Source time":v["record"]["source_time"],"Last observed":v["last_seen"],"State":", ".join(v["record"]["regions"]) or "Unknown"} for v in rows], hide_index=True,width="stretch")
    i = st.selectbox("Inspect observation",range(len(rows)),format_func=lambda i: NAMES[rows[i]["family"]] + " · " + rows[i]["record"]["headline"],key="monitor_record")
    v = rows[i]
    r = v["record"]
    st.text(r["headline"])
    st.caption(status(v) + " · First seen: " + v["first_seen"] + " · Last seen: " + v["last_seen"])
    st.text("Source ID: " + r["id"])
    st.caption("Source window: " + _text(r["effective"]) + " — " + _text(r["expires"]))
    st.link_button("Open agency source", LINKS[v["family"]])
    st.json(r["fields"])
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
    st.caption("No cross-identifier CAP merge is inferred. Feed disappearance is not cancellation or resolution. Up to 14 days, eight versions per identity and 200 versions per source in this projection.")
