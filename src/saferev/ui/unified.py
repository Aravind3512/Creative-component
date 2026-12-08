"""Read-only public Streamlit interface; no collection or execution authority."""

import os
from collections.abc import Callable, Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import cast

import streamlit as st

from saferev.operations.contracts import FAMILIES, PublicSnapshot, PublishedRecord
from saferev.operations.publication import read_snapshot, read_supabase_snapshot
from saferev.ui.experiment_results import render_historical_results
from saferev.ui.monitor import render_monitor, render_monitor_summary, render_worklog
from saferev.ui.source_browser import render_sources

NAMES = {
    "NWS": "NWS Weather",
    "IPAWS": "FEMA Emergency Archive",
    "GTFS": "MBTA Transit",
    "WZDX": "Iowa Work Zones",
}
SOURCE_INFO = {
    "NWS": (
        "Weather warnings and advisories",
        "https://www.weather.gov/documentation/services-web-alerts",
    ),
    "IPAWS": (
        "Delayed archive, not live emergency dispatch",
        (
            "https://www.fema.gov/emergency-managers/practitioners/integrated-"
            "public-alert-warning-system"
        ),
    ),
    "GTFS": ("Boston-area transit service alerts", "https://www.mbta.com/alerts"),
    "WZDX": ("Iowa road work and traffic restrictions", "https://511ia.org/"),
}
PAGES = (
    "Overview",
    "Source monitoring",
    "Source browser",
    "Alert explorer",
    "Change details",
    "Methods & results",
    "Processing status",
)
PAGE_NAMES = dict(
    zip(
        PAGES,
        (
            "Overview",
            "Monitor alerts",
            "Explore sources",
            "Published results",
            "Compare revisions",
            "LLM analysis",
            "System status",
        ),
        strict=True,
    )
)
STATUS = {
    "PENDING": "Awaiting analysis",
    "RUNNING": "Processing",
    "APPLIED": "Change recorded",
    "PRESERVED": "Prior state preserved",
    "DEFERRED": "Decision deferred",
    "REJECTED": "Proposal rejected",
    "FAILED": "Processing failed",
}
JUDGMENTS = ("All fields", "Proposed change", "Proposed preservation", "Deferred", "Not assessed")


def _load(path: str, url: str, key: str) -> PublicSnapshot:
    # File mode and auto mode retain explicit local-snapshot precedence.
    if path:
        return read_snapshot(Path(path))
    if url or key:
        if not url or not key:
            raise ValueError("Incomplete hosted projection settings")
        return read_supabase_snapshot(url, key)
    return PublicSnapshot(generated_at=datetime.now(UTC))


cached_load = cast(
    Callable[[str, str, str], PublicSnapshot], st.cache_data(ttl=60, show_spinner=False)(_load)
)


def _time(value: datetime | None) -> str:
    return value.astimezone(UTC).strftime("%b %d, %Y · %H:%M UTC") if value else "Not available"


def _status(record: PublishedRecord) -> str:
    return STATUS[record.status]


def _filter(
    records: Sequence[PublishedRecord],
    families: Sequence[str],
    query: str,
    status: str = "All statuses",
) -> list[PublishedRecord]:
    term = query.strip().casefold()
    return sorted(
        (
            r
            for r in records
            if r.family in families
            and (status == "All statuses" or r.status == status)
            and (not term or term in (r.headline + " " + r.native_id).casefold())
        ),
        key=lambda r: (r.source_time, r.collected_at, r.job_id),
        reverse=True,
    )


