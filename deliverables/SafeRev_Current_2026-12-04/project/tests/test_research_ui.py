"""Offline Streamlit checks for revision research views."""

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from saferev.chains import controlled_messages
from saferev.research_ui import _parse_uploaded_messages

ROOT = Path(__file__).parents[1]


def research_app(tmp_path: Path) -> AppTest:
    script = tmp_path / "research_app.py"
    script.write_text(
        "from pathlib import Path\n"
        f"import sys; sys.path.insert(0, {str(ROOT)!r})\n"
        "from saferev.research_ui import render_research\n"
        "render_research([])\n",
        encoding="utf-8",
    )
    return AppTest.from_file(str(script), default_timeout=15).run()


def button(app: AppTest, label: str):
    return next(item for item in app.button if item.label == label)


def test_empty_fetched_alert_mode_explains_requirement(tmp_path: Path) -> None:
    app = research_app(tmp_path)
    app.radio(key="research_data_mode").set_value("Fetched alerts").run()

    assert not app.exception
    assert any("Fetch alerts in the Alert workspace" in item.value for item in app.info)
    assert any(tab.label == "Offline replay" for tab in app.tabs)


def test_controlled_reference_inspector_resolves_declared_chain(tmp_path: Path) -> None:
    app = research_app(tmp_path)

    assert not app.exception
    assert any(item.label == "Resolved reference link" for item in app.selectbox)
    assert any("controlled-001" in item.value for item in app.selectbox)


def test_normalized_json_upload_parser_is_bounded_and_typed() -> None:
    messages = controlled_messages()
    payload = ("[" + ",".join(message.model_dump_json() for message in messages) + "]").encode()

    assert _parse_uploaded_messages(payload) == messages
    with pytest.raises(ValueError, match="2 MB"):
        _parse_uploaded_messages(b" " * 2_000_001)


def test_controlled_replay_and_preserve_baseline_are_offline(tmp_path: Path) -> None:
    app = research_app(tmp_path)
    assert not app.exception
    assert any("Controlled examples" in item.value for item in app.info)

    button(app, "Run replay").click().run()
    assert not app.exception
    assert any("Executor accepted" in item.value for item in app.success)
    app.radio(key="research_proposal_mode").set_value("Custom JSON").run()
    assert not app.exception
    assert any("Proposal changed since the last replay" in item.value for item in app.info)
    assert not any("Executor accepted" in item.value for item in app.success)

    button(app, "Run preserve-all baseline").click().run()
    assert not app.exception
    assert app.session_state["research_baseline_score"]["case_count"] > 0
    assert any(item.label == "Decision matches" for item in app.metric)
    assert any(item.label == "State matches" for item in app.metric)
    assert any("does not measure LLM performance" in item.value for item in app.caption)


def test_annotation_draft_saves_and_invalidates_export_on_edit(tmp_path: Path) -> None:
    app = research_app(tmp_path)
    assert not app.exception
    button(app, "Save annotation draft").click().run()
    assert not app.exception
    assert any("Draft saved" in item.value for item in app.success)

    evidence = next(
        item for item in app.text_area if item.label == "Evidence span (exact quote from update)"
    )
    evidence.set_value("not an exact source quote").run()
    assert not app.exception
    assert any("Form edits changed" in item.value for item in app.info)
