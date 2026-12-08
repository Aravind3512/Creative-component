"""Reviewed historical model responses, independent of operational publication.

Only packaged, authored-case presentation data is read. No research database,
private capture, provider or dispatch API is imported by this module.
"""

from importlib.resources import files
from typing import Literal, Self

import streamlit as st
from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, JsonValue, model_validator

REPOSITORY = "https://github.com/Aravind3512/Creative-component"


class HistoricalCase(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    case_id: Literal["O1-1", "O1-2"]
    title: str = Field(min_length=1, max_length=200)
    started_at: AwareDatetime
    ended_at: AwareDatetime
    model: Literal["qwen3:4b"]
    annotation: dict[str, JsonValue]
    verification: dict[str, JsonValue]
    host_binding: Literal["REJECTED_NONEXECUTABLE", "ACCEPTED_ASSESSMENT_ONLY"]
    before_sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    after_sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    execution_authorized: Literal[False]
    raw_annotation_sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    raw_verification_sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    result_sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    source_path: Literal[
        "outputs/week_one_operational_o1/case_1_result.json",
        "outputs/week_one_operational_o1/case_2_result.json",
    ]
    prior_value: str = Field(min_length=1, max_length=100)
    source_value: str = Field(min_length=1, max_length=100)
    recorded_value: str = Field(min_length=1, max_length=100)

    @model_validator(mode="after")
    def historical_boundary(self) -> Self:
        if self.ended_at < self.started_at or self.before_sha256 != self.after_sha256:
            raise ValueError("Historical assessment must retain its unchanged catalog")
        if self.recorded_value != self.prior_value:
            raise ValueError("Assessment-only response cannot change the recorded value")
        if self.annotation.get("decision") != "APPLY":
            raise ValueError("Unexpected retained proposal")
        if self.verification.get("verdict") != "SUPPORTED":
            raise ValueError("Unexpected retained verification")
        expected = (
            ("REJECTED_NONEXECUTABLE", "case_1_result.json")
            if self.case_id == "O1-1"
            else ("ACCEPTED_ASSESSMENT_ONLY", "case_2_result.json")
        )
        if self.host_binding != expected[0] or not self.source_path.endswith(expected[1]):
            raise ValueError("Historical case provenance differs")
        return self


class HistoricalResults(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)

    version: Literal["public-experiments-v1"]
    material: Literal["AUTHORED_INPUTS_REAL_MODEL_RESPONSES"]
    study_status: Literal["NOT_RUN"]
    semantic_accuracy: Literal["NOT_MEASURED"]
    source_revision: Literal["87e807cc69fac1b6dd42d92981a61fc2a1842ed9"]
    cases: list[HistoricalCase] = Field(min_length=2, max_length=2)

    @model_validator(mode="after")
    def distinct_cases(self) -> Self:
        if {case.case_id for case in self.cases} != {"O1-1", "O1-2"}:
            raise ValueError("Both historical cases must be represented once")
        return self


def load_historical_results() -> HistoricalResults:
    raw = files("saferev").joinpath("specs/public_experiments_v1.json").read_bytes()
    return HistoricalResults.model_validate_json(raw)


def render_historical_results() -> None:
    st.subheader("Saved LLM responses")
    st.caption("HISTORICAL MODEL RUN · October 20, 2026 · qwen3:4b · controlled authored inputs")
    st.write(
        "Inspect actual saved proposals and separate verification responses. These are "
        "development experiments, not analysis of today's alerts or a qualified live service."
    )
    try:
        results = load_historical_results()
    except (OSError, ValueError):
        st.warning("Historical responses could not be verified. No substitute was generated.")
        return
    left, middle, right = st.columns(3)
    left.metric("Saved model responses", len(results.cases) * 2)
    middle.metric("Controlled cases", len(results.cases))
    right.metric("Applied changes", 0)
    st.dataframe(
        [
            {
                "Case": case.case_id,
                "Model proposal": "APPLY / REPLACE",
                "Separate verification": "SUPPORTED",
                "Host outcome": case.host_binding.replace("_", " ").title(),
                "Recorded state": "Unchanged",
            }
            for case in results.cases
        ],
        hide_index=True,
        width="stretch",
    )
    cases = {case.case_id: case for case in results.cases}
    selected = st.selectbox(
        "Inspect a saved model case",
        list(cases),
        format_func=lambda key: cases[key].title,
        key="historical_case",
    )
    case = cases[selected]
    st.caption(f"{case.case_id} · Saved {case.ended_at:%b %d, %Y · %H:%M UTC}")
    st.dataframe(
        [
            {
                "Field (authored input)": "Response instruction",
                "Prior claim": case.prior_value,
                "New source value": case.source_value,
                "Recorded value": case.recorded_value,
            }
        ],
        hide_index=True,
        width="stretch",
    )
    proposal, verification = st.columns(2)
    with proposal, st.container(border=True):
        st.markdown("**01 · Model proposal**")
        st.text("APPLY / REPLACE")
        st.text(str(case.annotation["reason"]))
        with st.expander("Exact saved annotation"):
            st.json(case.annotation)
    with verification, st.container(border=True):
        st.markdown("**02 · Separate verification**")
        st.text("SUPPORTED")
        st.text(str(case.verification["reason"]))
        st.caption(str(case.verification["limitations"]))
        with st.expander("Exact saved verification"):
            st.json(case.verification)
    st.markdown("**03 · Host decision and recorded state**")
    if case.host_binding == "REJECTED_NONEXECUTABLE":
        st.warning(
            "Host rejected the replacement: its content was unchanged. A supportive "
            "verification response did not override the host's validation."
        )
    else:
        st.info(
            "Host accepted the assessment only. Execution was not authorized; "
            "the prior recorded value was preserved."
        )
    st.caption(
        "No operation was applied in either case. Semantic accuracy was not measured; "
        "agreement between model passes is not independent ground truth."
    )
    with st.expander("Run provenance and retained evidence"):
        st.write("Model: " + case.model)
        st.write("Execution authorized: No · Catalog before/after hashes: Equal")
        st.code(case.before_sha256, language=None)
        st.link_button(
            "Open retained case result",
            f"{REPOSITORY}/blob/{results.source_revision}/{case.source_path}",
        )
        st.json(
            {
                "source_revision": results.source_revision,
                "result_sha256": case.result_sha256,
                "annotation_envelope_sha256": case.raw_annotation_sha256,
                "verification_envelope_sha256": case.raw_verification_sha256,
            }
        )
        st.download_button(
            "Download historical case summary",
            case.model_dump_json(indent=2),
            file_name=f"saferev-historical-{case.case_id}.json",
            mime="application/json",
            key="download_historical_case",
        )