def _rows(record: PublishedRecord, judgment: str = "All fields") -> list[dict[str, str]]:
    keys = (
        set(record.prior)
        | set(record.source_fields)
        | set(record.recorded)
        | set(record.changed)
        | set(record.preserved)
        | set(record.deferred)
    )
    rows = []
    for key in sorted(keys):
        proposed = (
            "Proposed change"
            if key in record.changed
            else "Proposed preservation"
            if key in record.preserved
            else "Deferred"
            if key in record.deferred
            else "Not assessed"
        )
        if judgment != "All fields" and judgment != proposed:
            continue
        rows.append(
            {
                "Field": key.replace("_", " ").capitalize(),
                "Previous": record.prior.get(key, "Not established"),
                "Source update": record.source_fields.get(key, "Not supplied"),
                "Recorded state": record.recorded.get(key, "Not established"),
                "Proposal": proposed,
            }
        )
    return rows


def _go(page: str, job_id: str | None = None, family: str | None = None) -> None:
    st.session_state.public_page = page
    if family is not None:
        st.session_state.public_sources = [family]
        st.session_state.public_search = ""
        st.session_state.public_status = "All statuses"
    if job_id is not None:
        st.session_state.public_record = job_id
        st.session_state.public_status = "All statuses"


def _clear_filters() -> None:
    st.session_state.public_sources = list(FAMILIES)
    st.session_state.public_search = ""
    st.session_state.public_status = "All statuses"


def _empty(snapshot: PublicSnapshot, records: Sequence[PublishedRecord]) -> bool:
    if not snapshot.records:
        st.info(
            "No data has been published yet. This does not mean there are no "
            "alerts at the original sources."
        )
        st.button(
            "Check publication status",
            key="empty_status",
            on_click=_go,
            args=("Processing status",),
        )
        return True
    if not records:
        st.info("No published versions match these filters.")
        st.button("Clear filters", key="empty_reset", on_click=_clear_filters)
        return True
    return False


def _source_cards(snapshot: PublicSnapshot) -> None:
    st.subheader("Source coverage")
    st.caption(
        "Configured sources · counts refer only to the current published "
        "snapshot, not live feed health."
    )
    for offset in (0, 2):
        for col, family in zip(st.columns(2), FAMILIES[offset : offset + 2], strict=True):
            with col, st.container(border=True):
                st.markdown(f"**{NAMES[family]}**")
                st.caption(SOURCE_INFO[family][0])
                records = [r for r in snapshot.records if r.family == family]
                st.metric("Published versions", len(records))
                latest = max((r.collected_at for r in records), default=None)
                st.caption("Latest retained collection: " + _time(latest))
                if not records:
                    st.caption("No published coverage yet; feed availability unknown.")
                a, b = st.columns(2)
                a.button(
                    "Browse",
                    key=f"source_{family}",
                    on_click=_go,
                    args=("Alert explorer", None, family),
                    width="stretch",
                )
                b.link_button("Source website", SOURCE_INFO[family][1], width="stretch")


def _record_card(record: PublishedRecord, key: str) -> None:
    with st.container(border=True):
        st.caption(f"{NAMES[record.family]} · {_status(record)} · {record.lifecycle.title()}")
        st.text(record.headline or "Untitled source version")
        st.caption("Source: " + _time(record.source_time))
        if record.status == "APPLIED":
            changed = [
                k.replace("_", " ")
                for k in sorted(set(record.recorded) | set(record.prior))
                if record.recorded.get(k) != record.prior.get(k)
            ]
            st.text("Recorded changes: " + (", ".join(changed) or "None shown"))
        elif record.changed:
            st.caption("Proposed changes only; see the recorded state in details.")
        st.button(
            "View change details", key=key, on_click=_go, args=("Change details", record.job_id)
        )


def _overview_actions() -> None:
    a, b, c = st.columns(3)
    a.button(
        "Monitor alerts",
        key="top_monitor",
        on_click=_go,
        args=("Source monitoring",),
        width="stretch",
    )
    b.button(
        "Compare revisions",
        key="top_compare",
        on_click=_go,
        args=("Change details",),
        width="stretch",
    )
    c.button(
        "Inspect LLM results",
        key="top_analysis",
        on_click=_go,
        args=("Methods & results",),
        type="primary",
        width="stretch",
    )


