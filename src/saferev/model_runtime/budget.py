"""Durable week-one reservations; uncertain server completion blocks further calls.

Tables live alongside existing research jobs/raw attempts. This boundary does not
change historical gateways, worker contracts, permits or retained experiments.
"""

import hashlib
import sqlite3
import time
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path
from typing import Literal
from uuid import uuid4

from saferev.claim_contract import ClaimAssessment
from saferev.research_contract import canonical, digest
from saferev.research_model import ModelGateway, RawSink, parse_json

Phase = Literal["qualification", "study"]
LIMITS = {"qualification": 8, "study": 96}


def _now() -> str:
    return datetime.now(UTC).isoformat()


def verification_payload(payload: dict[str, object]) -> dict[str, object]:
    """Keep original evidence and candidate facts, withhold annotation explanations."""
    assessment = ClaimAssessment.model_validate(payload["assessment"])
    return {
        "packet": payload["packet"],
        "assessment": {
            "decision": assessment.decision,
            "lifecycle": {
                "action": assessment.lifecycle.action,
                "referenced_sources": [
                    ref.model_dump(mode="json") for ref in assessment.lifecycle.referenced_sources
                ],
            },
            "operations": [
                {
                    "operation": op.operation,
                    "expected_claim": op.expected_claim.model_dump(mode="json")
                    if op.expected_claim
                    else None,
                    "proposed_claim": op.proposed_claim.model_dump(mode="json")
                    if op.proposed_claim
                    else None,
                    "citations": [c.model_dump(mode="json") for c in op.support.citations],
                }
                for op in assessment.operations
            ],
            "no_change_evidence": [
                {
                    "expected_claim": item.expected_claim.model_dump(mode="json"),
                    "citations": [c.model_dump(mode="json") for c in item.support.citations],
                }
                for item in assessment.no_change_evidence
            ],
        },
    }


