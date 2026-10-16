"""SafeRev alert workspace: source records, evidence-backed analysis and audit history."""

from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import cast

import streamlit as st

from saferev.ollama_client import DEFAULT_MODEL, OllamaClientError, analyze_alert, available_models
from saferev.pipeline_ui import render_pipeline
from saferev.research_ui import render_research
from saferev.schemas import AnalysisRecord, NormalizedMessage
from saferev.sources import SOURCES, SourceBatch, SourceError, SourceSpec, fetch_source
from saferev.storage import (
    StorageError,
    message_fingerprint,
    recent_analyses,
    save_analysis,
)

ROOT = Path(__file__).resolve().parent
DATABASE = ROOT / "data" / "saferev.db"
RAW_DIR = ROOT / "data" / "raw"


@dataclass
class Workspace:
    batches: dict[str, SourceBatch] = field(default_factory=dict)
    errors: dict[str, str] = field(default_factory=dict)
    results: dict[str, AnalysisRecord] = field(default_factory=dict)
    models: list[str] = field(default_factory=list)
    model_status: str = "Not checked"


def initialize() -> Workspace:
    if "workspace" not in st.session_state:
        st.session_state.workspace = Workspace()
    return cast(Workspace, st.session_state.workspace)


def style_page() -> None:
    st.html("""<style>
    .stApp {background:#f5f7fb; color:#14253d;}
    .block-container {padding-top:2.2rem; max-width:1440px;}
    [data-testid="stSidebar"] {background:#eaf0f7;}
    h1,h2,h3 {letter-spacing:-.025em; color:#102843;}
    [data-testid="stMetric"] {background:white; border:1px solid #dce5ed;
      padding:16px 20px; border-radius:12px;}
    [data-testid="stVerticalBlockBorderWrapper"] {border-radius:12px;}
    .stButton > button[kind="primary"] {background:#087f8c; border-color:#087f8c;}
    .stTabs [data-baseweb="tab"] {font-weight:600;}
    </style>""")


def fetch_into_workspace(
    workspace: Workspace,
    spec: SourceSpec,
    endpoint: str,
    state: str,
    limit: int,
) -> None:
    try:
        batch = fetch_source(spec.key, RAW_DIR, endpoint=endpoint, state_code=state, limit=limit)
        workspace.batches[spec.key] = batch
        workspace.errors.pop(spec.key, None)
    except SourceError as error:
        workspace.errors[spec.key] = str(error)


def render_sidebar(workspace: Workspace) -> None:
    with st.sidebar:
        st.markdown("### Source controls")
        selected = st.selectbox("Source", SOURCES, format_func=lambda s: s.title, key="source")
        st.caption(selected.note)
        state = st.text_input(
            "NWS state filter",
            value="TX",
            max_chars=2,
            help="Applies only to NWS. Blank queries nationwide.",
        )
        limit = st.select_slider("Records per source", options=[1, 3, 5, 10, 20], value=5)
        endpoints: dict[str, str] = {}
        with st.expander("Agency feed configuration"):
            for spec in SOURCES:
                if spec.key in {"GTFS", "WZDX"}:
                    endpoints[spec.key] = st.text_input(
                        f"{spec.category} HTTPS feed",
                        value=spec.endpoint,
                        key=f"url_{spec.key}",
                    )
            st.caption("GTFS: service-alert protobuf. WZDx: version 4 road-event GeoJSON.")
        if st.button("Fetch selected source", type="primary", width="stretch"):
            with st.spinner(f"Fetching {selected.title}…"):
                fetch_into_workspace(
                    workspace,
                    selected,
                    endpoints.get(selected.key, selected.endpoint),
                    state,
                    limit,
                )
        if st.button("Fetch all four sources", width="stretch"):
            with st.status("Fetching source snapshots…", expanded=True) as status:
                for spec in SOURCES:
                    st.write(spec.title)
                    fetch_into_workspace(
                        workspace, spec, endpoints.get(spec.key, spec.endpoint), state, limit
                    )
                status.update(label="Source checks complete", state="complete", expanded=False)
        st.caption("Refresh is manual. Results are bounded snapshots, not every alert in a region.")
        st.divider()
        st.markdown("### Local model")
        st.text_input("Ollama model", value=DEFAULT_MODEL, key="model")
        if st.button("Check Ollama", width="stretch"):
            try:
                workspace.models = available_models()
                workspace.model_status = "Connected"
            except OllamaClientError as error:
                workspace.model_status = str(error)
                workspace.models = []
        st.caption(workspace.model_status)
        if workspace.models:
            st.caption("Installed: " + ", ".join(workspace.models))