def _overview(snapshot: PublicSnapshot, records: list[PublishedRecord]) -> None:
    st.subheader("Understand what the update changes")
    st.write(
        "Follow source observations through scoped proposals, separate verification, "
        "and a recorded host decision."
    )
    a, b, c = st.columns(3)
    a.metric("Published research versions", len(snapshot.records))
    b.metric("Runtime", snapshot.qualification.replace("_", " ").title())
    c.metric("Study", snapshot.study_status.replace("_", " ").title())
    st.caption("Source observations above are independent of qualified AI results.")
    with st.container(border=True):
        st.markdown("**Explore the research**")
        st.write(
            "Two historical controlled cases contain four real saved LLM responses. "
            "Inspect the proposal, separate verification and host outcome, "
            "or walk through the original revision demonstration."
        )
        st.caption(
            "Historical development evidence · zero applied changes · "
            "semantic accuracy not measured"
        )
    a, b, c = st.columns(3)
    a.button(
        "Monitor alerts",
        key="hero_monitor",
        on_click=_go,
        args=("Source monitoring",),
        type="primary",
        width="stretch",
    )
    b.button(
        "Explore sources",
        key="hero_browse",
        on_click=_go,
        args=("Source browser",),
        width="stretch",
    )
    c.button(
        "LLM analysis",
        key="hero_methods",
        on_click=_go,
        args=("Methods & results",),
        width="stretch",
    )
    if records:
        with st.expander("Latest published research versions"):
            for i, r in enumerate(records[:5]):
                _record_card(r, f"recent_{i}")
    else:
        st.info(
            "No qualified research results have been published yet. See AI "
            "analysis & study for the original research workflow and clearly "
            "labeled demonstrations."
        )


def _explorer(snapshot: PublicSnapshot, records: list[PublishedRecord]) -> None:
    st.title("Browse alerts")
    st.write("Find a retained source version, then open its change details and original source.")
    if _empty(snapshot, records):
        return
    sort = st.selectbox(
        "Sort by",
        ("Newest source time", "Newest collection time", "Oldest source time"),
        key="public_sort",
    )
    if sort == "Newest collection time":
        records = sorted(records, key=lambda r: r.collected_at, reverse=True)
    elif sort == "Oldest source time":
        records = list(reversed(records))
    st.caption(f"{len(records)} matching versions · times shown in UTC")
    view = st.radio("Display", ("List", "Table"), horizontal=True, key="public_view")
    if view == "Table":
        st.dataframe(
            [
                {
                    "Source": NAMES[r.family],
                    "Title": r.headline,
                    "Source ID": r.native_id,
                    "Status": _status(r),
                    "Source time": _time(r.source_time),
                    "Collected": _time(r.collected_at),
                    "Analyzed": _time(r.analyzed_at),
                }
                for r in records
            ],
            hide_index=True,
            width="stretch",
        )
        ids = {r.job_id: r for r in records}
        selected = st.selectbox(
            "Choose a version to inspect",
            list(ids),
            format_func=lambda x: (
                f"{NAMES[ids[x].family]} · {ids[x].headline[:80]} · {_time(ids[x].source_time)}"
            ),
            key="table_choice",
        )
        st.button(
            "Open selected version",
            type="primary",
            key="table_open",
            on_click=_go,
            args=("Change details", selected),
        )
    else:
        pages = (len(records) + 9) // 10
        page = (
            st.selectbox("Page", list(range(1, pages + 1)), key="public_list_page")
            if pages > 1
            else 1
        )
        for i, r in enumerate(records[(page - 1) * 10 : page * 10]):
            _record_card(r, f"browse_{page}_{i}")


