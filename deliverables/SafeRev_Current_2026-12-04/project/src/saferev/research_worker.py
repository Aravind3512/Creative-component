"""Bounded, restartable foreground research worker; no installed service or feed loop."""

import argparse
import fcntl
import json
import signal
import threading
import time
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from pydantic import BaseModel

from saferev.claim_contract import ClaimAssessment, ScopedClaim
from saferev.research_contract import (
    ExtractedCatalog,
    ResearchPacket,
    SemanticReview,
    catalog_hash,
    digest,
    guarded_replay,
    implementation_pin,
    validate_extraction,
)
from saferev.research_model import LocalOllama, ModelConfig, ModelGateway
from saferev.research_native import (
    NativeAssessment,
    NativeReview,
    bind_assessment,
    bind_review,
    declared_extraction,
)
from saferev.research_store import Job, ResearchStore, Status


class InferenceFailure(RuntimeError):
    """Terminal attempt failure, distinct from a successfully parsed gate rejection."""


def _bind_native_assessment(
    native: NativeAssessment, packet: ResearchPacket, extraction: ExtractedCatalog
) -> ClaimAssessment:
    try:
        return bind_assessment(native, packet, extraction)
    except ValueError as error:
        raise InferenceFailure(f"Native output mapping failed: {error}") from error


@contextmanager
def _wall_limit(seconds: float) -> Iterator[None]:
    if threading.current_thread() is not threading.main_thread():
        raise RuntimeError("Run worker in a foreground process; UI must launch the CLI")
    previous = signal.getsignal(signal.SIGALRM)
    if signal.getitimer(signal.ITIMER_REAL)[0]:
        raise RuntimeError("Cannot replace an active process deadline")

    def expired(signum: int, frame: object) -> None:
        raise TimeoutError("Research worker wall-time bound reached")

    signal.signal(signal.SIGALRM, expired)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous)


def _call(
    store: ResearchStore,
    job: Job,
    gateway: ModelGateway,
    stage: str,
    payload: dict[str, object],
    schema: type[BaseModel],
    deadline: float,
) -> dict[str, object]:
    cached = store.artifact(job.job_id, stage)
    if cached is not None:
        return schema.model_validate(cached).model_dump(mode="json")
    if any(a["stage"] == stage for a in store.attempts(job.job_id)):
        raise ValueError("Prior attempt has no validated artifact; no automatic resampling")
    remaining = deadline - time.monotonic() - 1
    if remaining <= 0:
        raise TimeoutError("Worker deadline reached before next stage")
    request: dict[str, object] = {
        "stage": stage,
        "input": payload,
        "schema": schema.model_json_schema(),
        "model_configuration": gateway.configuration(),
        "implementation_sha256": implementation_pin(),
    }
    attempt_id = store.start_attempt(job.job_id, stage, request)
    try:
        value = gateway.generate(
            stage,
            payload,
            schema.model_json_schema(),
            timeout=remaining,
            raw_sink=lambda b: store.append_raw(attempt_id, b),
        )
        parsed = schema.model_validate(value).model_dump(mode="json")
        # Parsing and validation never overwrite or repair the stored raw response.
        store.save_artifact(job.job_id, stage, parsed)
        store.end_attempt(attempt_id, "VALIDATED")
        return parsed
    except Exception as error:
        store.end_attempt(attempt_id, "FAILED", failure=f"{type(error).__name__}: {error}")
        raise InferenceFailure(f"{type(error).__name__}: {error}") from error


def metadata_differences(packet: ResearchPacket) -> dict[str, object]:
    """Pinned exact field subset; differences do not authorize semantic operations."""
    allowed = {
        "id",
        "identifier",
        "msgType",
        "sent",
        "start_date",
        "end_date",
        "severity",
        "event_type",
        "vehicle_impact",
        "route_id",
        "trip_id",
        "stop_id",
    }
    records = []
    for document in packet.documents:
        records.append(
            {
                "source": document.source.model_dump(mode="json"),
                "fields": [
                    f.model_dump(mode="json") for f in document.fields if f.field_path in allowed
                ],
            }
        )
    current = next(d for d in packet.documents if d.source == packet.context.current_source)
    now = {(f.field_path, f.field_index): f.text for f in current.fields if f.field_path in allowed}
    differences = []
    for parent in packet.context.available_direct_predecessors:
        doc = next(d for d in packet.documents if d.source == parent)
        old = {(f.field_path, f.field_index): f.text for f in doc.fields if f.field_path in allowed}
        for key in sorted(old.keys() | now.keys()):
            if old.get(key) != now.get(key):
                differences.append(
                    {
                        "predecessor": parent.model_dump(mode="json"),
                        "field_path": key[0],
                        "field_index": key[1],
                        "before": old.get(key),
                        "after": now.get(key),
                    }
                )
    return {
        "decision": "NOT_ASSESSED" if packet.context.relation == "CANCEL" else "DEFER",
        "reason": "Identity/relationship and allowlisted exact fields only; semantic mapping "
        "not established",
        "context": packet.context.model_dump(mode="json"),
        "observations": records,
        "exact_string_differences": differences,
        "allowed_fields": sorted(allowed),
        "operations": [],
    }


