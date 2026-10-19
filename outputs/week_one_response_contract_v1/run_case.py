"""Execute one approved fixed short-response case once; never retry or repair output."""

import argparse
import hashlib
import json
import time
from datetime import UTC, datetime
from pathlib import Path

from saferev.model_runtime.budget import AttemptBudget, BudgetedGateway
from saferev.model_runtime.response_contract import BoundedResponseGateway
from saferev.research_contract import ResearchPacket, ResearchPermit, digest
from saferev.research_model import LocalOllama, ModelConfig
from saferev.research_store import ResearchStore
from saferev.research_worker import run_worker

OUT = Path(__file__).resolve().parent


def store_previous_case(manifest):
    store = ResearchStore(OUT.parent / "week_one_qualification_v1" / "research.sqlite")
    previous = json.loads((OUT / "case_1_result.json").read_text())
    selected = manifest["cases"][0]
    permit = ResearchPermit.model_validate(selected["permit"])
    job = store.job(previous["job"]["job_id"])
    attempts = store.attempts(job.job_id)
    return (
        job.permit == permit
        and digest(job.packet.model_dump(mode="json")) == selected["packet_sha256"]
        and len(attempts) == 2
        and all(a["status"] == "VALIDATED" for a in attempts)
        and job.status not in {"FAILED", "INTERRUPTED", "PENDING", "RUNNING"}
        and store.artifact(job.job_id, "compact-propose") is not None
        and store.artifact(job.job_id, "compact-review") is not None
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=int, choices=(1, 2))
    args = parser.parse_args()
    raw_manifest = (OUT / "manifest.json").read_bytes()
    if hashlib.sha256(raw_manifest).hexdigest() != (OUT / "manifest.sha256").read_text().strip():
        raise ValueError("Frozen manifest bytes differ")
    manifest = json.loads(raw_manifest)
    if hashlib.sha256(Path(__file__).read_bytes()).hexdigest() != manifest["runner_sha256"]:
        raise ValueError("Frozen runner differs")
    if args.case == 2:
        previous = json.loads((OUT / "case_1_result.json").read_text())
        previous_job = store_previous_case(manifest)
        if not previous["qualification_case_passed"] or not previous_job:
            raise ValueError("Recovery stopped after first case failure")
    budget = AttemptBudget(OUT.parent / "week_one_qualification_v1" / "research.sqlite")
    store = ResearchStore(budget.database)
    config = ModelConfig.model_validate(manifest["model_config"])
    gateway = BudgetedGateway(BoundedResponseGateway(LocalOllama(config)), budget, "qualification")
    if gateway.configuration() != manifest["gateway_configuration"]:
        raise ValueError("Frozen runtime configuration/source changed")
    if any(not a["server_complete"] for a in budget.attempts()):
        raise RuntimeError("Unresolved backend; no inference")
    selected = manifest["cases"][args.case - 1]
    packet = ResearchPacket.model_validate(selected["packet"])
    permit = ResearchPermit.model_validate(selected["permit"])
    if digest(packet.model_dump(mode="json")) != selected["packet_sha256"]:
        raise ValueError("Frozen packet changed")
    result_path = OUT / f"case_{args.case}_result.json"
    if result_path.exists():
        raise ValueError("Result exists; no resampling")
    job = store.job(store.enqueue(packet, permit))
    if job.status != "PENDING" or any(
        j.status == "PENDING" and j.job_id != job.job_id for j in store.jobs(limit=100)
    ):
        raise ValueError("Only selected pending case may run")
    started, monotonic = datetime.now(UTC), time.monotonic()
    try:
        run_worker(store, gateway, max_jobs=1, max_seconds=365)
    finally:
        ended = datetime.now(UTC)
        attempts = store.attempts(job.job_id)
        passed = (
            len(attempts) == 2
            and all(a["status"] == "VALIDATED" for a in attempts)
            and store.artifact(job.job_id, "compact-propose") is not None
            and store.artifact(job.job_id, "compact-review") is not None
            and (ended - started).total_seconds() <= 365
            and store.job(job.job_id).status not in {"FAILED", "INTERRUPTED", "PENDING", "RUNNING"}
        )
        result = {
            "job": store.job(job.job_id).model_dump(mode="json"),
            "attempts": attempts,
            "budget_attempts": budget.attempts(),
            "catalog": [c.model_dump(mode="json") for c in store.catalog(job.catalog_id)],
            "started_at": started.isoformat(),
            "ended_at": ended.isoformat(),
            "utc_elapsed_seconds": (ended - started).total_seconds(),
            "monotonic_elapsed_seconds": time.monotonic() - monotonic,
            "qualification_case_passed": passed,
        }
        with result_path.open("x") as handle:
            json.dump(result, handle, indent=2)
        print(
            json.dumps(
                {
                    "case": args.case,
                    "status": result["job"]["status"],
                    "qualification_case_passed": passed,
                    "attempt_count": len(attempts),
                }
            ),
            flush=True,
        )


if __name__ == "__main__":
    main()
