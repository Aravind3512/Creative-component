# Week-one readiness assessment — October 24, 2026

**Verdict: partially meets the week-one goal.** Source inspection, bounded WZDx
mapping, failure inspection and the authored offline scorecard are usable locally.
Actual real-data LLM annotation plus separate LLM verification and the bounded
five-method study remain incomplete. This is an interim assessment before the fixed
October25deadline, not the final day-seven outcome or overall project closure.

Evaluated source: commit `b4b114d836e2b5a2be609c801fcd4b355e7dc5f2`, tree
`3e1fac5551d0e991259b09cc4af44e8e567b07ca`. Accepted criteria are
[the week-one PRD](WEEK_ONE_PRD_2026-10-18.md), including later approved amendments.
The canonical live status remains [STATE](STATE.md) and [worklog](../PROJECT_WORKLOG.md).
This dated report is a fixed evidence snapshot, not another tracker or a revised PRD.

## Separate readiness results

| Dimension | Evidence-supported result |
| --- | --- |
| Software | Usable bounded local inspection and authored outcome tooling; saved full suite1264passed/1Linux-only skipped, Ruff and strictMypy112files pass. These checks were not repeated for this report. |
| Model operation | O1 completed two authored operational cases/four calls. Actual real Q2 annotation timed out; separate verification did not run. C2 stopped on HTTP401. Real two-stage readiness is not established. |
| Study | Zero study reservations. Method/input/runtime freeze, isolated LLM annotation/separate LLM verification references and five-method results remain absent. Offline demonstration profiles are not study cases/results. |
| Original research gates | Still open. Original per-source50eligible pairs,10development groups,10reserved groups and3sequences of at least3real versions, plus reference/closure gates, remain unchanged. This assessment did not rescan coverage. |

Implementation start remains2026-10-18T05:30:32Z; deadline2026-10-25T05:30:32Z
(October25,00:30:32 America/Chicago). Planned24active hours and20hour feature cutoff
remain. Historical cumulative active time is UNKNOWN; scheduling/usage interruptions
are not measured active work. User plans server/Nova setup Sunday/Monday. That plan
may fall after the deadline; it does not extend the contract or lower acceptance.

## W1–W7 evidence mapping

The scope qualification in each row matters. A source-only acceptance does not
establish real model success, and a software pass cannot satisfy a research gate.

| Requirement | Status against its accepted scope | Primary evidence / remaining acceptance |
| --- | --- | --- |
| W1: inspect source relationships | Met within authored protocol scope | `tests/test_cap_chain_adapter.py`, `tests/test_snapshot_chain_adapters.py`, `outputs/authored_snapshot_chains_v1/README.md`: inspect declared predecessors, cancellation, missing/ambiguous/conflicting versions. Structural relationships do not establish semantic correctness. |
| W2: bounded claim domain | Met within declared mapping scope | `outputs/wzdx_domain_real_v1/summary.json`, `tests/test_wzdx_domain.py`: vehicle impact preserved, missing event status deferred, two scheduled-date candidates; scope/accuracy/order checks. Applicability and semantic support remain unresolved where declared unknown. |
| W3: safe real development admission | Met for the saved bounded view/pair boundary | `outputs/wzdx_real_views_v1/summary.json`, `outputs/wzdx_pair_certificate_v1/actual_result.json`, `tests/test_view_admission.py`: two selected-feature views and one certified real development pair, six observations/two contents. Protected siblings remain excluded. Fresh delivery still requires its current bindings and authorization. |
| W4: two documented model stages | Partly met | `outputs/week_one_operational_o1/summary.json` proves authored operation only. `outputs/week_one_context_q2/summary.json` records real timeout/zero bytes/no separate verification; `outputs/ollama_cloud_c2_connectivity_v1/result.json` records HTTP401. Need an actual real two-stage workflow with retained raw outputs and valid terminal disposition. |
| W5: complete local result | Partly met | Source report, explicitly simulated domain history and actual Q2 failure UI are retained in `outputs/readable_change_report_v1/`, `outputs/wzdx_domain_history_ui_v1/`, `outputs/q2_failure_inspection_v1/`. Actual real annotation/verification and eligible guarded replay history are not demonstrated. |
| W6: bounded study | Unmet | Read-only ledger audit confirms14qualification/0study. Methods/input/runtime and isolated reference judgments are not frozen/completed. No study is authorized by this report. |
| W7: recover and reproduce | Partly met; new clean-source proof below | Recovery tests and saved terminal resumes exist; a clean code snapshot reproduces authored outputs using the existing dependency environment. Fresh installation, target Linux and final actual real workflow/handoff remain unverified. |

Saved recovery checks include `test_research_pipeline.py` cases for stale/duplicate
jobs, no duplicate application, atomic rejection and resume without repeated inference;
`test_domain_workflow.py` covers atomic admission, persisted annotation, interrupted
raw prefix and stale catalogs. They are deterministic software evidence. Saved actual
Q2/C2 terminal resumes preserve their failures and do not establish successful inference.

## New offline reproducibility evidence

Evidence: [clean-source verification](../../outputs/week_one_readiness_2026-10-24/clean_source_verification.json)
and [code-only snapshot](../../outputs/week_one_readiness_2026-10-24/code-only-b4b114d836e2.tar.gz).
Snapshot SHA256:
`af7e9b9def42352e7b4d1490cbc224e28dee8bfb482511c33666371c8813317e`
(280517bytes). It contains committed src, app.py, pyproject.toml and README only;
no .git, .venv, registry, capture, reference labels, model, credentials or outputs.

