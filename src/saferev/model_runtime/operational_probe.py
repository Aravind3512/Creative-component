"""Approved O1 assessment-only probe; host rejection is recorded, never executable."""

import fcntl
import hashlib
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Literal
from uuid import uuid4

from jsonschema import Draft202012Validator
from pydantic import Field

from saferev.claim_contract import Checksum, ContractModel
from saferev.model_runtime import budget
from saferev.model_runtime.budget import AttemptBudget
from saferev.model_runtime.response_contract import bounded_native_schema
from saferev.research_contract import (
    ResearchPacket,
    ResearchPermit,
    canonical,
    catalog_hash,
    digest,
    implementation_pin,
)
from saferev.research_model import ModelGateway, parse_json
from saferev.research_native import (
    NativeAssessment,
    NativeReview,
    bind_assessment,
    compact_sources,
    declared_extraction,
)
from saferev.research_worker import _wall_limit

VERSION: Literal["week-one-operational-qualification-o1"] = "week-one-operational-qualification-o1"


def _now() -> str:
    return datetime.now(UTC).isoformat()


def _object(text: str) -> dict[str, object]:
    value = parse_json(text)
    if not isinstance(value, dict):
        raise ValueError("Expected retained JSON object")
    return value


def probe_configuration(gateway: ModelGateway) -> dict[str, object]:
    return {
        **gateway.configuration(),
        "operational_probe": VERSION,
        "operational_probe_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "budget_gateway_sha256": hashlib.sha256(Path(budget.__file__).read_bytes()).hexdigest(),
        "verification_input": "untrusted-native-candidate-without-reason-o1",
    }


class ProbeManifest(ContractModel):
    version: Literal["week-one-operational-qualification-o1"] = VERSION
    configuration: dict[str, object]
    packets: list[ResearchPacket] = Field(min_length=2, max_length=2)
    permits: list[ResearchPermit] = Field(min_length=2, max_length=2)
    approval_sha256: Checksum
    max_calls: Literal[4] = 4
    qualification_cap: Literal[12] = 12
    study_cap: Literal[92] = 92
    total_cap: Literal[104] = 104
    case_seconds: Literal[365] = 365
    execution_authorized: Literal[False] = False


def candidate_payload(packet: ResearchPacket, native: NativeAssessment) -> dict[str, object]:
    """Resolve supplied facts without constructing or repairing an executable assessment."""
    extracted = declared_extraction(packet)
    payload: dict[str, object] = {
        "packet": packet.model_dump(mode="json"),
        "current_extraction": extracted.model_dump(mode="json"),
    }
    Draft202012Validator(
        bounded_native_schema("compact-propose", payload, NativeAssessment.model_json_schema())
    ).validate(native.model_dump(mode="json"))
    prior = {c.claim_id: c for c in packet.prior_claims}
    current = {c.claim_id: c for c in extracted.claims}
    candidate = native.model_dump(mode="json", exclude={"reason"})
    candidate["operations"] = [
        {
            **op.model_dump(mode="json"),
            "expected_claim": prior[op.target_id].model_dump(mode="json")
            if op.target_id is not None
            else None,
            "proposed_claim": current[op.candidate_id].model_dump(mode="json")
            if op.candidate_id is not None
            else None,
        }
        for op in native.operations
    ]
    candidate["preserved_claims"] = [prior[i].model_dump(mode="json") for i in native.preserve_ids]
    return {
        **payload,
        "candidate_contract": "UNTRUSTED_NATIVE_CANDIDATE_NOT_EXECUTABLE",
        "assessment": candidate,
    }