class AttemptBudget:
    """One fixed database per study; construction never initializes missing budgets."""

    def __init__(self, database: Path) -> None:
        if database.is_symlink() or not database.is_file():
            raise ValueError("Existing research database required; no silent budget reset")
        self.database = database

    @contextmanager
    def _db(self) -> Iterator[sqlite3.Connection]:
        db = sqlite3.connect(f"{self.database.resolve().as_uri()}?mode=rw", uri=True, timeout=5)
        db.row_factory = sqlite3.Row
        try:
            with db:
                yield db
        finally:
            db.close()

    def initialize(self, contract: dict[str, object]) -> None:
        """Explicit first setup; repeat only with byte-identical accepted contract."""
        with self._db() as db:
            db.execute("BEGIN IMMEDIATE")
            db.execute(
                "CREATE TABLE IF NOT EXISTS week_budget (id INTEGER PRIMARY KEY, "
                "contract TEXT NOT NULL)"
            )
            db.execute(
                "CREATE TABLE IF NOT EXISTS week_phase (phase TEXT PRIMARY KEY, "
                "manifest TEXT NOT NULL)"
            )
            db.execute(
                "CREATE TABLE IF NOT EXISTS week_attempt (id TEXT PRIMARY KEY, "
                "phase TEXT NOT NULL, case_sha TEXT NOT NULL, method TEXT NOT NULL, "
                "stage TEXT NOT NULL, request TEXT NOT NULL, started_at TEXT NOT NULL, "
                "server_complete INTEGER NOT NULL DEFAULT 0, finished_at TEXT, "
                "result TEXT, UNIQUE(phase,case_sha,method,stage))"
            )
            encoded = canonical({"limits": LIMITS, "total": 104, "contract": contract}).decode()
            old = db.execute("SELECT contract FROM week_budget WHERE id=1").fetchone()
            if old is not None and old[0] != encoded:
                raise ValueError("Existing week-one budget contract differs")
            db.execute("INSERT OR IGNORE INTO week_budget VALUES (1,?)", (encoded,))

    @staticmethod
    def _recovery(
        db: sqlite3.Connection,
        table: Literal["week_recovery", "week_timeout", "week_response_contract"] = "week_recovery",
    ) -> dict[str, object] | None:
        exists = db.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (table,)
        ).fetchone()
        if not exists:
            return None
        row = db.execute(f"SELECT manifest FROM {table} WHERE id=1").fetchone()
        if row is None:
            return None
        value = parse_json(row[0])
        if not isinstance(value, dict):
            raise ValueError("Invalid recovery manifest")
        return value

    def approve_recovery(
        self, cases: list[str], configuration: dict[str, object], approval_sha256: str
    ) -> None:
        """Append the explicitly approved 9/95 amendment; never reset original records.

        This is an operator action, not authority inferred from a model response.
        The approval hash binds the maintained decision artifact; callers must have
        external authorization. Repeating the identical amendment is idempotent.
        """
        if (
            len(cases) != 2
            or len(set(cases)) != 2
            or any(
                len(c) != 64 or any(ch not in "0123456789abcdef" for ch in c)
                for c in [*cases, approval_sha256]
            )
        ):
            raise ValueError("Recovery requires two unique case hashes and approval hash")
        manifest = {
            "version": "week-one-approved-recovery-v1",
            "cases": cases,
            "configuration": configuration,
            "approval_sha256": approval_sha256,
            "limits": {"qualification": 9, "study": 95},
            "total": 104,
        }
        encoded = canonical(manifest).decode()
        with self._db() as db:
            db.execute("BEGIN IMMEDIATE")
            previous = self._recovery(db)
            if previous is not None:
                if previous != manifest:
                    raise ValueError("Frozen recovery amendment differs")
                return
            original = db.execute("SELECT contract FROM week_budget WHERE id=1").fetchone()
            phase = db.execute(
                "SELECT manifest FROM week_phase WHERE phase='qualification'"
            ).fetchone()
            if original is None or phase is None:
                raise ValueError("Original budget and qualification manifest required")
            prior = parse_json(phase[0])
            if not isinstance(prior, dict) or not set(cases).isdisjoint(prior["cases"]):
                raise ValueError("Recovery cases must be new; no resampling")
            counts = dict(db.execute("SELECT phase,count(*) FROM week_attempt GROUP BY phase"))
            if (
                counts != {"qualification": 5}
                or db.execute("SELECT 1 FROM week_phase WHERE phase='study'").fetchone()
            ):
                raise ValueError("Recovery amendment requires five prior attempts and no study")
            db.execute(
                "CREATE TABLE week_recovery (id INTEGER PRIMARY KEY CHECK(id=1), "
                "manifest TEXT NOT NULL, approved_at TEXT NOT NULL)"
            )
            db.execute("INSERT INTO week_recovery VALUES (1,?,?)", (encoded, _now()))

    def approve_timeout(
        self, cases: list[str], configuration: dict[str, object], approval_sha256: str
    ) -> None:
        """Append the explicit same-packet 180-second experiment after six attempts.

        Retain the prior failed experiment. A distinct experiment identity permits
        only this authorized repeat; the uniqueness constraint still rejects repeats
        within the new experiment. No model response can authorize this operation.
        """
        if len(approval_sha256) != 64 or any(
            ch not in "0123456789abcdef" for ch in approval_sha256
        ):
            raise ValueError("Approval SHA256 required")
        if configuration.get("timeout_seconds") != 180:
            raise ValueError("Approved timeout experiment requires180seconds")
        manifest = {
            "version": "week-one-approved-timeout-v1",
            "cases": cases,
            "configuration": configuration,
            "approval_sha256": approval_sha256,
            "limits": {"qualification": 10, "study": 94},
            "total": 104,
        }
        with self._db() as db:
            db.execute("BEGIN IMMEDIATE")
            previous = self._recovery(db, "week_timeout")
            if previous is not None:
                if previous != manifest:
                    raise ValueError("Frozen timeout amendment differs")
                return
            recovery = self._recovery(db)
            if recovery is None or recovery["cases"] != cases:
                raise ValueError("Timeout experiment must reuse exact recovery case order")
            old_configuration = recovery["configuration"]
            if not isinstance(old_configuration, dict) or {
                k: v
                for k, v in configuration.items()
                if k not in {"timeout_seconds", "budget_gateway_sha256"}
            } != {
                k: v
                for k, v in old_configuration.items()
                if k not in {"timeout_seconds", "budget_gateway_sha256"}
            }:
                raise ValueError("Only approved timeout and budget guard may change")
            counts = dict(db.execute("SELECT phase,count(*) FROM week_attempt GROUP BY phase"))
            if (
                counts != {"qualification": 6}
                or db.execute("SELECT 1 FROM week_phase WHERE phase='study'").fetchone()
            ):
                raise ValueError("Timeout amendment requires six prior attempts and no study")
            db.execute(
                "CREATE TABLE week_timeout (id INTEGER PRIMARY KEY CHECK(id=1), "
                "manifest TEXT NOT NULL, approved_at TEXT NOT NULL)"
            )
            db.execute(
                "INSERT INTO week_timeout VALUES (1,?,?)", (canonical(manifest).decode(), _now())
            )

    def approve_response_contract(
        self, cases: list[str], configuration: dict[str, object], approval_sha256: str
    ) -> None:
        """Append the approved four-call schema experiment after seven reservations.

        Only the response wrapper and budget guard may differ from the stopped
        timeout experiment. This operator action requires external user approval.
        """
        from saferev.model_runtime import response_contract

        added = {
            "response_contract": "native-short-explanations-v1",
            "response_contract_sha256": hashlib.sha256(
                Path(response_contract.__file__).read_bytes()
            ).hexdigest(),
            "reason_character_cap": 80,
            "claim_count_cap": 4,
            "identifier_character_cap": 160,
        }
        if len(approval_sha256) != 64 or any(
            ch not in "0123456789abcdef" for ch in approval_sha256
        ):
            raise ValueError("Approval SHA256 required")
        if any(configuration.get(k) != v for k, v in added.items()):
            raise ValueError("Approved short-response contract configuration required")
        manifest = {
            "version": "week-one-approved-response-contract-v1",
            "cases": cases,
            "configuration": configuration,
            "approval_sha256": approval_sha256,
            "limits": {"qualification": 11, "study": 93},
            "total": 104,
        }
        with self._db() as db:
            db.execute("BEGIN IMMEDIATE")
            previous = self._recovery(db, "week_response_contract")
            if previous is not None:
                if previous != manifest:
                    raise ValueError("Frozen response-contract amendment differs")
                return
            old = self._recovery(db, "week_timeout")
            if old is None or old["cases"] != cases:
                raise ValueError("Response experiment must reuse exact timeout case order")
            old_configuration = old["configuration"]
            if not isinstance(old_configuration, dict) or {
                k: v for k, v in configuration.items() if k not in {*added, "budget_gateway_sha256"}
            } != {k: v for k, v in old_configuration.items() if k != "budget_gateway_sha256"}:
                raise ValueError("Only approved response contract and budget guard may change")
            counts = dict(db.execute("SELECT phase,count(*) FROM week_attempt GROUP BY phase"))
            if (
                counts != {"qualification": 7}
                or db.execute("SELECT 1 FROM week_phase WHERE phase='study'").fetchone()
            ):
                raise ValueError("Response amendment requires seven prior attempts and no study")
            if db.execute(
                "SELECT 1 FROM week_attempt WHERE server_complete=0 OR finished_at IS NULL"
            ).fetchone():
                raise RuntimeError("Unresolved inference; amendment cannot clear it")
            db.execute(
                "CREATE TABLE week_response_contract (id INTEGER PRIMARY KEY CHECK(id=1), "
                "manifest TEXT NOT NULL, approved_at TEXT NOT NULL)"
            )
            db.execute(
                "INSERT INTO week_response_contract VALUES (1,?,?)",
                (canonical(manifest).decode(), _now()),
            )

    def register_phase(
        self, phase: Phase, cases: list[str], configuration: dict[str, object]
    ) -> None:
        if phase not in LIMITS or not 1 <= len(cases) <= (4 if phase == "qualification" else 16):
            raise ValueError("Invalid bounded phase/case count")
        if len(set(cases)) != len(cases) or any(
            len(c) != 64 or any(ch not in "0123456789abcdef" for ch in c) for c in cases
        ):
            raise ValueError("Unique SHA256 case identities required")
        manifest = canonical({"cases": cases, "configuration": configuration}).decode()
        with self._db() as db:
            db.execute("BEGIN IMMEDIATE")
            if phase == "study" and self._recovery(db) is not None and len(cases) > 15:
                raise ValueError("Approved recovery study is limited to fifteen cases")
            old = db.execute("SELECT manifest FROM week_phase WHERE phase=?", (phase,)).fetchone()
            if old is not None and old[0] != manifest:
                raise ValueError("Frozen phase manifest differs; no reset/substitution")
            db.execute("INSERT OR IGNORE INTO week_phase VALUES (?,?)", (phase, manifest))

    def reserve(
        self,
        phase: Phase,
        case_sha: str,
        method: str,
        stage: str,
        request: dict[str, object],
        configuration: dict[str, object],
    ) -> str:
        if phase not in LIMITS or method not in {"reference", "direct", "structured"}:
            raise ValueError("Unrecognized phase/method")
        if phase == "qualification" and method != "structured":
            raise ValueError("Qualification has one fixed method per case")
        expected_stage = "compact-direct" if method == "direct" else "compact-propose"
        if stage not in {expected_stage, "compact-review"}:
            raise ValueError("Only annotation and separate verification are budgeted")
        with self._db() as db:
            db.execute("BEGIN IMMEDIATE")
            if db.execute(
                "SELECT 1 FROM sqlite_master WHERE type='table' AND name='week_operational'"
            ).fetchone():
                raise RuntimeError("O1 amendment requires its assessment-only reservation guard")
            row = db.execute("SELECT manifest FROM week_phase WHERE phase=?", (phase,)).fetchone()
            timeout_experiment = self._recovery(db, "week_timeout")
            response_experiment = self._recovery(db, "week_response_contract")
            recovery = response_experiment or timeout_experiment or self._recovery(db)
            manifest = (
                recovery
                if recovery is not None and phase == "qualification"
                else None
                if row is None
                else parse_json(row[0])
            )
            if not isinstance(manifest, dict) or case_sha not in manifest["cases"]:
                raise ValueError("Case not in frozen phase manifest")
            if manifest["configuration"] != configuration:
                raise ValueError("Configuration differs from frozen phase")
            if db.execute("SELECT 1 FROM week_attempt WHERE server_complete=0").fetchone():
                raise RuntimeError("Unresolved inference; server completion is not established")
            counts = dict(db.execute("SELECT phase,count(*) FROM week_attempt GROUP BY phase"))
            limits = LIMITS if recovery is None else {"qualification": 9, "study": 95}
            if timeout_experiment is not None:
                limits = {"qualification": 10, "study": 94}
            if response_experiment is not None:
                limits = {"qualification": 11, "study": 93}
            if counts.get(phase, 0) >= limits[phase] or sum(counts.values()) >= 104:
                raise RuntimeError("Cumulative model attempt limit exhausted")
            if response_experiment is not None and phase == "qualification":
                # Four fixed slots, in order. A failed call stops this experiment.
                experiment_sha = digest(response_experiment)
                prior = [
                    r
                    for r in db.execute("SELECT * FROM week_attempt ORDER BY rowid")
                    if isinstance(value := parse_json(r["request"]), dict)
                    and value.get("experiment_sha256") == experiment_sha
                ]
                if any(
                    not isinstance(result := parse_json(r["result"]), dict)
                    or result.get("error") is not None
                    for r in prior
                ):
                    raise RuntimeError("Response experiment stopped after failed call")
                fixed_cases = response_experiment["cases"]
                if not isinstance(fixed_cases, list):
                    raise ValueError("Invalid response experiment cases")
                slots = [(c, s) for c in fixed_cases for s in ("compact-propose", "compact-review")]
                if len(prior) >= len(slots) or (case_sha, stage) != slots[len(prior)]:
                    raise ValueError(
                        "Response experiment requires fixed case/stage order; no resampling"
                    )
            if (response_experiment or timeout_experiment) is not None and phase == "qualification":
                experiment_sha = digest(response_experiment or timeout_experiment)
                request = {
                    "experiment_sha256": experiment_sha,
                    "packet_sha256": case_sha,
                    "request": request,
                }
                case_sha = digest({"experiment": experiment_sha, "packet": case_sha})
            attempt_id = str(uuid4())
            try:
                db.execute(
                    "INSERT INTO week_attempt "
                    "(id,phase,case_sha,method,stage,request,started_at) "
                    "VALUES (?,?,?,?,?,?,?)",
                    (
                        attempt_id,
                        phase,
                        case_sha,
                        method,
                        stage,
                        canonical(request).decode(),
                        _now(),
                    ),
                )
            except sqlite3.IntegrityError as error:
                raise ValueError("Prior reservation exists; no resampling") from error
        return attempt_id

    def finish(self, attempt_id: str, raw: bytes, elapsed: float, error: str | None) -> None:
        complete = False
        metrics: dict[str, object] = {}
        try:
            envelope = parse_json(raw.decode())
            if isinstance(envelope, dict):
                complete = envelope.get("done") is True
                metrics = {
                    k: envelope[k]
                    for k in (
                        "prompt_eval_count",
                        "eval_count",
                        "total_duration",
                        "load_duration",
                        "prompt_eval_duration",
                        "eval_duration",
                        "done_reason",
                    )
                    if k in envelope
                }
        except (ValueError, UnicodeError):
            pass  # Malformed/truncated raw is retained, never completion evidence.
        result = {
            "error": error,
            "elapsed_seconds": elapsed,
            "raw_bytes": len(raw),
            "raw_sha256": hashlib.sha256(raw).hexdigest(),
            "metrics": metrics,
        }
        with self._db() as db:
            changed = db.execute(
                "UPDATE week_attempt SET server_complete=?,finished_at=?,result=? "
                "WHERE id=? AND finished_at IS NULL",
                (int(complete), _now(), canonical(result).decode(), attempt_id),
            ).rowcount
            if changed != 1:
                raise ValueError("Attempt already finished or missing")

    def attempts(self) -> list[dict[str, object]]:
        with self._db() as db:
            return [dict(row) for row in db.execute("SELECT * FROM week_attempt ORDER BY rowid")]


