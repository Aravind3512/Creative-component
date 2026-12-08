"""Finite, restart-safe Ollama calls for a separately approved presentation demo.

This is an additive operational path. It does not grant research quota, collection,
Slurm, model installation, or execution authority. The operator supplies a pinned
manifest and a loopback runtime inside an already allocated finite job.
"""

import hashlib
import json
import os
import sqlite3
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Literal

import httpx
from pydantic import AwareDatetime, Field, StrictInt, model_validator

from saferev.bounded_http import read_response as bounded_read
from saferev.claim_contract import Checksum, ContractModel
from saferev.operations.contracts import Annotation, Verification, WorkItem
from saferev.operations.domain import check_annotation, expected_partition
from saferev.operations.model_io import (
    ResponseFailure,
    RuntimeOptions,
    Stage,
    build_request,
    read_response,
)
from saferev.research_contract import canonical, digest
from saferev.research_model import RawSink

CASES = ("changed", "preserved", "missing_context", "scope_mismatch")


class FiniteDemoPlan(ContractModel):
    version: Literal["finite-presentation-model-v1"] = "finite-presentation-model-v1"
    starts_at: AwareDatetime
    ends_at: AwareDatetime
    runtime_binary_sha256: Checksum
    model_digest: Checksum
    options: RuntimeOptions
    pair_certificate_sha256: Checksum
    pair_packet_sha256: Checksum
    slurm_account: str = Field(min_length=1, max_length=100, pattern=r"^[A-Za-z0-9_.-]+$")
    slurm_partition: str = Field(min_length=1, max_length=50, pattern=r"^[A-Za-z0-9_.-]+$")
    slurm_qos: str = Field(min_length=1, max_length=50, pattern=r"^[A-Za-z0-9_.-]+$")
    gpu_type: str = Field(min_length=1, max_length=50, pattern=r"^[A-Za-z0-9_.-]+$")
    gpu_count: Literal[1] = 1
    max_gpu_jobs: Literal[2] = 2
    max_job_minutes: StrictInt = Field(ge=1, le=30)
    max_calls: Literal[10] = 10
    max_call_seconds: StrictInt = Field(ge=10, le=180)
    endpoint: Literal["http://127.0.0.1:11435"] = "http://127.0.0.1:11435"

    @model_validator(mode="after")
    def finite_window(self) -> "FiniteDemoPlan":
        if self.options.model != "qwen3:4b":
            raise ValueError("Presentation plan pins qwen3:4b")
        if not self.starts_at < self.ends_at:
            raise ValueError("Finite model window must be ordered")
        if (self.ends_at - self.starts_at).total_seconds() > 7200:
            raise ValueError("Finite model window exceeds two hours")
        return self


def require_slurm_allocation(plan: FiniteDemoPlan) -> str:
    """Refuse login-node/model calls and mismatched account/partition/GPU count."""
    job = os.environ.get("SLURM_JOB_ID", "")
    if not job.isdecimal():
        raise PermissionError("Finite model operation requires a Slurm job allocation")
    if (
        os.environ.get("SLURM_JOB_ACCOUNT") != plan.slurm_account
        or os.environ.get("SLURM_JOB_PARTITION") != plan.slurm_partition
        or os.environ.get("SLURM_GPUS_ON_NODE") != "1"
    ):
        raise PermissionError("Slurm account, partition or one-GPU allocation differs")
    return job