def render_overview(workspace: Workspace) -> None:
    st.caption("SAFEREV / PUBLIC-SAFETY RESEARCH")
    st.title("Understand the alert. Keep the evidence.")
    st.write("Explore weather, emergency, transit and road issues with source-linked LLM findings.")
    cols = st.columns(4)
    for col, spec in zip(cols, SOURCES, strict=True):
        batch = workspace.batches.get(spec.key)
        count = len(batch.messages) if batch else 0
        status = (
            "Fetch failed"
            if spec.key in workspace.errors
            else ("Snapshot loaded" if batch else "Not fetched")
        )
        col.metric(spec.category, f"{count} alerts", delta=status, delta_color="off")
    st.write("")


def source_status(message: NormalizedMessage) -> str:
    now = datetime.now(UTC)
    if message.archived:
        return "Archived record"
    if message.expires_at and message.expires_at < now:
        return "Source window expired"
    if message.effective_at and message.effective_at > now:
        return "Scheduled / future"
    periods = message.structured_fields.get("active_period")
    if message.source == "GTFS" and isinstance(periods, list) and len(periods) > 1:
        return "Multiple service windows — see source details"
    return "Fetched snapshot — verify source window"


def render_source_record(message: NormalizedMessage) -> None:
    st.caption(f"{message.source}  /  {message.event_type}")
    st.subheader(message.headline or message.event_type)
    if message.message_type == "Cancel" and message.structured_fields.get("info_present") is False:
        st.warning(
            "CAP cancellation without an info block: inspect its declared references and raw "
            "header. No alert body is available for LLM analysis."
        )
    st.caption(source_status(message))
    left, right = st.columns(2)
    left.markdown("**Affected area / service**")
    left.write(message.area_description or "See routes/stops in structured details")
    right.markdown("**Source severity**")
    right.write(message.severity or "Not supplied")
    st.caption(f"Source timestamp: {message.sent_at.isoformat()}")
    if message.effective_at or message.expires_at:
        st.caption(
            f"From {message.effective_at or 'unspecified'} · Until "
            f"{message.expires_at or 'unspecified'}"
        )
    with st.expander("Read the source message", expanded=True):
        st.text(message.description or message.headline or "No description supplied.")
        if message.instruction:
            st.markdown("**Official instructions**")
            st.text(message.instruction)
    with st.expander("Structured details & provenance"):
        st.json(message.structured_fields)
        st.caption(f"Message ID: {message.message_id}")
        if message.references:
            st.write("Explicit references", message.references)
        st.caption(f"Raw file: {message.raw_path}")
        st.caption(f"Snapshot fingerprint: {message_fingerprint(message)}")
        st.caption(f"Feed: {message.source_url}")
        st.download_button(
            "Download normalized record",
            message.model_dump_json(indent=2),
            file_name="saferev-source.json",
            mime="application/json",
        )


def render_analysis(record: AnalysisRecord, key: str) -> None:
    st.caption(f"{record.model} · {record.created_at.strftime('%Y-%m-%d %H:%M UTC')}")
    source = NormalizedMessage.model_validate_json(record.source_json)
    st.caption(f"Based on source timestamp: {source.sent_at.isoformat()}")
    if source.archived:
        st.warning(
            "Historical record: this analysis describes the archived message, "
            "not current conditions."
        )
    elif source.expires_at and source.expires_at < datetime.now(UTC):
        st.warning("The source time window has expired. This is a historical analysis.")
    st.write(record.analysis.summary)
    for finding in record.analysis.findings:
        with st.container(border=True):
            st.markdown(f"**{finding.issue}**")
            st.write(finding.explanation)
            st.caption("SOURCE EVIDENCE · EXACT MATCH")
            st.text(finding.evidence_span)
    if record.analysis.uncertainty:
        st.warning(record.analysis.uncertainty)
    st.caption(
        "Excerpt matching verifies the quotation, not the model’s interpretation. "
        "Review against the source before relying on it."
    )
    st.download_button(
        "Download analysis + source",
        record.model_dump_json(indent=2),
        file_name="saferev-analysis.json",
        mime="application/json",
        key=key,
    )


