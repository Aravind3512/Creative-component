# Reproduce the local source and simulation inspector

Run from the repository root. This guide covers software inspection and recovery,
not a qualified model workflow or the bounded study. Current execution status and
next actions remain in [STATE](../project/STATE.md) and the canonical
[worklog](../PROJECT_WORKLOG.md). No inference or new collection is needed here.

## Environment and evidence

Use the existing `.venv` (Python 3.11+; measured host Python 3.14.3 on Apple M1).
Dependencies and development tools are declared in `pyproject.toml`. A fresh machine
needs that environment prepared before these commands; a new installation on
another platform has not been verified by this increment. No model download or
server is required for inspection.

On a clean checkout, restore the exact published registry snapshot before registry
use. Do not overwrite different or later local bytes:

```sh
.venv/bin/python -m saferev.registry_snapshot --restore data/collection_registry_v1/REGISTRY_SNAPSHOT.json
```

Registry restoration was verified previously; its historical evidence is in
`outputs/registry_snapshot_v1/`. This command is not a reason to replace a current
working registry. Never initialize an empty substitute. Saved receipts and selected
views retain their pinned paths; moving the checkout requires explicit path-binding
assessment, not silent edits to saved proofs.

Relevant retained inputs:

- `outputs/wzdx_real_views_v1/view_1_admitted.json` and `view_2_admitted.json`:
  selected feature views and their custody proofs.
- `outputs/wzdx_domain_real_v1/comparison.json`: prior verified source comparison.
- `outputs/wzdx_domain_packet_v1/prepared_real.json`: bound domain envelope.
- `outputs/wzdx_domain_workflow_v1/research.sqlite`: one assessment-only simulation
  job, two retained raw stage responses and unchanged catalog history.
- `outputs/wzdx_domain_history_ui_v1/real_ui.json`: actual app inspection receipt.

Do not run frozen `run_real.py`, qualification or recovery experiment drivers to
recreate these artifacts. They are retained evidence, not dispatch instructions.

## Current source-gated UI

```sh
.venv/bin/streamlit run app.py
```

Open **Revision research → Development fields**. Select **Inspect saved development
views**. The application checks current custody, receipts and source ordering;
expect approximately one minute on the measured host. A stale proof or changed
implementation must withhold results. A source link is not semantic correctness.

Select **Inspect simulated workflow history**. The panel shows the saved job,
annotation/verification simulation decisions, stage statuses, retained byte counts,
failure indicators and identical before/after catalog facts. It has no queue,
worker, retry or application control. It reads SQLite in read-only mode using one
consistent transaction. History reloads on rerender; source provenance changes
invalidate the parent display. History errors withhold output without echoing raw
responses or untrusted failure text.

Measured acceptance: 60.19 seconds for source verification, 0.43 seconds for history;
both simulation stages VALIDATED, terminal DEFERRED, three catalog facts unchanged.
Database and registry hashes before/after matched. This is software evidence only;
it does not establish an eligible real pair or actual LLM annotation/verification.

## Fast saved-evidence consistency check

The following checked command uses the retained comparison. It does **not** renew
registry admission or prove current source custody; use the UI gate above for that.
It checks bindings, current implementation pins, stage metadata and saved unchanged
history without constructing a writable store, calling a worker or opening parents:

```sh
.venv/bin/python - <<'PY'
from pathlib import Path
from saferev.source_views.admission import AdmittedView
from saferev.source_views.domain import DomainComparison
from saferev.ui.domain_history import DATABASE, load_history

admitted = [AdmittedView.model_validate_json(Path(
    f"outputs/wzdx_real_views_v1/view_{i}_admitted.json").read_bytes()) for i in (1, 2)]
comparison = DomainComparison.model_validate_json(Path(
    "outputs/wzdx_domain_real_v1/comparison.json").read_bytes())
result = load_history(DATABASE, comparison, admitted)
print(result)
PY
```

Expected saved record: job `8708cf414351735bde4b54c06a3f926635827814aa5e8ea9dd4c365288289b12`,
DEFERRED, simulated DEFER / UNCERTAIN, two stages, three unchanged facts.
A new compatible result should get its own evidence; never overwrite old attempts.

## Recovery checks

These commands were checked for this increment; full results are retained under
`outputs/wzdx_domain_history_ui_v1/`:

```sh
PYTHONDONTWRITEBYTECODE=1 .venv/bin/pytest -q -p no:cacheprovider tests/test_domain_history_ui.py tests/test_domain_inspection_ui.py tests/test_domain_workflow.py tests/test_research_ui.py
PYTHONDONTWRITEBYTECODE=1 .venv/bin/pytest -q -p no:cacheprovider
.venv/bin/ruff check --no-cache .
.venv/bin/mypy --cache-dir=/dev/null
git diff --check
```

Domain workflow tests use explicit synthetic custody responses. They exercise
saved-stage restart, retained partial output without resampling, duplicate admission,
rollback, stale state, runtime/permit denial and ordinary-worker isolation. UI tests
exercise lazy loading, provenance invalidation, changed bindings/config/history,
read-only access and failure-text containment. These tests never measure model
performance or satisfy real benchmark quotas.

Actual model qualification, eligible real-pair admission, study freeze/dispatch and
full week-one acceptance remain separate gates. Do not spend unused attempt capacity
or rerun stopped protocols as part of reproduction.

## Later bounded pair certificate and O1 result

The O1 assessment-only operational experiment completed two previously exposed
cases; its exact raw outputs, unchanged old rows and backend shutdown are in
`outputs/week_one_operational_o1/`. This is not independent semantic accuracy.
Do not rerun the frozen drivers or reuse their now-consumed12qualification slots.

A later one-shot source-only assessment certified the saved views as a bounded
real development pair, collapsing6receipt-bound observations to2contents under the
original source policy. Inspect `outputs/wzdx_pair_certificate_v1/certificate.json`
and `actual_result.json` for pins, limits and the unchanged registry hash. This
certificate does not add model/execution authority or global benchmark quota credit.
The original packet-v1 transport flags remain unchanged. Current admission must
renew bindings; reading a saved proof is not current-custody validation.

No full study has run. P1 records the measured verification-input size blocker and
its pending strategy decision; do not raise limits, truncate inputs or install a
model/tokenizer to bypass it. Preserve all prior protocols, failed outputs and counts.
