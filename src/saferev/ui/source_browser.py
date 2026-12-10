"""Source exploration UI. No LLM, credentials or private state."""
import streamlit as st
from saferev.public_sources import BROAD_LIMITS, COVERAGE, FAMILIES, LIMIT, STATES, fetch_current

NAMES = {"NWS":"NWS Weather","IPAWS":"FEMA Emergency Archive","GTFS":"MBTA Transit","WZDX":"Iowa Work Zones"}
LINKS = {"NWS":"https://www.weather.gov/documentation/services-web-alerts","IPAWS":"https://www.fema.gov/openfema-data-page/ipaws-archived-alerts-v1","GTFS":"https://www.mbta.com/alerts","WZDX":"https://511ia.org/"}
STATUS = {"SUCCESS":"Records received","PARTIAL":"Partial retrieval","EMPTY_SAMPLE":"No matching sample records","ERROR":"Retrieval failed","OUTSIDE_COVERAGE":"Outside agency coverage","NOT_REQUESTED":"Not requested"}

@st.cache_data(ttl=300, max_entries=64, show_spinner=False)
def cached_current(family, state):
    return fetch_current(family, state, limit=BROAD_LIMITS[family], broad=True)

def render_sources():
    st.title("Explore original sources")
    st.write("Select sources and geographic coverage, then retrieve available source records within explicit safety limits. No model or GPU is required.")
    st.info("Research browser, not an official warning service. Source observations are not qualified model results or retained revision history.")
    with st.form("source_request"):
        state = st.selectbox("State / territory", ["", *STATES], format_func=lambda s: s or "All available coverage", key="source_area")
        st.caption("NWS: upstream state filter. FEMA: delayed archive sample. MBTA: Massachusetts. Iowa DOT: Iowa.")
        chosen = []
        for group in (FAMILIES[:2], FAMILIES[2:]):
            for col, f in zip(st.columns(2), group, strict=True):
                if col.checkbox(NAMES[f], value=True, key="fetch_" + f):
                    chosen.append(f)
        submitted = st.form_submit_button("Get source data", type="primary")
    if submitted:
        if not chosen:
            st.warning("Select at least one source.")
        else:
            with st.spinner("Retrieving selected source samples..."):
                results = [cached_current(f, "" if f in COVERAGE and state in ("", COVERAGE[f]) else state) for f in chosen]
            st.session_state["source_results"] = results
            st.session_state["last_source_area"] = state
    results = st.session_state.get("source_results", [])
    if not results:
        st.caption("No retrieval requested yet.")
        return
    st.caption("Last request: " + (st.session_state.get("last_source_area") or "All coverage") + " · Up to 1,000 per current feed; 100 archive records · 5-minute shared cache")
    page_size=st.selectbox("Rows per page",[25,50,100,200],key="source_page_size")
    a,b,c = st.columns(3)
    a.metric("Sources requested",len(results))
    b.metric("Records visible",sum(len(r["records"]) for r in results))
    c.metric("Failures / partial",sum(r["status"] in ("ERROR","PARTIAL") for r in results))
    for result in results:
        f = result["family"]
        with st.container(border=True):
            st.subheader(NAMES[f])
            label = STATUS[result["status"]]
            if result["status"] == "ERROR":
                st.error(label)
            elif result["status"] == "SUCCESS":
                st.success(label)
            else:
                st.warning(label)
            st.caption(f"Checked: {result['checked_at']} · Inspected: {result['inspected']} · Rejected: {result['rejected']} · Excluded: {result['excluded']}")
            st.link_button("Original agency", LINKS[f])
            if result.get("truncated"):
                st.warning("Safety ceiling or archive page reached; not exhaustive.")
            for note in result["notes"]:
                st.caption(note)
            records = result["records"]
            if not records:
                continue
            query = st.text_input("Filter retrieved records", key="filter_" + f).strip().casefold()
            records = [r for r in records if query in (r["headline"] + " " + r["id"]).casefold()]
            if not records:
                st.caption("No retrieved records match the search.")
                continue
            pages=(len(records)+page_size-1)//page_size
            page_key="source_page_"+f
            if st.session_state.get(page_key,1) not in range(1,pages+1):
                st.session_state[page_key]=1
            page=st.selectbox("Results page",list(range(1,pages+1)),key=page_key) if pages>1 else 1
            st.caption(f"{len(records)} matching records · showing {(page-1)*page_size+1}–{min(page*page_size,len(records))}")
            records=records[(page-1)*page_size:page*page_size]
            st.dataframe([{"Title":r["headline"],"Event":r["event"],"Source time":r["source_time"],"Area":r["area"] or "Not supplied","Expires":r["expires"] or "Not supplied"} for r in records],hide_index=True,width="stretch")
            i = st.selectbox("Inspect record", range(len(records)),format_func=lambda j: records[j]["headline"],key="inspect_" + f)
            r = records[i]
            st.text(r["headline"])
            st.caption(r["time_kind"] + ": " + r["source_time"])
            st.caption("Effective: " + str(r["effective"] or "Not supplied") + " · Expires: " + str(r["expires"] or "Not supplied"))
            if r["description"]:
                st.text(r["description"])
            if r["instruction"]:
                st.markdown("**Source instructions**")
                st.text(r["instruction"])
            with st.expander("Source fields and provenance"):
                st.json(r["fields"])
                st.text("ID: " + r["id"])
                st.text("SHA256: " + r["sha256"])
                st.text("Source URL: " + str(r["source_url"]))
                st.json(r["references"])
            st.caption("Original source observation; not an AI interpretation or complete history.")
