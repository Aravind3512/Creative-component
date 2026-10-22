# Week-one PRD and five-hour delivery automation

Accepted October 18, 2026. Project: **Can Language Models Understand What an Update Actually Changes?**
Package remains SafeRev/saferev. This is an additive delivery contract; the
[original requirements](../PROJECT_REQUIREMENTS.md), [forward roadmap](FORWARD_REQUIREMENTS_AND_DELIVERY_PLAN_2026-10-16.md)
and frozen research evidence remain intact. Execution status is only in the
[worklog](../PROJECT_WORKLOG.md) and its [state summary](STATE.md).

## Latest accepted amendments — October 20, 2026

The user subsequently approved [O1 assessment-only operational qualification](WEEK_ONE_OPERATIONAL_QUALIFICATION_PROPOSAL_2026-10-20.md)
and [Q2 context qualification](WEEK_ONE_CONTEXT_QUALIFICATION_PROPOSAL_2026-10-20.md).
Q2 supersedes the older allocations below with cumulative ceilings of
**16 qualification / 88 study / 104 total**, retaining every prior reservation.
Historical headings and allocations below describe their own earlier amendments;
they do not override Q2. Actual consumed counters and terminal experiment status
remain exclusively in the canonical state/worklog.

O1's assessment-only criterion permits separate LLM verification of schema-valid,
host-rejected candidates. Completed rejected judgments count toward operational
qualification only; they establish neither semantic correctness nor permission to
execute. Host rejection remains nonexecutable regardless of verification agreement.
Q2 adopts this criterion under its own fixed cases, runtime, input checks, at-most-four
calls and stop-on-first-operational-failure rule. No amendment revives a stopped
protocol or grants study dispatch. Method/input/runtime freeze and a separate study
decision remain required; all other W1–W7 acceptance and original research gates,
fixed start/deadline and time constraints remain unchanged.

## Approved short-response amendment — October 19, 2026 (current allocation)

The user approved [the four-call schema experiment](WEEK_ONE_RESPONSE_CONTRACT_PROPOSAL_2026-10-19.md).
Its cumulative ceilings are **11 qualification / 93 study / 104 total**. It preserves
all seven previous reservations and repeats the same two packets with 80-character
explanations, context4096/output256/timeout180, stopping on the first failed case.
This supersedes the allocations below; all other acceptance conditions remain.
The immutable protocol and failures remain intact. Terminal execution status and
consumed counters belong in the canonical state/worklog; unused capacity is not
permission for another experiment.

## Approved timeout amendment — October 19, 2026

The user approved [the180second experiment](WEEK_ONE_TIMEOUT_DECISION_2026-10-19.md).
It supersedes prior caps with **10qualification/94study/104total**, retains all six
old reservations, and explicitly repeats the same two recovery packets under a
new180second timeout/365second job bound. Context4096/output256 remain. At most
four calls; stop on first failed case. This repeat is not independent case coverage.
Study remains12authored+up to3real (at most90calls). Reforecast study3→5active hours,
using2hours contingency; contingency3.5→1.5hours, total24unchanged. Both cases must
complete valid stages within limits; every other acceptance condition remains.

## Approved runtime amendment — October 18, 2026

The user's explicit approval of [the bounded recovery proposal](WEEK_ONE_RUNTIME_RECOVERY_PROPOSAL_2026-10-18.md)
supersedes the original numeric limits below. Retain those original requirements as
history: cumulative qualification **9**, study **95**, total **104**. All five prior
reservations remain counted. Two additional fixed cases permit at most four calls,
using separately pinned qwen3:4b context4096/generation256, timeout90 and no retries.
Both new cases must complete valid LLM annotation and separate LLM verification
within declared limits. Stop this recovery protocol if either case fails. Fresh
server-completion evidence must resolve the prior timeout before dispatch. Do not
run software checks concurrently with the recovery inference batch.

The study now contains 12 authored cases plus at most3 eligible real pairs (15cases,
at most90planned calls); >=1 real pair and every other W1–W7 acceptance gate remain.
No budget, timestamp, historical failure or original research target is reset.

## 1. Completion contract and feasibility

Deliver a usable local release plus a bounded research study within seven calendar
days of implementation starting, planning 24 active working hours. The user selected
this outcome and at least 24 hours of computer availability in random windows.
Original four-source benchmark requirements remain open until actually satisfied.
Primary research question: can the model identify supported changes while
preserving unaffected claims?

Use **LLM annotation** and **separate LLM verification** in new maintained
documentation. No human annotation dependency. Record both decisions, disagreement
and limitations. Verification is an additional model judgment, not independent
proof of correctness. Preserve historical evidence and frozen protocols unchanged.