class OperationalLedger(AttemptBudget):
    """Append-only O1 authority; original reservations and catalogs remain untouched."""

    def __init__(self, database: Path, expected_manifest_sha256: str) -> None:
        super().__init__(database)
        if len(expected_manifest_sha256) != 64 or any(
            c not in "0123456789abcdef" for c in expected_manifest_sha256
        ):
            raise ValueError("External approved manifest SHA256 required")
        self.expected_manifest_sha256 = expected_manifest_sha256

    def approve(self, manifest: ProbeManifest) -> None:
        manifest = ProbeManifest.model_validate(manifest.model_dump())
        if digest(manifest.model_dump(mode="json")) != self.expected_manifest_sha256:
            raise ValueError("Approved O1 manifest differs from external pin")
        with self._db() as db:
            db.execute("BEGIN IMMEDIATE")
            exists = db.execute(
                "SELECT 1 FROM sqlite_master WHERE type='table' AND name='week_operational'"
            ).fetchone()
            if exists:
                row = db.execute("SELECT manifest FROM week_operational WHERE id=1").fetchone()
                if row is None or ProbeManifest.model_validate_json(row[0]) != manifest:
                    raise ValueError("Frozen O1 amendment differs")
                return
            old = db.execute("SELECT manifest FROM week_response_contract WHERE id=1").fetchone()
            if old is None or _object(old[0])["cases"] != [
                digest(p.model_dump(mode="json")) for p in manifest.packets
            ]:
                raise ValueError("O1 must reuse the two exact approved exposed packets in order")
            counts = dict(db.execute("SELECT phase,count(*) FROM week_attempt GROUP BY phase"))
            if (
                counts != {"qualification": 8}
                or db.execute("SELECT 1 FROM week_phase WHERE phase='study'").fetchone()
            ):
                raise ValueError("O1 requires eight old reservations and no study freeze")
            if db.execute(
                "SELECT 1 FROM week_attempt WHERE server_complete=0 OR finished_at IS NULL"
            ).fetchone():
                raise RuntimeError("Unresolved backend cannot be cleared by O1")
            old_config = _object(old[0])["configuration"]
            if not isinstance(old_config, dict):
                raise ValueError("Missing old configuration")
            omitted = {"week_budget_version", "verification_input", "budget_gateway_sha256"}
            added = {"operational_probe", "operational_probe_sha256"}
            if {k: v for k, v in manifest.configuration.items() if k not in omitted | added} != {
                k: v for k, v in old_config.items() if k not in omitted
            }:
                raise ValueError("Only the approved probe/verification and ledger may change")
            for packet, permit in zip(manifest.packets, manifest.permits, strict=True):
                if (
                    packet.material_kind != "AUTHORED_FIXTURE"
                    or not permit.catalog_id.startswith("LOCAL_RESEARCH-")
                    or permit.allow_apply
                    or permit.packet_sha256 != digest(packet.model_dump(mode="json"))
                    or permit.expected_state_sha256 != catalog_hash(packet.prior_claims)
                    or permit.model_config_sha256 != digest(manifest.configuration)
                    or permit.implementation_sha256 != implementation_pin()
                    or permit.method != "structured"
                ):
                    raise ValueError("O1 requires bound external assessment-only authored permits")
            for statement in (
                "CREATE TABLE week_operational (id INTEGER PRIMARY KEY CHECK(id=1), "
                "manifest TEXT NOT NULL, approved_at TEXT NOT NULL)",
                "CREATE TABLE week_probe_case (case_sha TEXT PRIMARY KEY, status TEXT NOT NULL, "
                "result TEXT, started_at TEXT NOT NULL, ended_at TEXT)",
                "CREATE TABLE week_probe_raw (attempt_id TEXT NOT NULL, seq INTEGER NOT NULL, "
                "bytes BLOB NOT NULL, PRIMARY KEY(attempt_id,seq))",
            ):
                db.execute(statement)
            db.execute(
                "INSERT INTO week_operational VALUES (1,?,?)", (manifest.model_dump_json(), _now())
            )

    def manifest(self) -> ProbeManifest:
        with self._db() as db:
            row = db.execute("SELECT manifest FROM week_operational WHERE id=1").fetchone()
        if row is None:
            raise ValueError("No approved O1 manifest")
        manifest = ProbeManifest.model_validate_json(row[0])
        if digest(manifest.model_dump(mode="json")) != self.expected_manifest_sha256:
            raise ValueError("Persisted O1 manifest differs from external pin")
        if any(p.implementation_sha256 != implementation_pin() for p in manifest.permits):
            raise ValueError("Pinned core implementation changed")
        return manifest

    def open_case(self, index: int) -> dict[str, object] | None:
        manifest = self.manifest()
        if index not in (0, 1):
            raise ValueError("Exactly two fixed cases")
        key = digest(manifest.packets[index].model_dump(mode="json"))
        with self._db() as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("SELECT * FROM week_probe_case WHERE case_sha=?", (key,)).fetchone()
            if row is not None:
                if row["status"] == "RUNNING":
                    raise RuntimeError("Interrupted O1 case cannot resample")
                return _object(row["result"])
            rows = db.execute("SELECT status FROM week_probe_case ORDER BY rowid").fetchall()
            if len(rows) != index or any(r[0] != "PASSED" for r in rows):
                raise RuntimeError("O1 stopped or fixed case order violated")
            db.execute(
                "INSERT INTO week_probe_case VALUES (?, 'RUNNING',NULL,?,NULL)", (key, _now())
            )
        return None

    def reserve_probe(self, index: int, stage: str, request: dict[str, object]) -> str:
        manifest = self.manifest()
        key = digest(manifest.packets[index].model_dump(mode="json"))
        experiment = digest(manifest.model_dump(mode="json"))
        with self._db() as db:
            db.execute("BEGIN IMMEDIATE")
            if db.execute("SELECT 1 FROM week_attempt WHERE server_complete=0").fetchone():
                raise RuntimeError("Prior backend completion unresolved")
            if db.execute(
                "SELECT 1 FROM week_probe_case WHERE status NOT IN ('RUNNING','PASSED')"
            ).fetchone():
                raise RuntimeError("O1 stopped after failure")
            prior = [
                r
                for r in db.execute("SELECT * FROM week_attempt ORDER BY rowid")
                if _object(r["request"]).get("experiment_sha256") == experiment
            ]
            slots = [(i, s) for i in (0, 1) for s in ("compact-propose", "compact-review")]
            if len(prior) >= 4 or (index, stage) != slots[len(prior)]:
                raise ValueError("Fixed O1 case/stage order; no resampling")
            if any(
                r["result"] is None or _object(r["result"]).get("error") is not None for r in prior
            ):
                raise RuntimeError("Prior O1 call failed")
            counts = dict(db.execute("SELECT phase,count(*) FROM week_attempt GROUP BY phase"))
            if (
                counts.get("qualification", 0) >= 12
                or counts.get("study", 0) > 92
                or sum(counts.values()) >= 104
            ):
                raise RuntimeError("Cumulative O1 allocation exhausted")
            attempt = str(uuid4())
            db.execute(
                "INSERT INTO week_attempt (id,phase,case_sha,method,stage,request,started_at) "
                "VALUES (?,'qualification',?,'structured',?,?,?)",
                (
                    attempt,
                    digest({"experiment": experiment, "packet": key}),
                    stage,
                    canonical(
                        {"experiment_sha256": experiment, "packet_sha256": key, "request": request}
                    ).decode(),
                    _now(),
                ),
            )
        return attempt

    def append_raw(self, attempt: str, chunk: bytes) -> None:
        experiment = digest(self.manifest().model_dump(mode="json"))
        with self._db() as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute(
                "SELECT request,finished_at FROM week_attempt WHERE id=?", (attempt,)
            ).fetchone()
            if (
                row is None
                or row["finished_at"] is not None
                or _object(row["request"]).get("experiment_sha256") != experiment
            ):
                raise ValueError("Raw evidence requires a pending O1 attempt")
            size, seq = db.execute(
                "SELECT coalesce(sum(length(bytes)),0),count(*) FROM "
                "week_probe_raw WHERE attempt_id=?",
                (attempt,),
            ).fetchone()
            if size + len(chunk) > 5_000_000:
                raise ValueError("O1 raw response bound exceeded")
            db.execute("INSERT INTO week_probe_raw VALUES (?,?,?)", (attempt, seq, chunk))

    def raw(self, attempt: str) -> bytes:
        with self._db() as db:
            return b"".join(
                r[0]
                for r in db.execute(
                    "SELECT bytes FROM week_probe_raw WHERE attempt_id=? ORDER BY seq", (attempt,)
                )
            )

    def finish_case(self, index: int, status: str, result: dict[str, object]) -> None:
        key = digest(self.manifest().packets[index].model_dump(mode="json"))
        with self._db() as db:
            changed = db.execute(
                "UPDATE week_probe_case SET status=?,result=?,ended_at=? "
                "WHERE case_sha=? AND status='RUNNING'",
                (status, canonical(result).decode(), _now(), key),
            ).rowcount
            if changed != 1:
                raise ValueError("Case missing or terminal; no overwrite")


