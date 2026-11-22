"""Offline, externally pinned inspection of C2's retained HTTP authentication rejection.

This receipt describes a terminal HTTP response, not completed model generation or
upstream backend shutdown. It never clears a ledger flag or authorizes another call.
Frozen dispatchers and their dependency pins remain unchanged.
"""

import argparse
import hashlib
import json
import sqlite3
from contextlib import closing
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Literal

from saferev.research_contract import digest
from saferev.research_model import parse_json

PINS = {
    "manifest.json": "242b8219ba2571490e8cda929b41477c952e5db4166d97500939682c0bd4b18c",
    "result.json": "7a72d355d1a162a64b8ac7180dc6059b69fddff583141342c82065f07f7f5101",
    "compact-propose.actual.request.json":
        "25f1cbf51cafef9e08346992f451eb38c288cc02f0318d23610ffe0393b1edf6",
    "compact-propose.actual.raw.json":
        "f39b276ac5d639eed5759569c68389c85b2c222219d8c7f6abfb420f1013379c",
    "attempts.json": "2f61053944d7be13ec1a8449792cc2c50232abf2234353d7bb8c4929cb56c37b",
}
ATTEMPT_ID = "cd0d3bf6-015c-4568-a244-1511203abef3"
ATTEMPT_RESULT_SHA256 = "196a74892c39ba92f19c8bef0af2ca9fca509a2b462a86f88f9ecd2f39f8468e"


@dataclass(frozen=True)
class CloudRejectionReceipt:
    manifest_sha256: str
    request_sha256: str
    response_sha256: str
    terminal_result_sha256: str
    attempt_result_sha256: str
    attempt_snapshot_sha256: str
    attempt_id: str
    started_at: str
    finished_at: str
    elapsed_seconds: float
    raw_response_bytes: int
    catalog_sha256: str
    qualification_reservations: int
    study_reservations: int
    version: Literal["c2-http-rejection-inspection-v1"] = "c2-http-rejection-inspection-v1"
    disposition: Literal["RETAINED_HTTP_401_AUTH_REJECTION"] = "RETAINED_HTTP_401_AUTH_REJECTION"
    http_status: Literal[401] = 401
    original_server_complete: Literal[False] = False
    backend_completion_established: Literal[False] = False
    annotation_validated: Literal[False] = False
    verification_dispatched: Literal[False] = False
    new_dispatch_authorized: Literal[False] = False


def _read(path: Path) -> bytes:
    if path.is_symlink() or not path.is_file() or path.stat().st_size > 100_000:
        raise ValueError("Missing, symlinked or oversized C2 evidence")
    with path.open("rb") as handle:
        raw = handle.read(100_001)
    if len(raw) > 100_000:
        raise ValueError("C2 evidence exceeds inspection bound")
    return raw


def _object(raw: str | bytes) -> dict[str, object]:
    if len(raw) > 100_000:
        raise ValueError("C2 object exceeds inspection bound")
    value = parse_json(raw.decode() if isinstance(raw, bytes) else raw)
    if not isinstance(value, dict):
        raise ValueError("C2 JSON object required")
    return {str(k): v for k, v in value.items()}


