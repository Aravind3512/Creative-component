"""Prepare approved O1 once; no inference or server launch."""

import hashlib
import json
import sqlite3
from datetime import UTC, datetime
from pathlib import Path

from saferev.model_runtime.operational_probe import ProbeManifest, probe_configuration
from saferev.model_runtime.response_contract import BoundedResponseGateway
from saferev.research_contract import ResearchPacket, digest
from saferev.research_demo import make_permit
from saferev.research_model import LocalOllama, ModelConfig

OUT = Path(__file__).resolve().parent


def main():
    if (OUT / "manifest.json").exists() or (OUT / "before_amendment.sqlite").exists():
        raise ValueError("Preparation exists; never reset approved experiment")
    old_path = OUT.parent / "week_one_response_contract_v1/manifest.json"
    raw = old_path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == old_path.with_suffix(".sha256").read_text().strip()
    old = json.loads(raw)
    config = ModelConfig.model_validate(old["model_config"])
    configuration = probe_configuration(BoundedResponseGateway(LocalOllama(config)))
    packets = [ResearchPacket.model_validate(c["packet"]) for c in old["cases"]]
    proposal = Path("docs/project/WEEK_ONE_OPERATIONAL_QUALIFICATION_PROPOSAL_2026-10-20.md")
    approval = {
        "authority": "DIRECT_USER_REPLY_IN_EXISTING_CHAT",
        "answer": "Approve O1 assessment-only experiment (recommended)",
        "recorded_at": datetime.now(UTC).isoformat(),
        "proposal_sha256": hashlib.sha256(proposal.read_bytes()).hexdigest(),
        "maximum_new_calls": 4,
        "cumulative_caps": {"qualification": 12, "study": 92, "total": 104},
    }
    approval_raw = json.dumps(approval, indent=2).encode() + b"\n"
    plan = ProbeManifest(
        configuration=configuration,
        packets=packets,
        permits=[
            make_permit(
                p, f"LOCAL_RESEARCH-operational-o1-{i}", "structured", configuration
            ).model_copy(update={"allow_apply": False})
            for i, p in enumerate(packets)
        ],
        approval_sha256=hashlib.sha256(approval_raw).hexdigest(),
    )
    source = OUT.parent / "week_one_qualification_v1/research.sqlite"
    with sqlite3.connect(source.resolve().as_uri() + "?mode=ro", uri=True) as db:
        assert db.execute("SELECT count(*) FROM week_attempt").fetchone()[0] == 8
        assert not db.execute("SELECT 1 FROM week_attempt WHERE server_complete=0").fetchone()
        with sqlite3.connect(OUT / "before_amendment.sqlite") as backup:
            db.backup(backup)
    (OUT / "approval.json").write_bytes(approval_raw)
    envelope = {
        "version": "o1-frozen-execution-manifest-v1",
        "model_config": config.model_dump(mode="json"),
        "plan": plan.model_dump(mode="json"),
        "plan_sha256": digest(plan.model_dump(mode="json")),
        "runner_sha256": hashlib.sha256((OUT / "run_case.py").read_bytes()).hexdigest(),
        "prepare_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "old_database_backup_sha256": hashlib.sha256(
            (OUT / "before_amendment.sqlite").read_bytes()
        ).hexdigest(),
    }
    frozen = json.dumps(envelope, indent=2).encode() + b"\n"
    (OUT / "manifest.json").write_bytes(frozen)
    (OUT / "manifest.sha256").write_text(hashlib.sha256(frozen).hexdigest() + "\n")
    print("Frozen O1 manifest/approval and backup; no budget amendment or inference yet")


if __name__ == "__main__":
    main()