From a fresh temporary extraction and a separate empty working directory:

- All16authored family/profile combinations completed; imports were asserted to
  originate inside the extracted source, rather than the editable working tree.
- All4WZDx scorecards matched the saved authored results; the module CLI's JSON
  output was byte-identical to the saved preserve-all example.
- Network and SQLite connection seams were forbidden in the scorecard run; no model
  call, source/registry access or write, inference reservation or source scan occurred.
- No bytecode files were created in the extracted snapshot. The existing working
  tree and frozen protocols were not modified by reproduction.

This used macOS26.7.1/arm64, Python3.14.3, existing Pydantic2.13.5,
Streamlit1.64.0 and httpx0.28.1. Profile computation took0.389seconds; that is authored
software time, not model inference performance. Existing dependencies were reused.
The environment cannot currently import setuptools; a fresh regular wheel build/
installation was **not verified**. Local pip-cache inspection was inconclusive under
its permissions; no claim of an empty cache, package installation or download is made.
Source-checkout reproduction is narrower than full environment/installed-package or
another person's/target Linux reproduction. Do not promote W7 to fully met.

Exact driver, stdout/stderr, CLI result and evidence hashes are retained in
`outputs/week_one_readiness_2026-10-24/`. Prior full pytest/Ruff/Mypy/UI checks were
reused for unchanged code; no model protocol or completed capture was repeated.

## Interpretation corrections and accounting

**One eligible bounded real pair exists.** Its later exact index/group/receipt/
adjacency/policy certificate supersedes historical `NOT_ESTABLISHED` notes about
source eligibility. It grants neither current fresh admission, semantic correctness,
model/execution authority nor global quota credit. The missing release evidence is
actual real two-stage operation and the downstream study/integration.

**The study ceiling can fit a smaller permitted case range.** Fifteen maximum cases
at six calls each would require90calls, exceeding88. Twelve authored plus the one
certified real pair would need at most78calls, within88. This is feasibility arithmetic,
not case selection, protocol freeze or dispatch authority. No allocation change is
inherently necessary for that scenario. Actual runtime, methods, reference isolation,
inputs and finite dispatch still need their approved freeze/decision. Additional
qualification reservations may need a concrete amendment; unused stopped slots never
become authorization.

[Read-only budget audit](../../outputs/week_one_readiness_2026-10-24/budget_read_only.json)
queried aggregate metadata using SQLite `mode=ro&immutable=1`:14qualification,0study,
only row14 backend-completion flag unresolved. Database SHA before/after is identical.
Ceilings remain16qualification/88study/104total. Row14 is C2's retained HTTP401;
accounting needs explicit supported rejection/completion handling before new inference.
This report does not change the row, resolve it by assertion, restart C2 or reset budgets.

O1 includes a negative authored observation: identical content was proposed as REPLACE,
and separate verification said SUPPORTED, while the host rejected the proposal.
Operational completion and model agreement are not independent semantic accuracy.
Q2's6085token prompt plus512output fit8192, but its real annotation timed out with no
response bytes. C2'sHTTP401 is authentication evidence, not a speed/accuracy result.
These bounded findings cannot replace the unrun fixed research study.

## Remaining conditions in dependency order

1. User completes the chosen server/Nova setup and supplies actual environment,
   permitted resources/window, model availability/digest and safe endpoint evidence.
   For the ISU bundle, init/selftest/doctor and empty-server metadata/tunnel/shutdown
   are still required on target. No automatic SSH/install/model transfer is authorized.
2. Resolve C2 rejection-completion accounting through supported bound evidence; retain
   every old reservation/raw result. Pin a new finite compute/model/exposure protocol
   and obtain its explicit approval. Do not resume stopped Q2/C2/O1 experiments.
3. Demonstrate actual eligible real LLM annotation and separate LLM verification,
   retaining raw output before parsing, reasons/disagreements/deferrals and backend
   completion. Integrate the real domain worker/history while preserving existing
   nonapplication and external-permit boundaries.
4. After qualification, freeze method/input/runtime, deterministic eligible case
   selection and isolated reference stages. Select an in-cap study plan explicitly;
   retain every scheduled case, failure and undefined metric. Compare five methods.
5. Demonstrate eligible externally permitted guarded atomic replay and full end-to-end
   recovery/reproduction. Complete environment/target qualification and final handoff.
6. At the existing day-seven deadline, publish a complete or partial outcome at the
   first available window. Missing mandatory gates remain open. Continue authorized
   unfinished project work afterward without repeating study runs or resetting budgets.

## Prioritized findings

- **Major, high confidence:** actual real two-stage model/workflow evidence is absent;
  blocks W4/W5/full release. Resolution is retained valid real annotation/verification
  plus integrated guarded disposition, under a new approved qualified protocol.
- **Major, high confidence:** bounded study/reference/freeze results are absent;
  blocks W6/research delivery. Resolution is an approved frozen in-cap study with
  complete accounting and bounded conclusions, including failures.
- **Major acceptance gap, high confidence:** final end-to-end/target/fresh-install
  reproduction is unverified; clean-source success supports only its narrower scope.
  Resolve the concrete build/environment and target checks plus final workflow handoff.
- **Feasibility limitation, high confidence:** historical active time was not measured
  reliably. The24hour target cannot be certified from schedule duration; retain UNKNOWN
  and prospectively measured units. This does not alter any acceptance criterion.

No new scope, acceptance waiver, live collection, model download/inference, reserved
access, account action, deployment or permanent service is authorized by this assessment.
