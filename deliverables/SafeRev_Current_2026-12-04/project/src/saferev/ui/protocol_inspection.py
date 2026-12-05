"""Read-only protocol chain inspection, separated from scoped claim comparison."""

import streamlit as st

from saferev.research_demo import FAMILIES
from saferev.revision.protocol_examples import inspect_protocol_example, protocol_cases


def render_protocol_inspection() -> None:
    st.subheader("Source protocol chains")
    st.caption(
        "Authored source examples. These use the CAP, GTFS and WZDx policies to inspect "
        "relationships and missing context. Links do not prove a supported change in meaning. "
        "No model calls or catalog changes."
    )
    family = st.selectbox("Protocol source family", FAMILIES, key="protocol_family")
    case = st.selectbox("Protocol situation", protocol_cases(family), key=f"protocol_case_{family}")
    try:
        report = inspect_protocol_example(family, case)
    except (ValueError, OSError) as error:
        st.error(f"Could not inspect the packaged authored source: {error}")
        return
    chain = report.chain
    if chain is None or not chain.links:
        st.info("No eligible relationship can be shown. Inspect the policy diagnostics below.")
    else:
        st.dataframe(
            [
                {
                    "Predecessor": link.parent.message_id,
                    "Prior version": link.parent.version_id,
                    "Next message": link.child.message_id,
                    "Next version": link.child.version_id,
                    "Prior capture hash": link.parent.raw_sha256,
                    "Next capture hash": link.child.raw_sha256,
                }
                for link in chain.links
            ],
            hide_index=True,
        )
    st.warning(
        "Older ancestry remains unknown. Cancellation or disappearance does not imply reopening."
    )
    with st.expander("Chain, missing context and withheld relationships", expanded=True):
        st.json(report.model_dump(mode="json", exclude={"policy"}))
    with st.expander("Original source fields and policy diagnostics"):
        st.json(report.policy.model_dump(mode="json"))
    st.download_button(
        "Download authored protocol report",
        report.model_dump_json(indent=2),
        file_name=f"authored-protocol-{family}.json",
        mime="application/json",
        key="download_authored_protocol",
    )
