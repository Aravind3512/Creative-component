"""Run one pre-frozen authored qualification job; never initialize/reset its budget."""

import argparse
import json
from pathlib import Path

from saferev.model_runtime.budget import AttemptBudget, BudgetedGateway
from saferev.research_contract import ResearchPacket, ResearchPermit, digest
from saferev.research_model import LocalOllama, ModelConfig
from saferev.research_store import ResearchStore
from saferev.research_worker import run_worker

OUT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=int, choices=range(1, 5))
    args = parser.parse_args()
    manifest = json.loads((OUT / "manifest.json").read_text())
    config = ModelConfig.model_validate(manifest["model_config"])
    budget = AttemptBudget(OUT / "research.sqlite")
    store = ResearchStore(budget.database)
    gateway = BudgetedGateway(LocalOllama(config), budget, "qualification")
    if gateway.configuration() != manifest["gateway_configuration"]:
        raise ValueError("Frozen runtime configuration/source changed")
    if any(not a["server_complete"] for a in budget.attempts()):
        raise RuntimeError("Unresolved server execution; no further inference")
    selected = manifest["cases"][args.case - 1]
    packet = ResearchPacket.model_validate(selected["packet"])
    permit = ResearchPermit.model_validate(selected["permit"])
    job = store.job(store.enqueue(packet, permit))
    if digest(job.packet.model_dump(mode="json")) != selected["packet_sha256"]:
        raise ValueError("Frozen case identity differs")
    pending = [j for j in store.jobs(limit=100) if j.status == "PENDING"]
    if job.status != "PENDING" or any(j.job_id != job.job_id for j in pending):
        raise ValueError("Only selected pending case may run; no repeat or mixed queue")
    run_worker(store, gateway, max_jobs=1, max_seconds=185)
    result = {
        "job": store.job(job.job_id).model_dump(mode="json"),
        "attempts": store.attempts(job.job_id),
        "budget_attempts": budget.attempts(),
        "catalog": [c.model_dump(mode="json") for c in store.catalog(job.catalog_id)],
    }
    path = OUT / f"case_{args.case}_result.json"
    with path.open("x") as handle:
        json.dump(result, handle, indent=2)
    print(
        json.dumps(
            {
                "case": args.case,
                "status": result["job"]["status"],
                "attempt_count": len(result["attempts"]),
            }
        ),
        flush=True,
    )


if __name__ == "__main__":
    main()
