"""Assessment-only domain workflow in the existing store; deterministic gateways only.

Actual model dispatch remains gated by qualification and a separate approved protocol.
No source-only derivation or model judgment grants permission to apply state changes.
"""

import argparse
import fcntl
import hashlib
import json
import time
from pathlib import Path
from typing import Literal

from saferev.claim_contract import Checksum, ContractModel
from saferev.model_runtime.budget import verification_payload
from saferev.research_contract import (
    ResearchPermit,
    canonical,
    catalog_hash,
    digest,
    implementation_pin,
)
from saferev.research_model import ModelGateway, RawSink
from saferev.research_native import NativeAssessment, NativeReview, bind_assessment, bind_review
from saferev.research_store import Job, ResearchStore, job_identity
from saferev.research_worker import InferenceFailure, _call, _wall_limit
from saferev.source_views import admission, domain, packet
from saferev.source_views.packet import (
    PreparedDomainPacket,
    annotation_payload,
    verify_prepared_packet,
)

STAGE = "workflow-admission"


def workflow_pin() -> str:
    inputs = {
        "core": implementation_pin(),
        "workflow": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    }
    for name, module in (("packet", packet), ("domain", domain), ("admission", admission)):
        location = module.__file__
        if location is None:
            raise ValueError("Domain workflow requires file-backed implementation modules")
        inputs[name] = hashlib.sha256(Path(location).read_bytes()).hexdigest()
    return digest(inputs)


class DomainPermit(ContractModel):
    version: Literal["wzdx-domain-assessment-permit-v1"] = "wzdx-domain-assessment-permit-v1"
    prepared_sha256: Checksum
    workflow_sha256: Checksum
    research_permit: ResearchPermit


class DomainAdmission(ContractModel):
    version: Literal["wzdx-domain-assessment-admission-v1"] = "wzdx-domain-assessment-admission-v1"
    prepared: PreparedDomainPacket
    permit: DomainPermit
    purpose: Literal["DETERMINISTIC_SOFTWARE_ASSESSMENT_ONLY"] = (
        "DETERMINISTIC_SOFTWARE_ASSESSMENT_ONLY"
    )
    execution_authorized: Literal[False] = False


def _configuration(configuration: dict[str, object]) -> None:
    if (
        configuration.get("provider") != "DETERMINISTIC_TEST_ONLY"
        or configuration.get("simulation") is not True
        or configuration.get("interface") not in {"compact-native-v2", "compact-lowmem-v3"}
    ):
        raise PermissionError(
            "Domain workflow currently permits deterministic software checks only"
        )


def make_domain_permit(
    prepared: PreparedDomainPacket,
    catalog_id: str,
    configuration: dict[str, object],
    *,
    method: Literal["direct", "structured"] = "structured",
) -> DomainPermit:
    """External local workflow constructs this permit; never consume one from model output."""
    _configuration(configuration)
    prepared = PreparedDomainPacket.model_validate(prepared.model_dump())
    if not catalog_id.startswith("LOCAL_RESEARCH-"):
        raise ValueError("An isolated LOCAL_RESEARCH catalog is required")
    return DomainPermit(
        prepared_sha256=digest(prepared.model_dump(mode="json")),
        workflow_sha256=workflow_pin(),
        research_permit=ResearchPermit(
            purpose="LOCAL_RESEARCH",
            catalog_id=catalog_id,
            packet_sha256=digest(prepared.draft.packet.model_dump(mode="json")),
            expected_state_sha256=catalog_hash(prepared.draft.packet.prior_claims),
            method=method,
            implementation_sha256=implementation_pin(),
            model_config_sha256=digest(configuration),
            allow_apply=False,
        ),
    )


def _permit_binding(prepared: PreparedDomainPacket, permit: DomainPermit) -> None:
    if (
        permit.prepared_sha256 != digest(prepared.model_dump(mode="json"))
        or permit.workflow_sha256 != workflow_pin()
        or permit.research_permit.implementation_sha256 != implementation_pin()
        or permit.research_permit.packet_sha256
        != digest(prepared.draft.packet.model_dump(mode="json"))
    ):
        raise ValueError("Prepared packet or implementation differs from external domain permit")
    if (
        not permit.research_permit.catalog_id.startswith("LOCAL_RESEARCH-")
        or permit.research_permit.method not in {"direct", "structured"}
        or permit.research_permit.allow_apply
    ):
        raise PermissionError("Domain assessment permit cannot authorize state application")


def enqueue_domain(
    store: ResearchStore, prepared: PreparedDomainPacket, permit: DomainPermit
) -> str:
    prepared = PreparedDomainPacket.model_validate(prepared.model_dump())
    permit = DomainPermit.model_validate(permit.model_dump())
    _permit_binding(prepared, permit)
    draft = verify_prepared_packet(prepared)
    annotation_payload(draft)  # Reject oversized input without truncating its saved draft.
    binding = DomainAdmission(prepared=prepared, permit=permit)
    return store._enqueue_verified(
        draft.packet, permit.research_permit, workflow_admission=binding.model_dump(mode="json")
    )


