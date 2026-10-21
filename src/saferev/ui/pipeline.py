"""Inspect and control bounded local research jobs from Streamlit."""

import json
import os
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

import streamlit as st

from saferev.claim_contract import Family
from saferev.research_contract import Method
from saferev.research_demo import AuthoredGateway, fixture_packet, make_permit
from saferev.research_model import LocalOllama, ModelConfig
from saferev.research_store import ResearchStore
from saferev.ui.qualification_history import render_qualification_history

ROOT = Path(__file__).resolve().parents[3]


def research_directory() -> Path:
    return Path(os.environ.get("SAFEREV_RESEARCH_DIR", str(ROOT / "data" / "research_pipeline")))


def launch_worker(database: Path, *, fixture: bool, config: Path, max_seconds: int = 180) -> Path:
    folder = database.parent / "worker_runs"
    folder.mkdir(parents=True, exist_ok=True)
    log_path = folder / f"{datetime.now(UTC):%Y%m%dT%H%M%SZ}-{uuid4().hex[:8]}.log"
    command = [
        sys.executable,
        "-m",
        "saferev.research_worker",
        "--database",
        str(database),
        "--max-jobs",
        "1",
        "--max-seconds",
        str(max_seconds),
        "--resume",
    ]
    command += ["--fixture-gateway"] if fixture else ["--config", str(config)]
    with log_path.open("xb") as log:
        process = subprocess.Popen(command, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT)
    st.session_state["research_worker_pid"] = process.pid
    return log_path


def render_pipeline() -> None:
    st.subheader("Persistent revision pipeline")
    st.caption(
        "Isolated local research catalog · software demonstration and benchmark readiness "
        "are tracked separately. Reserved benchmark sources are not loaded here."
    )
    render_qualification_history()
    engine = st.radio("Pipeline engine", ["Authored walkthrough", "Local Ollama"], horizontal=True)
    fixture = engine == "Authored walkthrough"
    directory = research_directory()
    database = directory / ("authored.sqlite" if fixture else "ollama.sqlite")
    config_path = directory / "model_config.json"
    family: Family = st.selectbox("Walkthrough source family", ["NWS", "IPAWS", "GTFS_RT", "WZDX"])
    method: Method = st.selectbox(
        "Comparison method",
        ["structured", "direct", "preserve-all", "metadata-only", "replace-all-offline"],
    )
    st.info(
        "The walkthrough uses authored source fields for all four families. Its judgments "
        "are demonstration results, not benchmark labels or measured accuracy."
    )
    if st.button("Queue source update", key="pipeline_queue"):
        try:
            packet = fixture_packet(family)
            configuration = (
                AuthoredGateway().configuration()
                if fixture
                else LocalOllama(
                    ModelConfig.model_validate_json(config_path.read_bytes())
                ).configuration()
            )
            store = ResearchStore(database)
            catalog_id = f"{family}-{method}-{uuid4().hex[:10]}"
            store.create_catalog(catalog_id, packet.prior_claims)
            job_id = store.enqueue(packet, make_permit(packet, catalog_id, method, configuration))
            st.success(f"Queued {job_id[:12]} in an isolated catalog")
        except (OSError, ValueError) as error:
            st.error(str(error))
    if not database.exists():
        st.info("Queue a source update to create the persistent research catalog and job ledger.")
        return
    store = ResearchStore(database)
    run, stop, refresh = st.columns(3)
    if run.button("Run next job", key="pipeline_run"):
        try:
            if not fixture and not config_path.exists():
                raise ValueError("Pinned local model_config.json is missing")
            log_path = launch_worker(database, fixture=fixture, config=config_path)
            st.success(f"Bounded worker launched; log: {log_path.name}")
        except (OSError, ValueError) as error:
            st.error(str(error))
    if stop.button("Stop after current job", key="pipeline_stop"):
        store.request_stop(True)
        st.info("Stop requested. The current job keeps its configured deadline.")
    refresh.button("Refresh pipeline", key="pipeline_refresh")
    jobs = store.jobs()
    st.write(
        {
            status: sum(j.status == status for j in jobs)
            for status in sorted({j.status for j in jobs})
        }
    )
    selected = st.selectbox(
        "Research job",
        jobs,
        format_func=lambda j: (
            f"{j.packet.context.current_source.family} · {j.method} · {j.status} · {j.job_id[:12]}"
        ),
    )
    if selected is None:
        return
    st.write(f"Status: {selected.status}")
    with st.expander("Source evidence and prior scoped claims"):
        st.json(selected.packet.model_dump(mode="json"))
    for stage, label in (
        ("extract", "Current claim extraction"),
        ("direct", "Direct proposal"),
        ("propose", "Structured proposal"),
        ("review", "Separate silver review"),
    ):
        artifact = store.artifact(selected.job_id, stage)
        if artifact is not None:
            with st.expander(label):
                st.json(artifact)
    with st.expander("Validation result and before/after history", expanded=True):
        st.json(selected.outcome)
        transition = store.transition(selected.job_id)
        if transition:
            st.json(
                {
                    key: json.loads(value)
                    if key in {"before_json", "after_json"} and isinstance(value, str)
                    else value
                    for key, value in transition.items()
                }
            )
    with st.expander("Raw attempts and failures"):
        for attempt in store.attempts(selected.job_id):
            st.json(attempt)
            st.download_button(
                f"Download raw {attempt['stage']} response",
                store.raw(str(attempt["id"])),
                file_name=f"{attempt['id']}.raw",
                key=f"raw-{attempt['id']}",
            )
