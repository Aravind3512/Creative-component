"""One current-custody real development-pair assessment; no model or raw parent access."""

import hashlib
import json
import time
from datetime import UTC, datetime
from pathlib import Path

import httpx

from saferev.group_registry import GroupRegistry
from saferev.research_worker import _wall_limit
from saferev.source_views import admission
from saferev.source_views.packet import PreparedDomainPacket
from saferev.source_views.pair import certify_development_pair

OUT = Path(__file__).resolve().parent
REPORT = OUT / "actual_result.json"
if REPORT.exists():
    raise RuntimeError("Retained assessment exists; no silent rescan")


def forbidden(*args, **kwargs):
    raise AssertionError("No parent rebind, HTTP or registry write permitted")


admission.bind_capture = forbidden
GroupRegistry._append = forbidden
httpx.Client = forbidden
original_open = Path.open


def guarded_open(path, *args, **kwargs):
    if path.parent.name == "raw":
        raise AssertionError("Original raw parent must remain closed")
    return original_open(path, *args, **kwargs)


Path.open = guarded_open
prepared = PreparedDomainPacket.model_validate_json(
    Path("outputs/wzdx_domain_packet_v1/prepared_real.json").read_bytes()
)
registry = Path(prepared.admissions[0].proof.registry_path)
with registry.open("rb") as handle:
    before = hashlib.file_digest(handle, "sha256").hexdigest()
started = datetime.now(UTC).isoformat()
mono = time.monotonic()
try:
    with _wall_limit(240):
        certificate = certify_development_pair(prepared)
    (OUT / "certificate.json").write_text(certificate.model_dump_json(indent=2) + "\n")
    with registry.open("rb") as handle:
        after = hashlib.file_digest(handle, "sha256").hexdigest()
    assert before == after
    report = {
        "status": "CERTIFIED_BOUNDED_REAL_DEVELOPMENT_PAIR",
        "started_at": started,
        "ended_at": datetime.now(UTC).isoformat(),
        "elapsed_seconds": time.monotonic() - mono,
        "observations": len(certificate.ordered_observations),
        "distinct_versions": len(certificate.distinct_feature_sha256),
        "registry_sha256_before": before,
        "registry_sha256_after": after,
        "original_parent_reopens": 0,
        "model_calls": 0,
        "registry_writes": 0,
        "execution_authorized": False,
        "global_benchmark_quota_credit": 0,
    }
except BaseException as error:
    report = {
        "status": "FAILED_OR_INTERRUPTED",
        "error_type": type(error).__name__,
        "reason": str(error),
        "started_at": started,
        "ended_at": datetime.now(UTC).isoformat(),
        "elapsed_seconds": time.monotonic() - mono,
        "model_calls": 0,
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n")
    raise
REPORT.write_text(json.dumps(report, indent=2) + "\n")
print(json.dumps(report), flush=True)
