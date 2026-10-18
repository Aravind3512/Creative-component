"""Visible authored before/after examples; no model, job or catalog mutation."""

import streamlit as st

from saferev.research_demo import FAMILIES
from saferev.revision.demo import SCENARIOS, authored_comparison


def render_change_inspection() -> None:
    st.subheader("Scoped change inspection")
    st.caption(
        "Authored examples only. This compares supplied fields, not LLM understanding or "
        "real-source semantic accuracy. Nothing is applied to a catalog."
    )
    family = st.selectbox("Example source family", FAMILIES, key="change_family")
    scenario = st.radio("Example situation", SCENARIOS, key="change_scenario", horizontal=True)
    chain, comparison = authored_comparison(family, scenario)
    st.dataframe(
        [
            {
                "Prior claim": row.prior.claim_id if row.prior else "—",
                "Predicate": row.prior.predicate
                if row.prior is not None
                else (row.current.predicate if row.current is not None else "—"),
                "Before": row.prior.value if row.prior else "—",
                "Current source": row.current.value if row.current else "—",
                "Outcome": row.status,
                "Changed fields": ", ".join(row.changed_fields),
                "Reason": row.reason,
            }
            for row in comparison.rows
        ],
        hide_index=True,
    )
    counts = {
        status: sum(r.status == status for r in comparison.rows)
        for status in ("CHANGED", "PRESERVED", "DEFERRED", "NEW_CANDIDATE")
    }
    st.write(counts)
    with st.expander("Supplied chain and context diagnostics"):
        st.json(chain.model_dump(mode="json"))
    with st.expander("Prior/current scoped claims, citations and comparison"):
        st.json(comparison.model_dump(mode="json"))
    st.download_button(
        "Download authored comparison",
        comparison.model_dump_json(indent=2),
        file_name=f"authored-comparison-{family}.json",
        mime="application/json",
        key="download_authored_comparison",
    )
