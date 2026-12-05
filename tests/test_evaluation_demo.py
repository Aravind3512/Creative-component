"""All five real worker paths, actual snapshots and explicit failure denominators."""

import hashlib
import json
import sqlite3

import pytest

from saferev.revision.evaluation_demo import METHODS, run_evaluation_demo


def test_all_five_methods_account_for_actual_authored_states(tmp_path):
    directory = tmp_path / "evaluation"
    report = run_evaluation_demo(directory)
    assert report["planned_runs"] == report["recorded_runs"] == 20
    assert report["actual_model_calls"] == report["real_pair_quota_credit"] == 0
    assert len({(row["case_id"], row["method"]) for row in report["runs"]}) == 20
    scores = {method: json.loads((directory / f"{method}.json").read_text()) for method in METHODS}
    assert all(score["case_count"] == 4 for score in scores.values())
    assert scores["preserve-all"]["recorded"]["achieved_changes"]["numerator"] == 0
    assert scores["metadata-only"]["deferral_count"] == 4
    assert scores["structured"]["recorded"]["exact_states"]["numerator"] == 4
    assert scores["replace-all-offline"]["intended"]["exact_states"]["numerator"] == 4
    assert scores["replace-all-offline"]["recorded"]["exact_states"]["numerator"] == 0
    with sqlite3.connect(directory / "research.sqlite") as db:
        identifiers = [row[0] for row in db.execute("SELECT id FROM research_attempt")]
        raw = [
            b"".join(
                row[0]
                for row in db.execute(
                    "SELECT bytes FROM research_chunk WHERE attempt_id=? ORDER BY seq",
                    (identifier,),
                )
            )
            for identifier in identifiers
        ]
    expected = sorted(hashlib.sha256(body).hexdigest() for body in raw)
    assert expected == sorted(sha for row in report["runs"] for sha in row["raw_response_sha256"])
    with pytest.raises(FileExistsError):
        run_evaluation_demo(directory)


def test_failed_worker_outputs_stay_in_planned_denominator(tmp_path, monkeypatch):
    from saferev.research_demo import AuthoredGateway

    original = AuthoredGateway.generate

    def generate(self, stage, payload, schema, *, timeout, raw_sink):
        if stage == "direct":
            raw_sink(b"AUTHORED malformed attempt")
            return {"INVALID": True}
        return original(self, stage, payload, schema, timeout=timeout, raw_sink=raw_sink)

    monkeypatch.setattr(AuthoredGateway, "generate", generate)
    folder = tmp_path / "failed"
    report = run_evaluation_demo(folder)
    score = json.loads((folder / "direct.json").read_text())
    assert report["recorded_runs"] == 20
    assert score["status_counts"]["FAILED"] == 4
    assert score["recorded"]["available_cases"]["denominator"] == 4
    assert score["completed_joint_agreement"]["numerator"] == 0
