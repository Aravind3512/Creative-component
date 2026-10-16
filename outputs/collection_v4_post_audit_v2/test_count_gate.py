"""Regression for stale cardinality literals in the fourth-cohort post-auditor."""

import hashlib
import runpy
from collections.abc import Callable
from pathlib import Path
from typing import cast

import pytest

CHECK = cast(
    Callable[[Path, str, int, int], int],
    runpy.run_path(str(Path(__file__).with_name("audit_intake.py")))["verify_version_count"],
)


@pytest.mark.parametrize("prior_count", [5, 21699])
def test_uses_pinned_prior_size(tmp_path: Path, prior_count: int) -> None:
    prior = tmp_path / "index.jsonl"
    prior.write_bytes(b"{}\n" * prior_count)
    pin = hashlib.sha256(prior.read_bytes()).hexdigest()
    assert CHECK(prior, pin, 1851, prior_count + 1851) == prior_count
    with pytest.raises(ValueError, match="pinned prior plus cohort"):
        CHECK(prior, pin, 1851, 19768 + 1851)


def test_changed_prior_bytes_fail(tmp_path: Path) -> None:
    prior = tmp_path / "index.jsonl"
    prior.write_bytes(b"{}\n")
    pin = hashlib.sha256(prior.read_bytes()).hexdigest()
    prior.write_bytes(b"{}\n{}\n")
    with pytest.raises(ValueError, match="changed pinned prior index"):
        CHECK(prior, pin, 1, 3)


def test_empty_or_negative_count_fails(tmp_path: Path) -> None:
    prior = tmp_path / "index.jsonl"
    prior.write_bytes(b"")
    pin = hashlib.sha256(prior.read_bytes()).hexdigest()
    with pytest.raises(ValueError, match="pinned prior plus cohort"):
        CHECK(prior, pin, 0, 0)
    with pytest.raises(ValueError, match="Invalid cardinality"):
        CHECK(prior, pin, -1, 0)
