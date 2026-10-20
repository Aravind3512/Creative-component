"""Approved Q2 assessment-only ledger/probe; separate from historical jobs and replay."""

import fcntl
import hashlib
import time
from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path
from typing import Literal
from uuid import uuid4

import httpx
from jsonschema import Draft202012Validator
from pydantic import Field

from saferev.claim_contract import Checksum, ContractModel
from saferev.model_runtime import context_input
from saferev.model_runtime.budget import AttemptBudget
from saferev.model_runtime.context_input import TokenProof, frame_request, verify_context
from saferev.model_runtime.operational_probe import _now, _object
from saferev.research_contract import (
    ExtractedCatalog,
    ResearchPacket,
    ResearchPermit,
    canonical,
    catalog_hash,
    digest,
    implementation_pin,
    validate_extraction,
)
from saferev.research_native import NativeAssessment, NativeReview, bind_assessment
from saferev.research_worker import _wall_limit
from saferev.source_views.packet import PreparedDomainPacket
from saferev.source_views.pair import DevelopmentPairCertificate, implementation_sha256

VERSION: Literal["week-one-context-qualification-q2"] = "week-one-context-qualification-q2"


def configuration() -> dict[str, object]:
    return {
        **context_input.configuration(),
        "probe_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    }


class ContextManifest(ContractModel):
    version: Literal["week-one-context-qualification-q2"] = VERSION
    configuration: dict[str, object]
    packets: list[ResearchPacket] = Field(min_length=2, max_length=2)
    extractions: list[ExtractedCatalog] = Field(min_length=2, max_length=2)
    permits: list[ResearchPermit] = Field(min_length=2, max_length=2)
    prepared: PreparedDomainPacket
    certificate: DevelopmentPairCertificate
    file_pins: dict[str, Checksum]
    approval_sha256: Checksum
    max_calls: Literal[4] = 4
    qualification_cap: Literal[16] = 16
    study_cap: Literal[88] = 88
    total_cap: Literal[104] = 104
    case_seconds: Literal[365] = 365
    execution_authorized: Literal[False] = False


def check_manifest(manifest: ContextManifest) -> None:
    if manifest.configuration != configuration():
        raise ValueError("Q2 configuration or code pin changed")
    prepared, certificate = manifest.prepared, manifest.certificate
    if (
        certificate.prepared_sha256 != digest(prepared.model_dump(mode="json"))
        or certificate.implementation_sha256 != implementation_sha256()
        or manifest.packets[0] != prepared.draft.packet
        or manifest.extractions[0] != prepared.draft.current_extraction
        or manifest.packets[0].material_kind != "REGISTERED_DEVELOPMENT"
        or manifest.packets[1].material_kind != "AUTHORED_FIXTURE"
    ):
        raise ValueError("Q2 fixed real-first case/certificate binding differs")
    required = {
        prepared.admissions[0].proof.registry_path: certificate.registry_sha256,
        prepared.admissions[0].proof.index_path: certificate.index_sha256,
    }
    if not required.items() <= manifest.file_pins.items() or len(manifest.file_pins) > 32:
        raise ValueError("Q2 requires current registry/index admission pins")
    for name, expected in manifest.file_pins.items():
        path = Path(name)
        if path.is_symlink() or not path.is_file() or path.parent.name == "raw":
            raise ValueError("Invalid Q2 structural pin path; parent raw stays closed")
        with path.open("rb") as handle:
            if hashlib.file_digest(handle, "sha256").hexdigest() != expected:
                raise ValueError("Q2 admission artifact changed")
    for packet, extraction, permit in zip(
        manifest.packets, manifest.extractions, manifest.permits, strict=True
    ):
        validate_extraction(extraction, packet)
        if (
            permit.allow_apply or not permit.catalog_id.startswith("LOCAL_RESEARCH-")
            or permit.method != "structured"
            or permit.packet_sha256 != digest(packet.model_dump(mode="json"))
            or permit.expected_state_sha256 != catalog_hash(packet.prior_claims)
            or permit.model_config_sha256 != digest(manifest.configuration)
            or permit.implementation_sha256 != implementation_pin()
        ):
            raise ValueError("Q2 needs bound external assessment-only permits")


def verification_input(
    packet: ResearchPacket, extraction: ExtractedCatalog, native: NativeAssessment
) -> dict[str, object]:
    """Supplied native facts only; no annotator reasoning, host verdict or reference answers."""
    prior = {c.claim_id: c for c in packet.prior_claims}
    current = {c.claim_id: c for c in extraction.claims}
    candidate = native.model_dump(mode="json", exclude={"reason"})
    candidate["operations"] = [
        {**op.model_dump(mode="json"),
         "expected_claim": prior[op.target_id].model_dump(mode="json")
         if op.target_id is not None else None,
         "proposed_claim": current[op.candidate_id].model_dump(mode="json")
         if op.candidate_id is not None else None}
        for op in native.operations
    ]
    candidate["preserved_claims"] = [prior[i].model_dump(mode="json") for i in native.preserve_ids]
    return {
        "packet": packet.model_dump(mode="json"),
        "current_extraction": extraction.model_dump(mode="json"),
        "candidate_contract": "UNTRUSTED_NATIVE_CANDIDATE_NOT_EXECUTABLE",
        "assessment": candidate,
    }


class ContextLedger(AttemptBudget):
    def __init__(self, database: Path, expected_manifest_sha256: Checksum) -> None:
        super().__init__(database)
        self.expected_manifest_sha256 = expected_manifest_sha256

    def approve(self, manifest: ContextManifest) -> None:
        manifest = ContextManifest.model_validate(manifest.model_dump())
        if digest(manifest.model_dump(mode="json")) != self.expected_manifest_sha256:
            raise ValueError("External Q2 manifest pin differs")
        check_manifest(manifest)
        with self._db() as db:
            db.execute("BEGIN IMMEDIATE")
            exists = db.execute(
                "SELECT 1 FROM sqlite_master WHERE type='table' AND name='week_context_q2'"
            ).fetchone()
            if exists:
                row = db.execute("SELECT manifest FROM week_context_q2 WHERE id=1").fetchone()
                if row is None or _object(row[0]) != manifest.model_dump(mode="json"):
                    raise ValueError("Immutable Q2 amendment differs")
                return
            counts = dict(db.execute("SELECT phase,count(*) FROM week_attempt GROUP BY phase"))
            if counts != {"qualification": 12} or db.execute(
                "SELECT 1 FROM week_phase WHERE phase='study'"
            ).fetchone():
                raise ValueError("Q2 requires twelve old reservations and no study freeze")
            if db.execute(
                "SELECT 1 FROM week_attempt WHERE server_complete=0 OR finished_at IS NULL"
            ).fetchone():
                raise RuntimeError("Unresolved backend blocks Q2 amendment")
            old = db.execute("SELECT manifest FROM week_operational WHERE id=1").fetchone()
            old_packets = _object(old[0]).get("packets") if old is not None else None
            if not isinstance(old_packets, list) or not old_packets or old_packets[0] != (
                manifest.packets[1].model_dump(mode="json")
            ):
                raise ValueError("Q2 control must be exact exposed O1case1")
            passed = db.execute(
                "SELECT count(*) FROM week_probe_case WHERE status='PASSED'"
            ).fetchone()[0]
            if passed != 2:
                raise ValueError("Completed O1 required before Q2")
            for statement in (
                "CREATE TABLE week_context_q2 (id INTEGER PRIMARY KEY CHECK(id=1), "
                "manifest TEXT NOT NULL, approved_at TEXT NOT NULL)",
                "CREATE TABLE week_context_case (case_index INTEGER PRIMARY KEY, "
                "status TEXT NOT NULL, result TEXT, started_at TEXT NOT NULL, ended_at TEXT)",
                "CREATE TABLE week_context_raw (attempt_id TEXT NOT NULL, seq INTEGER NOT NULL, "
                "bytes BLOB NOT NULL, PRIMARY KEY(attempt_id,seq))",
            ):
                db.execute(statement)
            db.execute(
                "INSERT INTO week_context_q2 VALUES (1,?,?)", (manifest.model_dump_json(), _now())
            )

    def manifest(self) -> ContextManifest:
        with self._db() as db:
            row = db.execute("SELECT manifest FROM week_context_q2 WHERE id=1").fetchone()
        if row is None:
            raise ValueError("No Q2 amendment")
        manifest = ContextManifest.model_validate_json(row[0])
        if digest(manifest.model_dump(mode="json")) != self.expected_manifest_sha256:
            raise ValueError("Stored Q2 manifest differs from external pin")
        check_manifest(manifest)
        return manifest

    def open_case(self, index: int) -> dict[str, object] | None:
        if index not in (0, 1):
            raise ValueError("Two fixed Q2 cases only")
        with self._db() as db:
            db.execute("BEGIN IMMEDIATE")
            rows = db.execute("SELECT * FROM week_context_case ORDER BY case_index").fetchall()
            if index < len(rows):
                row = rows[index]
                if row["status"] == "RUNNING":
                    raise RuntimeError("Interrupted Q2 case cannot resample")
                return _object(row["result"])
            if len(rows) != index or any(r["status"] != "PASSED" for r in rows):
                raise RuntimeError("Q2 stopped or fixed order violated")
            db.execute(
                "INSERT INTO week_context_case VALUES (?, 'RUNNING',NULL,?,NULL)", (index, _now())
            )
        return None

    def reserve_context(self, index: int, stage: str, request: dict[str, object]) -> str:
        manifest = self.manifest()
        experiment = digest(manifest.model_dump(mode="json"))
        with self._db() as db:
            db.execute("BEGIN IMMEDIATE")
            if db.execute("SELECT 1 FROM week_attempt WHERE server_complete=0").fetchone():
                raise RuntimeError("Prior backend unresolved")
            cases = db.execute("SELECT * FROM week_context_case ORDER BY case_index").fetchall()
            if not cases or cases[-1]["case_index"] != index or cases[-1]["status"] != "RUNNING":
                raise ValueError("No pending Q2 case")
            rows = db.execute(
                "SELECT * FROM week_attempt WHERE case_sha IN (?,?) ORDER BY rowid",
                tuple(digest({"experiment": experiment, "index": i}) for i in (0, 1)),
            ).fetchall()
            slots = [(i, s) for i in (0, 1) for s in ("compact-propose", "compact-review")]
            if len(rows) >= 4 or (index, stage) != slots[len(rows)]:
                raise ValueError("Q2 fixed stage order; no repeats")
            if any(r["result"] is None or _object(r["result"]).get("error") for r in rows):
                raise RuntimeError("Earlier Q2 attempt failed")
            counts = dict(db.execute("SELECT phase,count(*) FROM week_attempt GROUP BY phase"))
            if (counts.get("qualification", 0) >= 16 or counts.get("study", 0) > 88
                    or sum(counts.values()) >= 104):
                raise RuntimeError("Cumulative Q2 allocation exhausted")
            attempt = str(uuid4())
            db.execute(
                "INSERT INTO week_attempt (id,phase,case_sha,method,stage,request,started_at) "
                "VALUES (?,'qualification',?,'structured',?,?,?)",
                (attempt, digest({"experiment": experiment, "index": index}), stage,
                 canonical({"experiment_sha256": experiment, "request": request}).decode(), _now()),
            )
        return attempt

    def append_raw(self, attempt: str, chunk: bytes) -> None:
        with self._db() as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute(
                "SELECT request,finished_at FROM week_attempt WHERE id=?", (attempt,)
            ).fetchone()
            if row is None or row["finished_at"] is not None or _object(row["request"]).get(
                "experiment_sha256"
            ) != self.expected_manifest_sha256:
                raise ValueError("Only pending owned Q2 attempts can retain raw")
            size, seq = db.execute(
                "SELECT coalesce(sum(length(bytes)),0),count(*) FROM "
                "week_context_raw WHERE attempt_id=?",
                (attempt,),
            ).fetchone()
            if size + len(chunk) > 1_000_000:
                raise ValueError("Q2 raw byte bound exceeded")
            db.execute("INSERT INTO week_context_raw VALUES (?,?,?)", (attempt, seq, chunk))

    def raw(self, attempt: str) -> bytes:
        with self._db() as db:
            return b"".join(r[0] for r in db.execute(
                "SELECT bytes FROM week_context_raw WHERE attempt_id=? ORDER BY seq", (attempt,)
            ))

    def finish_case(self, index: int, status: str, result: dict[str, object]) -> None:
        with self._db() as db:
            changed = db.execute(
                "UPDATE week_context_case SET status=?,result=?,ended_at=? "
                "WHERE case_index=? AND status='RUNNING'",
                (status, canonical(result).decode(), _now(), index),
            ).rowcount
            if changed != 1:
                raise ValueError("Missing or terminal Q2 case; no overwrite")


def run_case(
    ledger: ContextLedger, index: int, counter: Callable[[str], TokenProof], *,
    client: httpx.Client | None = None, simulation: bool = False,
) -> dict[str, object]:
    manifest = ledger.manifest()
    lock_path = ledger.database.with_suffix(".worker.lock")
    if lock_path.is_symlink():
        raise ValueError("Worker lock cannot be symlinked")
    with lock_path.open("a+b") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        cached = ledger.open_case(index)
        if cached is not None:
            return cached
        packet, extraction = manifest.packets[index], manifest.extractions[index]
        result: dict[str, object] = {
            "simulation": simulation, "execution_authorized": False,
            "before_sha256": catalog_hash(packet.prior_claims),
            "after_sha256": catalog_hash(packet.prior_claims),
        }
        payload: dict[str, object] = {
            "packet": packet.model_dump(mode="json"),
            "current_extraction": extraction.model_dump(mode="json"),
        }
        preflight_start = time.monotonic()
        try:
            with _wall_limit(90):
                first_request = frame_request("compact-propose", payload)
                first_prompt = first_request["prompt"]
                if not isinstance(first_prompt, str):
                    raise ValueError("Q2 framed prompt missing")
                first_proof = counter(first_prompt)
                verify_context(first_request, first_proof)
        except BaseException as failure:
            result.update(
                operational_pass=False, failure=f"{type(failure).__name__}: {failure}",
                preflight_seconds=time.monotonic() - preflight_start,
                model_calls=0, ended_at=_now(),
            )
            ledger.finish_case(index, "FAILED_STOPPED", result)
            if not isinstance(failure, Exception):
                raise
            return result
        result["annotation_preflight_seconds"] = time.monotonic() - preflight_start
        started, mono = datetime.now(UTC), time.monotonic()

        def call(stage: str, payload: dict[str, object]) -> object:
            if stage == "compact-propose":
                request, proof = first_request, first_proof
            else:
                request = frame_request(stage, payload)
                prompt = request["prompt"]
                if not isinstance(prompt, str):
                    raise ValueError("Q2 framed prompt missing")
                proof = counter(prompt)
                verify_context(request, proof)
            remaining = min(180.0, mono + 365 - time.monotonic() - 1)
            if remaining <= 0:
                raise TimeoutError("Q2 case deadline exhausted before dispatch")
            attempt = ledger.reserve_context(index, stage, {
                "input": payload, "request": request, "proof": proof.model_dump(mode="json")
            })
            call_start, error = time.monotonic(), None
            try:
                value = context_input.dispatch(
                    request, proof, timeout=remaining,
                    raw_sink=lambda b: ledger.append_raw(attempt, b), client=client,
                )
                schema = request["format"]
                if not isinstance(schema, dict):
                    raise ValueError("Q2 request schema missing")
                Draft202012Validator(schema).validate(value)
                return value
            except BaseException as failure:
                error = f"{type(failure).__name__}: {failure}"
                raise
            finally:
                ledger.finish(attempt, ledger.raw(attempt), time.monotonic() - call_start, error)

        try:
            with _wall_limit(365):
                native = NativeAssessment.model_validate(call("compact-propose", payload))
                result["annotation"] = native.model_dump(mode="json")
                try:
                    bound = bind_assessment(native, packet, extraction)
                    result["host_binding"] = "ACCEPTED_ASSESSMENT_ONLY"
                    result["bound_assessment_sha256"] = digest(bound.model_dump(mode="json"))
                except ValueError as rejection:
                    result["host_binding"] = "REJECTED_NONEXECUTABLE"
                    result["host_rejection"] = str(rejection)
                review = NativeReview.model_validate(call(
                    "compact-review", verification_input(packet, extraction, native)
                ))
                result["verification"] = review.model_dump(mode="json")
            if (datetime.now(UTC) - started).total_seconds() > 365 or time.monotonic() - mono > 365:
                raise TimeoutError("Q2 UTC or monotonic case deadline exceeded")
            if any(not row["server_complete"] for row in ledger.attempts()):
                raise RuntimeError("Q2 backend completion unresolved")
            result["operational_pass"] = True
            status = "PASSED"
        except BaseException as failure:
            result["operational_pass"] = False
            result["failure"] = f"{type(failure).__name__}: {failure}"
            status = "FAILED_STOPPED"
            if not isinstance(failure, Exception):
                ledger.finish_case(index, status, result)
                raise
        result.update(started_at=started.isoformat(), ended_at=_now(),
                      monotonic_seconds=time.monotonic() - mono,
                      utc_seconds=(datetime.now(UTC) - started).total_seconds())
        ledger.finish_case(index, status, result)
        return result
