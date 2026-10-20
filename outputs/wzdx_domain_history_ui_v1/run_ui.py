"""One real source-gated UI inspection; simulation history only, no inference."""

import hashlib
import json
import time
from datetime import UTC, datetime
from pathlib import Path

from streamlit.testing.v1 import AppTest

from saferev.research_model import LocalOllama
from saferev.research_store import ResearchStore
from saferev.source_views import admission, workflow
from saferev.ui.domain_history import DATABASE

OUT = Path("outputs/wzdx_domain_history_ui_v1")
REPORT = OUT / "real_ui.json"
if REPORT.exists():
    raise RuntimeError("Retained UI inspection cannot be silently repeated")


def checksum(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def forbidden(*args, **kwargs):
    raise AssertionError("No parent rebinding, model call, queueing or worker is authorized here")


admission.bind_capture = forbidden
LocalOllama.generate = forbidden
ResearchStore.enqueue = forbidden
ResearchStore._enqueue_verified = forbidden
workflow.run_domain_job = forbidden
registry = Path("data/collection_registry_v1/events.jsonl")
protected = [DATABASE, registry]
before = {str(p): checksum(p) for p in protected}
start = datetime.now(UTC).isoformat()
clock = time.monotonic()
try:
    app = AppTest.from_file(str(Path("app.py").resolve()), default_timeout=240).run()
    assert not app.exception
    app.button(key="load_development_fields").click().run(timeout=240)
    assert not app.exception and not app.error
    source_seconds = time.monotonic() - clock
    history_start = time.monotonic()
    app.button(key="load_domain_history").click().run(timeout=60)
    assert not app.exception and not app.error
    assert not any("Saved history withheld" in v.value for v in app.warning)
    tables = [d.value for d in app.dataframe]
    stages = next(t for t in tables if "Raw bytes retained" in t.columns)
    state = next(t for t in tables if list(t.columns) == ["Predicate", "Before", "After"])
    assert list(stages["Status"]) == ["VALIDATED", "VALIDATED"]
    assert len(state) == 3 and (state["Before"] == state["After"]).all()
    assert any("Simulation only" in c.value for c in app.caption)
    assert list(stages["Stage"]) == ["compact-propose", "compact-review"]
    after = {str(p): checksum(p) for p in protected}
    assert before == after
    report = {
        "status": "VERIFIED_READ_ONLY_SIMULATION_HISTORY_UI",
        "started_at": start,
        "ended_at": datetime.now(UTC).isoformat(),
        "source_gate_seconds": source_seconds,
        "history_inspection_seconds": time.monotonic() - history_start,
        "stages": stages.to_dict(orient="records"),
        "catalog_rows": state.to_dict(orient="records"),
        "before_sha256": before,
        "after_sha256": after,
        "simulation": True,
        "actual_model_calls": 0,
        "original_parent_reopens": 0,
        "execution_authorized": False,
        "pair_eligibility": "NOT_ESTABLISHED",
        "semantic_accuracy": "NOT_MEASURED",
    }
except BaseException as error:
    report = {
        "status": "FAILED_OR_INTERRUPTED",
        "error_type": type(error).__name__,
        "reason": str(error),
        "started_at": start,
        "ended_at": datetime.now(UTC).isoformat(),
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n")
    raise
REPORT.write_text(json.dumps(report, indent=2) + "\n")
print(json.dumps(report), flush=True)
