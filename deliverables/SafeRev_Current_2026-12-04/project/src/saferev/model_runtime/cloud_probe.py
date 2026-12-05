"""C2 authored-only cloud diagnostic: external pins, two reservations, no application."""

import fcntl
import hashlib
import time
from datetime import UTC, datetime
from pathlib import Path
from typing import Literal
from uuid import uuid4

import httpx

from saferev.bounded_http import response_chunks
from saferev.claim_contract import Checksum, ContractModel
from saferev.model_runtime import budget
from saferev.model_runtime.budget import AttemptBudget
from saferev.model_runtime.cloud_preparation import (
    CloudPreparationConfig,
    OfflineCloudPreparation,
    parse_response,
    prepare_request,
    prepare_verification_input,
)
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

INPUT_SHA: Literal["7247c441792318d4c7fe104e564d9e6447fc368be5ace60bc68d40516e2232ee"] = (
    "7247c441792318d4c7fe104e564d9e6447fc368be5ace60bc68d40516e2232ee"
)


def configuration(*, simulation: bool) -> dict[str, object]:
    prepared = OfflineCloudPreparation(
        CloudPreparationConfig(), httpx.MockTransport(lambda r: httpx.Response(500))
    ).configuration()
    return {
        **prepared,
        "provider": "OLLAMA_CLOUD_C2_ASSESSMENT_ONLY",
        "simulation": simulation,
        "live_dispatch_authorized": not simulation,
        "actual_model_calls": "RESERVATIONS_NOT_CONFIGURATION",
        "probe_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "budget_sha256": hashlib.sha256(Path(budget.__file__).read_bytes()).hexdigest(),
    }


class CloudManifest(ContractModel):
    version: Literal["ollama-cloud-authored-connectivity-c2-v1"] = (
        "ollama-cloud-authored-connectivity-c2-v1"
    )
    configuration: dict[str, object]
    packet: ResearchPacket
    extraction: ExtractedCatalog
    permit: ResearchPermit
    approval_sha256: Checksum
    input_sha256: Literal["7247c441792318d4c7fe104e564d9e6447fc368be5ace60bc68d40516e2232ee"] = (
        INPUT_SHA
    )
    max_calls: Literal[2] = 2
    qualification_cap: Literal[16] = 16
    study_cap: Literal[88] = 88
    total_cap: Literal[104] = 104
    case_seconds: Literal[365] = 365
    no_additional_charges: Literal[True] = True
    execution_authorized: Literal[False] = False


def check_manifest(manifest: CloudManifest) -> None:
    simulation = manifest.configuration.get("simulation")
    if type(simulation) is not bool or manifest.configuration != configuration(
        simulation=simulation
    ):
        raise ValueError("C2 runtime/dependency configuration differs")
    payload = {
        "packet": manifest.packet.model_dump(mode="json"),
        "current_extraction": manifest.extraction.model_dump(mode="json"),
    }
    if (
        digest(payload) != manifest.input_sha256
        or manifest.packet.material_kind != "AUTHORED_FIXTURE"
    ):
        raise ValueError("C2 accepts only the exact approved authored input")
    validate_extraction(manifest.extraction, manifest.packet)
    permit = manifest.permit
    if (
        permit.allow_apply
        or not permit.catalog_id.startswith("LOCAL_RESEARCH-")
        or permit.method != "structured"
        or permit.packet_sha256 != digest(manifest.packet.model_dump(mode="json"))
        or permit.expected_state_sha256 != catalog_hash(manifest.packet.prior_claims)
        or permit.model_config_sha256 != digest(manifest.configuration)
        or permit.implementation_sha256 != implementation_pin()
    ):
        raise ValueError("C2 requires a source/config/state-bound external nonapply permit")


