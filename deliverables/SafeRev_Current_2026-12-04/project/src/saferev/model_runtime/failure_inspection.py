"""Read-only metadata for the frozen Q2 failure; never an admission or dispatch path.

Historical source pins are compared as saved bytes, not renewed against raw sources.
Only failure/runtime metadata leaves this boundary. New experiments need their own
inspector; this one deliberately refuses a different Q2 outcome or extra Q2 calls.
"""

import hashlib
import json
import sqlite3
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path

from saferev.model_runtime.context_input import TokenProof, frame_request, verify_context
from saferev.model_runtime.context_probe import ContextManifest
from saferev.research_contract import canonical, catalog_hash, digest

MANIFEST_SHA256 = "749a6945da5c78c478e13fae650f844213c191f052f6484d6293a868e2480e09"
RECEIPT_SHA256 = "187802a6a962ab0ec3fb6366f9f69c413f0767647ee3f3e9df46a8f7878baf2d"
RESULT_SHA256 = "d863126155080e6012f4598fb861bf89b9860416b420ca919ec881ffa4692ba5"


@dataclass(frozen=True)
class Q2Failure:
    manifest_sha256: str
    experiment_sha256: str
    attempt_id: str
    qualification_attempts: int
    study_attempts: int
    context_tokens: int
    output_cap: int
    prompt_tokens: int
    timeout_seconds: int
    elapsed_seconds: float
    raw_response_bytes: int
    raw_response_sha256: str
    started_at: str
    finished_at: str
    catalog_sha256: str
    backend_receipt_sha256: str


def _read(path: Path, limit: int) -> bytes:
    if path.is_symlink() or not path.is_file() or path.stat().st_size > limit:
        raise ValueError("Missing or oversized Q2 inspection artifact")
    with path.open("rb") as handle:
        value = handle.read(limit + 1)
    if len(value) > limit:
        raise ValueError("Q2 inspection artifact exceeds bound")
    return value


def _object(raw: str | bytes) -> dict[str, object]:
    if len(raw) > 1_000_000:
        raise ValueError("Q2 JSON bound exceeded")
    value = json.loads(raw)
    if not isinstance(value, dict):
        raise ValueError("Q2 object required")
    return {str(k): v for k, v in value.items()}


