"""Streamlit views for bounded, offline revision research."""

import hashlib
import json
from collections.abc import Sequence
from typing import cast

import streamlit as st

from saferev.annotations import AnnotationDecision, Relation, create_annotation
from saferev.benchmark import (
    ReplayCase,
    controlled_cases,
    preserve_proposal,
    replay_case,
    score_baseline,
)
from saferev.chains import (
    ReferenceLink,
    controlled_messages,
    inspect_references,
    message_fingerprint,
)
from saferev.schemas import NormalizedMessage, RevisionProposal
from saferev.ui.change_inspection import render_change_inspection
from saferev.ui.domain_inspection import render_domain_inspection
from saferev.ui.protocol_inspection import render_protocol_inspection
from saferev.ui.scoped_scorecard import render_scoped_scorecard

MAX_UPLOAD_BYTES = 2_000_000
MAX_RESEARCH_MESSAGES = 500
RELATIONS = (
    "CANCELS",
    "PARTIAL_SUPERSEDES",
    "SUPERSEDES",
    "SUPPORTS",
    "CONFLICTS",
    "INSUFFICIENT",
    "UNRELATED",
)
DECISIONS = ("APPLY", "PRESERVE", "DEFER")


def _display_text(message: NormalizedMessage) -> str:
    sections = [message.headline or message.event_type]
    if message.description:
        sections.append(message.description)
    if message.instruction:
        sections.append(f"Instructions: {message.instruction}")
    if message.message_type == "Cancel" and message.structured_fields.get("info_present") is False:
        sections.append("No info block; inspect the declared references and raw CAP header.")
        sections.extend(f"Reference: {reference}" for reference in message.references)
    return "\n\n".join(sections)


def _parse_uploaded_messages(payload: bytes) -> list[NormalizedMessage]:
    if len(payload) > MAX_UPLOAD_BYTES:
        raise ValueError("Upload exceeds the 2 MB size limit.")
    decoded = json.loads(payload.decode("utf-8"))
    records = [decoded] if isinstance(decoded, dict) else decoded
    if not isinstance(records, list):
        raise ValueError("Upload must contain one normalized record or a JSON list of records.")
    if len(records) > MAX_RESEARCH_MESSAGES:
        raise ValueError(f"Upload exceeds the {MAX_RESEARCH_MESSAGES} message limit.")
    return [NormalizedMessage.model_validate(record) for record in records]


def _render_reference_inspector(messages: Sequence[NormalizedMessage]) -> None:
    st.subheader("Explicit-reference chain inspector")
    st.caption(
        "Only source-declared references connect alerts here. Similar wording alone does not "
        "create a chain. References are resolved within supplied snapshots; this does not verify "
        "source authenticity or semantic updates."
    )
    result = inspect_references(messages)
    if result.issues:
        for issue in result.issues:
            st.warning(issue)
    if not result.links:
        st.info("No explicit links were found in this set of messages.")
        return

    by_fingerprint = {message_fingerprint(message): message for message in messages}
    link_labels: dict[str, ReferenceLink] = {}
    for index, link in enumerate(result.links, start=1):
        parent = by_fingerprint.get(link.parent_fingerprint)
        child = by_fingerprint.get(link.child_fingerprint)
        if parent is None or child is None:
            st.warning(f"Link {index} points to a message missing from this fetched snapshot.")
            continue
        label = f"{index}. {parent.message_id} → {child.message_id} · reference: {link.reference}"
        link_labels[label] = link
    if not link_labels:
        st.info("The references do not resolve to two messages in the current snapshot.")
        return

    selected_label = st.selectbox("Resolved reference link", list(link_labels))
    link = link_labels[selected_label]
    parent = by_fingerprint[link.parent_fingerprint]
    child = by_fingerprint[link.child_fingerprint]
    left, right = st.columns(2)
    with left:
        st.markdown("**Referenced message**")
        st.caption(f"{parent.source} · {parent.message_id} · {parent.sent_at.isoformat()}")
        st.text(_display_text(parent))
    with right:
        st.markdown("**Message containing the reference**")
        st.caption(f"{child.source} · {child.message_id} · {child.sent_at.isoformat()}")
        st.text(_display_text(child))
    st.caption(f"Source reference: {link.reference}")