def process_job(store: ResearchStore, job: Job, gateway: ModelGateway, deadline: float) -> None:
    try:
        if job.permit.implementation_sha256 != implementation_pin():
            raise ValueError("Queued implementation pin is stale; no silent method change")
        if job.permit.model_config_sha256 != digest(gateway.configuration()):
            raise ValueError("Queued model/configuration differs from external permit")
        if catalog_hash(store.catalog(job.catalog_id)) != job.permit.expected_state_sha256:
            raise ValueError("Queued prior state is stale")
        packet = ResearchPacket.model_validate(job.packet)
        if packet.material_kind == "REGISTERED_DEVELOPMENT":
            from saferev.research_admission import verify_development_packet

            verify_development_packet(packet)
        if job.method == "preserve-all":
            store.finish(
                job,
                "INACTION",
                {
                    "decision": "INACTION",
                    "reason": "Baseline intentionally takes no semantic position",
                    "model_calls": 0,
                },
            )
            return
        if job.method == "metadata-only":
            result = metadata_differences(packet)
            store.finish(
                job, "NOT_ASSESSED" if result["decision"] == "NOT_ASSESSED" else "DEFERRED", result
            )
            return
        original = packet.model_dump(mode="json")
        compact = gateway.configuration().get("interface") in {
            "compact-native-v2",
            "compact-lowmem-v3",
        }
        extraction = (
            validate_extraction(declared_extraction(packet), packet)
            if compact
            else validate_extraction(
                ExtractedCatalog.model_validate(
                    _call(
                        store,
                        job,
                        gateway,
                        "extract",
                        {"packet": original},
                        ExtractedCatalog,
                        deadline,
                    )
                ),
                packet,
            )
        )
        if compact:
            store.save_artifact(job.job_id, "extract", extraction.model_dump(mode="json"))
            if not extraction.complete:
                raise InferenceFailure("METHOD_NOT_IMPLEMENTED: " + extraction.reason)
        if job.method == "replace-all-offline":
            if not extraction.complete:
                raise ValueError("Aggressive comparison requires complete current extraction")
            old = {c.claim_id: c for c in packet.prior_claims}
            after = {c.claim_id: c for c in extraction.claims}
            for claim_id, claim in old.items():
                if claim_id not in after:
                    after[claim_id] = ScopedClaim.model_validate(
                        {**claim.model_dump(), "active": False}
                    )
                elif (
                    after[claim_id].entity,
                    after[claim_id].predicate,
                    after[claim_id].geography,
                    after[claim_id].affected_scope,
                ) != (claim.entity, claim.predicate, claim.geography, claim.affected_scope):
                    raise ValueError("Aggressive ID correspondence is unmapped")
            result = {
                "decision": "OFFLINE_REPLACE_ALL",
                "offline_after": [c.model_dump(mode="json") for c in after.values()],
                "reason": "Isolated aggressive comparison; absence deactivation is intentional; "
                "shared research catalog is unchanged",
            }
            store.finish(job, "OFFLINE_COMPARISON", result)
            return
        stage = "direct" if job.method == "direct" else "propose"
        proposal_input: dict[str, object] = {
            "packet": original,
            "current_extraction": extraction.model_dump(mode="json"),
        }
        assessment = (
            _bind_native_assessment(
                NativeAssessment.model_validate(
                    _call(
                        store,
                        job,
                        gateway,
                        "compact-" + stage,
                        proposal_input,
                        NativeAssessment,
                        deadline,
                    )
                ),
                packet,
                extraction,
            )
            if compact
            else ClaimAssessment.model_validate(
                _call(
                    store,
                    job,
                    gateway,
                    stage,
                    {"packet": original, "current_extraction": extraction.model_dump(mode="json")},
                    ClaimAssessment,
                    deadline,
                )
            )
        )
        if compact:
            store.save_artifact(job.job_id, stage, assessment.model_dump(mode="json"))
        if assessment.context != packet.context:
            raise ValueError("Proposal changed source context")
        # Reviewer gets sources/prior state and the proposal, never extraction reasoning,
        # saved labels or proposer chat history. Same-model correlation remains explicit.
        review_input: dict[str, object] = {
            "packet": original,
            "assessment": assessment.model_dump(mode="json"),
        }
        review = (
            bind_review(
                NativeReview.model_validate(
                    _call(
                        store, job, gateway, "compact-review", review_input, NativeReview, deadline
                    )
                ),
                assessment,
            )
            if compact
            else SemanticReview.model_validate(
                _call(
                    store,
                    job,
                    gateway,
                    "review",
                    {
                        "packet": original,
                        "assessment": assessment.model_dump(mode="json"),
                        "assessment_sha256": digest(assessment.model_dump(mode="json")),
                    },
                    SemanticReview,
                    deadline,
                )
            )
        )
        if compact:
            store.save_artifact(job.job_id, "review", review.model_dump(mode="json"))
        outcome: dict[str, object] = {
            "decision": assessment.decision,
            "assessment": assessment.model_dump(mode="json"),
            "review": review.model_dump(mode="json"),
            "semantic_accuracy": "NOT_MEASURED",
        }
        if review.assessment_sha256 != digest(assessment.model_dump(mode="json")):
            raise ValueError("Review hash differs from proposal")
        if review.verdict != "SUPPORTED":
            store.finish(job, "REJECTED", {**outcome, "reason": review.reason})
            return
        if assessment.decision in {"DEFER", "NOT_ASSESSED"}:
            status: Status = "DEFERRED" if assessment.decision == "DEFER" else "NOT_ASSESSED"
            store.finish(job, status, outcome)
            return
        replayed = guarded_replay(
            packet, assessment, review, job.permit, store.catalog(job.catalog_id)
        )
        store.finish(
            job, "APPLIED" if assessment.decision == "APPLY" else "PRESERVED", outcome, replayed
        )
    except Exception as error:
        status = (
            "FAILED" if isinstance(error, (InferenceFailure, TimeoutError, OSError)) else "REJECTED"
        )
        store.finish(
            job,
            status,
            {"reason": f"{type(error).__name__}: {error}", "raw_attempts_retained": True},
        )


