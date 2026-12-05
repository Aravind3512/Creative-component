# Reproduce local source, simulation and actual failure inspection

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

No full study has run. P1 completed lossless preparation, then measured a4096token
context failure. The approved Q2 context8192 probe fit its full6085token prompt but
timed out180seconds with zero response bytes. Q2 is terminal FAILED_STOPPED; actual
counters13qualification/0study, approved Q2 caps16/88/104. User chose continued
software work with compute unavailable. No new inference or pending resource
question exists. Preserve all prior protocols, failed outputs and counts.

## Actual Q2 failure in Pipeline — October21

Start the existing app with `.venv/bin/streamlit run app.py`. Open **Pipeline →
Actual model qualification · Q2 failure → Inspect retained Q2 failure**. This works
before any ordinary pipeline catalog exists. Do not queue a job or select Run next
job for this inspection. No model server or registry restoration/use is needed for
this metadata-only panel.

Expected: actual annotation timed out, raw response0bytes, separate LLM verification
and control case NOT DISPATCHED, backend ended by owned shutdown, no validated
annotation or application. The record shows full input tokens, configured output
cap, latency, cumulative reservations and frozen Q2 caps. It distinguishes backend
abort resolution from a completed response. Source admission, model operation,
study and original research readiness remain separate.

The loader validates pinned historical manifest/failure/abort bytes against the
read-only ledger in one transaction. It checks experiment ownership, empty raw
chunks, prompt/proof bindings, terminal stage order and recorded before/after
hashes. A mismatch withholds the result. It returns metadata only, never source
fields, prompts or stored arbitrary error text. It does not renew current custody,
read raw parents, instantiate a writable ledger or call a worker/model. Future
experiments need their own inspection contract; do not edit frozen Q2 evidence to
make this panel pass. Retained hash equality is evidence about the recorded
assessment, not an independent audit of arbitrary current catalogs.

Equivalent checked metadata command from the repository root:

```sh
.venv/bin/python - <<'PY'
from pathlib import Path
from saferev.model_runtime.failure_inspection import load_q2_failure
print(load_q2_failure(
    Path("outputs/week_one_qualification_v1/research.sqlite"),
    Path("outputs/week_one_context_q2"),
))
PY
```

UI and recovery regression command:

```sh
PYTHONDONTWRITEBYTECODE=1 .venv/bin/pytest -q -p no:cacheprovider tests/test_q2_failure_inspection.py tests/test_pipeline_ui.py
```

Actual app/hash preservation and required check results are retained in
`outputs/q2_failure_inspection_v1/`. The existing terminal Q2 resume proof is in
`outputs/week_one_context_q2/actual_terminal_resume.json`; inspection does not rerun
that experiment. New inference still needs a separately approved finite protocol.

## Clean wheel installation — verified macOS scope

W7 evidence is in outputs/wheel_reproduction_v1: clean-source archive, regular
saferev0.2.0wheel, exact dependency lock, package/install manifests and authored/UI
smoke outputs. The wheel is SHA256
`596ac8fdb73a538673f8165a8fd06f89fe10b389c64164475c46c8c9e2bb5927`.
It was built from committed a1139d4 with all134source/resource files checked.

In a **new disposable directory**, using Python3.14.3 on macOS arm64, create a new
venv, then install the supplied wheel with the retained requirements-lock.txt:

```sh
python3 -m venv env
env/bin/python -m pip install --index-url https://pypi.org/simple --only-binary=:all: \
  -r /absolute/path/to/wheel_reproduction_v1/requirements-lock.txt \
  /absolute/path/to/wheel_reproduction_v1/saferev-0.2.0-py3-none-any.whl
env/bin/python -m pip check
env/bin/python -m saferev.revision.scorecard_demo --family WZDX \
  --profile 'Preserve everything' --format json
```

Use the actual absolute artifact paths. Keep this env separate from the repository's
existing .venv. The code-only archive also supplies app.py for offline app inspection;
its package imports resolve to the regular wheel when launched with this env's
Streamlit. A cold fresh-install app check exceeded20seconds; the retained diagnostic
60second AppTest passed and sampled pandas native imports at15seconds. Do not treat
a cold-start timeout as a model result or silently claim a startup SLA.