def _annotation_state_key(link: ReferenceLink) -> str:
    return "annotation_" + link.parent_fingerprint + "_" + link.child_fingerprint


def _invalidate_annotation(draft_key: str) -> None:
    if draft_key in st.session_state:
        st.session_state.pop(draft_key)
        st.session_state[f"{draft_key}_needs_save"] = True


def _render_annotation(messages: Sequence[NormalizedMessage]) -> None:
    st.subheader("Annotation draft")
    st.caption("Draft labels support review; they are not adjudicated gold labels.")
    result = inspect_references(messages)
    by_fingerprint = {message_fingerprint(message): message for message in messages}
    usable_links = [
        link
        for link in result.links
        if link.parent_fingerprint in by_fingerprint and link.child_fingerprint in by_fingerprint
    ]
    if not usable_links:
        st.info("A draft needs a verified explicit link between two messages.")
        return

    labels = {
        f"{by_fingerprint[link.parent_fingerprint].message_id} → "
        f"{by_fingerprint[link.child_fingerprint].message_id} ({link.reference})": link
        for link in usable_links
    }
    label = st.selectbox("Link to annotate", list(labels), key="annotation_link")
    link = labels[label]
    prior = by_fingerprint[link.parent_fingerprint]
    update = by_fingerprint[link.child_fingerprint]
    with st.expander("Messages under review", expanded=True):
        st.markdown("**Prior message**")
        st.text(_display_text(prior))
        st.markdown("**Update message**")
        st.text(_display_text(update))

    prefix = _annotation_state_key(link)
    annotator_key = f"{prefix}_annotator"
    relation_key = f"{prefix}_relation"
    decision_key = f"{prefix}_decision"
    scope_key = f"{prefix}_scope"
    evidence_key = f"{prefix}_evidence"
    notes_key = f"{prefix}_notes"
    draft_key = f"{prefix}_saved"

    def invalidate() -> None:
        _invalidate_annotation(draft_key)

    st.text_input("Annotator", value="researcher", key=annotator_key, on_change=invalidate)
    st.selectbox(
        "Relationship",
        RELATIONS,
        index=0 if update.message_type == "Cancel" else 1,
        key=relation_key,
        on_change=invalidate,
    )
    st.selectbox("Expected handling", DECISIONS, key=decision_key, on_change=invalidate)
    st.text_input(
        "Affected scope",
        value="Zone A" if prior.source == "SYNTHETIC" else "",
        key=scope_key,
        on_change=invalidate,
    )
    default_evidence = (
        update.headline
        or update.description
        or update.instruction
        or (update.references[0] if update.references else "")
    )
    st.text_area(
        "Evidence span (exact quote from update)",
        value=default_evidence,
        key=evidence_key,
        on_change=invalidate,
    )
    st.text_area("Reviewer notes (optional)", key=notes_key, on_change=invalidate)
    submitted = st.button("Save annotation draft", key=f"{prefix}_save")

    current = {
        "annotator": str(st.session_state.get(annotator_key, "")).strip(),
        "relation": str(st.session_state.get(relation_key, RELATIONS[0])),
        "decision": str(st.session_state.get(decision_key, DECISIONS[0])),
        "scope": str(st.session_state.get(scope_key, "Full message")),
        "evidence_span": str(st.session_state.get(evidence_key, "")).strip(),
        "notes": str(st.session_state.get(notes_key, "")).strip(),
    }
    if submitted:
        try:
            annotation = create_annotation(
                prior=prior,
                update=update,
                annotator=current["annotator"],
                relation=cast(Relation, current["relation"]),
                decision=cast(AnnotationDecision, current["decision"]),
                scope=current["scope"],
                evidence_span=current["evidence_span"],
                notes=current["notes"],
            )
            payload = json.loads(annotation.model_dump_json())
            st.session_state[draft_key] = {"fields": current.copy(), "json": payload}
            st.session_state.pop(f"{draft_key}_needs_save", None)
            st.success("Draft saved for this explicit link.")
        except (TypeError, ValueError) as error:
            st.error(f"Could not save draft: {error}")

    saved = st.session_state.get(draft_key)
    if isinstance(saved, dict) and saved.get("fields") == current:
        st.download_button(
            "Download current annotation JSON",
            json.dumps(saved["json"], indent=2),
            file_name="saferev-annotation-draft.json",
            mime="application/json",
            key=f"{prefix}_download",
        )
    elif st.session_state.get(f"{draft_key}_needs_save"):
        st.info("Form edits changed. Save again to create an export for these values.")


