"""Small sqlite3 persistence boundary for successful Demo-1 revisions."""

import json
import sqlite3
from datetime import UTC, datetime
from pathlib import Path

from saferev.schemas import Claim, Decision, RevisionProposal

DEFAULT_DB_PATH = Path("data/saferev.db")


class StorageError(RuntimeError):
    """A safe, user-displayable persistence failure."""


def initialize_database(database_path: Path = DEFAULT_DB_PATH) -> None:
    """Create the single Demo-1 table if it does not exist."""
    database_path.parent.mkdir(parents=True, exist_ok=True)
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
        with sqlite3.connect(database_path, timeout=5.0) as connection:
            connection.execute(statement)
    except sqlite3.Error as error:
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
        with sqlite3.connect(database_path, timeout=5.0) as connection:
            connection.execute(statement, values)
    except sqlite3.Error as error:
        raise StorageError(f"could not save successful demo run: {error}") from error