def _detail(record: PublishedRecord) -> None:
    st.caption(f"{NAMES[record.family]} · {record.lifecycle.title()} · {_status(record)}")
    st.text(record.headline or "Untitled source version")
    if record.archived:
        st.info("IPAWS archive · publication is delayed. Not a live emergency dispatch feed.")
    a, b, c = st.columns(3)
    a.caption("Source time")
    a.write(_time(record.source_time))
    b.caption("Collected by SafeRev")
    b.write(_time(record.collected_at))
    c.caption("Analysis time")
    c.write(_time(record.analyzed_at))
    st.link_button("Open original source", record.source_url)
    if record.status in {"DEFERRED", "REJECTED", "FAILED", "PENDING", "RUNNING"}:
        st.info(
            "Do not treat proposed changes as recorded or verified facts. "
            "Inspect the actual recorded state below."
        )
    compare, decision, provenance = st.tabs(
        ["Field comparison", "Analysis & verification", "Source & evidence"]
    )
    with compare:
        st.caption(
            "Previous = retained prior state; Source update = observed fields;"
            " Recorded state = guarded system outcome. Proposal is not an "
            "approval."
        )
        judgment = st.selectbox("Show fields", JUDGMENTS, key="public_judgment")
        rows = _rows(record, judgment)
        if rows:
            st.dataframe(rows, hide_index=True, width="stretch")
        else:
            st.info("No fields match this selection.")
    with decision:
        st.subheader("Annotation")
        st.text(record.reason or "No annotation published")
        st.subheader("Separate verification")
        st.write(record.verification.title() if record.verification else "Not completed")
        if record.verification_reason:
            st.text(record.verification_reason)
        st.caption(
            "Agreement between model passes is not independent proof of "
            "accuracy. Original source information remains authoritative."
        )
    with provenance:
        st.caption("Source identifier")
        st.text(record.native_id)
        st.caption("Source scope")
        if record.scope:
            st.json(record.scope)
        else:
            st.caption("No scope fields supplied.")
        with st.expander("Full published record (JSON)"):
            st.json(record.model_dump(mode="json"))
        st.download_button(
            "Download this public record",
            record.model_dump_json(indent=2),
            file_name="saferev-record.json",
            mime="application/json",
            key="download_record",
        )


def _changes(snapshot: PublicSnapshot, records: list[PublishedRecord]) -> None:
    st.title("What changed")
    st.write("Compare previous information, the source update and the final recorded state.")
    if _empty(snapshot, records):
        return
    ids = {r.job_id: r for r in records}
    if st.session_state.get("public_record") not in ids:
        st.session_state.public_record = next(iter(ids))
    selected = st.selectbox(
        "Select retained version",
        list(ids),
        key="public_record",
        format_func=lambda x: (
            f"{NAMES[ids[x].family]} · {ids[x].headline[:80]} · {_time(ids[x].source_time)}"
        ),
    )
    record = ids[selected]
    _detail(record)
    st.subheader("Retained version history")
    history = sorted(
        (
            r
            for r in snapshot.records
            if r.entity_key == record.entity_key and r.family == record.family
        ),
        key=lambda r: r.source_time,
    )
    st.caption("Only published versions are shown; this may not be a complete source history.")
    st.dataframe(
        [
            {
                "Source time": _time(r.source_time),
                "Collected": _time(r.collected_at),
                "Status": _status(r),
                "Proposed changes": ", ".join(r.changed) or "None",
            }
            for r in history
        ],
        hide_index=True,
        width="stretch",
    )


