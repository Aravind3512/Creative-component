"""New assessment-only admission demonstration; deterministic, no collection or model calls."""

import hashlib
import json
import sqlite3
import subprocess
import sys
import time
from pathlib import Path

import httpx

from saferev.research_contract import digest
from saferev.research_store import ResearchStore
from saferev.source_views import admission
from saferev.source_views.packet import PreparedDomainPacket
from saferev.source_views.workflow import (
    DeterministicDomainGateway,
    enqueue_domain,
    make_domain_permit,
    run_domain_job,
)

OUT = Path(__file__).resolve().parent


def forbidden(*args, **kwargs):
    raise AssertionError("Parent/network access is forbidden in deterministic demonstration")


def model_counts():
    path = OUT.parent / "week_one_qualification_v1/research.sqlite"
    with sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True) as db:
        return dict(db.execute("SELECT phase,count(*) FROM week_attempt GROUP BY phase"))


def main():
    path = OUT / "research.sqlite"
    if path.exists():
        raise ValueError("Saved deterministic demonstration exists; no automatic repetition")
    admission.bind_capture = forbidden
    httpx.Client.request = forbidden
    httpx.Client.stream = forbidden
    prepared = PreparedDomainPacket.model_validate_json(
        (OUT.parent / "wzdx_domain_packet_v1/prepared_real.json").read_bytes()
    )
    original_counts = model_counts()
    assert original_counts == {"qualification": 8}
    store = ResearchStore(path)
    catalog = "LOCAL_RESEARCH-wzdx-domain-walkthrough-v1"
    store.create_catalog(catalog, prepared.draft.packet.prior_claims)
    gateway = DeterministicDomainGateway()
    permit = make_domain_permit(prepared, catalog, gateway.configuration())
    (OUT / "external_permit.json").write_text(permit.model_dump_json(indent=2) + "\n")
    started = time.monotonic()
    job = enqueue_domain(store, prepared, permit)
    admission_seconds = time.monotonic() - started
    (OUT / "admitted_job.json").write_text(store.job(job).model_dump_json(indent=2) + "\n")
    (OUT / "admission_artifact.json").write_text(
        json.dumps(store.artifact(job, "workflow-admission"), indent=2) + "\n"
    )
    worker_started = time.monotonic()
    result = run_domain_job(store, job, gateway, max_seconds=180)
    worker_seconds = time.monotonic() - worker_started
    assert result.status == "DEFERRED" and result.outcome["simulation"]
    assert store.catalog(catalog) == prepared.draft.packet.prior_claims
    attempts = store.attempts(job)
    assert len(attempts) == 2 and all(a["status"] == "VALIDATED" for a in attempts)
    for attempt in attempts:
        (OUT / f"{attempt['stage']}_raw.json").write_bytes(store.raw(attempt["id"]))
    # CLI terminal resume performs no verification scan or simulated stage again.
    checked = subprocess.run(
        [
            sys.executable,
            "-m",
            "saferev.source_views.workflow",
            "--database",
            str(path),
            "--job",
            job,
        ],
        check=True,
        capture_output=True,
        text=True,
        timeout=30,
    )
    (OUT / "cli_terminal_resume.txt").write_text(checked.stdout + checked.stderr)
    assert store.attempts(job) == attempts and model_counts() == original_counts
    (OUT / "result.json").write_text(
        json.dumps(
            {
                "job": result.model_dump(mode="json"),
                "attempts": attempts,
                "transition": store.transition(job),
                "catalog": [c.model_dump(mode="json") for c in store.catalog(catalog)],
                "admission_seconds": admission_seconds,
                "worker_seconds": worker_seconds,
                "simulation": True,
                "actual_model_calls": 0,
                "parent_reopens": 0,
                "qualification_attempts": 8,
                "study_attempts": 0,
                "source_packet_sha256": digest(prepared.model_dump(mode="json")),
                "driver_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                "pair_eligibility": "NOT_ESTABLISHED",
            },
            indent=2,
        )
        + "\n"
    )
    print(
        json.dumps(
            {
                "job_id": job,
                "status": result.status,
                "admission_seconds": admission_seconds,
                "worker_seconds": worker_seconds,
                "simulation": True,
                "actual_model_calls": 0,
            }
        ),
        flush=True,
    )


if __name__ == "__main__":
    main()
