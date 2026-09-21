"""Streamlit interface for SafeRev Demo-1."""

from pathlib import Path
from typing import cast

import streamlit as st

from saferev.cap import CapIngestError, fetch_live_cap
from saferev.ollama_client import OllamaClientError, generate_revision
from saferev.schemas import Claim, Decision, NormalizedMessage, RawMessage, RevisionProposal
from saferev.state import DEFAULT_UPDATE, apply_revision, deterministic_fallback, seeded_state
from saferev.storage import StorageError, save_demo_run

st.set_page_config(page_title="SafeRev Demo-1", page_icon="🛡️", layout="wide")


def initialize_session() -> None:
    """Create all revision-session values once."""
    if "current_state" not in st.session_state:
        st.session_state.current_state = seeded_state()
    if "proposal" not in st.session_state:
        st.session_state.proposal = None
    if "proposal_message" not in st.session_state:
        st.session_state.proposal_message = ""
    if "proposal_source_id" not in st.session_state:
        st.session_state.proposal_source_id = ""
    if "ollama_error" not in st.session_state:
        st.session_state.ollama_error = ""
    if "revision_count" not in st.session_state:
        st.session_state.revision_count = 0
    if "revision_notice" not in st.session_state:
        st.session_state.revision_notice = ""
    if "cap_raw" not in st.session_state:
        st.session_state.cap_raw = None
    if "cap_normalized" not in st.session_state:
        st.session_state.cap_normalized = None
    if "cap_error" not in st.session_state:
        st.session_state.cap_error = ""


def current_state() -> list[Claim]:
    """Return the typed state stored by Streamlit."""
    return cast(list[Claim], st.session_state.current_state)


def next_source_id() -> str:
    """Create a stable session-local source ID."""
    count = cast(int, st.session_state.revision_count) + 1
    return f"demo-update-{count}"


def reset_revision() -> None:
    """Reset the revision scenario to its seeded state."""
    for key in (
        "current_state",
        "proposal",
        "proposal_message",
        "proposal_source_id",
        "ollama_error",
        "revision_count",
        "revision_notice",
        "update_text",
    ):
        st.session_state.pop(key, None)
    st.rerun()


def generate_with_ollama(message_text: str) -> None:
    """Generate a proposal without changing claim state."""
    source_id = next_source_id()
    st.session_state.proposal = None
    st.session_state.ollama_error = ""
    try:
        st.session_state.proposal = generate_revision(
            current_state(), source_id, message_text
        )
        st.session_state.proposal_message = message_text
        st.session_state.proposal_source_id = source_id
    except OllamaClientError as error:
        st.session_state.ollama_error = str(error)


def load_fallback(message_text: str) -> None:
    """Load, but do not apply, the visibly labeled fallback."""
    try:
        st.session_state.proposal = deterministic_fallback(current_state(), message_text)
        st.session_state.proposal_message = message_text
        st.session_state.proposal_source_id = next_source_id()
    except ValueError as error:
        st.error(str(error))


def apply_candidate() -> None:
    """Validate and apply the current candidate proposal."""
    proposal = cast(RevisionProposal | None, st.session_state.proposal)
    if proposal is None:
        st.error("Generate or load a proposal first.")
        return
    before = current_state()
    try:
        revised = apply_revision(
            before,
            proposal,
            cast(str, st.session_state.proposal_source_id),
            cast(str, st.session_state.proposal_message),
        )
    except ValueError as error:
        st.error(f"Validation rejected the proposal: {error}")
        return
    if proposal.decision is Decision.APPLY:
        try:
            save_demo_run(
                cast(str, st.session_state.proposal_source_id),
                proposal,
                before,
                revised,
            )
        except StorageError as error:
            st.error(f"Persistence failed; state was not advanced: {error}")
            return
    st.session_state.current_state = revised
    st.session_state.revision_count = cast(int, st.session_state.revision_count) + 1
    st.session_state.proposal = None
    st.session_state.revision_notice = (
        "Revision validated, persisted, and applied atomically."
        if proposal.decision is Decision.APPLY
        else f"{proposal.decision.value} validated; state remains equivalent."
    )
    st.rerun()