class FiniteCallLedger:
    """One exact plan, at most ten attempted calls; ambiguous attempts stay spent."""

    def __init__(self, path: Path, plan: FiniteDemoPlan) -> None:
        self.path = path
        self.plan = FiniteDemoPlan.model_validate(plan)
        if path.is_symlink() or not path.is_file():
            raise ValueError("Existing finite call ledger required")
        with self._connect() as db:
            row = db.execute("SELECT value FROM meta WHERE key='plan_sha256'").fetchone()
            if row is None or row[0] != digest(self.plan.model_dump(mode="json")):
                raise ValueError("Finite call ledger plan differs")

    @classmethod
    def create(cls, path: Path, plan: FiniteDemoPlan) -> "FiniteCallLedger":
        plan = FiniteDemoPlan.model_validate(plan)
        if path.exists() or path.is_symlink():
            raise FileExistsError("Finite call ledger must be new")
        path.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(path) as db:
            db.execute("PRAGMA synchronous=FULL")
            db.execute("CREATE TABLE meta(key TEXT PRIMARY KEY,value TEXT NOT NULL)")
            db.execute(
                "CREATE TABLE call(id TEXT PRIMARY KEY,phase TEXT NOT NULL,stage TEXT NOT NULL,"
                "status TEXT NOT NULL,request_sha256 TEXT NOT NULL,raw BLOB NOT NULL,"
                "backend_complete INTEGER NOT NULL DEFAULT 0,result TEXT)"
            )
            db.execute("CREATE TABLE qualified_case(name TEXT PRIMARY KEY)")
            db.execute(
                "INSERT INTO meta VALUES('plan_sha256',?)",
                (digest(plan.model_dump(mode="json")),),
            )
            db.commit()
        return cls(path, plan)

    def _connect(self) -> sqlite3.Connection:
        db = sqlite3.connect(self.path, timeout=10)
        db.execute("PRAGMA busy_timeout=10000")
        db.execute("PRAGMA synchronous=FULL")
        return db

    def reserve(self, phase: str, stage: Stage, request: dict[str, object]) -> str:
        job = require_slurm_allocation(self.plan)
        now = datetime.now(UTC)
        if not self.plan.starts_at <= now < self.plan.ends_at:
            raise PermissionError("Finite model window is closed")
        if phase not in CASES and phase != "real_wzdx":
            raise ValueError("Unapproved finite model phase")
        if phase == "real_wzdx" and not self.qualified():
            raise PermissionError("Four qualification cases have not passed")
        call_id = f"{phase}:{stage}"
        job_phase = "qualification" if phase in CASES else "real_wzdx"
        with self._connect() as db:
            db.execute("BEGIN IMMEDIATE")
            prior_job = db.execute(
                "SELECT value FROM meta WHERE key=?", (f"slurm_job:{job_phase}",)
            ).fetchone()
            if prior_job is not None and prior_job[0] != job:
                raise PermissionError("Finite phase cannot move to another Slurm job")
            assigned = db.execute(
                "SELECT COUNT(*) FROM meta WHERE key LIKE 'slurm_job:%'"
            ).fetchone()[0]
            if prior_job is None and assigned >= self.plan.max_gpu_jobs:
                raise PermissionError("Finite GPU job ceiling reached")
            if db.execute("SELECT 1 FROM call WHERE status!='VALIDATED'").fetchone():
                raise RuntimeError("Failed or ambiguous model attempt blocks dispatch")
            if (
                stage == "verification"
                and not db.execute(
                    "SELECT 1 FROM call WHERE id=? AND status='VALIDATED'",
                    (f"{phase}:annotation",),
                ).fetchone()
            ):
                raise ValueError("Verification requires a completed same-phase annotation")
            if db.execute("SELECT COUNT(*) FROM call").fetchone()[0] >= self.plan.max_calls:
                raise RuntimeError("Finite model call ceiling reached")
            if prior_job is None:
                db.execute("INSERT INTO meta VALUES(?,?)", (f"slurm_job:{job_phase}", job))
            db.execute(
                "INSERT INTO call(id,phase,stage,status,request_sha256,raw) VALUES(?,?,?,?,?,X'')",
                (call_id, phase, stage, "STARTED", digest(request)),
            )
            db.commit()
        return call_id

    def append_raw(self, call_id: str, chunk: bytes) -> None:
        with self._connect() as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute(
                "SELECT length(raw),status FROM call WHERE id=?", (call_id,)
            ).fetchone()
            if row is None or row[1] != "STARTED" or row[0] + len(chunk) > 128_000:
                raise ValueError("Invalid or oversized retained model response")
            db.execute("UPDATE call SET raw=CAST(raw||? AS BLOB) WHERE id=?", (chunk, call_id))
            db.commit()

    def finish(
        self, call_id: str, result: Annotation | Verification | None, *, backend_complete: bool
    ) -> None:
        if result is not None and not backend_complete:
            raise ValueError("Model result requires observed completion")
        with self._connect() as db:
            db.execute("BEGIN IMMEDIATE")
            changed = db.execute(
                "UPDATE call SET status=?,backend_complete=?,result=? "
                "WHERE id=? AND status='STARTED'",
                (
                    "VALIDATED" if result is not None else "FAILED",
                    int(backend_complete),
                    canonical(result.model_dump(mode="json")).decode() if result else None,
                    call_id,
                ),
            ).rowcount
            if changed != 1:
                raise ValueError("Missing or terminal finite model attempt")
            db.commit()

    def qualified(self) -> bool:
        with self._connect() as db:
            rows = db.execute(
                "SELECT id,status FROM call WHERE phase!='real_wzdx' ORDER BY id"
            ).fetchall()
            passed = [row[0] for row in db.execute("SELECT name FROM qualified_case ORDER BY name")]
        expected = sorted(
            f"{case}:{stage}" for case in CASES for stage in ("annotation", "verification")
        )
        return (
            [row[0] for row in rows] == expected
            and all(row[1] == "VALIDATED" for row in rows)
            and passed == sorted(CASES)
        )

    def mark_case_pass(self, case: str) -> None:
        if case not in CASES:
            raise ValueError("Unknown qualification case")
        with self._connect() as db:
            db.execute("BEGIN IMMEDIATE")
            rows = db.execute(
                "SELECT stage,status FROM call WHERE phase=? ORDER BY stage", (case,)
            ).fetchall()
            if rows != [("annotation", "VALIDATED"), ("verification", "VALIDATED")]:
                raise ValueError("Qualification case lacks two retained valid stages")
            db.execute("INSERT INTO qualified_case VALUES(?)", (case,))
            db.commit()

    def receipt(self) -> dict[str, object]:
        with self._connect() as db:
            rows = db.execute(
                "SELECT id,status,request_sha256,hex(raw),backend_complete,result "
                "FROM call ORDER BY id"
            ).fetchall()
        return {
            "plan_sha256": digest(self.plan.model_dump(mode="json")),
            "qualified": self.qualified(),
            "calls": [
                {
                    "id": row[0],
                    "status": row[1],
                    "request_sha256": row[2],
                    "raw_sha256": hashlib.sha256(bytes.fromhex(row[3])).hexdigest(),
                    "backend_complete": bool(row[4]),
                    "result": json.loads(row[5]) if row[5] else None,
                }
                for row in rows
            ],
        }


