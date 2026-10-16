# Integrated delivery implementation — October 16

Implemented the approved workflow reset: same chat/checkout, hourly continuation,
no account usage polling or percentage stops, integrated Steps3–4 alongside the
unfinished original benchmark. The app now has a persistent **Pipeline** tab and
bounded foreground worker. See `../../docs/INTEGRATED_WORKFLOW.md` for commands.

## Working software

Twenty clearly authored family/method walkthroughs: eight guarded updates APPLIED,
four preserve-all INACTION, four metadata DEFERRED, four isolated replace-all comparisons.
SQLite retains full scoped prior/after state, external execution permits, jobs, source
inputs, raw attempts, parsed stages, reviews, rejection/failure reasons and history.
CAS/state/ledger/status commit atomically; duplicate application, stale state, unknown
scope/time, missing ancestry and unrelated-claim preservation are covered. The UI
queues/runs/stops/refreshes and displays artifacts/raw downloads. Original four tabs
remain. Scoped replay never uses the legacy unscoped executor.

- `walkthrough_explicit_scope/`: current source fields explicitly include geography,
  affected scope and time. `walkthrough/` plus `authored_gateway_initial.py` retain the
  preceding authored mapping version; neither is real benchmark data.
- `implementation_manifest.json`: development code/config pins, not final research freeze.
- `full_pytest_final.txt`: **875 passed,48.31s**. `full_pytest_initial.txt` retains the
  initial869pass/2fail run caused by mocked tests sharing the actual model-request lock.
  Mock locks are now isolated, with a separate concurrency guard test.
- `focused_final.txt`:50passed6.87s; `ui_smoke.txt`:2AppTestscenarios passed6.09s.
- `ruff_final_all.txt`:whole-tree no-cache PASS. `mypy_final.txt`:strict69package files
  PASS; the intake evidence also has a strict72file package+controller/auditor/preload pass.
- `frozen_pilot.txt`:original preflight still passes; no original frozen protocol changed.

## Runtime and real-data limits

Verified installed qwen3:4b digest359d7dd4. No download/substitution/hosted charge.
`local_model_pilot/` retains the first actual authored attempt: extraction ReadTimeout,
no response body observed. Server log confirms cancellation during model loading.
`runtime_preload_v1/` retains one empty-request preload: succeeded20.09s, no generated
source text. `local_model_explicit_scope_v2/` is a NEW authored case with explicit source
scope, same model/settings: it also timed out at extraction. Neither failure was
repaired, replaced, retried or scored as semantic deferral. No further unchanged model
attempt is justified. The next useful unit is compact native output plus host-bound
provenance/capacity verification. Semantic model quality is NOT MEASURED.

`development_admission.json`:an actual eligible development pair was DENIED before
raw source delivery because its envelope is shared with protected records. Both
accesses were exactly snapshotted. No reserved data/model/reference access occurred.
Real source-bound safe views, ancestry/target mapping, final method/input/runtime
freezes, all-source quotas and two isolated reference passes remain open.

The new terminal-batch membership path was also exercised on approved/consumed v7:
see `../collection_v7_intake_v2/`. It committed2,013records and passed a separate
37-proof post-audit, without waiting until the wider window ended. Current index is
27,397; zero prohibited merges. No new public requests, semantic or pair credit.
Last4/2/2/0 pair/group/sequence coverage belongs to the earlier five-observation index;
the sixth-observation inventory must be independently rebound before new counts.

This is verified software progress and verified collection metadata, **not complete
Step2, a final benchmark release, independent accuracy or overall project closure**.
