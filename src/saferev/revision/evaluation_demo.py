"""Run all five maintained methods on authored fixtures and retain measured states.

This connects existing worker/store/scorecard APIs. No study data, reference labels,
model dispatch or independent semantic accuracy is introduced.
"""

import argparse
import hashlib
import json
import time
from collections import Counter
from pathlib import Path

from saferev.claim_contract import ScopedClaim
from saferev.research_contract import Method, canonical
from saferev.research_demo import FAMILIES, AuthoredGateway, fixture_packet, make_permit
from saferev.research_native import declared_extraction
from saferev.research_store import ResearchStore
from saferev.research_worker import run_worker
from saferev.revision.scorecard import (
    AuthoredCase,
    Decision,
    RecordedOutcome,
    Status,
    build_scorecard_report,
    score_outcomes,
)

METHODS: tuple[Method, ...] = (
    "preserve-all",
    "metadata-only",
    "direct",
    "structured",
    "replace-all-offline",
)


def run_evaluation_demo(destination: Path) -> dict[str, object]:
    """Create a new evidence directory; preserve failures, all denominators and raw calls."""
    destination.mkdir(parents=True, exist_ok=False)
    store = ResearchStore(destination / "research.sqlite")
    gateway = AuthoredGateway()
    cases = []
    packets = []
    for family in FAMILIES:
        packet = fixture_packet(family)
        expected = declared_extraction(packet)
        if not expected.complete:
            raise ValueError("Authored expected-state transform is incomplete")
        cases.append(
            AuthoredCase(
                case_id=f"AUTHORED-{family}",
                title=f"Authored {family} changed scalar",
                prior=packet.prior_claims,
                expected=expected.claims,
                expected_decision="APPLY",
            )
        )
        packets.append(packet)
        (destination / f"{family}.json").write_bytes(canonical(packet.model_dump(mode="json")))
    measured: list[dict[str, object]] = []
    for method in METHODS:
        outcomes = []
        for case, packet in zip(cases, packets, strict=True):
            catalog = f"{case.case_id}-{method}"
            store.create_catalog(catalog, packet.prior_claims)
            job_id = store.enqueue(
                packet, make_permit(packet, catalog, method, gateway.configuration())
            )
            started = time.monotonic()
            run_worker(store, gateway, max_seconds=15)
            elapsed = time.monotonic() - started
            job = store.job(job_id)
            recorded = store.catalog(catalog)
            intended = recorded
            decision: Decision = "PRESERVE"
            status: Status = "COMPLETED"
            if job.status == "OFFLINE_COMPARISON":
                raw_after = job.outcome.get("offline_after")
                if not isinstance(raw_after, list):
                    raise ValueError("Offline comparison lacks measured intended state")
                intended = [ScopedClaim.model_validate(claim) for claim in raw_after]
                decision = "APPLY"
            elif job.status == "APPLIED":
                decision = "APPLY"
            elif job.status in {"DEFERRED", "NOT_ASSESSED"}:
                decision = "DEFER"
            elif job.status == "REJECTED":
                status = "REJECTED"
            elif job.status in {"FAILED", "INTERRUPTED"}:
                status = "FAILED"
            elif job.status in {"PENDING", "RUNNING"}:
                status = "NOT_RUN"
            attempts = store.attempts(job_id)
            raw_hashes = []
            for attempt in attempts:
                identifier = attempt["id"]
                if not isinstance(identifier, str):
                    raise ValueError("Retained attempt identifier must be text")
                raw_hashes.append(hashlib.sha256(store.raw(identifier)).hexdigest())
            outcomes.append(
                RecordedOutcome(
                    case_id=case.case_id,
                    status=status,
                    decision=decision if status == "COMPLETED" else None,
                    intended_after=intended if status == "COMPLETED" else None,
                    recorded_after=recorded if status in {"COMPLETED", "REJECTED"} else None,
                    reason=f"Actual authored worker status {job.status}; no LLM was called",
                )
            )
            measured.append(
                {
                    "case_id": case.case_id,
                    "method": method,
                    "job_id": job_id,
                    "status": job.status,
                    "seconds": elapsed,
                    "authored_gateway_invocations": len(attempts),
                    "raw_response_sha256": raw_hashes,
                }
            )
        score = score_outcomes(method, cases, outcomes)
        (destination / f"{method}.json").write_text(score.model_dump_json(indent=2) + "\n")
        (destination / f"{method}.md").write_text(build_scorecard_report(score))
    report: dict[str, object] = {
        "status": "AUTHORED_FIVE_METHOD_SOFTWARE_EVALUATION",
        "cases_per_method": len(cases),
        "methods": list(METHODS),
        "planned_runs": len(cases) * len(METHODS),
        "recorded_runs": len(measured),
        "status_counts": dict(Counter(str(row["status"]) for row in measured)),
        "runs": measured,
        "actual_model_calls": 0,
        "real_pair_quota_credit": 0,
        "semantic_accuracy": "NOT_MEASURED",
        "reference_kind": "DEVELOPER_AUTHORED_STRUCTURAL_EXPECTATIONS",
        "configuration": gateway.configuration(),
        "limitations": [
            "Four simple authored changed-scalar cases, not a research benchmark",
            "Fixture proposer and expectation share authored source fields",
            "No independent labels, protected data or frozen study admission",
            "Offline replace-all intended state is scored separately from retained catalog",
            "Wall times include local control/storage work, not model inference latency",
        ],
    }
    (destination / "evaluation.json").write_bytes(canonical(report))
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(run_evaluation_demo(args.output), indent=2))


if __name__ == "__main__":
    main()
