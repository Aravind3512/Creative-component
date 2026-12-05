"""UI relocation preserves public imports and file-relative runtime paths."""

from pathlib import Path

from saferev import pipeline_ui
from saferev import research_ui as legacy_research
from saferev.ui import pipeline, research


def test_pipeline_compatibility_and_checkout_root(monkeypatch):
    monkeypatch.delenv("SAFEREV_RESEARCH_DIR", raising=False)
    assert pipeline_ui.render_pipeline is pipeline.render_pipeline
    assert pipeline_ui.launch_worker is pipeline.launch_worker
    assert pipeline_ui.research_directory is pipeline.research_directory
    expected_root = Path(__file__).resolve().parents[1]
    assert expected_root == pipeline_ui.ROOT
    assert pipeline.research_directory() == pipeline_ui.ROOT / "data" / "research_pipeline"
    assert (pipeline_ui.ROOT / "app.py").is_file()


def test_pipeline_respects_explicit_research_directory(tmp_path, monkeypatch):
    monkeypatch.setenv("SAFEREV_RESEARCH_DIR", str(tmp_path))
    assert pipeline_ui.research_directory() == tmp_path
    assert not list(tmp_path.iterdir())


def test_offline_research_compatibility_exports():
    for name in legacy_research.__all__:
        assert getattr(legacy_research, name) is getattr(research, name)
