"""Read-only simulation history, displayed only beside currently verified source views."""

import json
import sqlite3
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path

import streamlit as st

from saferev.claim_contract import ScopedClaim
from saferev.research_contract import canonical, catalog_hash, digest
from saferev.research_native import NativeAssessment, NativeReview
from saferev.research_store import Job, job_identity
from saferev.source_views.admission import AdmittedView
from saferev.source_views.domain import DomainComparison
from saferev.source_views.workflow import DomainAdmission, _permit_binding

DATABASE = Path(__file__).resolve().parents[3] / "outputs/wzdx_domain_workflow_v1/research.sqlite"


@dataclass(frozen=True)
class HistoryView:
    job_id: str
    status: str
    annotation: str
    verification: str
    stages: list[dict[str, str | int]]
    state: list[dict[str, str]]


def load_history(
    database: Path, comparison: DomainComparison, admitted: list[AdmittedView]
) -> HistoryView:
    """Bind retained history to the caller's current source verification, without scans."""
    if database.is_symlink() or not database.is_file() or database.stat().st_size > 8_000_000:
        raise ValueError("Saved workflow database is missing or exceeds its bound")
    with closing(sqlite3.connect(database.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        db.row_factory = sqlite3.Row
        db.execute("BEGIN")  # One consistent read snapshot; never migrate or recover the store.
        row = db.execute(
            "SELECT * FROM research_job ORDER BY created_at DESC,id LIMIT 1"
        ).fetchone()
        if row is None:
            raise ValueError("No saved domain workflow")
        job = Job.model_validate(
            dict(
                job_id=row["id"],
                catalog_id=row["catalog_id"],
                packet=json.loads(row["packet"]),
                permit=json.loads(row["permit"]),
                method=row["method"],
                status=row["status"],
                outcome=json.loads(row["outcome"]),
            )
        )
        artifacts = {}
        for item in db.execute("SELECT * FROM research_artifact WHERE job_id=?", (job.job_id,)):
            value = json.loads(item["payload"])
            if digest(value) != item["sha256"]:
                raise ValueError("Stored workflow artifact changed")
            artifacts[item["stage"]] = value
        bound = DomainAdmission.model_validate_json(canonical(artifacts["workflow-admission"]))
        _permit_binding(bound.prepared, bound.permit)
        if job_identity(job.packet, job.permit, artifacts["workflow-admission"]) != job.job_id or (
            bound.permit.research_permit != job.permit
            or bound.prepared.draft.packet != job.packet
            or bound.prepared.admissions != admitted
        ):
            raise ValueError("History is not bound to the currently verified views")
        if len(comparison.observations) != 2:
            raise ValueError("Exactly two verified observations required")
        before, after = comparison.observations
        draft = bound.prepared.draft
        binding = digest(
            {
                "admissions": [a.model_dump(mode="json") for a in admitted],
                "draft": draft.model_dump(mode="json"),
            }
        )
        if (
            bound.prepared.binding_sha256 != binding
            or job.catalog_id != job.permit.catalog_id
            or job.method != job.permit.method
            or job.permit.expected_state_sha256 != catalog_hash(before.claims)
            or job.packet.documents != [before.source_document, after.source_document]
            or job.packet.prior_claims != before.claims
            or draft.current_extraction.claims != after.claims
            or [a.view.derived_sha256 for a in admitted] != draft.source_view_sha256
            or job.status
            not in {"PENDING", "RUNNING", "DEFERRED", "REJECTED", "FAILED", "INTERRUPTED"}
        ):
            raise ValueError("History source correspondence or assessment-only status differs")
        stages = []
        for attempt in db.execute(
            "SELECT * FROM research_attempt WHERE job_id=? ORDER BY started_at,id", (job.job_id,)
        ):
            request = json.loads(attempt["request"])
            config = request["model_configuration"]
            if (
                not isinstance(config, dict)
                or config.get("provider") != "DETERMINISTIC_TEST_ONLY"
                or config.get("simulation") is not True
                or digest(config) != job.permit.model_config_sha256
            ):
                raise ValueError("History is not the bound software simulation")
            size = db.execute(
                "SELECT coalesce(sum(length(bytes)),0) FROM research_chunk WHERE attempt_id=?",
                (attempt["id"],),
            ).fetchone()[0]
            stages.append(
                {
                    "Stage": attempt["stage"],
                    "Status": attempt["status"],
                    "Raw bytes retained": size,
                    "Failure recorded": "Yes" if attempt["failure"] else "No",
                }
            )
        if len(stages) > 2 or any(
            s["Stage"] not in {"compact-propose", "compact-direct", "compact-review"}
            for s in stages
        ):
            raise ValueError("Unexpected domain stage inventory")
        transition = db.execute(
            "SELECT * FROM research_transition WHERE job_id=?", (job.job_id,)
        ).fetchone()
        if transition is not None:
            old = [ScopedClaim.model_validate(v) for v in json.loads(transition["before_json"])]
            new = [ScopedClaim.model_validate(v) for v in json.loads(transition["after_json"])]
            if (
                old != before.claims
                or new != old
                or transition["catalog_id"] != job.catalog_id
                or transition["before_sha256"] != catalog_hash(old)
                or transition["after_sha256"] != catalog_hash(new)
                or json.loads(transition["outcome"]) != job.outcome
            ):
                raise ValueError("Assessment history changed catalog state or outcome")
        elif job.status not in {"PENDING", "RUNNING", "INTERRUPTED"}:
            raise ValueError("Terminal assessment lacks retained state history")
    native = artifacts.get("compact-propose", artifacts.get("compact-direct"))
    annotation = NativeAssessment.model_validate(native).decision if native else "Not completed"
    review = artifacts.get("compact-review")
    verification = NativeReview.model_validate(review).verdict if review else "Not completed"
    return HistoryView(
        job.job_id,
        job.status,
        annotation,
        verification,
        stages,
        [{"Predicate": c.predicate, "Before": c.value, "After": c.value} for c in before.claims],
    )


def render_domain_history(comparison: DomainComparison, admitted: list[AdmittedView]) -> None:
    st.subheader("Saved assessment workflow")
    st.caption(
        "Simulation only: these are not actual LLM annotation or separate LLM verification "
        "judgments."
    )
    if st.button("Inspect simulated workflow history", key="load_domain_history"):
        st.session_state["domain_history_requested"] = True
    if not st.session_state.get("domain_history_requested"):
        return
    try:
        history = load_history(DATABASE, comparison, admitted)
    except (ValueError, OSError, RuntimeError, sqlite3.Error, KeyError, TypeError) as error:
        st.warning(
            f"Saved history withheld ({type(error).__name__}). "
            "Check bindings and current provenance."
        )
        return
    st.write(
        {
            "Saved job": history.job_id,
            "Status": history.status,
            "Simulated annotation": history.annotation,
            "Simulated verification": history.verification,
        }
    )
    st.dataframe(history.stages, hide_index=True)
    st.write("Research catalog before and after: unchanged")
    st.dataframe(history.state, hide_index=True)
    st.info(
        "No state change was applied. Model qualification and real-pair study eligibility "
        "remain open."
    )