This recipe's lock is derived from the actual successful fresh installation; its
source/direct pins, resolved transitives and full pip report are retained.16authored
profiles, four saved WZDx matches, app boot/scorecard UI and pip check passed. Full
pytest in fresh dependencies and actual target Linux/ISU/Nova remain NOT_RUN.
The wheel/archive exclude captures, registry, reference answers and shared project
records; these runtime artifacts are not a complete project transfer or real model
qualification. No source fetch/model call is needed for the authored scorecard.

## Retained C2 authentication rejection — read only

Open **Pipeline → Actual cloud diagnostic · C2 authentication rejection** and click
**Inspect retained C2 rejection**. The panel verifies five externally pinned saved
files against a read-only ledger transaction before showing sanitized metadata.
**Download verified C2 rejection receipt** exports JSON without source/prompt/error
text. A failed verification withholds the result; it never creates a replacement
database or repairs evidence. Loading the app alone does not inspect C2.

Equivalent stdout-only CLI from the repository root:

```sh
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m saferev.model_runtime.cloud_rejection \
  --database outputs/week_one_qualification_v1/research.sqlite \
  --artifacts outputs/ollama_cloud_c2_connectivity_v1
```

The receipt records the original HTTP401/25-byte rejection, FAILED_STOPPED attempt,
NOT DISPATCHED verification and unchanged catalog. It does not claim completed model
generation or backend shutdown. The original completion flag remains0; neither this
screen nor CLI changes reservations, signs in, calls a model, clears that flag or
authorizes new inference. Qualification remains14/0study, caps16/88/104 as of the
November22inspection. C2 cannot be retried. A new finite approved protocol must
explicitly account for the rejection and any backend uncertainty before dispatch.

Evidence/checks: `outputs/c2_rejection_inspection_v1/README.md`. No new server or
provider setup is needed to use this historical inspection.

## Readable source change report

Open **Revision research → Development fields → Inspect saved development views**.
After the existing source checks pass, select **Download readable change report**.
The Markdown file opens in an ordinary text or Markdown viewer. The technical
**Download field comparison** JSON remains available beside it.

The readable report answers:

1. Which of the four supported fields have different source values?
2. Which values stayed the same?
3. Which fields cannot be decided, and why?
4. Which exact source quotations, versions and hashes support the comparison?

It preserves date accuracy and the distinction between scheduled dates and observed
reopening. It omits complete feed envelopes and unrelated description fields. Source
text is escaped for Markdown, and excessive output rejects rather than truncates.
Changing source provenance removes the download until reinspection. This adds no
model call, custody bypass, state application or benchmark credit. LLM annotation
and separate LLM verification are explicitly absent from this source-only report.
A separately simulated history can still be inspected; it is not silently merged
into the report as real model evidence.

Current feature status is maintained only in [STATE](../project/STATE.md); this guide
is the user workflow, not another live task tracker.

```mermaid
flowchart TD
    A[Choose previous and next source observations] --> B[Verify identity, scope, ordering and admission]
    B --> C[Compare changed, preserved and unknown fields]
    C --> D[Inspect or download the readable source report]
    C --> E[LLM annotation under an approved qualified runtime]
    E --> F[Separate LLM verification against source evidence]
    F --> G[Retain agreement, disagreement, rejection or deferral]
    G --> H[External permit and guarded local replay if eligible]
    G --> I[Fixed five-method study and bounded release report]
```

The source-only path through the readable report works without model compute. The
model path must pass runtime qualification and any source/permit prerequisites;
completion of one path does not imply the other is finished. Even a supporting
verification judgment cannot grant an execution permit. Full study work also needs
its separately approved input/method/runtime freeze and fixed-case accounting.


## Offline scoped outcome scorecard

While the user configures ISU/Nova, use Revision research → Baseline scorecard →
Scoped outcome scorecard. Select a source family and authored outcome profile, then
Build scoped scorecard. Try Preserve everything:5/5unaffected claims remain, but the
required change is0/1 and only1/3decisions+states match. Try Rejected / failed / pending:
all3scheduled cases remain visible; intended and recorded snapshots differ, and two
unmeasured after-states are not credited as preserved. Download JSON/Markdown. Changing
family/profile invalidates the old result until another explicit build.

CLI from repository root:

```sh
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m saferev.revision.scorecard_demo --family WZDX --profile 'Preserve everything'
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m saferev.revision.scorecard_demo --family NWS --profile 'Expected outcomes' --format json
```

For a new output path use --output; existing output files are refused. This is
controlled structural agreement only, with zero model calls, replay, source/registry
access or real-data quota. Actual LLM annotation/separate LLM verification and study
remain gated. No server setup is required for this software feature.
