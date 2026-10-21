"""On-demand historical failure metadata; presentation has no dispatch controls."""

import sqlite3
from dataclasses import asdict
from pathlib import Path

import streamlit as st

from saferev.model_runtime.failure_inspection import load_q2_failure

ROOT = Path(__file__).resolve().parents[3]


def render_qualification_history() -> None:
    with st.expander("Actual model qualification · Q2 failure"):
        st.caption(
            "Read-only historical metadata. Loading this record does not open source captures, "
            "renew source admission, create a job or call a model."
        )
        if not st.button("Inspect retained Q2 failure", key="inspect_q2_failure"):
            return
        try:
            result = load_q2_failure(
                ROOT / "outputs/week_one_qualification_v1/research.sqlite",
                ROOT / "outputs/week_one_context_q2",
            )
        except (OSError, ValueError, sqlite3.Error, KeyError, TypeError, RecursionError):
            st.warning("Q2 history could not be verified. No qualification result is displayed.")
            return
        st.error("Q2 FAILED_STOPPED · actual LLM annotation timed out")
        st.write(
            "The full input fit context8192. The call timed out at180seconds and retained "
            "an empty raw response (0bytes); no annotation was validated."
        )
        st.write("Separate LLM verification: NOT DISPATCHED. Control case: NOT DISPATCHED.")
        st.warning(
            "Backend activity ended by owned server shutdown. This is an abort receipt, "
            "not a completed model response. Q2 cannot be resumed or retried."
        )
        st.json({
            "qualification_reservations": result.qualification_attempts,
            "study_reservations": result.study_attempts,
            "Q2_approved_caps": {"qualification": 16, "study": 88, "total": 104},
            "Q2_new_calls": 1,
            "model": "qwen3:4b",
            "context_tokens": result.context_tokens,
            "full_prompt_tokens": result.prompt_tokens,
            "generation_cap": result.output_cap,
            "timeout_seconds": result.timeout_seconds,
            "measured_gateway_seconds": result.elapsed_seconds,
        })
        st.info(
            "Catalog before/after hashes are equal; no execution was authorized. "
            "O1 passed operation only. The real model workflow and study remain incomplete; "
            "semantic accuracy is not measured. Original research gates remain open."
        )
        st.caption("Verified historical bindings and empty-response digest")
        st.json(asdict(result))
