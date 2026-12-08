"""Prepare an empty public projection for an operator-reviewed initial publication."""

import argparse
from datetime import UTC, datetime
from pathlib import Path

from saferev.operations.contracts import PublicSnapshot
from saferev.research_contract import canonical, digest


def prepare_initial_publication(at: datetime) -> str:
    """Return SQL only; no database connection, credentials or dispatch authority."""
    if at.utcoffset() is None:
        raise ValueError("Explicit timezone-aware initialization time required")
    snapshot = PublicSnapshot(generated_at=at.astimezone(UTC))
    payload = snapshot.model_dump(mode="json")
    # Only the fixed empty snapshot and a validated UTC timestamp enter this literal.
    body = canonical(payload).decode("utf-8").replace("'", "''")
    revision = digest(payload)
    return (
        "-- Initial empty projection only. Do not rerun after uncertain completion.\n"
        "-- Run in the selected new project after 001 and its permission audit.\n"
        "begin;\n"
        "set local role service_role;\n"
        "select public.saferev_publish_projection(\n"
        f"    '{body}'::jsonb,\n"
        f"    '{revision}',\n"
        "    null\n"
        ");\n"
        "commit;\n"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    sql = prepare_initial_publication(datetime.now(UTC))
    with args.output.open("x", encoding="utf-8") as handle:
        handle.write(sql)


if __name__ == "__main__":
    main()