def _methods(snapshot: PublicSnapshot | None) -> None:
    st.title("LLM analysis")
    st.write("Can language models understand what an update actually changes?")
    with st.expander("Live analysis qualification and publication status"):
        a, b, c = st.columns(3)
        a.metric(
            "Runtime qualification",
            snapshot.qualification.replace("_", " ").title() if snapshot else "Unavailable",
        )
        b.metric(
            "Published analyzed versions",
            sum(
                r.analyzed_at is not None and r.material == "OPERATIONAL_CAPTURE"
                for r in snapshot.records
            )
            if snapshot
            else "Unavailable",
        )
        c.metric(
            "Study", snapshot.study_status.replace("_", " ").title() if snapshot else "Unavailable"
        )
    if snapshot is None:
        st.warning(
            "Research publication unavailable. Historical controlled-case responses "
            "and the original demonstration remain accessible."
        )
    elif snapshot.qualification != "QUALIFIED":
        st.info(
            "No qualified operational LLM analysis is available. Saved historical "
            "model responses below are separate development evidence."
        )
    view = st.radio(
        "Analysis view",
        [
            "Historical model results",
            "Published AI results",
            "Original demo workflow",
            "Evaluation & methods",
        ],
        horizontal=True,
        key="ai_view",
    )
    if view == "Historical model results":
        render_historical_results()
    elif view == "Published AI results":
        records = (
            [
                r
                for r in snapshot.records
                if r.analyzed_at is not None and r.material == "OPERATIONAL_CAPTURE"
            ]
            if snapshot
            else []
        )
        if snapshot is None:
            st.warning(
                "Research publication unavailable. No LLM result can be verified; "
                "the demonstration and methods remain accessible."
            )
        elif not records or snapshot.qualification != "QUALIFIED":
            st.info(
                "No qualified operational LLM analysis is available. Source "
                "observations and deterministic differences remain available; no "
                "model result is generated here."
            )
            st.caption(
                "Nova V1–V3 qualification attempts failed. No automatic inference "
                "or model provider is running on this public site."
            )
            st.markdown(
                "**Analysis stages:** Source evidence → LLM proposal → separate "
                "verification → host decision → recorded state."
            )
            st.button(
                "Inspect the original demonstration",
                on_click=lambda: st.session_state.update(ai_view="Original demo workflow"),
                key="llm_demo_open",
            )
        else:
            ids = {r.job_id: r for r in records}
            selected = st.selectbox(
                "Analyzed version",
                list(ids),
                format_func=lambda k: NAMES[ids[k].family] + " · " + ids[k].headline,
                key="ai_record",
            )
            _detail(ids[selected])
    elif view == "Original demo workflow":
        st.warning(
            "AUTHORED ILLUSTRATION FROM DEMO 2 · No model inference or operational mutation."
        )
        st.markdown(
            "**Input update:** Work now ends at 20:00 and a new detour is "
            "open. Existing catalog: Bridge A, eastbound, end time 18:00."
        )
        st.dataframe(
            [
                {
                    "Decision": "ADD",
                    "Prior": "No detour claim",
                    "New evidence": "New detour is open",
                    "Outcome": "Candidate new claim",
                },
                {
                    "Decision": "REVISE",
                    "Prior": "End 18:00",
                    "New evidence": "End 20:00",
                    "Outcome": "Revise declared end",
                },
                {
                    "Decision": "RETAIN",
                    "Prior": "Bridge A, eastbound",
                    "New evidence": "No supported location change",
                    "Outcome": "Keep scoped location",
                },
                {
                    "Decision": "UNRESOLVED",
                    "Prior": "Actual reopening unknown",
                    "New evidence": "No confirmation",
                    "Outcome": "Defer",
                },
            ],
            hide_index=True,
            width="stretch",
        )
        st.caption(
            "Illustration of the four original claim decisions. An ADD "
            "candidate is not permission to apply a mutation."
        )
        st.markdown(
            "**Guarded transaction:** source evidence → scoped proposal → "
            "separate verification → host validation → before/after receipt."
        )
        st.caption(
            "Demo 1 used a controlled transaction; Demo 2 added source "
            "relationships, scoped claims, persistent history and scorecards."
        )
        st.subheader("Retained Demo 2 real-source comparison")
        st.caption(
            "Saved Iowa DOT development pair documented in the original "
            "presentation; deterministic source report, no LLM annotation or "
            "verification."
        )
        st.dataframe(
            [
                {
                    "Field": "Estimated start (UTC)",
                    "Earlier": "2026-10-19 13:00",
                    "Later": "2026-10-14 13:00",
                },
                {
                    "Field": "Estimated end (UTC)",
                    "Earlier": "2026-10-22 23:00",
                    "Later": "2026-10-16 23:00",
                },
                {"Field": "Vehicle impact", "Earlier": "All lanes open", "Later": "All lanes open"},
                {"Field": "Event status", "Earlier": "Not supplied", "Later": "Not supplied"},
            ],
            hide_index=True,
            width="stretch",
        )
        st.caption(
            "Six observations contained two distinct versions. Declared "
            "estimates are not confirmed work start/end; no real-domain "
            "application is claimed."
        )
        with st.expander("Earlier model experiments — Demo 2"):
            st.dataframe(
                [
                    {
                        "Experiment": "O1",
                        "Observed": (
                            "Two authored cases / four calls; host rejected a non-executable "
                            "proposed replacement despite supportive verification"
                        ),
                    },
                    {
                        "Experiment": "Q2",
                        "Observed": (
                            "Annotation timed out; zero response bytes; verification not dispatched"
                        ),
                    },
                    {"Experiment": "C2", "Observed": "HTTP 401 authentication failure"},
                ],
                hide_index=True,
                width="stretch",
            )
            st.caption(
                "Historical development outcomes documented in the presentation, "
                "not final model accuracy."
            )
        st.link_button(
            "Original Demo 2 speaker notes",
            (
                "https://github.com/Aravind3512/Creative-component/blob/13f39ca5d5"
                "30c075cf8a25e4c597c82797a3918b/deliverables/SafeRev_Current_2026-"
                "12-04/documents/presentation/SC_CC_1_demo2_speaker_notes.md"
            ),
        )
    else:
        st.subheader("Comparison methods")
        st.dataframe(
            [
                {"Method": n, "Purpose": d}
                for n, d in (
                    ("Preserve all", "Missed changes baseline"),
                    ("Metadata only", "Explicit structured differences"),
                    ("Direct prompting", "Unguided model proposal"),
                    ("Structured guarded revision", "Annotation, verification and host validation"),
                    ("Replace all (offline)", "Aggressive replacement baseline"),
                )
            ],
            hide_index=True,
            width="stretch",
        )
        st.subheader("Original authored scorecard")
        st.caption("Supplied Demo 2 profiles — not measured model accuracy.")
        st.dataframe(
            [
                {
                    "Profile": "Expected supplied outcome",
                    "Required changes": "1/1",
                    "Unaffected claims preserved": "5/5",
                },
                {
                    "Profile": "Preserve all",
                    "Required changes": "0/1",
                    "Unaffected claims preserved": "5/5",
                },
                {
                    "Profile": "Collateral edit",
                    "Required changes": "1/1",
                    "Unaffected claims preserved": "4/5",
                },
            ],
            hide_index=True,
            width="stretch",
        )
        st.subheader("Research extension: evidence ablation")
        st.write(
            "Compare a judgment with complete evidence against the same case "
            "with the decisive evidence removed. Measure whether it defers "
            "rather than repeating an unsupported decision."
        )
        st.caption("Development protocol only. No new evaluation results have been published.")
        st.link_button(
            "Evidence-ablation research (2026 preprint)", "https://arxiv.org/abs/2609.08943"
        )
        st.link_button(
            "Temporal knowledge conflict research (ACL 2026)",
            "https://aclanthology.org/2026.findings-acl.103/",
        )
    st.caption(
        "A second model pass is not independent ground truth. Only "
        "approved host decisions may change recorded state."
    )


