"""Offline checks for the operator-reviewed initial projection."""

import json
import re
from datetime import UTC, datetime, timedelta, timezone

import pytest

from saferev.operations.bootstrap import prepare_initial_publication
from saferev.operations.contracts import PublicSnapshot
from saferev.research_contract import digest


def test_initial_publication_has_empty_valid_projection_and_exact_digest() -> None:
    sql = prepare_initial_publication(datetime(2026, 12, 4, tzinfo=UTC))
    match = re.search(r"'([^']+)'::jsonb,\n    '([0-9a-f]{64})',\n    null", sql)
    assert match is not None
    payload = json.loads(match.group(1))
    snapshot = PublicSnapshot.model_validate(payload)
    assert snapshot.records == [] and snapshot.total_records == 0
    assert snapshot.qualification == "NOT_QUALIFIED"
    assert snapshot.study_status == "NOT_RUN"
    assert digest(payload) == match.group(2)
    assert sql.count("saferev_publish_projection(") == 1
    assert "set local role service_role;" in sql
    assert sql.endswith("commit;\n")


def test_timestamp_is_normalized_to_utc() -> None:
    utc = datetime(2026, 12, 4, 18, tzinfo=UTC)
    local = utc.astimezone(timezone(timedelta(hours=-6)))
    assert prepare_initial_publication(local) == prepare_initial_publication(utc)


def test_naive_timestamp_is_rejected() -> None:
    with pytest.raises(ValueError, match="timezone-aware"):
        prepare_initial_publication(datetime(2026, 12, 4))