class CloudLedger(AttemptBudget):
    def __init__(self, database: Path, expected_manifest_sha256: str) -> None:
        super().__init__(database)
        self.expected_manifest_sha256 = expected_manifest_sha256

    def approve(self, manifest: CloudManifest) -> None:
        manifest = CloudManifest.model_validate(manifest)
        check_manifest(manifest)
        if digest(manifest.model_dump(mode="json")) != self.expected_manifest_sha256:
            raise ValueError("External C2 manifest pin differs")
        with self._db() as db:
            db.execute("BEGIN IMMEDIATE")
            if db.execute("SELECT 1 FROM sqlite_master WHERE name='week_cloud_c2'").fetchone():
                row = db.execute("SELECT manifest FROM week_cloud_c2 WHERE id=1").fetchone()
                if row is None or _object(row[0]) != manifest.model_dump(mode="json"):
                    raise ValueError("Immutable C2 manifest differs")
                return
            counts = dict(db.execute("SELECT phase,count(*) FROM week_attempt GROUP BY phase"))
            if (
                counts != {"qualification": 13}
                or db.execute("SELECT 1 FROM week_phase WHERE phase='study'").fetchone()
            ):
                raise ValueError("C2 requires thirteen prior reservations and no study")
            if db.execute(
                "SELECT 1 FROM week_attempt WHERE server_complete=0 OR finished_at IS NULL"
            ).fetchone():
                raise RuntimeError("Unresolved prior backend prevents C2")
            for statement in (
                "CREATE TABLE week_cloud_c2 (id INTEGER PRIMARY KEY CHECK(id=1), "
                "manifest TEXT NOT NULL, approved_at TEXT NOT NULL)",
                "CREATE TABLE week_cloud_case (id INTEGER PRIMARY KEY CHECK(id=1), "
                "started_at TEXT NOT NULL, status TEXT NOT NULL, result TEXT)",
                "CREATE TABLE week_cloud_raw (attempt_id TEXT NOT NULL, seq INTEGER NOT NULL, "
                "bytes BLOB NOT NULL, PRIMARY KEY(attempt_id,seq))",
            ):
                db.execute(statement)
            db.execute(
                "INSERT INTO week_cloud_c2 VALUES (1,?,?)", (manifest.model_dump_json(), _now())
            )

    def manifest(self) -> CloudManifest:
        with self._db() as db:
            row = db.execute("SELECT manifest FROM week_cloud_c2 WHERE id=1").fetchone()
        if row is None:
            raise ValueError("C2 external approval not registered")
        manifest = CloudManifest.model_validate_json(row[0])
        if digest(manifest.model_dump(mode="json")) != self.expected_manifest_sha256:
            raise ValueError("Stored C2 differs from external pin")
        check_manifest(manifest)
        return manifest

    def open_case(self) -> tuple[str, dict[str, object] | None]:
        with self._db() as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("SELECT * FROM week_cloud_case WHERE id=1").fetchone()
            if row is not None:
                return row["started_at"], _object(row["result"]) if row["result"] else None
            started = _now()
            db.execute("INSERT INTO week_cloud_case VALUES (1,?,'RUNNING',NULL)", (started,))
            return started, None

    def reserve_cloud(self, stage: str, request: dict[str, object]) -> tuple[str, bool]:
        self.manifest()
        experiment = self.expected_manifest_sha256
        with self._db() as db:
            db.execute("BEGIN IMMEDIATE")
            case = db.execute("SELECT status FROM week_cloud_case WHERE id=1").fetchone()
            if case is None or case[0] != "RUNNING":
                raise RuntimeError("C2 case is absent or terminal")
            rows = db.execute(
                "SELECT * FROM week_attempt WHERE case_sha=? ORDER BY rowid", (experiment,)
            ).fetchall()
            for row in rows:
                if row["stage"] == stage:
                    if _object(row["request"])["request"] != request:
                        raise ValueError("Retained stage input differs; no substitution")
                    if (
                        row["finished_at"] is None
                        or not row["server_complete"]
                        or _object(row["result"]).get("error")
                    ):
                        raise RuntimeError("Interrupted/failed C2 call cannot resample")
                    return row["id"], True
            if db.execute("SELECT 1 FROM week_attempt WHERE server_complete=0").fetchone():
                raise RuntimeError("Prior backend unresolved")
            if any(
                row["finished_at"] is None or _object(row["result"]).get("error")
                for row in rows
            ):
                raise RuntimeError("Earlier C2 stage failed or was interrupted")
            slots = ["compact-propose", "compact-review"]
            if len(rows) >= 2 or stage != slots[len(rows)]:
                raise ValueError("C2 fixed two-stage order; no extra calls")
            counts = dict(db.execute("SELECT phase,count(*) FROM week_attempt GROUP BY phase"))
            if (
                counts.get("qualification", 0) >= 15
                or counts.get("study", 0) != 0
                or sum(counts.values()) >= 104
            ):
                raise RuntimeError("C2 bounded cumulative allocation exhausted")
            attempt = str(uuid4())
            db.execute(
                "INSERT INTO week_attempt (id,phase,case_sha,method,stage,request,started_at) "
                "VALUES (?,'qualification',?,'structured',?,?,?)",
                (
                    attempt,
                    experiment,
                    stage,
                    canonical({"experiment_sha256": experiment, "request": request}).decode(),
                    _now(),
                ),
            )
            return attempt, False

    def append_raw(self, attempt: str, chunk: bytes) -> None:
        with self._db() as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("SELECT * FROM week_attempt WHERE id=?", (attempt,)).fetchone()
            if (
                row is None
                or row["case_sha"] != self.expected_manifest_sha256
                or row["finished_at"] is not None
            ):
                raise ValueError("C2 raw requires pending owned attempt")
            size, seq = db.execute(
                "SELECT coalesce(sum(length(bytes)),0),count(*) FROM week_cloud_raw "
                "WHERE attempt_id=?",
                (attempt,),
            ).fetchone()
            if size + len(chunk) > 1_000_000:
                raise ValueError("C2 raw bound exceeded")
            db.execute("INSERT INTO week_cloud_raw VALUES (?,?,?)", (attempt, seq, chunk))

    def raw(self, attempt: str) -> bytes:
        with self._db() as db:
            return b"".join(
                r[0]
                for r in db.execute(
                    "SELECT bytes FROM week_cloud_raw WHERE attempt_id=? ORDER BY seq", (attempt,)
                )
            )

    def finish_case(self, result: dict[str, object]) -> None:
        with self._db() as db:
            changed = db.execute(
                "UPDATE week_cloud_case SET status=?,result=? WHERE id=1 AND status='RUNNING'",
                (
                    "PASSED_OPERATIONAL_ONLY"
                    if result.get("operational_pass")
                    else "FAILED_STOPPED",
                    canonical(result).decode(),
                ),
            ).rowcount
            if changed != 1:
                raise ValueError("C2 terminal result cannot change")


