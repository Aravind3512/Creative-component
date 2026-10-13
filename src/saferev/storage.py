"""Small sqlite3 persistence boundary for successful Demo-1 revisions."""

import hashlib
import json
import sqlite3
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path
from uuid import uuid4

from saferev.schemas import (
    AlertAnalysis,
    AnalysisRecord,
    Claim,
    Decision,
    NormalizedMessage,
    RevisionProposal,
)

DEFAULT_DB_PATH = Path("data/saferev.db")


def message_fingerprint(message: NormalizedMessage) -> str:
    """Bind results to content and agency URL, not a transient file location."""
    text = json.dumps(message.model_dump(mode="json", exclude={"raw_path"}), sort_keys=True)
    return hashlib.sha256(text.encode()).hexdigest()


def save_analysis(
    message: NormalizedMessage,
    analysis: AlertAnalysis,
    model: str,
    database_path: Path = DEFAULT_DB_PATH,
) -> AnalysisRecord:
    """Append a source snapshot and its successful analysis in one transaction."""
    record = AnalysisRecord(
        analysis_id=uuid4().hex,
        created_at=datetime.now(UTC),
        model=model,
        source=message.source,
        message_id=message.message_id,
        source_sha256=message_fingerprint(message),
        source_json=message.model_dump_json(),
        analysis=analysis,
    )
    try:
        database_path.parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(database_path, timeout=5.0)) as connection, connection:
            connection.execute("""CREATE TABLE IF NOT EXISTS alert_analysis (
                analysis_id TEXT PRIMARY KEY, created_at TEXT NOT NULL,
                record_json TEXT NOT NULL)""")
            connection.execute(
                "INSERT INTO alert_analysis VALUES (?, ?, ?)",
                (record.analysis_id, record.created_at.isoformat(), record.model_dump_json()),
            )
    except (sqlite3.Error, OSError) as error:
        raise StorageError(f"Could not save analysis: {error}") from error
    return record


def recent_analyses(database_path: Path = DEFAULT_DB_PATH, limit: int = 20) -> list[AnalysisRecord]:
    """Read recent records without creating a database during page rendering."""
    if not 1 <= limit <= 100:
        raise StorageError("History limit must be between 1 and 100")
    if not database_path.exists():
        return []
    try:
        with closing(sqlite3.connect(database_path, timeout=5.0)) as connection:
            exists = connection.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name='alert_analysis'"
            ).fetchone()
            if exists is None:
                return []
            rows = connection.execute(
                "SELECT record_json FROM alert_analysis ORDER BY created_at DESC LIMIT ?", (limit,)
            ).fetchall()
        return [AnalysisRecord.model_validate_json(row[0]) for row in rows]
    except (sqlite3.Error, OSError, ValueError) as error:
        raise StorageError(f"Could not load analysis history: {error}") from error


class StorageError(RuntimeError):
    """A safe, user-displayable persistence failure."""


def initialize_database(database_path: Path = DEFAULT_DB_PATH) -> None:
    """Create the single Demo-1 table if it does not exist."""
    statement = """
        CREATE TABLE IF NOT EXISTS demo_run (
            created_at TEXT NOT NULL,
            source_message_id TEXT NOT NULL,
            decision TEXT NOT NULL,
            proposal_json TEXT NOT NULL,
            state_before_json TEXT NOT NULL,
            state_after_json TEXT NOT NULL
        )
    """
    try:
        database_path.parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(database_path, timeout=5.0)) as connection, connection:
            connection.execute(statement)
    except (sqlite3.Error, OSError) as error:
        raise StorageError(f"could not initialize SQLite: {error}") from error


def _claims_json(state: list[Claim]) -> str:
    data = [claim.model_dump(mode="json") for claim in state]
    return json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def save_demo_run(
    source_message_id: str,
    proposal: RevisionProposal,
    state_before: list[Claim],
    state_after: list[Claim],
    database_path: Path = DEFAULT_DB_PATH,
) -> None:
    """Persist one successfully applied mutation using a single transaction."""
    if proposal.decision is not Decision.APPLY:
        raise StorageError("only successfully applied mutation proposals may be saved")
    if not source_message_id:
        raise StorageError("source_message_id must not be empty")
    initialize_database(database_path)
    values = (
        datetime.now(UTC).isoformat(),
        source_message_id,
        proposal.decision.value,
        json.dumps(
            proposal.model_dump(mode="json"),
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
        ),
        _claims_json(state_before),
        _claims_json(state_after),
    )
    statement = """
        INSERT INTO demo_run (
            created_at, source_message_id, decision,
            proposal_json, state_before_json, state_after_json
        ) VALUES (?, ?, ?, ?, ?, ?)
    """
    try:
        with closing(sqlite3.connect(database_path, timeout=5.0)) as connection, connection:
            connection.execute(statement, values)
    except (sqlite3.Error, OSError) as error:
        raise StorageError(f"could not save successful demo run: {error}") from error