class PinnedOllama:
    """Loopback-only, one bounded POST per reserved call; no retry or model pull."""

    def __init__(self, plan: FiniteDemoPlan, binary: Path) -> None:
        self.plan = FiniteDemoPlan.model_validate(plan)
        if binary.is_symlink() or not binary.is_file():
            raise ValueError("Regular pinned runtime binary required")
        if hashlib.sha256(binary.read_bytes()).hexdigest() != plan.runtime_binary_sha256:
            raise ValueError("Runtime binary bytes differ from finite plan")

    def check_model(self) -> None:
        with httpx.Client(trust_env=False, follow_redirects=False) as client:
            raw = bounded_read(
                client,
                "GET",
                self.plan.endpoint + "/api/tags",
                max_bytes=128_000,
                timeout=self.plan.max_call_seconds,
            )
        value = json.loads(raw)
        models = value.get("models") if isinstance(value, dict) else None
        matches = (
            [m for m in models if isinstance(m, dict) and m.get("name") == self.plan.options.model]
            if isinstance(models, list)
            else []
        )
        if len(matches) != 1 or matches[0].get("digest") != self.plan.model_digest:
            raise ValueError("Selected model digest differs from finite plan")

    def call(
        self,
        item: WorkItem,
        stage: Stage,
        ledger: FiniteCallLedger,
        phase: str,
        *,
        candidate: Annotation | None = None,
        extra_sink: RawSink | None = None,
    ) -> Annotation | Verification:
        if not self.plan.starts_at <= datetime.now(UTC) < self.plan.ends_at:
            raise PermissionError("Finite model window is closed")
        self.check_model()
        request = build_request(stage, item, self.plan.options, candidate=candidate)
        call_id = ledger.reserve(phase, stage, request)
        complete = False
        remaining = (self.plan.ends_at - datetime.now(UTC)).total_seconds()
        deadline = time.monotonic() + min(self.plan.max_call_seconds, remaining)

        def retain(chunk: bytes) -> None:
            if time.monotonic() >= deadline:
                raise TimeoutError("Finite model call wall time expired")
            ledger.append_raw(call_id, chunk)
            if extra_sink is not None:
                extra_sink(chunk)

        try:
            with (
                httpx.Client(trust_env=False, follow_redirects=False) as client,
                client.stream(
                    "POST",
                    self.plan.endpoint + "/api/chat",
                    json=request,
                    timeout=self.plan.max_call_seconds,
                ) as response,
            ):
                result = read_response(
                    response,
                    stage,
                    model=self.plan.options.model,
                    sink=retain,
                    expected_annotation_sha256=digest(candidate.model_dump(mode="json"))
                    if candidate
                    else None,
                )
            complete = True
            if time.monotonic() >= deadline:
                raise TimeoutError("Finite model call completed after wall deadline")
            ledger.finish(call_id, result, backend_complete=True)
            return result
        except ResponseFailure as error:
            complete = error.backend_complete
            ledger.finish(call_id, None, backend_complete=complete)
            raise
        except Exception:
            ledger.finish(call_id, None, backend_complete=complete)
            raise


def qualify_case(
    item: WorkItem,
    case: str,
    runtime: PinnedOllama,
    ledger: FiniteCallLedger,
) -> None:
    if case not in CASES or item.observation.material != "AUTHORED":
        raise PermissionError("Qualification requires a named authored case")
    annotation = Annotation.model_validate(runtime.call(item, "annotation", ledger, case))
    expected = expected_partition(item)
    if (
        set(annotation.changed) != set(expected.changed)
        or set(annotation.preserved) != set(expected.preserved)
        or set(annotation.deferred) != set(expected.deferred)
    ):
        raise ValueError("Qualification annotation partition differs from authored reference")
    if case in {"missing_context", "scope_mismatch"}:
        bad = Annotation(
            changed=["end_date"],
            deferred=[key for key in expected.deferred if key != "end_date"],
            reason="Deliberately unsupported qualification candidate",
        )
        candidate = bad
        verdict = "UNSUPPORTED"
    else:
        candidate = annotation
        verdict = "SUPPORTED"
    verification = Verification.model_validate(
        runtime.call(item, "verification", ledger, case, candidate=candidate)
    )
    if verification.verdict != verdict:
        raise ValueError("Qualification verifier failed authored positive/negative case")
    if verdict == "SUPPORTED":
        check_annotation(item, candidate)
    ledger.mark_case_pass(case)