def run_analysis(workspace: Workspace, message: NormalizedMessage) -> None:
    model = str(st.session_state.model).strip()
    if not model:
        st.error("Enter an installed Ollama model name.")
        return
    try:
        with st.spinner("Reading this alert with the local model…"):
            analysis = analyze_alert(message, model=model)
            record = save_analysis(message, analysis, model, DATABASE)
        # Commit to the UI only after the analysis and its source snapshot are saved.
        if len(workspace.results) >= 100:
            workspace.results.pop(next(iter(workspace.results)))
        workspace.results[message_fingerprint(message)] = record
    except (OllamaClientError, StorageError, ValueError) as error:
        st.error(str(error))
        st.caption("No result was saved for this attempt. The source record is still available.")


def render_alerts(workspace: Workspace) -> None:
    if not workspace.batches:
        st.info("Start with Fetch selected source, or fetch all four to explore different issues.")
        for spec in SOURCES:
            with st.container(border=True):
                st.markdown(f"**{spec.category} · {spec.title}**")
                st.caption(spec.note)
        return
    batches = list(workspace.batches.values())
    source = st.selectbox("Browse fetched source", [b.source for b in batches], key="browse_source")
    batch = workspace.batches[source]
    st.caption(
        f"Fetched {batch.fetched_at.strftime('%Y-%m-%d %H:%M:%S UTC')} · "
        f"{batch.inspected} inspected · {len(batch.messages)} available"
    )
    if source in workspace.errors:
        st.warning("Latest refresh failed. Showing the previous successful snapshot.")
    for warning in batch.warnings:
        st.info(warning)
    if not batch.messages:
        return
    indexed = {message_fingerprint(m): m for m in batch.messages}
    selection = st.selectbox(
        "Select an issue",
        list(indexed),
        format_func=lambda k: (indexed[k].headline or indexed[k].message_id)[:160],
        key="alert",
    )
    message = indexed[selection]
    left, right = st.columns([1.1, 1], gap="large")
    with left:
        render_source_record(message)
    with right:
        st.subheader("LLM analysis")
        st.caption("A focused reading of the selected source, with evidence for each finding.")
        header_only_cancel = (
            message.message_type == "Cancel"
            and message.structured_fields.get("info_present") is False
        )
        if st.button("Analyze selected alert", type="primary", disabled=header_only_cancel):
            run_analysis(workspace, message)
        record = workspace.results.get(selection)
        if record:
            render_analysis(record, "current_analysis_download")
        else:
            st.info(
                "Select Analyze to generate findings for this record. Nothing is generated "
                "automatically when you switch alerts."
            )


def render_connections(workspace: Workspace) -> None:
    st.subheader("API connections")
    st.caption(
        "Status describes the last manual fetch. A successful response is not a freshness check."
    )
    for spec in SOURCES:
        with st.container(border=True):
            st.markdown(f"**{spec.title}**")
            batch = workspace.batches.get(spec.key)
            st.caption(spec.note)
            st.code(batch.endpoint if batch else spec.endpoint, language=None)
            if spec.key in workspace.errors:
                st.error(workspace.errors[spec.key])
            elif batch:
                st.success(
                    f"Fetched {len(batch.messages)} records at {batch.fetched_at.isoformat()}"
                )
            else:
                st.write("Not fetched this session")
    st.info(
        "FEMA is a delayed archive and may repeat NWS alerts. Cross-source records retain their "
        "provenance; matching text alone is not used to merge distinct alerts."
    )


def render_history() -> None:
    st.subheader("Saved analyses")
    try:
        records = recent_analyses(DATABASE)
    except StorageError as error:
        st.error(str(error))
        return
    if not records:
        st.info("Successful analyses appear here with the exact source snapshot used.")
        return
    record = st.selectbox(
        "Recent analysis",
        records,
        format_func=lambda r: (
            f"{r.created_at:%m/%d %H:%M} · {r.source} · {r.analysis.summary[:90]}"
        ),
    )
    st.caption(f"Source snapshot: {record.source_sha256}")
    render_analysis(record, "history_analysis_download")
    with st.expander("Source used for this analysis"):
        st.json(record.source_json)


def main() -> None:
    st.set_page_config(page_title="SafeRev | Alert intelligence", page_icon="◈", layout="wide")
    style_page()
    workspace = initialize()
    render_sidebar(workspace)
    render_overview(workspace)
    alerts, connections, history, research, pipeline = st.tabs(
        ["Alert workspace", "API connections", "Analysis history", "Revision research", "Pipeline"]
    )
    for error in workspace.errors.values():
        st.error(error)
    with alerts:
        render_alerts(workspace)
    with connections:
        render_connections(workspace)
    with history:
        render_history()
    with research:
        messages = [message for batch in workspace.batches.values() for message in batch.messages]
        render_research(messages)
    with pipeline:
        render_pipeline()


if __name__ == "__main__":
    main()