def run_case(
    ledger: CloudLedger, *, transport: httpx.MockTransport | None = None
) -> dict[str, object]:
    """Use live relay only for an externally approved non-simulated manifest; cache stages."""
    manifest = ledger.manifest()
    simulation = manifest.configuration["simulation"]
    if (simulation and type(transport) is not httpx.MockTransport) or (
        not simulation and transport
    ):
        raise PermissionError("C2 simulation/live transport mismatch")
    lock_path = ledger.database.with_suffix(".worker.lock")
    if lock_path.is_symlink():
        raise ValueError("C2 worker lock cannot be symlinked")
    with lock_path.open("a+b") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        started_text, cached = ledger.open_case()
        if cached is not None:
            return cached
        started = datetime.fromisoformat(started_text)
        remaining_case = 365 - (datetime.now(UTC) - started).total_seconds()
        mono = time.monotonic()
        result: dict[str, object] = {
            "simulation": simulation,
            "execution_authorized": False,
            "before_sha256": catalog_hash(manifest.packet.prior_claims),
            "after_sha256": catalog_hash(manifest.packet.prior_claims),
            "semantic_accuracy_established": False,
        }
        config = CloudPreparationConfig()

        def call(stage: str, payload: dict[str, object]) -> object:
            schema = (
                NativeAssessment.model_json_schema()
                if stage == "compact-propose"
                else NativeReview.model_json_schema()
            )
            request = prepare_request(config, stage, payload, schema)
            remaining = min(180.0, remaining_case - (time.monotonic() - mono) - 1)
            if remaining <= 0:
                raise TimeoutError("C2 case deadline exhausted")
            attempt, completed = ledger.reserve_cloud(stage, request)
            if completed:
                return parse_response(config, ledger.raw(attempt), stage, payload, schema)
            began, error = time.monotonic(), None
            try:
                with (
                    httpx.Client(
                        transport=transport, trust_env=False, follow_redirects=False
                    ) as client,
                    client.stream(
                        "POST",
                        config.endpoint,
                        content=canonical(request),
                        headers={"Content-Type": "application/json"},
                        timeout=remaining,
                    ) as response,
                ):
                    for chunk in response_chunks(response, config.max_response_bytes):
                        ledger.append_raw(attempt, chunk)
                        if time.monotonic() - began > remaining:
                            raise TimeoutError("C2 call deadline exceeded")
                    response.raise_for_status()
                if time.monotonic() - began > remaining:
                    raise TimeoutError("C2 call deadline exceeded")
                return parse_response(config, ledger.raw(attempt), stage, payload, schema)
            except BaseException as failure:
                error = f"{type(failure).__name__}: {failure}"
                raise
            finally:
                ledger.finish(attempt, ledger.raw(attempt), time.monotonic() - began, error)

        try:
            if remaining_case <= 0 or remaining_case > 365:
                raise TimeoutError("C2 fixed case window expired or clock moved backwards")
            with _wall_limit(remaining_case):
                native = NativeAssessment.model_validate(
                    call(
                        "compact-propose",
                        {
                            "packet": manifest.packet.model_dump(mode="json"),
                            "current_extraction": manifest.extraction.model_dump(mode="json"),
                        },
                    )
                )
                result["annotation"] = native.model_dump(mode="json")
                try:
                    bound = bind_assessment(native, manifest.packet, manifest.extraction)
                    result["host_binding"] = "ACCEPTED_ASSESSMENT_ONLY"
                    result["bound_assessment_sha256"] = digest(bound.model_dump(mode="json"))
                except ValueError as rejection:
                    result["host_binding"] = "REJECTED_NONEXECUTABLE"
                    result["host_rejection"] = str(rejection)
                review = NativeReview.model_validate(
                    call(
                        "compact-review",
                        prepare_verification_input(manifest.packet, manifest.extraction, native),
                    )
                )
                result["verification"] = review.model_dump(mode="json")
            if (datetime.now(UTC) - started).total_seconds() > 365:
                raise TimeoutError("C2 fixed case deadline exceeded")
            result["operational_pass"] = True
        except BaseException as failure:
            result.update(operational_pass=False, failure=f"{type(failure).__name__}: {failure}")
            if not isinstance(failure, Exception):
                result.update(started_at=started_text, ended_at=_now())
                ledger.finish_case(result)
                raise
        result.update(
            started_at=started_text, ended_at=_now(), current_resume_seconds=time.monotonic() - mono
        )
        ledger.finish_case(result)
        return result
