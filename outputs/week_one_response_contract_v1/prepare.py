"""Freeze the externally approved experiment once; never dispatch inference."""

import hashlib
import json
import sqlite3
from datetime import UTC, datetime
from pathlib import Path

from saferev.model_runtime.budget import AttemptBudget, BudgetedGateway
from saferev.model_runtime.response_contract import BoundedResponseGateway
from saferev.research_contract import ResearchPacket, canonical, digest
from saferev.research_demo import make_permit
from saferev.research_model import LocalOllama, ModelConfig

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]


def main():
    if (OUT / "manifest.json").exists() or (OUT / "before_amendment.sqlite").exists():
        raise ValueError("Frozen preparation already exists; never reset it")
    old = json.loads((OUT.parent / "week_one_timeout_v1/manifest.json").read_text())
    proposal_path = ROOT / "docs/project/WEEK_ONE_RESPONSE_CONTRACT_PROPOSAL_2026-10-19.md"
    proposal = json.loads(
        (OUT.parent / "native_response_contract_v1/protocol_proposal.json").read_text()
    )
    approval = {
        "recorded_at": datetime.now(UTC).isoformat(),
        "authority": "DIRECT_USER_REPLY_IN_EXISTING_CHAT",
        "answer": "Approve four-call schema experiment",
        "proposal_sha256": hashlib.sha256(proposal_path.read_bytes()).hexdigest(),
        "limits": {"qualification": 11, "study": 93, "total": 104},
        "maximum_new_calls": 4,
        "stop_on_first_failed_case": True,
    }
    approval_bytes = json.dumps(approval, indent=2).encode() + b"\n"
    (OUT / "approval.json").write_bytes(approval_bytes)
    database = OUT.parent / "week_one_qualification_v1/research.sqlite"
    with sqlite3.connect(database.resolve().as_uri() + "?mode=ro", uri=True) as db:
        with sqlite3.connect(OUT / "before_amendment.sqlite") as target:
            db.backup(target)
        tables = [r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")]
        before = {
            t: [
                [
                    {"blob_sha256": hashlib.sha256(v).hexdigest(), "bytes": len(v)}
                    if isinstance(v, bytes)
                    else v
                    for v in r
                ]
                for r in db.execute(f'SELECT * FROM "{t}" ORDER BY rowid')
            ]
            for t in tables
        }
    (OUT / "before_tables.json").write_bytes(canonical(before))
    budget = AttemptBudget(database)
    assert len(budget.attempts()) == 7 and all(a["server_complete"] for a in budget.attempts())
    config = ModelConfig.model_validate(old["model_config"])
    gateway = BudgetedGateway(BoundedResponseGateway(LocalOllama(config)), budget, "qualification")
    cases = []
    for i, (prior, proposed) in enumerate(zip(old["cases"], proposal["cases"], strict=True), 1):
        assert (
            prior["packet"] == proposed["packet"]
            and prior["packet_sha256"] == proposed["packet_sha256"]
        )
        packet = ResearchPacket.model_validate(prior["packet"])
        assert digest(packet.model_dump(mode="json")) == prior["packet_sha256"]
        permit = make_permit(
            packet,
            f"LOCAL_RESEARCH-short-response-v1-case-{i}",
            "structured",
            gateway.configuration(),
        )
        cases.append(
            {
                "case_id": prior["case_id"],
                "packet": prior["packet"],
                "packet_sha256": prior["packet_sha256"],
                "permit": permit.model_dump(mode="json"),
                "annotation_schema": proposed["annotation_schema"],
                "verification_schema": proposed["verification_schema"],
            }
        )
    manifest = {
        "version": "approved-short-response-experiment-v1",
        "frozen_at": datetime.now(UTC).isoformat(),
        "approval_sha256": hashlib.sha256(approval_bytes).hexdigest(),
        "original_database_backup_sha256": hashlib.sha256(
            (OUT / "before_amendment.sqlite").read_bytes()
        ).hexdigest(),
        "runner_sha256": hashlib.sha256((OUT / "run_case.py").read_bytes()).hexdigest(),
        "model_config": config.model_dump(mode="json"),
        "gateway_configuration": gateway.configuration(),
        "job_seconds": 365,
        "maximum_new_calls": 4,
        "limits": {"qualification": 11, "study": 93, "total": 104},
        "prior_attempts": 7,
        "cases": cases,
        "reuse": "EXPLICIT_NEW_RESPONSE_CONTRACT_NOT_INDEPENDENT_CASES",
    }
    raw = json.dumps(manifest, indent=2).encode() + b"\n"
    (OUT / "manifest.json").write_bytes(raw)
    (OUT / "manifest.sha256").write_text(hashlib.sha256(raw).hexdigest() + "\n")
    print("Frozen; original seven reservations preserved; no amendment or inference dispatched")


if __name__ == "__main__":
    main()