def render_revision_tab() -> None:
    """Render the seeded and chained revision workflow."""
    st.subheader("Revision scenario")
    st.caption("Current typed claims. Failed generation or validation never changes this state.")
    notice = cast(str, st.session_state.revision_notice)
    if notice:
        st.success(notice)
        st.session_state.revision_notice = ""
    st.json([claim.model_dump(mode="json") for claim in current_state()], expanded=True)
    message_text = st.text_area("Source update", value=DEFAULT_UPDATE, key="update_text")
    generate_col, reset_col = st.columns([3, 1])
    with generate_col:
        if st.button("Generate LLM revision", type="primary"):
            generate_with_ollama(message_text)
    with reset_col:
        if st.button("Reset"):
            reset_revision()

    error = cast(str, st.session_state.ollama_error)
    if error:
        st.error(error)
        st.warning("The deterministic fallback is separate and has not been selected.")
        if st.button("Load deterministic Zone A fallback"):
            load_fallback(message_text)

    candidate = cast(RevisionProposal | None, st.session_state.proposal)
    if candidate is not None:
        st.markdown("#### Candidate RevisionProposal")
        st.json(candidate.model_dump(mode="json"))
        if st.button("Validate and apply"):
            apply_candidate()

    values = {claim.entity: claim.value for claim in current_state() if claim.active}
    if values.get("Zone A") == "OPEN":
        preserved = all(values.get(zone) == "CLOSED" for zone in ("Zone B", "Zone C", "Zone D"))
        st.info(f"Preservation check — Zones B/C/D remain CLOSED: {preserved}")


def render_live_tab() -> None:
    """Render independently fetched NWS CAP data."""
    st.subheader("Live NWS CAP ingest")
    st.caption("This pipeline is independent of the seeded revision scenario.")
    state_code = st.text_input("Optional two-letter state code", max_chars=2).strip().upper()
    if st.button("Fetch live CAP"):
        st.session_state.cap_raw = None
        st.session_state.cap_normalized = None
        st.session_state.cap_error = ""
        try:
            raw, normalized = fetch_live_cap(Path("data/raw"), state_code)
            st.session_state.cap_raw = raw
            st.session_state.cap_normalized = normalized
        except CapIngestError as error:
            st.session_state.cap_error = str(error)

    cap_error = cast(str, st.session_state.cap_error)
    if cap_error:
        st.error(cap_error)
    raw = cast(RawMessage | None, st.session_state.cap_raw)
    normalized = cast(NormalizedMessage | None, st.session_state.cap_normalized)
    if raw is not None and normalized is not None:
        st.success("Exact CAP XML saved before normalization.")
        st.code(str(raw.raw_path), language=None)
        st.caption(f"SHA-256: {raw.checksum_sha256}")
        st.json(normalized.model_dump(mode="json"))


def render_design_tab() -> None:
    """Render the constrained Demo-1 architecture."""
    st.subheader("Design")
    st.code(
        "Seeded state + update → Ollama/Qwen → Pydantic RevisionProposal\n"
        "→ deterministic validation → deterministic apply_revision() → SQLite\n\n"
        "NWS API → exact immutable CAP XML → NormalizedMessage",
        language=None,
    )
    st.markdown(
        "**State-preservation invariant:** A claim not explicitly targeted by a validated "
        "revision operation remains unchanged. The model proposes; Python alone validates, "
        "applies, and persists."
    )
    st.info("The live CAP record is intentionally not treated as a revision chain in Demo-1.")


def main() -> None:
    """Render the three Demo-1 tabs."""
    initialize_session()
    st.title("SafeRev Demo-1")
    st.write("A claim not explicitly targeted by a validated revision remains unchanged.")
    revision_tab, live_tab, design_tab = st.tabs(["Revision scenario", "Live CAP ingest", "Design"])
    with revision_tab:
        render_revision_tab()
    with live_tab:
        render_live_tab()
    with design_tab:
        render_design_tab()


if __name__ == "__main__":
    main()
