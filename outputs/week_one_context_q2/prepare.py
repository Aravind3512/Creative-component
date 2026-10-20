"""Prepare approved Q2 and renew real admission once; no inference or model server."""

import hashlib
import json
import sqlite3
import time
from datetime import UTC, datetime
from pathlib import Path

import httpx

from saferev.group_registry import GroupRegistry
from saferev.model_runtime.context_probe import ContextLedger, ContextManifest, configuration
from saferev.research_contract import ResearchPacket, digest
from saferev.research_demo import make_permit
from saferev.research_native import declared_extraction
from saferev.research_worker import _wall_limit
from saferev.source_views import admission
from saferev.source_views.packet import PreparedDomainPacket
from saferev.source_views.pair import DevelopmentPairCertificate, certify_development_pair

OUT = Path(__file__).resolve().parent
DATABASE = OUT.parent / "week_one_qualification_v1/research.sqlite"


def sha(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def forbidden(*args, **kwargs):
    raise AssertionError("Preparation forbids parent binding, HTTP and registry append")


def main():
    if any((OUT / name).exists() for name in (
        "manifest.json", "before_q2.sqlite", "admission_result.json"
    )):
        raise RuntimeError("Q2 preparation retained; no silent repeat/reset")
    for name in ("run_case.py", "native_tokenizer.py"):
        assert (OUT / name).is_file()
    prepared = PreparedDomainPacket.model_validate_json(
        Path("outputs/wzdx_domain_packet_v1/prepared_real.json").read_bytes()
    )
    old_certificate = DevelopmentPairCertificate.model_validate_json(
        Path("outputs/wzdx_pair_certificate_v1/certificate.json").read_bytes()
    )
    original_open = Path.open

    def guarded_open(path, *args, **kwargs):
        if path.parent.name == "raw":
            raise AssertionError("Original parents remain closed")
        return original_open(path, *args, **kwargs)

    Path.open = guarded_open
    httpx.Client = forbidden
    admission.bind_capture = forbidden
    GroupRegistry._append = forbidden
    started = time.monotonic()
    try:
        with _wall_limit(240):
            certificate = certify_development_pair(prepared)
        assert certificate == old_certificate
        result = {"status": "CURRENT_ADMISSION_REVALIDATED", "model_calls": 0,
                  "registry_writes": 0, "parent_reopens": 0,
                  "elapsed_seconds": time.monotonic() - started}
    except BaseException as failure:
        result = {"status": "FAILED_STOPPED", "model_calls": 0,
                  "failure": f"{type(failure).__name__}: {failure}",
                  "elapsed_seconds": time.monotonic() - started}
        (OUT / "admission_result.json").write_text(json.dumps(result, indent=2) + "\n")
        raise
    (OUT / "certificate_admission.json").write_text(certificate.model_dump_json(indent=2) + "\n")
    (OUT / "admission_result.json").write_text(json.dumps(result, indent=2) + "\n")
    old = json.loads(Path("outputs/week_one_operational_o1/manifest.json").read_bytes())
    control = ResearchPacket.model_validate(old["plan"]["packets"][0])
    cfg = configuration()
    packets = [prepared.draft.packet, control]
    approval = {
        "authority": "DIRECT_USER_REPLY_IN_EXISTING_CHAT",
        "answer": "Approve bounded Q2 experiment (recommended)",
        "recorded_at": datetime.now(UTC).isoformat(),
        "proposal_sha256": sha(Path(
            "docs/project/WEEK_ONE_CONTEXT_QUALIFICATION_PROPOSAL_2026-10-20.md"
        )),
        "maximum_new_calls": 4,
        "caps": {"qualification": 16, "study": 88, "total": 104},
    }
    approval_bytes = json.dumps(approval, indent=2).encode() + b"\n"
    pins = {}
    for admitted in prepared.admissions:
        for path in (Path(admitted.proof.registry_path), Path(admitted.proof.index_path),
                     Path(admitted.proof.capture_store) / "config.json",
                     Path(admitted.proof.capture_store) / "captures.sqlite"):
            pins[str(path)] = sha(path)
    for name in ("prepare.py", "run_case.py", "native_tokenizer.py"):
        path = OUT / name
        pins[str(path)] = sha(path)
    for name in (
        "model_runtime/budget.py", "model_runtime/operational_probe.py", "bounded_http.py"
    ):
        path = Path("src/saferev") / name
        pins[str(path)] = sha(path)
    plan = ContextManifest(
        configuration=cfg, packets=packets,
        extractions=[prepared.draft.current_extraction, declared_extraction(control)],
        permits=[make_permit(p, f"LOCAL_RESEARCH-context-q2-{i}", "structured", cfg).model_copy(
            update={"allow_apply": False}
        ) for i, p in enumerate(packets)],
        prepared=prepared, certificate=certificate, file_pins=pins,
        approval_sha256=hashlib.sha256(approval_bytes).hexdigest(),
    )
    with sqlite3.connect(DATABASE.resolve().as_uri() + "?mode=ro", uri=True) as source:
        assert source.execute("SELECT count(*) FROM week_attempt").fetchone()[0] == 12
        assert not source.execute("SELECT 1 FROM week_attempt WHERE server_complete=0").fetchone()
        with sqlite3.connect(OUT / "before_q2.sqlite") as backup:
            source.backup(backup)
    envelope = {
        "version": "q2-external-execution-manifest-v1", "plan": plan.model_dump(mode="json"),
        "plan_sha256": digest(plan.model_dump(mode="json")),
        "backup_sha256": sha(OUT / "before_q2.sqlite"),
    }
    frozen = json.dumps(envelope, indent=2).encode() + b"\n"
    (OUT / "approval.json").write_bytes(approval_bytes)
    (OUT / "manifest.json").write_bytes(frozen)
    (OUT / "manifest.sha256").write_text(hashlib.sha256(frozen).hexdigest() + "\n")
    ContextLedger(DATABASE, envelope["plan_sha256"]).approve(plan)
    print(json.dumps({**result, "plan_sha256": envelope["plan_sha256"],
                      "allocation_amended": "16qualification/88study/104total",
                      "actual_reservations": 12}), flush=True)


if __name__ == "__main__":
    main()
