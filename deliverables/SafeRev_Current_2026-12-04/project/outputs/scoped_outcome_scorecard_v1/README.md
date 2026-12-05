# Offline scoped outcome scorecard — development evidence

Plan from the October23 user request: leave ISU/Nova setup to the user (planned
Sunday/Monday), implement the next independent feature. Selected feature measures
expected changes and preservation using supplied authored scoped catalogs, without
server/model/source/registry access. It prepares evaluation software, not research
study dispatch, method/input/runtime freeze, model references or semantic accuracy.

## Implemented increment and acceptance

1. Pure scorer in src/saferev/revision/scorecard.py: validated authored cases and
outcomes, stable explicit fixture IDs, exact scoped content from claim_content,
separate intended/recorded states, scheduled-case accounting, explicit denominators,
unmeasured claims and null ratios at0denominator. No executor/permit invocation.
2. scorecard_demo.py: three existing authored situations per selected source family,
four deliberately supplied outcome profiles; no new independent coverage credit or
claim that expected outcomes were produced by a model. CLI prints JSON/Markdown or
creates a new output file, refusing overwrite.
3. ui/scoped_scorecard.py: lazy button in Revision research → Baseline scorecard →
Scoped outcome scorecard, summary/detail tables and JSON/Markdown download. Changing
family/profile clears stale results/exports. Existing scoped inspector retained.
4. Focused/full/strict static/UI verification and canonical/private checkpoint.

## What the profiles demonstrate

Each WZDx profile has3scheduled authored cases; .inputs.json retains declared prior/
expected and supplied outcomes, .json scores them, .md is the readable export.
These are software demonstrations, never a model experiment or frozen study reference.

| Profile | Recorded expected changes | Recorded unaffected preserved | Completed decision+state matches |
| --- | --- | --- | --- |
| Expected outcomes | 1/1 | 5/5 | 3/3 |
| Preserve everything | 0/1 | 5/5 | 1/3 |
| Change unaffected claim | 1/1 | 4/5 | 2/3 |
| Rejected / failed / pending | 0/1 measured | 1/1 measured;4unmeasured | 0/3 |

The last profile keeps1rejected,1failed,1unrun. Its rejected candidate intends the
required change plus an unsupported edit, while the recorded catalog stays unchanged.
Failed/unrun after-states are unavailable, not counted as preserved. A zero-change
unsupported-change ratio is undefined0/0. Missing expected changes include wrong
final values. Provenance-only refreshes do not change structural content. Scope,
geography, time and active status participate; IDs never rematch by similar text.

## Verification retained from actual commands

focused_initial.txt:35core tests pass6.25seconds. Parent revalidated all focused,
new UI and existing scoped inspector tests after the UI worker stopped on a service
usage limit; its old session handle was missing. focused_verification.json records
40passed7.81seconds. Full pytest_full.txt:1264passed/1Linux-only skip/21subtests,
40.25seconds. Ruff no-cache pass; strict Mypy no-cache112files pass. New UI and actual
full-app AppTest composition exercised; no browser/server launch was needed. Source
pins in demonstration.json retain all7unchanged frozen research boundary hashes.
Original14qualification/0study and16/88/104ceilings unchanged. No actual inference,
backend checks, source scans, model install or server connection occurred.

## Review and limits

Reviewed concrete weaknesses and fixes: legacy unscoped scoring misses scope/time;
preservation alone rewards preserve-all; rejected intent can be hidden by unchanged
recorded state; failed/unrun cases can disappear; selection changes can export stale
results. New contracts/counts/statuses and UI invalidation address those behaviors.
Initial lint/format diagnostics were corrected; final files pass. Research-model
qualification and real domain pipeline remain incomplete; no research gate is waived.

Reproduce from repository root:

```sh
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m saferev.revision.scorecard_demo --family WZDX --profile 'Preserve everything'
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m saferev.revision.scorecard_demo --family GTFS_RT --profile 'Rejected / failed / pending' --format json
PYTHONDONTWRITEBYTECODE=1 .venv/bin/pytest -q -p no:cacheprovider tests/test_scoped_scorecard.py tests/test_scoped_scorecard_ui.py
```

No result from this feature authorizes replay. The inputs must declare AUTHORED_FIXTURE
and use authored-provider claims; real study inputs/references require their own future
approved qualified path. Current feature has no real-data upload interface.