def run_worker(
    store: ResearchStore, gateway: ModelGateway, *, max_jobs: int = 1, max_seconds: float = 120
) -> list[str]:
    if isinstance(max_jobs, bool) or not 1 <= max_jobs <= 100:
        raise ValueError("Worker max_jobs must be 1..100")
    if not 1 <= max_seconds <= 3600:
        raise ValueError("Worker max_seconds must be 1..3600")
    lock_path = store.path.with_suffix(".worker.lock")
    if lock_path.is_symlink():
        raise ValueError("Worker lock cannot be a symlink")
    completed: list[str] = []
    with lock_path.open("a+b") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as error:
            raise RuntimeError("Another research worker is already active") from error
        store.recover()
        deadline = time.monotonic() + max_seconds
        with _wall_limit(max_seconds):
            for _ in range(max_jobs):
                if time.monotonic() >= deadline - 2:
                    break
                job = store.claim_next()
                if job is None:
                    break
                process_job(store, job, gateway, deadline)
                completed.append(job.job_id)
    return completed


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", type=Path, required=True)
    parser.add_argument("--config", type=Path)
    parser.add_argument(
        "--fixture-gateway",
        action="store_true",
        help="Explicit authored-only deterministic walkthrough; no model calls",
    )
    parser.add_argument("--max-jobs", type=int, default=1)
    parser.add_argument("--max-seconds", type=float, default=120)
    parser.add_argument(
        "--until-idle",
        action="store_true",
        help="Drain only up to explicit max-jobs/max-seconds bounds",
    )
    parser.add_argument("--resume", action="store_true", help="Clear an explicit stop request")
    args = parser.parse_args()
    if args.fixture_gateway:
        from saferev.research_demo import AuthoredGateway

        gateway: ModelGateway = AuthoredGateway()
    else:
        if args.config is None:
            parser.error("--config is required for local Ollama")
        gateway = LocalOllama(ModelConfig.model_validate_json(args.config.read_bytes()))
    store = ResearchStore(args.database)
    if args.resume:
        store.request_stop(False)
    result = run_worker(
        store,
        gateway,
        max_jobs=args.max_jobs if args.until_idle else 1,
        max_seconds=args.max_seconds,
    )
    print(json.dumps({"completed_job_ids": result, "database": str(args.database)}))


if __name__ == "__main__":
    main()