Inspected planning baseline: Apple M1, 8 GiB RAM, approximately 60 GiB free disk.
Existing qwen3:4b configuration: context 8192, generation cap 768, timeout 90 seconds,
maximum input 20000 characters, zero retries. Verify actual installed digest/runtime
before calls. Existing Streamlit UI, persistent jobs, raw attempts, permits and
guarded replay are reused. Latest recorded 947 passing tests are historical evidence,
not a new test run. Authored comparison exists; real correspondence and model
runtime qualification remain unfinished.

Keep the existing five-hour heartbeat in this chat. Run now or resume starts work
when another availability window opens. Local scheduled work requires the computer
and app to be running; missed-run catch-up is not assumed.
[Official scheduling documentation](https://learn.chatgpt.com/docs/automations).
Calendar completion depends on actual execution time and early runtime/admission
gates. Failure produces partial delivery, never a manufactured completion claim.

Start/deadline, cumulative active time, attempt usage and next action are maintained
in the canonical worklog/state. Preserve these across wakes. The existing automation
ID is continue-saferev-goal-first-delivery; update it, never create a duplicate.

## 2. Requirements and acceptance

| ID | Deliverable and acceptance |
| --- | --- |
| W1 — Inspect source relationships | Reuse CAP/GTFS/WZDx policies. Authored protocol cases expose predecessors, ambiguity, conflicting versions and missing context. Structural links never establish semantics. |
| W2 — Bounded claim domain | Real work initially maps WZDx vehicle_impact, event_status, scheduled start and scheduled end. Preserve publisher/event identity, geometry, direction and date accuracy. Unmapped meaning, changed scope and uncertain correspondence defer. |
| W3 — Safe real development admission | Versioned admission delivers only eligible development features and necessary context from retained captures. Bind parent capture, selected feature, transformation code and derived hashes. Preserve existing denials; protected siblings never reach model/UI. |
| W4 — Two documented model stages | Annotation proposes scoped changes/preservation; separate verification checks original evidence and candidate. Save raw outputs before parsing, citations, reasons, limitations and terminal dispositions. Verification cannot silently repair annotation. |
| W5 — Inspect complete local result | Existing UI shows chain, prior/next claims, changed/preserved/deferred outcomes, both stages, failures and replay history. Apply only through an external permit into an isolated LOCAL_RESEARCH catalog. |
| W6 — Bounded study | Freeze 12 authored cases and up to 4 eligible real development pairs. Compare five existing methods with limitations and explicit denominators. Preserve all scheduled cases, disagreements, exclusions and failed attempts. |
| W7 — Recovery and reproduction | Demonstrate interruption/restart, duplicate delivery, stale-state rejection and no duplicate application. Provide checked commands, manifests, report and remotely verified GitHub checkpoint. |

Three authored cases per family: (1) localized supported change with an unaffected
claim, (2) representation/provenance change without a semantic change,
(3) missing-context/cancellation/disappearance requiring restraint. Fixtures never
satisfy real quotas. Select real pairs deterministically before inspecting method
performance. Zero eligible real pairs leaves W3 incomplete.

Versioned domain-bound real admission/packet metadata must retain public imports,
commands and historical packet behavior. Inventory completeness is within the
declared domain, never every fact in the source. Reuse the store, worker and UI;
do not create another service or tracker. No cosmetic moves or frontend redesign.

## 3. Ordered work and active-hour estimates

Budgets include focused verification and are estimates, not measured promises.

| Order | Hours | Observable outcome |
| --- | ---: | --- |
| A — PRD, critique, prompt and baseline recovery | 1 | Accepted contract and existing automation updated |
| B — Runtime qualification | 1.5 | Measured go/no-go for local workload |
| C — Source-policy chain adapters | 3 | Authored protocol inputs reach existing inspector |
| D — WZDx safe view and scoped mapping | 5 | Eligible real pair admitted, or exact blocker preserved |
| E — Two-stage workflow and UI integration | 3.5 | Inspectable annotation/verification/guarded disposition |
| F — Bounded study | 3 | Fixed-case results, exclusions, disagreement and resource accounting |
| G — Recovery, reproduction and handoff | 3.5 | Verified candidate and report |
| Contingency | 3.5 | Concrete defects and overruns |
| **Total** | **24** | |

Reforecast after the first 2 active hours and each increment. At 20 active hours stop
new features; prioritize verification and blocking fixes. An overrun consumes
contingency explicitly; no acceptance condition disappears. New live campaigns,
additional real-source semantic adapters, hosting and frontend redesign are outside
the week-one critical path.

## 4. Draft critique and incorporated revisions

| Evidenced weakness in the initial proposal | Accepted revision |
| --- | --- |
| A second model pass could be presented as independent correctness | Retain annotation and verification decisions/disagreement/limits; no correctness claim from agreement alone. |
| Comparable-claim extraction was open-ended | Four named WZDx predicates; explicit identity/scope/time rules; unsupported correspondence defers. |
| All original quotas depended on unproven evidence availability | Separate week-one release from full research closure; retained development evidence only on critical path; quotas remain open. |
| Five-hour recurrence was treated as available work time | Active-hour budget, Run now, resumable increments and honest deadline assessment. |
| Repeated critique/retries/experiments could consume the week | Fixed cases/configurations, cumulative attempt caps, retained failures and no repeated unchanged blockers. |

Evidence basis: original requirements DATA-03/ANN-01/MODEL-01/EVAL-03;
frozen evaluation protocol sections 4–8; current source-chain design; retained
compact review timeouts; five-observation WZDx coverage 4 eligible pairs/0 sequences.
These do not prove the entire project impossible. The model result is not known in
advance. See the original dated artifacts rather than interpreting historical
counts as current-index counts.

Each increment follows draft → up to five evidenced weaknesses → revise → verify.
Do not fabricate five findings. At most two critique/revision passes precede a
concrete fix, recorded blocker or next authorized unit. This is self-review, not
independent external research validation.

## 5. Compute and token bounds

One local request at a time. Preserve the installed model and initial settings.
Necessary changes require a separately pinned development configuration and reason.
Do not silently truncate evidence. Qualification: four new bounded cases, two calls
each, maximum 8 attempts. At least 2 cases must produce valid annotation and verification
within declared job limits before expanding the study. A valid disagreement counts
as completed judgment; malformed output or timeout does not.

Study: up to 16 cases with up to 6 calls each (2 reference annotation/verification,
up to 2 direct-method calls, up to 2 structured-method calls). Deterministic methods
require no model calls. Total cap 104 dispatched attempts, including failed and
interrupted calls; reserve/persist before dispatch and recover across wakes.
No automatic retries, resampling, hidden substitution or budget reset.

At 768 generated tokens/call, configured generation ceiling 79,872 tokens. Actual prompt
and generation counts are recorded when observable; this is not total token usage.
At 90 seconds/call, nominal cumulative client waiting is at most 2.6 hours, not a
server-compute guarantee. A timed-out server request may continue: establish its
completion before further dispatch, otherwise block inference and continue
independent software work. No hosted charges or automatic model downloads.

Codex development-token totals are separate and cannot be promised from available
measurements. Read current summaries and targeted evidence; avoid full-history
reloads. Never invent usage figures or poll account usage/percentage stops.

## 6. Verification, recovery and persistence

For completed code increments run focused checks, full pytest without cache,
Ruff no-cache, strict Mypy and maintained diff checks. UI changes also need
applicable Streamlit smoke coverage. Reuse passing evidence for unchanged code;
do not rerun code tests for prose-only saves.

Scenarios: changed fact/unaffected preservation; wording/provenance-only changes;
scope narrowing, missing ancestry and conflicting identity; cancellation/absence
without reopening; wrong citations/malformed output/unsupported verification;
interrupted inference with raw retention and no resampling; resume without repeating
completed calls; stale permits/duplicate jobs/atomic rejection; safe-view tampering
and protected-sibling delivery. Deterministic gateway recovery tests are software
evidence, separate from actual model performance.

Use 30–60 minute units within longer available sessions. Checkpoint at meaningful units
and before substantial model/registry/migration operations. Continue while execution
is available; do not stop after one unit by default. On recovery inspect Git, jobs
and artifacts; preserve unfinished edits and partial attempts. Account for observed
active time honestly; unknown interrupted time stays unknown rather than zero.

Use the canonical worklog/state for execution progress, decisions, limits and exact
next action. Evidence manifests/attempt counters are run evidence, not a competing
project tracker. Save all durable evidence in the repository. Follow the existing
GitHub sync policy: check/fetch remote, preserve concurrent history, never force-push,
verify remote SHA/tree. Snapshot exact registry bytes after writes and before
checkpoints; retain archives/sidecars, never stage oversized events.jsonl.

## 7. Completion and unchanged boundaries

Report software, model operation, study and original research gates separately.
Week-one completion requires W1–W7 evidence, at least 1 admitted real development pair,
at least 1 actual two-stage model workflow with valid disposition, every scheduled
case accounted for, no critical admission/preservation/replay defect, required
checks and remotely verified GitHub checkpoint. Negative semantic results are
acceptable. Missing real admission or an unusable runtime means partial delivery.

At the day-seven deadline publish complete/partial status at the first available
execution window. Continue distinct already-authorized unfinished project work;
never rerun this study or reset its budgets automatically. Delete continuation
only at independently verified overall project closure and reproducible handoff.

No deployment, GitLab, credentials/accounts changes, permanent services, submitted
Week 6 edits, hosted charges or automatic model installation. Reserved data remains
sealed until existing method/input/runtime and reference prerequisites pass.
Model output never grants execution. Live collection needs separately approved
finite hashed campaigns; V8/V9 drafts are not dispatch authority.

## 8. Continuation prompt

The exact saved prompt is [STEP2_WORK_PROMPT.md](../STEP2_WORK_PROMPT.md). This PRD
defines acceptance; the existing worklog alone tracks progress. Preserve the
five-hour cadence/current-chat destination and notification preferences.