def _call(
    ledger: OperationalLedger,
    gateway: ModelGateway,
    index: int,
    stage: str,
    payload: dict[str, object],
    deadline: float,
) -> object:
    schema = (
        NativeReview.model_json_schema()
        if stage == "compact-review"
        else NativeAssessment.model_json_schema()
    )
    if len(canonical(compact_sources(payload)).decode()) > 20000:
        raise ValueError("O1 payload exceeds input bound; no truncation")
    remaining = min(180.0, deadline - time.monotonic() - 1)
    if remaining <= 0:
        raise TimeoutError("O1 case deadline exhausted")
    attempt = ledger.reserve_probe(
        index,
        stage,
        {"input": payload, "schema": schema, "configuration": probe_configuration(gateway)},
    )
    started = time.monotonic()
    error = None
    try:
        value = gateway.generate(
            stage,
            payload,
            schema,
            timeout=remaining,
            raw_sink=lambda b: ledger.append_raw(attempt, b),
        )
        Draft202012Validator(bounded_native_schema(stage, payload, schema)).validate(value)
        return value
    except BaseException as exc:
        error = f"{type(exc).__name__}: {exc}"
        raise
    finally:
        ledger.finish(attempt, ledger.raw(attempt), time.monotonic() - started, error)


def run_case(ledger: OperationalLedger, gateway: ModelGateway, index: int) -> dict[str, object]:
    """Run one externally approved fixed case; terminal records return without inference."""
    manifest = ledger.manifest()
    if probe_configuration(gateway) != manifest.configuration:
        raise ValueError("Frozen O1 configuration/implementation changed")
    lock_path = ledger.database.with_suffix(".worker.lock")
    if lock_path.is_symlink():
        raise ValueError("Worker lock cannot be a symlink")
    with lock_path.open("a+b") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        cached = ledger.open_case(index)
        if cached is not None:
            return cached
        started = datetime.now(UTC)
        mono = time.monotonic()
        packet = manifest.packets[index]
        result: dict[str, object] = {
            "simulation": False,
            "execution_authorized": False,
            "packet_sha256": digest(packet.model_dump(mode="json")),
            "before_sha256": catalog_hash(packet.prior_claims),
            "after_sha256": catalog_hash(packet.prior_claims),
        }
        try:
            with _wall_limit(manifest.case_seconds):
                extraction = declared_extraction(packet)
                native = NativeAssessment.model_validate(
                    _call(
                        ledger,
                        gateway,
                        index,
                        "compact-propose",
                        {
                            "packet": packet.model_dump(mode="json"),
                            "current_extraction": extraction.model_dump(mode="json"),
                        },
                        mono + 365,
                    )
                )
                result["annotation"] = native.model_dump(mode="json")
                try:
                    bound = bind_assessment(native, packet, extraction)
                    result["host_binding"] = "ACCEPTED_ASSESSMENT_ONLY"
                    result["bound_assessment_sha256"] = digest(bound.model_dump(mode="json"))
                except ValueError as rejection:
                    result["host_binding"] = "REJECTED_NONEXECUTABLE"
                    result["host_rejection"] = str(rejection)
                review = NativeReview.model_validate(
                    _call(
                        ledger,
                        gateway,
                        index,
                        "compact-review",
                        candidate_payload(packet, native),
                        mono + 365,
                    )
                )
                result["verification"] = review.model_dump(mode="json")
            if (datetime.now(UTC) - started).total_seconds() > 365 or time.monotonic() - mono > 365:
                raise TimeoutError("O1 case exceeded UTC or monotonic limit")
            if any(not a["server_complete"] for a in ledger.attempts()):
                raise RuntimeError("Backend completion unresolved")
            result["operational_pass"] = True
            status = "PASSED"
        except BaseException as failure:
            result["operational_pass"] = False
            result["failure"] = f"{type(failure).__name__}: {failure}"
            status = "FAILED_STOPPED"
            if not isinstance(failure, Exception):
                ledger.finish_case(index, status, result)
                raise
        result["started_at"] = started.isoformat()
        result["ended_at"] = _now()
        result["utc_seconds"] = (datetime.now(UTC) - started).total_seconds()
        result["monotonic_seconds"] = time.monotonic() - mono
        ledger.finish_case(index, status, result)
        return result