def _case_options(cases: Sequence[ReplayCase]) -> dict[str, ReplayCase]:
    return {f"{case.case_id} · {case.title}": case for case in cases}


def _render_replay(cases: Sequence[ReplayCase]) -> None:
    st.subheader("Controlled offline revision replay")
    st.caption(
        "These fixed examples exercise the deterministic executor. They are controlled cases, "
        "not source alerts or model evaluations."
    )
    options = _case_options(cases)
    label = st.selectbox("Controlled case", list(options), key="research_case")
    case = options[label]
    st.write(case.description)
    with st.expander("Current claims and update", expanded=True):
        st.markdown("**Claims before update**")
        st.json([claim.model_dump(mode="json") for claim in case.prior_claims])
        st.markdown("**Incoming message**")
        st.text(case.message_text)

    mode = st.radio(
        "Proposal source",
        ["Example proposal", "Preserve all", "Custom JSON"],
        horizontal=True,
        key="research_proposal_mode",
    )
    if mode == "Custom JSON":
        initial_json = case.example_proposal.model_dump_json(indent=2)
        proposal_json = st.text_area(
            "RevisionProposal JSON",
            value=initial_json,
            height=240,
            key=f"custom_proposal_{case.case_id}",
        )
    elif mode == "Preserve all":
        proposal_json = preserve_proposal().model_dump_json()
    else:
        proposal_json = case.example_proposal.model_dump_json()
    current_signature = hashlib.sha256(f"{mode}\0{proposal_json}".encode()).hexdigest()

    replay_key = f"replay_result_{case.case_id}"
    if st.button("Run replay", type="primary", key=f"run_{case.case_id}"):
        try:
            proposal = RevisionProposal.model_validate_json(proposal_json)
            st.session_state[replay_key] = {
                "result": replay_case(case, proposal),
                "mode": mode,
                "signature": current_signature,
                "proposal_json": proposal.model_dump_json(indent=2),
            }
        except (ValueError, TypeError) as error:
            st.session_state.pop(replay_key, None)
            st.error(f"Proposal could not be replayed: {error}")

    saved = st.session_state.get(replay_key)
    if isinstance(saved, dict) and saved.get("signature") == current_signature:
        result = saved["result"]
        st.caption(f"Last replay used: {saved['mode']}")
        with st.expander("Proposal used for this replay"):
            st.json(json.loads(saved["proposal_json"]))
        if result.accepted:
            st.success("Executor accepted the proposal.")
        else:
            st.error("Executor rejected the proposal.")
        if result.error:
            st.warning(result.error)
        st.markdown("**Claims after update**")
        st.json([claim.model_dump(mode="json") for claim in result.after])
        st.write(
            {
                "expected_decision_matches": result.decision_correct,
                "expected_state_matches": result.state_correct,
            }
        )
    elif isinstance(saved, dict):
        st.info("Proposal changed since the last replay. Run replay again to see current results.")