class BudgetedGateway:
    """Wrap current local gateway; reserve before call and retain uncertainty on crash."""

    def __init__(
        self, gateway: ModelGateway, budget: AttemptBudget, phase: Phase, method: str = "structured"
    ) -> None:
        self.gateway, self.budget, self.phase, self.method = gateway, budget, phase, method

    def configuration(self) -> dict[str, object]:
        return {
            **self.gateway.configuration(),
            "week_budget_version": "week-one-v1",
            "verification_input": "candidate-facts-without-annotation-reasoning-v1",
            "budget_gateway_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        }

    def generate(
        self,
        stage: str,
        payload: dict[str, object],
        schema: dict[str, object],
        *,
        timeout: float,
        raw_sink: RawSink,
    ) -> object:
        presented = verification_payload(payload) if stage == "compact-review" else payload
        case_sha = digest(payload["packet"])
        request: dict[str, object] = {"stage": stage, "input": presented, "schema": schema}
        attempt = self.budget.reserve(
            self.phase, case_sha, self.method, stage, request, self.configuration()
        )
        chunks: list[bytes] = []

        def retain(chunk: bytes) -> None:
            raw_sink(chunk)  # Existing ResearchStore persists bytes before any parsing.
            chunks.append(chunk)

        started = time.monotonic()
        error = None
        try:
            return self.gateway.generate(stage, presented, schema, timeout=timeout, raw_sink=retain)
        except BaseException as exc:
            error = f"{type(exc).__name__}: {exc}"
            raise
        finally:
            self.budget.finish(attempt, b"".join(chunks), time.monotonic() - started, error)