def load_cloud_rejection(database: Path, artifacts: Path) -> CloudRejectionReceipt:
    """Read a consistent ledger snapshot; return sanitized failure metadata only.

    Exact historical pins are checked without re-running runtime qualification,
    source admission or the frozen C2 dispatcher. No request/error text is returned.
    The resulting receipt is evidence for a future explicit protocol decision, not
    a substitute for backend-completion evidence or that protocol's admission gate.
    """
    evidence = {name: _read(artifacts / name) for name in PINS}
    if any(hashlib.sha256(raw).hexdigest() != PINS[name] for name, raw in evidence.items()):
        raise ValueError("Frozen C2 evidence bytes differ")
    manifest = _object(evidence["manifest.json"])
    terminal = _object(evidence["result.json"])
    request = _object(evidence["compact-propose.actual.request.json"])
    archived_attempts = parse_json(evidence["attempts.json"].decode())
    if not isinstance(archived_attempts, list) or len(archived_attempts) != 1:
        raise ValueError("Frozen C2 attempt snapshot differs")
    raw = evidence["compact-propose.actual.raw.json"]
    experiment = PINS["manifest.json"]
    if digest(manifest) != experiment or request.get("experiment_sha256") != experiment:
        raise ValueError("C2 manifest/request identity differs")
    if (
        _object(raw) != {"error": "Unauthorized"}
        or terminal.get("operational_pass") is not False
        or terminal.get("simulation") is not False
        or terminal.get("execution_authorized") is not False
        or terminal.get("semantic_accuracy_established") is not False
        or terminal.get("before_sha256") != terminal.get("after_sha256")
        or not isinstance(terminal.get("before_sha256"), str)
    ):
        raise ValueError("C2 rejection/unchanged catalog differs")
    if database.is_symlink() or not database.is_file() or database.stat().st_size > 16_000_000:
        raise ValueError("Existing bounded C2 database required")
    with closing(sqlite3.connect(database.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA query_only=ON")
        db.execute("BEGIN")
        amendment = db.execute("SELECT manifest FROM week_cloud_c2 WHERE id=1").fetchone()
        if amendment is None or _object(amendment[0]) != manifest:
            raise ValueError("Stored C2 manifest differs")
        counts = dict(db.execute("SELECT phase,count(*) FROM week_attempt GROUP BY phase"))
        if (
            set(counts) - {"qualification", "study"}
            or not 14 <= counts.get("qualification", 0) <= 16
            or not 0 <= counts.get("study", 0) <= 88
            or sum(counts.values()) > 104
        ):
            raise ValueError("Cumulative reservations exceed accepted bounds")
        cases = db.execute("SELECT * FROM week_cloud_case").fetchall()
        if (
            len(cases) != 1 or cases[0]["id"] != 1
            or cases[0]["status"] != "FAILED_STOPPED"
            or _object(cases[0]["result"]) != terminal
            or cases[0]["started_at"] != terminal["started_at"]
        ):
            raise ValueError("C2 terminal failure differs")
        attempts = db.execute(
            "SELECT * FROM week_attempt WHERE case_sha=? OR "
            "CASE WHEN json_valid(request) THEN json_extract(request,'$.experiment_sha256') "
            "END=? ORDER BY rowid", (experiment, experiment),
        ).fetchall()
        if len(attempts) != 1:
            raise ValueError("Stopped C2 must retain only its first annotation attempt")
        attempt = attempts[0]
        if (
            dict(attempt) != archived_attempts[0]
            or attempt["id"] != ATTEMPT_ID or attempt["case_sha"] != experiment
            or attempt["phase"] != "qualification" or attempt["method"] != "structured"
            or attempt["stage"] != "compact-propose" or not attempt["finished_at"]
            or attempt["server_complete"] != 0 or _object(attempt["request"]) != request
            or hashlib.sha256(attempt["result"].encode()).hexdigest() != ATTEMPT_RESULT_SHA256
        ):
            raise ValueError("C2 attempt binding or original completion flag differs")
        result = _object(attempt["result"])
        if (
            result.get("error") != terminal["failure"] or result.get("raw_bytes") != len(raw)
            or result.get("raw_sha256") != PINS["compact-propose.actual.raw.json"]
            or result.get("metrics") != {}
        ):
            raise ValueError("C2 attempt rejection differs")
        size, count = db.execute(
            "SELECT coalesce(sum(length(bytes)),0),count(*) FROM week_cloud_raw "
            "WHERE attempt_id=?", (ATTEMPT_ID,),
        ).fetchone()
        if size != len(raw) or not 1 <= count <= len(raw):
            raise ValueError("C2 retained raw response size/chunk count differs")
        chunks = db.execute(
            "SELECT seq,bytes FROM week_cloud_raw WHERE attempt_id=? ORDER BY seq", (ATTEMPT_ID,),
        ).fetchall()
        if [row["seq"] for row in chunks] != list(range(count)) or b"".join(
            row["bytes"] for row in chunks
        ) != raw:
            raise ValueError("C2 retained raw response differs")
        elapsed = result["elapsed_seconds"]
        if not isinstance(elapsed, (int, float)) or not 0 <= elapsed < 180:
            raise ValueError("C2 rejection timing differs")
        return CloudRejectionReceipt(
            experiment, PINS["compact-propose.actual.request.json"],
            PINS["compact-propose.actual.raw.json"], PINS["result.json"],
            ATTEMPT_RESULT_SHA256, PINS["attempts.json"], ATTEMPT_ID,
            attempt["started_at"], attempt["finished_at"],
            float(elapsed), len(raw), str(terminal["before_sha256"]),
            counts["qualification"], counts.get("study", 0),
        )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", type=Path, required=True)
    parser.add_argument("--artifacts", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(asdict(load_cloud_rejection(args.database, args.artifacts)), sort_keys=True))


if __name__ == "__main__":
    main()
