"""Account for the terminal experiment and reproduce its rejection without inference."""

import hashlib
import json
import sqlite3
from pathlib import Path

from saferev.claim_contract import claim_content
from saferev.research_contract import ResearchPacket
from saferev.research_native import NativeAssessment, bind_assessment, declared_extraction

OUT = Path(__file__).resolve().parent


def main():
    result = json.loads((OUT / "case_1_result.json").read_text())
    manifest = json.loads((OUT / "manifest.json").read_text())
    packet = ResearchPacket.model_validate(manifest["cases"][0]["packet"])
    extraction = declared_extraction(packet)
    envelope = json.loads((OUT / "case_1_raw_response.json").read_bytes())
    native = NativeAssessment.model_validate_json(envelope["message"]["content"])
    assert claim_content(packet.prior_claims[0]) == claim_content(extraction.claims[0])
    try:
        bind_assessment(native, packet, extraction)
    except ValueError as error:
        failure = str(error)
        assert "REPLACE requires changed content" in failure
    else:
        raise AssertionError("Saved unsupported replacement unexpectedly accepted")
    database = OUT.parent / "week_one_qualification_v1/research.sqlite"
    with sqlite3.connect(database.resolve().as_uri() + "?mode=ro", uri=True) as db:
        old = json.loads((OUT / "before_tables.json").read_bytes())
        preserved = {}
        for table, rows in old.items():
            current = [
                [
                    {"blob_sha256": hashlib.sha256(v).hexdigest(), "bytes": len(v)}
                    if isinstance(v, bytes)
                    else v
                    for v in r
                ]
                for r in db.execute(f'SELECT * FROM "{table}" ORDER BY rowid LIMIT ?', (len(rows),))
            ]
            preserved[table] = rows == current
        assert all(preserved.values())
        counts = dict(db.execute("SELECT phase,count(*) FROM week_attempt GROUP BY phase"))
        unresolved = db.execute(
            "SELECT count(*) FROM week_attempt WHERE server_complete=0"
        ).fetchone()[0]
        catalogs = dict(db.execute("SELECT id,claims FROM research_catalog"))
    for case in manifest["cases"]:
        assert json.loads(catalogs[case["permit"]["catalog_id"]]) == case["packet"]["prior_claims"]
    assert counts == {"qualification": 8} and unresolved == 0
    metrics = json.loads(result["budget_attempts"][-1]["result"])
    summary = {
        "status": "FAILED_STOPPED",
        "scheduled_cases": 2,
        "completed_cases": 0,
        "case_1": "FAILED_UNCHANGED_CONTENT_REPLACEMENT",
        "case_2": "NOT_DISPATCHED_PROTOCOL_STOP",
        "verification": "NOT_DISPATCHED_ANNOTATION_MAPPING_FAILED",
        "new_calls_consumed": 1,
        "qualification_attempts_consumed": 8,
        "study_attempts": 0,
        "qualification_cap": 11,
        "study_cap": 93,
        "total_cap": 104,
        "schema_valid_complete_response": True,
        "valid_scoped_assessment": False,
        "native_decision": native.decision,
        "native_operation": native.operations[0].operation,
        "structural_content_equal": True,
        "catalogs_unchanged": True,
        "utc_case_seconds": result["utc_elapsed_seconds"],
        "monotonic_case_seconds": result["monotonic_elapsed_seconds"],
        "gateway": metrics,
        "backend_completion": "done:true, all slots idle, owned server stopped",
        "new_model_calls_during_offline_reproduction": 0,
        "study_expansion_allowed": False,
        "independent_semantic_accuracy": "NOT_ESTABLISHED",
    }
    (OUT / "preservation.json").write_text(json.dumps(preserved, indent=2) + "\n")
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    (OUT / "offline_rejection.txt").write_text(failure + "\n")
    print(
        json.dumps(
            {"status": summary["status"], "total_reservations": 8, "preserved_all_old_rows": True}
        )
    )


if __name__ == "__main__":
    main()
