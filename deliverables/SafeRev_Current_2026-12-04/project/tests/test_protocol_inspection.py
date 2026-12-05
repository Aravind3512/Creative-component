"""Authored wire resources and their visible read-only UI; no model-performance claim."""

import json
import shutil
from importlib.resources import files
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from saferev.research_demo import FAMILIES
from saferev.revision.protocol_examples import inspect_protocol_example, protocol_cases


@pytest.mark.parametrize("family", FAMILIES)
def test_every_packaged_case_recomputes_policy_report(family):
    for case in protocol_cases(family):
        report = inspect_protocol_example(family, case)
        assert report.semantic_status == "NOT_EVALUATED"
        assert report.execution_authorized is False
        assert report.real_sequence_quota_credit == 0
        if report.chain:
            assert all(c.older_context_status == "UNKNOWN" for c in report.chain.contexts)
    if family in {"NWS", "IPAWS"}:
        assert inspect_protocol_example(family, "Conflicting parent versions").unadapted_versions
    else:
        assert inspect_protocol_example(family, protocol_cases(family)[-1]).chain is None


def test_packaged_bytes_are_exact_retained_authored_inputs_and_tamper_fails(tmp_path, monkeypatch):
    root = files("saferev.revision").joinpath("examples")
    repo = Path(__file__).parents[1]
    manifest = json.loads(root.joinpath("manifest.json").read_bytes())
    for name, entry in manifest.items():
        assert root.joinpath(name).read_bytes() == (repo / entry["origin"]).read_bytes()
    shutil.copytree(str(root), tmp_path / "examples")
    target = tmp_path / "examples" / "gtfs-change-input.json"
    target.write_bytes(target.read_bytes() + b" ")
    monkeypatch.setattr("saferev.revision.protocol_examples.files", lambda _: tmp_path)
    with pytest.raises(ValueError, match="checksum"):
        inspect_protocol_example("GTFS_RT", "Changed observation")
    with pytest.raises(ValueError, match="Unknown authored"):
        inspect_protocol_example("GTFS_RT", "../../unapproved-input")


def test_protocol_ui_exposes_families_and_missing_context():
    app = AppTest.from_file(str(Path(__file__).parents[1] / "app.py"), default_timeout=25).run()
    assert not app.exception
    assert any(t.label == "Source protocol chains" for t in app.tabs)
    for family in ("IPAWS", "GTFS_RT", "WZDX"):
        app.selectbox(key="protocol_family").set_value(family).run()
        assert not app.exception
        assert app.selectbox(key=f"protocol_case_{family}").options == list(protocol_cases(family))
    app.selectbox(key="protocol_case_WZDX").set_value("Missing publisher context").run()
    assert not app.exception
    assert any("No eligible relationship" in i.value for i in app.info)
    assert any("does not imply reopening" in w.value for w in app.warning)
