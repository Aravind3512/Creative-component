"""On-demand authored scoped outcome inspection; no model or persistent writes."""

import streamlit as st

from saferev.research_demo import FAMILIES
from saferev.revision.scorecard import (
    OutcomeScorecard,
    Ratio,
    StateScore,
    build_scorecard_report,
)
from saferev.revision.scorecard_demo import DEMO_PROFILES, demo_scorecard


def _fraction(ratio: Ratio) -> str:
    if ratio.denominator == 0:
        return "Undefined (0/0)"
    return f"{ratio.numerator}/{ratio.denominator}"


def _count(score: StateScore | None, attribute: str) -> str:
    if score is None:
        return "Not measured"
    return str(len(getattr(score, attribute)))


def render_scoped_scorecard() -> None:
    with st.expander("Scoped outcome scorecard", expanded=False):
        st.caption(
            "Authored structural agreement only. These controlled snapshots contain no LLM "
            "annotation or separate LLM verification. No model is called and nothing is applied; "
            "the results do not measure real-source semantic accuracy."
        )
        family = st.selectbox("Scorecard source family", FAMILIES, key="scorecard_family")
        profile = st.selectbox("Authored outcome profile", DEMO_PROFILES, key="scorecard_profile")
        signature = f"{family}\0{profile}"
        saved = st.session_state.get("scoped_outcome_scorecard")
        if isinstance(saved, dict) and saved.get("signature") != signature:
            del st.session_state["scoped_outcome_scorecard"]
            saved = None
        if st.button("Build scoped scorecard", key="build_scoped_scorecard"):
            try:
                result = demo_scorecard(family, profile)
                saved = {"signature": signature, "json": result.model_dump_json()}
                st.session_state["scoped_outcome_scorecard"] = saved
            except (ValueError, TypeError) as error:
                st.session_state.pop("scoped_outcome_scorecard", None)
                saved = None
                st.error(f"Could not score authored outcomes: {error}")
        if not isinstance(saved, dict):
            st.info(
                "Build the scoped scorecard to inspect authored intended and recorded outcomes."
            )
            return
        score = OutcomeScorecard.model_validate_json(saved["json"])
        st.markdown("**Scheduled case accounting**")
        st.write(
            {
                "Scheduled cases": score.case_count,
                "Supplied outcomes": score.supplied_outcome_count,
                **score.status_counts,
                "Decisions to defer": score.deferral_count,
            }
        )
        st.metric(
            "Completed decision and state matches", _fraction(score.completed_joint_agreement)
        )
        st.caption(
            "Every scheduled case stays in the completed-match denominator. State/claim ratios "
            "use only supplied snapshots; missing measurements are listed separately."
        )
        measures = (
            ("Cases with snapshots", "available_cases"),
            ("Exact expected states", "exact_states"),
            ("Expected changes achieved", "achieved_changes"),
            ("Unaffected claims preserved", "preserved_claims"),
            ("Changes outside expected outcome", "unsupported_changes"),
        )
        totals: list[dict[str, str]] = []
        for label, attribute in measures:
            totals.append(
                {
                    "Measure": label,
                    "Intended": _fraction(getattr(score.intended, attribute)),
                    "Recorded": _fraction(getattr(score.recorded, attribute)),
                }
            )
        for label, attribute in (
            ("Expected changes not measured", "expected_changes_not_measured"),
            ("Unaffected claims not measured", "unaffected_claims_not_measured"),
            ("Unexpected changed claims", "unexpected_changes"),
            ("Wrong changed claims", "wrong_changes"),
        ):
            totals.append(
                {
                    "Measure": label,
                    "Intended": str(getattr(score.intended, attribute)),
                    "Recorded": str(getattr(score.recorded, attribute)),
                }
            )
        st.dataframe(totals, hide_index=True)
        st.dataframe(
            [
                {
                    "Case": row.case_id,
                    "Status": row.status,
                    "Expected decision": row.expected_decision,
                    "Recorded decision": row.recorded_decision or "Not supplied",
                    "Intended missed changes": _count(row.intended, "missed_change_ids"),
                    "Recorded missed changes": _count(row.recorded, "missed_change_ids"),
                    "Intended altered unaffected": _count(row.intended, "altered_unaffected_ids"),
                    "Recorded altered unaffected": _count(row.recorded, "altered_unaffected_ids"),
                    "Reason": row.reason,
                }
                for row in score.rows
            ],
            hide_index=True,
        )
        with st.expander("Claim IDs and complete authored scorecard"):
            st.json(score.model_dump(mode="json"))
        st.download_button(
            "Download scoped scorecard JSON",
            score.model_dump_json(indent=2),
            file_name=f"authored-scoped-scorecard-{family}.json",
            mime="application/json",
            key="download_scoped_scorecard_json",
        )
        st.download_button(
            "Download scoped scorecard Markdown",
            build_scorecard_report(score),
            file_name=f"authored-scoped-scorecard-{family}.md",
            mime="text/markdown",
            key="download_scoped_scorecard_markdown",
        )
