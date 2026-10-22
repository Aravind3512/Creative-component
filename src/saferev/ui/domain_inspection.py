"""On-demand development field inspection with provenance-bound session reuse."""

import hashlib
from pathlib import Path

import streamlit as st

from saferev.source_views.admission import AdmittedView
from saferev.source_views.domain import DomainComparison, compare_domain_views, input_from_admitted
from saferev.source_views.report import build_change_report
from saferev.ui.domain_history import render_domain_history

ROOT = Path(__file__).resolve().parents[3]
INPUTS = tuple(ROOT / f"outputs/wzdx_real_views_v1/view_{i}_admitted.json" for i in (1, 2))


def _admitted_inputs() -> list[AdmittedView]:
    result = []
    for path in INPUTS:
        if path.is_symlink() or not path.is_file() or path.stat().st_size > 2_100_000:
            raise ValueError("Saved selected-feature input is missing or outside its bound")
        result.append(AdmittedView.model_validate_json(path.read_bytes()))
    return result


def saved_fingerprint() -> str:
    admitted = _admitted_inputs()
    code = list(Path(__file__).parents[1].rglob("*.py"))
    if len(code) > 500:
        raise ValueError("Source fingerprint file-count bound exceeded")
    paths = [*INPUTS, *code, Path(__file__).parents[1] / "specs/wzdx4.0/RoadEventFeature.json"]
    for item in admitted:
        paths += [
            Path(item.proof.registry_path),
            Path(item.proof.capture_store) / "captures.sqlite",
        ]
    fingerprint = hashlib.sha256()
    for path in sorted(set(paths), key=str):
        if path.is_symlink() or not path.is_file() or path.stat().st_size > 512_000_000:
            raise ValueError("Provenance input path or size changed")
        with path.open("rb") as handle:
            checksum = hashlib.file_digest(handle, "sha256").digest()
        fingerprint.update(str(path).encode())
        fingerprint.update(checksum)
    return fingerprint.hexdigest()


def load_saved_comparison() -> DomainComparison:
    admitted = _admitted_inputs()
    inputs = [input_from_admitted(item) for item in admitted]
    return compare_domain_views(inputs[0], inputs[1])


def render_domain_inspection() -> None:
    st.subheader("Development field comparison")
    st.caption(
        "Read-only comparison of four fields in the saved admitted WZDx views. "
        "Candidate differences do not establish model accuracy or authorize an update."
    )
    clicked = st.button("Inspect saved development views", key="load_development_fields")
    if not clicked and "domain_verified_result" not in st.session_state:
        st.info("Inspect the saved views to compare source assertions and deferred fields.")
        return
    try:
        key = saved_fingerprint()
        if clicked:
            with st.spinner("Verifying admission and source ordering…"):
                result = load_saved_comparison()
            if saved_fingerprint() != key:
                raise ValueError("Provenance changed during inspection")
            st.session_state["domain_verified_result"] = result
            st.session_state["domain_verified_key"] = key
        elif st.session_state.get("domain_verified_key") != key:
            st.session_state.pop("domain_verified_result", None)
            st.session_state.pop("domain_verified_key", None)
            st.info("Provenance changed. Inspect the saved views again before displaying them.")
            return
        result = DomainComparison.model_validate(st.session_state["domain_verified_result"])
        admitted = _admitted_inputs()
        readable_report = build_change_report(result)
    except (ValueError, OSError, RuntimeError) as error:
        st.session_state.pop("domain_verified_result", None)
        st.session_state.pop("domain_verified_key", None)
        st.error(f"Inspection failed ({type(error).__name__}). Check saved data and provenance.")
        return
    st.write({"Observation relationship": result.ordering})
    st.dataframe(
        [
            {
                "Predicate": row.predicate,
                "Before": row.prior.value if row.prior else "Not mapped",
                "After": row.current.value if row.current else "Not mapped",
                "Outcome": row.status,
                "Reason": row.reason,
            }
            for row in result.rows
        ],
        hide_index=True,
    )
    st.warning(
        "Older ancestry and assertion applicability remain unresolved. No reopening is inferred."
    )
    st.info("No qualified LLM annotation and separate LLM verification accompany this comparison.")
    with st.expander("Scoped claims, source quotations and observation-policy report"):
        st.json(result.model_dump(mode="json"))
    st.download_button(
        "Download readable change report",
        readable_report,
        file_name="wzdx-source-change-report.md",
        mime="text/markdown",
        key="download_development_report",
    )
    st.caption(
        "The readable report lists comparison candidates and limitations; it applies no changes."
    )
    st.download_button(
        "Download field comparison",
        result.model_dump_json(indent=2),
        file_name="wzdx-development-fields.json",
        mime="application/json",
        key="download_development_fields",
    )
    render_domain_history(result, admitted)