def _process(store: ResearchStore, job: Job, gateway: ModelGateway, deadline: float) -> None:
    try:
        value = store.artifact(job.job_id, STAGE)
        if value is None:
            raise PermissionError("No domain admission artifact")
        if job_identity(job.packet, job.permit, value) != job.job_id:
            raise ValueError("Domain admission is not bound to this job identity")
        bound = DomainAdmission.model_validate_json(canonical(value))
        _permit_binding(bound.prepared, bound.permit)
        if job.permit != bound.permit.research_permit or job.packet != bound.prepared.draft.packet:
            raise ValueError("Queued job differs from bound domain admission")
        if digest(gateway.configuration()) != job.permit.model_config_sha256:
            raise ValueError("Domain gateway configuration differs from external permit")
        if catalog_hash(store.catalog(job.catalog_id)) != job.permit.expected_state_sha256:
            raise ValueError("Queued prior state is stale")
        draft = verify_prepared_packet(bound.prepared)
        payload = annotation_payload(draft)
        if time.monotonic() >= deadline - 1:
            raise TimeoutError("Domain custody verification exhausted job deadline")
        store.save_artifact(job.job_id, "extract", draft.current_extraction.model_dump(mode="json"))
        stage = "compact-direct" if job.method == "direct" else "compact-propose"
        native = NativeAssessment.model_validate(
            _call(store, job, gateway, stage, payload, NativeAssessment, deadline)
        )
        try:
            assessment = bind_assessment(native, draft.packet, draft.current_extraction)
        except ValueError as error:
            raise InferenceFailure(f"Native domain mapping failed: {error}") from error
        store.save_artifact(job.job_id, "propose", assessment.model_dump(mode="json"))
        review_input = verification_payload(
            {"packet": payload["packet"], "assessment": assessment.model_dump(mode="json")}
        )
        review = bind_review(
            NativeReview.model_validate(
                _call(store, job, gateway, "compact-review", review_input, NativeReview, deadline)
            ),
            assessment,
        )
        store.save_artifact(job.job_id, "review", review.model_dump(mode="json"))
        outcome: dict[str, object] = {
            "assessment": assessment.model_dump(mode="json"),
            "review": review.model_dump(mode="json"),
            "intended_decision": assessment.decision,
            "simulation": True,
            "actual_model_calls": 0,
            "semantic_accuracy": "NOT_MEASURED",
            "pair_eligibility": draft.pair_eligibility,
            "applied": False,
            "reason": "Assessment only: ancestry/applicability, inventory and execution gates open",
        }
        store.finish(job, "REJECTED" if review.verdict == "UNSUPPORTED" else "DEFERRED", outcome)
    except Exception as error:
        store.finish(
            job,
            "FAILED"
            if isinstance(error, (InferenceFailure, TimeoutError, OSError))
            and not isinstance(error, PermissionError)
            else "REJECTED",
            {"reason": f"{type(error).__name__}: {error}", "simulation": True, "applied": False},
        )


def run_domain_job(
    store: ResearchStore, job_id: str, gateway: ModelGateway, *, max_seconds: float = 180
) -> Job:
    """Resume one specific domain job; completed stages reuse artifacts, never resample."""
    _configuration(gateway.configuration())
    if not 1 <= max_seconds <= 3600:
        raise ValueError("Domain worker wall limit must be 1..3600 seconds")
    lock_path = store.path.with_suffix(".worker.lock")
    if lock_path.is_symlink():
        raise ValueError("Worker lock cannot be a symlink")
    with lock_path.open("a+b") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as error:
            raise RuntimeError("Another research worker is already active") from error
        store.recover()
        deadline = time.monotonic() + max_seconds
        with _wall_limit(max_seconds):
            job = store.claim_next(workflow_job_id=job_id)
            if job is not None:
                _process(store, job, gateway, deadline)
    return store.job(job_id)


class DeterministicDomainGateway:
    """Explicit software walkthrough, never an LLM annotation or verification result."""

    def configuration(self) -> dict[str, object]:
        return {
            "provider": "DETERMINISTIC_TEST_ONLY",
            "simulation": True,
            "interface": "compact-native-v2",
            "behavior": "defer-uncertain-v1",
            "implementation_sha256": workflow_pin(),
        }

    def generate(
        self,
        stage: str,
        payload: dict[str, object],
        schema: dict[str, object],
        *,
        timeout: float,
        raw_sink: RawSink,
    ) -> object:
        if stage == "compact-review":
            value: dict[str, object] = {
                "verdict": "UNCERTAIN",
                "reason": "Deterministic software walkthrough only",
                "limitations": "No actual model or independent correctness measurement",
            }
        else:
            value = {
                "decision": "DEFER",
                "operations": [],
                "preserve_ids": [],
                "lifecycle": "NONE",
                "reference_indices": [],
                "reason": "Deterministic walkthrough: unknown ancestry and applicability",
            }
        raw_sink(canonical({"done": True, "simulation": True, "message": {"content": value}}))
        return value


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", type=Path, required=True)
    parser.add_argument("--job", required=True)
    parser.add_argument("--max-seconds", type=float, default=180)
    args = parser.parse_args()
    job = run_domain_job(
        ResearchStore(args.database),
        args.job,
        DeterministicDomainGateway(),
        max_seconds=args.max_seconds,
    )
    print(json.dumps({"job_id": job.job_id, "status": job.status, "simulation": True}))


if __name__ == "__main__":
    main()
