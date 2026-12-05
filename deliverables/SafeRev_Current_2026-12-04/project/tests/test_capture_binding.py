"""Offline receipt binding checks, using the unchanged worker and mock transport."""

import hashlib
import sqlite3
from datetime import UTC, datetime, timedelta
from pathlib import Path

import httpx
import pytest

from saferev.capture_binding import bind_capture
from saferev.capture_worker import CaptureConfig, CaptureWorker, FeedConfig


@pytest.fixture
def cohort(tmp_path: Path) -> tuple[Path, str, str]:
    now = datetime(2026, 10, 13, tzinfo=UTC)
    config = CaptureConfig(
        cohort_id="binding-fixture",
        starts_at=now,
        ends_at=now + timedelta(days=1),
        live_enabled=True,
        feeds=[
            FeedConfig(
                family=f,
                publisher="fixture",
                stream_id=f,
                endpoint=f"https://example.org/{f}",
                raw_format="json",
                spec_context="unknown",
            )
            for f in ("NWS", "IPAWS", "GTFS_RT", "WZDX")
        ],
    )
    worker = CaptureWorker(config, tmp_path)
    with httpx.Client(
        transport=httpx.MockTransport(lambda r: httpx.Response(200, content=b"{}"))
    ) as c:
        attempt = str(worker.cycle(c, clock=lambda: now)[0]["attempt"])
    digest = hashlib.sha256((tmp_path / "config.json").read_bytes()).hexdigest()
    return tmp_path, attempt, digest


def mutate(cohort: tuple[Path, str, str], field: str, value: object) -> None:
    folder, attempt, _ = cohort
    # Column identifiers are test constants, not external input.
    with sqlite3.connect(folder / "captures.sqlite") as db:
        db.execute(f"UPDATE attempts SET {field}=? WHERE id=?", (value, attempt))


def test_worker_receipt_binding_is_read_only(cohort: tuple[Path, str, str]) -> None:
    folder, attempt, digest = cohort
    before = {p: p.read_bytes() for p in folder.rglob("*") if p.is_file()}
    result = bind_capture(folder, attempt, expected_config_sha256=digest)
    assert result.capture_usable and result.body == b"{}"
    assert result.benchmark_eligibility == "NOT_ASSESSED"
    assert {p: p.read_bytes() for p in folder.rglob("*") if p.is_file()} == before
    assert result.receipt is not None and result.receipt.completeness == "UNKNOWN"


@pytest.mark.parametrize(
    ("field", "value", "issue"),
    [
        ("config_sha256", "0" * 64, "RECEIPT_CONFIG_MISMATCH"),
        ("family", "IPAWS", "REQUEST_CONTEXT_MISMATCH"),
        ("endpoint", "https://example.org/other", "REQUEST_CONTEXT_MISMATCH"),
        ("params", '{"filter":"changed"}', "REQUEST_CONTEXT_MISMATCH"),
        ("params", '{"x":1,"x":2}', "INVALID_RECEIPT"),
        ("received", 3, "CONTENT_HASH_SIZE_OR_CHARGE_MISMATCH"),
        ("charged", 1, "CONTENT_HASH_SIZE_OR_CHARGE_MISMATCH"),
        ("started", "2026-10-12T00:00:00Z", "START_OUTSIDE_CARD_WINDOW"),
        ("started", "2026-10-13T00:00:00", "INVALID_RECEIPT"),
        ("response_headers", '{"date":42}', "INVALID_RESPONSE_HEADERS"),
        ("truncated", 2, "INVALID_RECEIPT"),
    ],
)
def test_corrupt_receipt_retained_with_failure(
    cohort: tuple[Path, str, str], field: str, value: object, issue: str
) -> None:
    mutate(cohort, field, value)
    folder, attempt, digest = cohort
    result = bind_capture(folder, attempt, expected_config_sha256=digest)
    assert not result.capture_usable
    assert result.retained_receipt[field] == value
    assert any(i.startswith(issue) for i in result.binding_issues)


@pytest.mark.parametrize(
    ("field", "value", "issue"),
    [
        ("status", "FAILED", "ATTEMPT_FAILED"),
        ("status", "INTERRUPTED", "ATTEMPT_INTERRUPTED"),
        ("status", "PENDING", "ATTEMPT_PENDING"),
        ("truncated", 1, "TRUNCATED_BODY"),
        ("http_status", 302, "NON_SUCCESS_HTTP"),
        ("finished", None, "MISSING_OR_REVERSED_FINISH"),
        ("finished", "2026-10-12T00:00:00Z", "MISSING_OR_REVERSED_FINISH"),
        ("error", "retained failure", "RETAINED_ERROR"),
    ],
)
def test_partial_and_failed_capture_keeps_body_but_is_unusable(
    cohort: tuple[Path, str, str], field: str, value: object, issue: str
) -> None:
    mutate(cohort, field, value)
    folder, attempt, digest = cohort
    result = bind_capture(folder, attempt, expected_config_sha256=digest)
    assert result.body == b"{}" and not result.capture_usable
    assert issue in result.capture_issues


@pytest.mark.parametrize("symlink", [False, True])
def test_content_substitution(cohort: tuple[Path, str, str], symlink: bool) -> None:
    folder, attempt, digest = cohort
    raw = next((folder / "raw").iterdir())
    if symlink:
        target = folder / "outside"
        target.write_bytes(raw.read_bytes())
        raw.unlink()
        raw.symlink_to(target)
    else:
        raw.write_bytes(b"[]")
    result = bind_capture(folder, attempt, expected_config_sha256=digest)
    assert not result.capture_usable and result.body is None


def test_external_path_is_not_read(cohort: tuple[Path, str, str]) -> None:
    mutate(cohort, "raw_path", "/etc/passwd")
    folder, attempt, digest = cohort
    result = bind_capture(folder, attempt, expected_config_sha256=digest)
    assert result.body is None and "CONTENT_PATH_MISMATCH" in result.binding_issues


def test_missing_store_not_created(tmp_path: Path) -> None:
    absent = tmp_path / "absent"
    with pytest.raises(FileNotFoundError):
        bind_capture(absent, "id", expected_config_sha256="0" * 64)
    assert not absent.exists()


def test_configuration_pin_and_missing_attempt(cohort: tuple[Path, str, str]) -> None:
    folder, attempt, digest = cohort
    with pytest.raises(ValueError, match="externally pinned"):
        bind_capture(folder, attempt, expected_config_sha256="0" * 64)
    with pytest.raises(ValueError, match="does not exist"):
        bind_capture(folder, "missing", expected_config_sha256=digest)
    with pytest.raises(ValueError, match="digest is required"):
        bind_capture(folder, attempt, expected_config_sha256="invalid")
    (folder / "config.json").write_bytes((folder / "config.json").read_bytes() + b"\n")
    with pytest.raises(ValueError, match="externally pinned"):
        bind_capture(folder, attempt, expected_config_sha256=digest)


def test_active_capture_lock_is_respected(cohort: tuple[Path, str, str]) -> None:
    from saferev.capture_worker import _process_lock

    folder, attempt, digest = cohort
    with (
        _process_lock(folder / "worker.lock"),
        pytest.raises(RuntimeError, match="Active capture cycle"),
    ):
        bind_capture(folder, attempt, expected_config_sha256=digest)


def test_card_charge_bound(cohort: tuple[Path, str, str]) -> None:
    mutate(cohort, "charged", 20_000_001)
    folder, attempt, digest = cohort
    result = bind_capture(folder, attempt, expected_config_sha256=digest)
    assert "CHARGE_EXCEEDS_CARD_BOUND" in result.binding_issues
    assert not result.capture_usable
