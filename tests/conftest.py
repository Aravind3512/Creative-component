"""Frozen pilot tests explicitly replay their original manifest, never the live corpus."""

from pathlib import Path

import pytest

from saferev.frozen_reproduction import prepare_frozen_workspace


@pytest.fixture
def frozen_pilot_workspace(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    root = Path(__file__).resolve().parents[1]
    destination = tmp_path / "frozen-pilot"
    prepare_frozen_workspace(root, destination)
    monkeypatch.chdir(destination)