def _render_scorecard(cases: Sequence[ReplayCase]) -> None:
    st.subheader("Baseline scorecard")
    st.caption(
        "This scorecard runs the preserve-all baseline on controlled labeled cases. It does not "
        "measure LLM performance or real-world alert accuracy."
    )
    if st.button("Run preserve-all baseline", key="run_preserve_baseline"):
        try:
            score = score_baseline(cases)
            st.session_state["research_baseline_score"] = score.model_dump(mode="json")
        except (ValueError, TypeError) as error:
            st.error(f"Could not score controlled baseline: {error}")
    score = st.session_state.get("research_baseline_score")
    if isinstance(score, dict):
        columns = st.columns(4)
        case_count = int(score["case_count"])
        decision_count = int(score["decision_correct_count"])
        state_count = int(score["state_correct_count"])
        preservation_count = int(score["preservation_correct_count"])
        preservation_total = int(score["preservation_total"])
        columns[0].metric("Cases", case_count)
        columns[1].metric("Decision matches", f"{decision_count}/{case_count}")
        columns[2].metric("State matches", f"{state_count}/{case_count}")
        columns[3].metric(
            "Preserved claims",
            f"{preservation_count}/{preservation_total}",
        )
        if int(score["mutation_count"]) == 0:
            st.caption("No mutations occurred; unsupported-mutation rate is undefined.")
        else:
            st.caption(
                "Unsupported mutations: "
                f"{score['unsupported_mutation_count']}/{score['mutation_count']}"
            )
        with st.expander("Detailed controlled scorecard JSON"):
            st.json(score)
        st.download_button(
            "Download controlled baseline JSON",
            json.dumps(score, indent=2),
            file_name="saferev-controlled-baseline.json",
            mime="application/json",
            key="download_research_baseline",
        )
    else:
        st.info("Run the baseline to produce a scorecard for the controlled cases.")


def render_research(messages: Sequence[NormalizedMessage]) -> None:
    """Render offline chain inspection, annotation, replay, and baseline views."""
    st.header("Revision research")
    st.caption(
        "Local research tools use explicit references and controlled fixtures. No alerts are "
        "fetched and no LLM is called from this tab."
    )
    mode = st.radio(
        "Research data",
        ["Controlled examples", "Fetched alerts"],
        horizontal=True,
        key="research_data_mode",
    )
    cases = controlled_cases()
    if mode == "Controlled examples":
        active_messages = controlled_messages()
        st.info("Controlled examples are fixtures for interface and executor research.")
    else:
        active_messages = list(messages)
        uploaded = st.file_uploader(
            "Optional normalized JSON snapshots",
            type=["json"],
            help="Upload one NormalizedMessage JSON object or a list, up to 2 MB / 500 records.",
            key="research_normalized_upload",
        )
        if uploaded is not None:
            try:
                uploaded_messages = _parse_uploaded_messages(uploaded.getvalue())
                if len(active_messages) + len(uploaded_messages) > MAX_RESEARCH_MESSAGES:
                    raise ValueError(
                        "Fetched and uploaded records exceed the "
                        f"{MAX_RESEARCH_MESSAGES} message limit."
                    )
                active_messages = [*active_messages, *uploaded_messages]
                st.caption(
                    f"Added {len(uploaded_messages)} uploaded normalized snapshots. "
                    "Their supplied provenance is not authenticated."
                )
            except (UnicodeDecodeError, json.JSONDecodeError, ValueError) as error:
                active_messages = []
                st.error(f"Could not load normalized JSON snapshots: {error}")
        if not active_messages:
            st.info("Fetch alerts in the Alert workspace to inspect explicit references.")
    tabs = st.tabs(
        [
            "Reference inspector",
            "Annotation draft",
            "Offline replay",
            "Baseline scorecard",
            "Source protocol chains",
            "Development fields",
            "Scoped changes",
        ]
    )
    with tabs[0]:
        if active_messages:
            _render_reference_inspector(active_messages)
        else:
            st.info("No messages are available in this research data set.")
    with tabs[1]:
        if active_messages:
            _render_annotation(active_messages)
        else:
            st.info("No messages are available for annotation.")
    with tabs[2]:
        _render_replay(cases)
    with tabs[3]:
        _render_scorecard(cases)
        render_scoped_scorecard()
    with tabs[4]:
        render_protocol_inspection()
    with tabs[5]:
        render_domain_inspection()
    with tabs[6]:
        render_change_inspection()