def _processing(snapshot: PublicSnapshot, origin: str) -> None:
    st.title("System status")
    st.write(
        "Publication, collection and model processing are independent. The"
        " dashboard cannot launch jobs or change the queue."
    )
    st.info(
        "Source monitoring reports the collector heartbeat and retained "
        "observations when available. GPU processing and qualified "
        "research publication are separate."
    )
    a, b = st.columns(2)
    a.metric("Runtime qualification", snapshot.qualification.replace("_", " ").title())
    b.metric("Study status", snapshot.study_status.replace("_", " ").title())
    st.caption(
        "Qualification is limited to the admitted runtime and scope, not a safety certification."
    )
    st.write("Publication backend: " + origin)
    st.write(
        "Snapshot generated: "
        + (_time(snapshot.generated_at) if origin != "Not configured" else "Not available")
    )
    st.subheader("Published source coverage")
    st.dataframe(
        [
            {
                "Source": NAMES[f],
                "Published versions": sum(r.family == f for r in snapshot.records),
                "Last retained collection": _time(
                    max((r.collected_at for r in snapshot.records if r.family == f), default=None)
                ),
                "Live feed health": "Not reported",
            }
            for f in FAMILIES
        ],
        hide_index=True,
        width="stretch",
    )
    st.subheader("Published processing outcomes")
    st.dataframe(
        [
            {"Outcome": label, "Versions": sum(r.status == code for r in snapshot.records)}
            for code, label in STATUS.items()
        ],
        hide_index=True,
        width="stretch",
    )
    st.caption(
        "These counts describe the published snapshot, not the live "
        "private queue or Nova scheduler."
    )