def load_q2_failure(database: Path, artifacts: Path) -> Q2Failure:
    """Inspect bound terminal records with SQLite mode=ro; no store/worker creation.

    This is a historical display, not a current source eligibility check. The fixed
    external pins prevent a substituted summary/manifest from promoting a failure.
    No prompt, source fields, model reasoning or arbitrary stored errors are returned.
    """
    raw_manifest = _read(artifacts / "manifest.json", 1_000_000)
    if hashlib.sha256(raw_manifest).hexdigest() != MANIFEST_SHA256:
        raise ValueError("Frozen Q2 manifest bytes differ")
    envelope = _object(raw_manifest)
    plan = ContextManifest.model_validate_json(canonical(envelope["plan"]))
    experiment = digest(plan.model_dump(mode="json"))
    if envelope.get("plan_sha256") != experiment:
        raise ValueError("Frozen Q2 plan hash differs")
    result_bytes = _read(artifacts / "case_1_result.json", 20_000)
    receipt_bytes = _read(artifacts / "backend_shutdown.json", 20_000)
    if (hashlib.sha256(result_bytes).hexdigest() != RESULT_SHA256
            or hashlib.sha256(receipt_bytes).hexdigest() != RECEIPT_SHA256):
        raise ValueError("Frozen Q2 failure/abort evidence differs")
    expected_result, receipt = _object(result_bytes), _object(receipt_bytes)
    # Do not instantiate a ledger: even its read helpers open a read/write connection.
    if database.is_symlink() or not database.is_file() or database.stat().st_size > 16_000_000:
        raise ValueError("Existing bounded Q2 ledger required")
    with closing(sqlite3.connect(database.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA query_only=ON")
        db.execute("BEGIN")
        amended = db.execute("SELECT manifest FROM week_context_q2 WHERE id=1").fetchone()
        if amended is None or digest(_object(amended[0])) != experiment:
            raise ValueError("Ledger Q2 amendment differs from frozen external plan")
        counts = dict(db.execute("SELECT phase,count(*) FROM week_attempt GROUP BY phase"))
        if (set(counts) - {"qualification", "study"}
                or not 13 <= counts.get("qualification", 0) <= plan.qualification_cap
                or counts.get("study", 0) > plan.study_cap
                or sum(counts.values()) > plan.total_cap):
            raise ValueError("Invalid cumulative reservations")
        cases = db.execute("SELECT * FROM week_context_case ORDER BY case_index").fetchall()
        if (len(cases) != 1 or cases[0]["case_index"] != 0
                or cases[0]["status"] != "FAILED_STOPPED"
                or _object(cases[0]["result"]) != expected_result):
            raise ValueError("Q2 terminal failure/order differs")
        case_hashes = tuple(digest({"experiment": experiment, "index": i}) for i in (0, 1))
        attempts = db.execute(
            "SELECT * FROM week_attempt WHERE case_sha IN (?,?) OR "
            "CASE WHEN json_valid(request) THEN json_extract(request,'$.experiment_sha256') "
            "END=? ORDER BY rowid", (*case_hashes, experiment)
        ).fetchall()
        if len(attempts) != 1:
            raise ValueError("Stopped Q2 must contain only its first annotation attempt")
        attempt = attempts[0]
        if (attempt["case_sha"] != case_hashes[0] or attempt["phase"] != "qualification"
                or attempt["method"] != "structured" or attempt["stage"] != "compact-propose"
                or not attempt["finished_at"]):
            raise ValueError("Q2 attempt identity/stage differs")
        request = _object(attempt["request"])
        if request.get("experiment_sha256") != experiment:
            raise ValueError("Q2 request belongs to a different experiment")
        bound_request = _object(canonical(request["request"]))
        framed = _object(canonical(bound_request["request"]))
        proof = TokenProof.model_validate_json(canonical(bound_request["proof"]))
        verify_context(framed, proof)
        expected_input: dict[str, object] = {
            "packet": plan.packets[0].model_dump(mode="json"),
            "current_extraction": plan.extractions[0].model_dump(mode="json"),
        }
        if (bound_request["input"] != expected_input or proof.tokens != 6085
                or framed != frame_request("compact-propose", expected_input)):
            raise ValueError("Saved Q2 input or context proof differs")
        result = _object(attempt["result"])
        chunks = db.execute(
            "SELECT seq,bytes FROM week_context_raw WHERE attempt_id=? ORDER BY seq",
            (attempt["id"],),
        ).fetchall()
        # The actual timeout retained zero bytes. Do not infer a successful response
        # from server_complete: its flag was resolved by external backend abort.
        if (chunks or result.get("raw_bytes") != 0
                or result.get("raw_sha256") != hashlib.sha256(b"").hexdigest()
                or result.get("error") != "ReadTimeout: timed out"
                or _read(artifacts / "case_1_annotation.raw", 1) != b""):
            raise ValueError("Q2 empty timeout response differs")
        resolution = db.execute(
            "SELECT receipt,receipt_sha256 FROM week_context_resolution WHERE attempt_id=?",
            (attempt["id"],),
        ).fetchone()
        if (resolution is None or _object(resolution[0]) != receipt
                or resolution[1] != RECEIPT_SHA256
                or receipt.get("attempt_id") != attempt["id"]
                or receipt.get("work_ended_by_owned_shutdown") is not True
                or receipt.get("completed_annotation") is not False
                or attempt["server_complete"] != 1):
            raise ValueError("Q2 backend abort resolution differs")
        state_hash = catalog_hash(plan.packets[0].prior_claims)
        if (expected_result.get("simulation") is not False
                or expected_result.get("execution_authorized") is not False
                or expected_result.get("operational_pass") is not False
                or expected_result.get("before_sha256") != state_hash
                or expected_result.get("after_sha256") != state_hash):
            raise ValueError("Q2 failure/catalog evidence differs")
        elapsed = result.get("elapsed_seconds")
        if not isinstance(elapsed, (int, float)) or not 180 <= elapsed < 365:
            raise ValueError("Q2 elapsed time differs")
        return Q2Failure(
            MANIFEST_SHA256, experiment, attempt["id"], counts["qualification"],
            counts.get("study", 0), 8192, 512, proof.tokens, 180, float(elapsed), 0,
            hashlib.sha256(b"").hexdigest(), attempt["started_at"], attempt["finished_at"],
            state_hash, RECEIPT_SHA256,
        )