def render_public() -> None:
    st.set_page_config(
        page_title="SafeRev · Public alert intelligence", page_icon="◈", layout="wide"
    )
    # Native controls and theme; no source text is interpolated into HTML.
    st.html("""<style>
      .stApp {background:#f5f7fb;color:#172b3a;}
      .block-container {max-width:1280px;padding-top:2.4rem;padding-bottom:3rem;}
      [data-testid="stSidebar"] {background:#edf2f7;border-right:1px solid #dce5ed;}
      h1,h2,h3 {letter-spacing:-.03em;color:#112c44;}
      h1 {font-weight:750;}
      [data-testid="stMetric"] {background:#fff;border:1px solid #dce5ed;
        border-radius:14px;padding:1rem 1.2rem;}
      [data-testid="stVerticalBlockBorderWrapper"] {border-radius:14px;}
      [data-testid="stTabs"] [data-baseweb="tab"] {font-weight:600;}
      .sr-hero {background:linear-gradient(120deg,#102d45,#164755);color:#fff;
        border-radius:18px;padding:2rem;margin-bottom:1.5rem;}
      .sr-hero p {margin:0;font-size:1.05rem;max-width:48rem;color:#e0edf2;}
      .sr-hero h2 {color:#fff;margin:0 0 .65rem;font-size:2rem;}
      .sr-eyebrow {font-size:.85rem;font-weight:600;letter-spacing:.12em;
        text-transform:uppercase;margin-bottom:.65rem;color:#9de0db;}
      @media(max-width:640px) {
        .block-container {padding-top:1.2rem;}
        .sr-hero {padding:1.4rem;}
        .sr-hero h2 {font-size:1.6rem;}
      }
    </style>""")
    with st.sidebar:
        st.title("SafeRev")
        st.caption("Public alert intelligence · Research platform")
        st.caption("UI release: research workspace · 2026-12-08-r3")
        page = st.radio("Workspace", PAGES, format_func=lambda x: PAGE_NAMES[x], key="public_page")
        st.divider()
        families, query, status = list(FAMILIES), "", "All statuses"
        if page in {"Alert explorer", "Change details"}:
            if "public_sources" not in st.session_state:
                st.session_state.public_sources = list(FAMILIES)
            families = st.multiselect(
                "Source families", FAMILIES, format_func=lambda f: NAMES[f], key="public_sources"
            )
            query = st.text_input(
                "Search alerts", placeholder="Title or source identifier", key="public_search"
            )
            status = st.selectbox(
                "Processing status",
                ["All statuses", *STATUS],
                format_func=lambda s: STATUS.get(s, s),
                key="public_status",
            )
            st.button("Reset filters", key="reset_filters", on_click=_clear_filters)
        st.caption("Read-only · not an emergency notification service.")
        if page in {
            "Alert explorer",
            "Change details",
            "Methods & results",
            "Processing status",
        } and st.button("Refresh published view", key="refresh_view"):
            cached_load.clear()
    if page == "Source monitoring":
        render_monitor()
        return
    if page == "Source browser":
        render_sources()
        st.divider()
        st.caption("SafeRev · Academic research prototype; original agencies remain authoritative.")
        return
    if page == "Overview":
        st.html("""<section class="sr-hero" aria-label="SafeRev introduction">
          <div class="sr-eyebrow">SafeRev / Evidence &amp; revision</div>
          <h2>See the update. Understand the change.</h2>
          <p>Explore public source observations, compare retained versions, and inspect
          how a model proposal becomes a guarded research decision.</p>
        </section>""")
        _overview_actions()
        render_monitor_summary()
    elif page == "Processing status":
        st.title("Source collection and research status")
        render_worklog()
    path = os.environ.get("SAFEREV_PUBLIC_SNAPSHOT", "")
    url = os.environ.get("SAFEREV_PUBLIC_SUPABASE_URL", "")
    key = os.environ.get("SAFEREV_PUBLIC_SUPABASE_KEY", "")
    backend = os.environ.get("SAFEREV_PUBLIC_BACKEND", "auto")
    if backend == "file":
        url, key = "", ""
    elif backend == "supabase":
        path = ""
        if not (url and key):
            st.error("Hosted publication is not configured.")
            if page == "Methods & results":
                _methods(None)
            return
    elif backend != "auto":
        st.error("Unknown publication backend.")
        if page == "Methods & results":
            _methods(None)
        return
    origin = "Hosted projection" if url or key else "Published file" if path else "Not configured"
    mode = os.environ.get("SAFEREV_PUBLIC_MODE", "live")
    try:
        snapshot = cached_load(path, url, key)
        if mode != "preview" and any(r.material == "AUTHORED" for r in snapshot.records):
            raise ValueError("Live mode cannot display authored data as real operation")
        if snapshot.qualification != "QUALIFIED" and any(
            r.material == "OPERATIONAL_CAPTURE" and r.analyzed_at is not None
            for r in snapshot.records
        ):
            raise ValueError("Analyzed operational results require runtime qualification")
    except Exception:
        if page == "Methods & results":
            _methods(None)
            return
        st.title("Published data unavailable")
        st.warning(
            "Published data is unavailable or could not be verified. No "
            "replacement results were generated."
        )
        st.caption(
            "Refresh the view after the publication issue is resolved. "
            "Original sources remain authoritative."
        )
        for family in FAMILIES:
            st.link_button(NAMES[family], SOURCE_INFO[family][1])
        return
    if any(r.material == "AUTHORED" for r in snapshot.records):
        st.warning(
            "AUTHORED SOFTWARE PREVIEW · No live collection, LLM annotation or"
            " separate LLM verification ran."
        )
    if page != "Overview":
        st.caption("SAFEREV / " + PAGE_NAMES[page].upper())
    if origin != "Not configured":
        st.caption("Published snapshot · " + _time(snapshot.generated_at))
    else:
        st.caption("No publication backend configured")
    if snapshot.total_records > len(snapshot.records):
        st.caption(
            f"Showing {len(snapshot.records)} published versions "
            f"of {snapshot.total_records} retained."
        )
    records = _filter(snapshot.records, families, query, status)
    if page == "Overview":
        _overview(snapshot, records)
    elif page == "Alert explorer":
        _explorer(snapshot, records)
    elif page == "Change details":
        _changes(snapshot, records)
    elif page == "Methods & results":
        _methods(snapshot)
    else:
        _processing(snapshot, origin)
    st.divider()
    st.caption(
        "SafeRev · Academic research prototype. Original source links "
        "remain authoritative; not an official alerting service."
    )
