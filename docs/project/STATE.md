# Cloud migration handoff

Read this record, then docs/PROJECT_REQUIREMENTS.md, docs/PROJECT_WORKLOG.md,
docs/project/ARCHITECTURE.md and docs/project/DECISIONS.md. Step 1 is complete.
The current user instruction authorizes migration and validation only, not Steps 2–4.
Do not restart the pilot, recreate the deleted automation, choose a runtime provider
or execute real-source claim changes. The local historical narrative below preserves
past evidence; references to local skills, AGENTS.md and chat sessions are historical
and are not required cloud setup dependencies.

This repository now includes research modules/tests, source evidence and labels.
Run the restoration command in README before research checks. The database backup
is supplied separately and must never be committed. Personal-path frozen artifacts
are sanitized derivatives: original hashes identify withheld local originals, not
these copies. Consult docs/MIGRATION_MANIFEST.json for provenance and limitations.
Historical local PASS does not itself establish a cloud PASS.


## Latest research migration — October 13, 2026

The expanded private GitHub repository now contains 190 reviewed files: portable documents/Word, complete research modules/tests, annotations/model responses, verification artifacts and a lossless bundle of 171 captures. Separate document, code/test and evidence commits culminated at `90fab03bf99b6d52493483d4bf872df6ec42818c`; a subsequent document checkpoint records the transfer. Remote hashes/sizes and private visibility verified. No existing repository path removed. Sanitized derivatives and withheld original hashes are recorded in docs/MIGRATION_MANIFEST.json.

Fresh isolated install and dependency check passed. The first fresh suite had one 15-second UI timeout (277 passed); focused UI rerun passed four tests, and full rerun passed 278 in 5.84s. Ruff/Mypy (28 files), original frozen preflight, idempotent source restoration and actual Streamlit health HTTP 200 passed. All original research evidence remains local; only this state/worklog checkpoint and additive migration receipts changed.

The database is outside Git: outputs/cloud_migration_v1/private/cloud_history_backup.db preserves 16 saved analyses and one demo, with 12 personal path references sanitized and fingerprints unchanged. Prepared locally, not yet privately transferred/restored. No connected cloud-control tool is available. Next: refresh the existing cloud setup from current main, read requirements/current state, follow README installation/restoration/check commands, privately attach/restore the database without overwriting existing history, and verify cloud outcomes before environment publication. Step 1 remains closed; no later stage/provider/deployment authorized.

# Historical local state and next-session handoff

**Can Language Models Understand What an Update Actually Changes?**

Checkpoint: **October 13, 2026 (America/Chicago)**. Package/internal prototype:
`saferev` / SafeRev. This is the authoritative compact handoff snapshot. The
[worklog](../PROJECT_WORKLOG.md) is the single live subtask tracker and historical
evidence record; the [requirements](../PROJECT_REQUIREMENTS.md) define acceptance.
Update this summary when the current state changes, without duplicating those documents.

Global context maintenance uses `$project-context-continuity`; fresh-chat recovery
uses `$project-handoff-resume`. Both are installed under `~/.codex/skills/` and routed
by `~/.codex/AGENTS.md`. Milestones update the existing shared state with changed
files, results, outstanding work and the next action. Context checks at 60–70% and
80–85% apply only when actual usage is available; otherwise use milestone/pause and
before-new-phase checkpoints. Near exhaustion, save verified state before new work.
Recovery verifies documentation against code/Git, summarizes understanding in at most
300 words and plans the next authorized task. It preserves uncommitted work and prior
decisions. New projects default to root-level context files; no duplicate records were
created here. This is an agent workflow, not a background job or a new schedule.
Sub-steps 1.1–1.8 are verified for their respective gates; Step 1 is complete. October 12 added a
separate scoped contract and read-only diagnostics, without changing legacy/frozen
modules. Four-source policies are defined in outputs/source_policies_v1/. Evaluation definitions are frozen in outputs/evaluation_protocol_v1/. Final requirements Word export is docs/PROJECT_REQUIREMENTS.docx. No next project stage is authorized; real execution remains unauthorized.

## Latest authorized transfer — October 12, 2026

The user subsequently authorized a runtime-only code copy to the existing private
[Aravind3512/Creative-component](https://github.com/Aravind3512/Creative-component)
repository. Completed on main, commit `47435bd22b0f0d570350b6f530951a767e375cb9`:
14 unchanged runtime Python files plus minimal packaging, sanitized README and ignore
rules. No agent/context/env files, tests, datasets, database, labels, reports, local
history or standalone audits uploaded. All original local files remain; only additive
STATE/worklog checkpoints changed. Local receipts: outputs/runtime_github_transfer_v1/.

Offline wheel build/isolated package install, all 13 package imports and Streamlit
startup passed without excluded local artifacts. Remote file inventory/blob hashes,
main commit and private visibility verified. No inference/deployment/new runtime or
Step 2–4 work occurred; cloud execution still needs an accessible Ollama service.
The transfer plan's explicit GitHub upload authorization supersedes the earlier
commit deferral for this new repository only. Original local Git/remotes/history
remain unchanged. Next: await a new user instruction; no development automation runs.

## Objective, deliverables and authority

Study which atomic claims an update supports adding, changing, retracting, confirming,
preserving or deferring, with geography, time and provenance explicit. The intended
final product is a local four-source research application, continuous capture/revision
worker, reproducible silver benchmark and evaluation, inspectable revision ledger,
setup instructions, report, diagrams and demonstration. It is not an official warning
service. Those final capabilities are not all implemented.

The original kickoff PDFs informed the requirements. Current user decisions require
NWS, FEMA IPAWS, GTFS-Realtime transit and WZDx road work; final reference labels are
agent-produced silver. The original client request for human gold differs from this
choice; client acceptance of that change remains unestablished. Future per-source
targets are 50 real revision pairs, 10 development groups, 10 reserved evaluation
groups and three sequences of at least three versions. These targets remain unmet.
Runtime-provider selection is deferred to Step 4; no fixed completion date or minimum
performance score has been agreed. Full details and nonfunctional requirements remain
in the maintained requirements source rather than being copied here.

**Only Step 1 is authorized.** Its eight subtasks must be verified sequentially, one
numbered subtask per scheduled run. The five-hour development automation is separate
from future feed monitoring. Steps 2–4, full collection, continuous monitoring and
real-data execution remain future work. After 1.2 closeout and a preserved dispatch
blocker, the user resumed; a separately reviewed v2 delivery enabled the bounded
1.3 attempt. October 12 completed separate 1.4 silver review; claim-contract
implementation was subsequently completed in 1.5 as an additive definition only.
October 12 subsequently completed 1.6 source policy definition; 1.7 evaluation definition was subsequently frozen; 1.8 independently closed Step 1 with the final Word export; no later project stage started.

## Implemented versus unfinished

| State | Capability and evidence |
| --- | --- |
| Implemented and tested offline | Manual bounded four-source capture/normalization, immutable raw storage, single-alert workspace, saved SQLite analysis history and error handling. Existing tests cover source/model failures and Streamlit behavior. Live feeds and Ollama availability were not checked at this checkpoint. |
| Implemented and tested on controlled inputs | Explicit reference inspection, annotation drafts, six-case replay, preserve-all scorecard; deterministic executor operations and fixture-only expected-state adapter. These do not validate real-data semantic changes. |
| Implemented and reproducible on saved data | CAP cancellation parsing, corpus/context/group diagnostics, saved-envelope recovery audit, exploratory whole-group split, original v1/v2 silver runs and decision replay, five-target source-only packet and structural proposal checker. |
| Verified procedure gate | Sub-step 1.2 protocol, prompt, schema, read-only preflight and 22 regression cases; independent final review PASS October 11 with 43 focused tests and full software/preservation checks. The later v2 attempt is preserved separately. |
| Verified project gate | Sub-step 1.1 requirements, tracker, reusable prompt and stored automation alignment, as documented October 9. |
| Raw/structural pilot established | One v2 Astra medium response: five APPLY proposals structurally valid, no edits executed; semantics NOT_EVALUATED and isolation unverified. |
| Separate silver review established | All five local headline end-time changes supported by one GPT-6.1 medium review; scope/time/context checked, 80 citations bound, three authored failure patterns retained. No gold/independent accuracy or execution approval. |
| Additive contract defined/validated | ScopedClaim/ClaimAssessment, explicit dimensions and missing-reference keys, guarded operations/lifecycle and read-only catalog/compatibility diagnostics; 71 new tests, independent review and full checks. No runtime migration/extraction/execution. |
| Planned, not implemented | Frozen 1.7 definitions have no runnable final study. Later reserved corpus, persistent worker/jobs, real revision integration and final evaluation. |

The legacy `Claim` remains unscoped; the separate `ScopedClaim` defines geography,
sub-entity scope, validity periods, source identities, citations and context gaps.
No lossless projection or runtime migration is provided. Low-level ADD
exists, but real-source initial claim extraction and semantic mapping are not implemented.
The fixture adapter only executes one supplied REPLACE, explicit DEFER or lifecycle-only
NOT_ASSESSED. It is disconnected from real CAP execution.

## Research evidence and limits

- Saved corpus: **113 parseable CAP XML records**, locally classified as 48 NWS and
  65 IPAWS; ten are header-only cancellations. There are **15 candidate edges**
  (eight Update, seven Cancel), six conservative review groups, 37 reference issues,
  seven incomplete-ancestry pairs and **no resolved three-message path**.
- Saved-envelope checks found reference mentions for seven missing predecessors but
  no matching primary record. October 5 official queries returned seven NWS 404s and
  seven empty FEMA lists; no exact predecessor XML was recovered. This is not proof
  that the messages never existed. The query results are historical, not rechecked now.
- The split has development 3 groups / 9 pairs and exploratory `test` 3 groups / 6
  pairs. All 15 were inspected before splitting. The latter subset is IPAWS-only,
  with one Update, five Cancels and no incomplete-context case; it is not untouched.
- Original Astra medium runs: v1 agrees on 8/15 categories and retains seven Cancel
  disagreements. V2 separates lifecycle, current claim decision and historical retention;
  the targeted Update runs each have six APPLY and two DEFER, and lifecycle-only Cancel
  runs leave current claims NOT_ASSESSED. Original disagreements remain unresolved.
- Controlled preserve-all baseline: 1/6 decision agreement, 2/6 expected fixture states,
  9/9 unaffected claims retained. Unsupported-mutation rate is undefined because there
  are no mutations. Saved silver decision replay is category comparison, not new prediction.
- Quotes prove source presence only. A whole headline can pass the existing structural
  checker as a time value; a wrong-location quotation can pass fixture validation.
  Neither software tests nor model agreement establishes semantic correctness or accuracy.

See [architecture](ARCHITECTURE.md) for artifact locations and contracts and
[decisions](DECISIONS.md) for reasons and rejected approaches.

## Exact stopping point: Step 1 complete; later stages unauthorized

The live tracker records **1.1–1.8 verified**. Closure evidence is in outputs/step1_closure_v1/; final Word export is docs/PROJECT_REQUIREMENTS.docx. DATA-01–03/ANN-01/EVAL-01–03 definitions are frozen in outputs/evaluation_protocol_v1/; targets, reservation, references, runtime methods and measured study remain incomplete. SOURCE-01/02 definition evidence is in outputs/source_policies_v1/; implementation remains pending. CLAIM-01–03 are
established for definition/validation, with runtime integration pending. New paths:
`src/saferev/claim_contract.py`, `tests/test_claim_contract.py`,
`outputs/claim_contract_v1/` schemas/examples/compatibility/review/check receipts.
Read-only diagnostics revalidate nested models and retain explicit unknown/missing
context and conservative catalog/peer dispositions. V1/v2 freezes and legacy source
modules remain unchanged; no real extraction or executor integration. PILOT-03 is established
for separate silver review. Its raw artifact, bindings, acceptance/counterexample and
preservation records are in `outputs/proposal_semantic_review_v1/`. All five targets
receive SUPPORTED_LOCAL_CHANGE for the narrow predicate, and all remain
REAL_EXECUTION_NOT_AUTHORIZED. Three authored failure patterns remain separate from
real proposals; the original proposer/structural records are unchanged. PILOT-02 is established
for raw/structural/preservation accounting. The original v1 freeze and earlier blocked
checkpoint/proposed revision remain preserved; the user's resume was followed by a
separately reviewed file-delivery v2.

Artifacts: `outputs/proposal_pilot_delivery_v2/{protocol.json,bootstrap.txt,task.txt,
README.md,review.json,attempt_01/}`. Prior uninvoked bootstrap/manifest candidates are
retained. `attempt_01` contains invocation, exact returned raw text, duplicate-key
parse report, structural report, all-five outcomes, tool observations and preservation
snapshot. Raw: **6,811 bytes**, SHA-256
`485697b2b8d430c353bc4d127ce5abbbb5309279b029ef2bd5928d1b20abf63c`.
One attempt, zero retries; targets **1, 5, 9, 10, 14** all return APPLY and pass
structure. The preserved structural report retains **NOT_EVALUATED**; the separate October 12
semantic review is additive and does not rewrite it. No claim state changes ran.

V2 task is byte-identical to v1: **86,959 bytes**, SHA-256
`7f22f8838cdb8a07c0aad7f6a8562e5e5e24405ed6bd8b3813285d6e78503b52`.
V1 protocol SHA-256 stays
`183b365582d462fc45015b9cd7762de3b542fa13a5d796b9b242fdd320aadd15`.
V2 bootstrap SHA-256:
`b065a20063c1d0f25cb0d5f939f1f5fdccf61484ca89ca4b7586d50f71d4e003`;
v2 protocol SHA-256:
`f2d0d13cb74b6135b13e14a7085daa6b1539cad12645b5e5e49ef7623fe24fa4`.
Do not regenerate either freeze to hide drift.

The proposer requested/locally reported `gpt-6-astra` medium, fresh context,
agent `01a12de1-2340-7a02-9c30-3f10920d8fe1`. V2 permits one designated Node read,
byte/string hash checks and eight memory-only slices. Nine exec wrappers are visible;
local argument payloads are encrypted, so actual dispatch/single-file isolation is
**UNVERIFIED**. No clean/enforced-isolation claim. Temperature/top-p/seed/snapshot/
output limit remain uncontrolled. One transient retry is permitted by policy, but
none was used; invalid/refused/semantic/delivery deviations cannot justify resampling.

A fresh GPT-6.1 medium reviewer passed the revised delivery and independently
reproduced raw parsing, the saved checker report and preservation checks. This does
not establish semantic correctness, source authenticity, complete ancestry or
independent accuracy. The separate 1.4 review retains those limits; 1.5 must not reinterpret silver support
as execution authorization. The new 1.5 contract retains that boundary.

## Verification at this checkpoint

Latest October 12 1.8 closure: independent gate audit PASS with 195 checks and
Word fidelity PASS with 190 checks. Current full suite **271 passed in 6.97 s**,
Ruff passed, strict Mypy passed 27 source files, diff and read-only CLI smoke checks
passed. Original pilot task and exact five-target structural report reproduce; no
new model response or execution. Final ten-page Word export matches all maintained
requirements prose/tables, 27 IDs and source links; every final page inspected.
Inherited title border was removed before final rendering. Temporary renders/drafts
stay outside final deliverables. Preservation confirms 339/344 preexisting files
unchanged, only five canonical edits; source/tests/data/database and submitted W6
report remain intact. Final checkpoint review passed 18 checks; app automation_update mode=delete confirmed
continue-saferev-project-work deleted on October 12. Its actual result is preserved
in automation_deletion.json. Stop: no Steps 2–4 or provider choice authorized.


Latest October 12 1.7 (documents only): independent GPT-6.1 medium definition
review PASS after exact split encoding, closed-inventory extra-ADD and group-mean/
quantile fixes. 24 authored checks passed across eleven worked examples and encoding safeguards; raw review/check results and
initial findings preserved. Freeze binds protocol/source-policy/claim-schema bytes.
Original pilot preflight and diff checks pass; preservation confirms 330/335 prior
files unchanged with five canonical edits only, including submitted W6 report intact.
No full tests/lint/type/smoke repeated for document-only changes; 271-test evidence
remains historical 1.5. No capture, fresh reference/prediction, execution, provider
selection, reservation or Word export happened.


Latest October 12 1.6 checks (documents only): independent GPT-6.1 medium review
PASS after GTFS new-period precedence/containment and WZDx version-branch fixes.
Eight raw example hashes bind real fields; original pilot preflight and diff check
pass. 322 preexisting files protected, with only five canonical context edits;
preservation receipt records 317 unchanged plus submitted W6 report hash verification.
No code/config/UI changes, so full tests/lint/type/smoke were not repeated; 271 tests
remain historical 1.5 evidence. No new capture, proposal, execution or Word export.
The historical W6 source manifest is not a current baseline: 7/12 entries match;
five previously modified working files differ, while the submitted report hash matches.
Official OpenFEMA landing-page retrieval failed; alternate official archive/sample
documentation was inspected, without asserting archive completeness or an SLA.


Latest October 12 1.5 checks:

- Independent review PASS after boundary regression fixes: 71 new contract tests;
  46 unchanged legacy state/adapter checks. Source/test review hashes retained.
- Staged combined 271 tests passed in 6.57 s; installed **271 passed in 12.13 s**,
  including existing Streamlit AppTest. Repository Ruff passed; strict Mypy passed
  **27 source files**; diff check passed.
- Schemas/examples/compatibility match models; frozen pilot preflight still valid.
- 315 existing files protected before implementation. Final receipt confirms
  **310 of 315** unchanged, only five context/status edits and all **263** cleanup
  hashes matched; new source/test/output files are additive. Original
  data, database, annotations, source modules, tests and saved outputs are unchanged.
- No UI change required a browser walkthrough; no network/model/source query,
  dependency installation, runtime choice, real execution or migration occurred.


Latest October 12 1.4 checks:

- Separate fresh-context GPT-6.1 medium silver review: all five narrow local changes
  supported; every item explicitly REAL_EXECUTION_NOT_AUTHORIZED.
- All 80 evidence citations bound to original source fields, unchanged question and
  values retained; three authored semantic failure patterns covered.
- Focused no-cache tests: **45 passed in 0.88 s**; v1 preflight passed.
- Raw review **46,926 bytes**, SHA-256
  `2f55187e2c87910c796c16fb75272c6dc31e7e4737e1a66bb17838636685900c`.
- 306 protected files unchanged before installation; final receipt confirms
  **302 of 306** unchanged, exactly four context/status edits and all **263** cleanup
  hashes matched. Original data/outputs/source/tests/database unchanged. Narrow write
  permission was granted, raw review bytes preserved, and closeout coverage review PASS.
- No application code/UI change; full suite/Ruff/Mypy/browser checks not repeated.
  Prior exposure, unverified proposer isolation and missing older ancestry persist.


Latest October 11 resumed 1.3 checks:

- Focused no-cache tests: coordinator **43 passed in 4.23 s**; reviewer **43 passed
  in 2.83 s**. Independent delivery and structural/preservation reviews PASS.
- V1 preflight/task identity unchanged. All five parse/schema/structural outcomes
  reproduce. Semantic status NOT_EVALUATED; execution disabled.
- Before final context edits, **289 of 290** snapshot files unchanged (worklog only).
  Final receipt confirms **285 of 290** unchanged, five context/status documents
  edited, and all **263** cleanup hashes matched; original data,
  code, database, annotations, outputs and v1 are unchanged.
- Nine delivery wrappers visible; encrypted arguments leave isolation unverified.
  No source query, application code/UI change, dependency install or real edits.
- Full suite/Ruff/Mypy were not repeated for artifact/document-only work; the earlier
  200-test result is historical. Diff checks pass.

The earlier pre-invocation 1.3 blocker checkpoint is retained in the worklog and v1
folder, superseded by the user-resumed v2 delivery, not erased or counted as an attempt.

Earlier October 11 Sub-step 1.2 closeout checks:

- Full no-cache suite: **200 passed in 6.75 s**, including existing Streamlit AppTest.
- Independent no-cache focused suite: **43 passed in 4.66 s**; final review PASS.
- Ruff passed; strict Mypy passed **26 source files**; diff checks passed.
- Pilot preflight reproduces the frozen task, packet/schema/code/runtime identities
  and exact five targets with execution/model calls false. No attempt files exist.
- All **288** task-snapshot files were unchanged before closeout documentation edits;
  all **263** cleanup-manifest protected hashes matched. Final comparison confirmed
  **283 of 288** unchanged, with only the five closeout documentation files changed.
  Final independent documentation review PASS; the two known historical missing
  presentation links remain, with no new missing links.

These are offline checks, not semantic accuracy or live-service measurements. No
code/UI change required a browser walkthrough. No model/source call or claim edit ran.

Retained historical coordinator checks on October 10:

- Full suite: **200 passed in 8.80 s**, including Streamlit AppTest smoke coverage.
- Repository Ruff passed; strict Mypy passed **26 source files**; `git diff --check`
  passed. The tests and analysis do not exercise live endpoints or inference.
- Read-only pilot CLI passed and task identity reproduces. No attempt directory or
  proposal response exists. Earlier preserved software baseline was 178 tests; it is
  historical, not the current total.
- Before handoff edits, all **270 files** protected by the prior task snapshot were
  unchanged. Handoff preservation checks cover existing application/source/test/config,
  data, database and output files; navigation documentation is the only intended edit.
  Exact final preservation and document checks are recorded in the worklog checkpoint.

The October 10 checkpoint changed documentation only and performed no inference,
live query, dependency installation, schema migration or claim edit. Its software
checks did not close the procedure gate; October 11 independent review closes 1.2,
without establishing semantic correctness or completing Step 1.

## Git and local environment

Branch: **`main`**. Only one commit is visible in the current local log:
`5b5db3b` — `feat: implement SafeRev Demo-1`. Most later work is uncommitted.

Twelve tracked files already had modifications: `.gitignore`, `README.md`, `app.py`,
`pyproject.toml`, `src/saferev/{__init__,cap,ollama_client,schemas,state,storage}.py`,
and `tests/{test_cap,test_state}.py`. Research modules/tests, `AGENTS.md`, docs and
outputs are untracked. Before handoff, tracked diff stats were 997 insertions and 409
deletions; these historical counts do not include untracked work or later document edits.
Use `git status --short` for the live inventory; do not discard or reset these changes.

`.venv/`, raw captures and the database are ignored. Git alone therefore does not
preserve all research evidence. `CODE_REVIEW/` is an ignored symlink view, not a second
checkout/export. Keep environment, Git metadata and original files at their paths.
No commit, push, deployment or GitLab action was made or authorized at this checkpoint.

## Next Session Handoff

1. **Objective:** complete Step 1's bounded experiment, contracts and protocols toward
   the four-source research system; use the requirements for the full future roadmap.
2. **Status:** 1.1–1.8 verified; Step 1 complete.
   Existing application works in offline checks; live availability is unmeasured now.
3. **Stopped at:** independent Step 1 closure and final ten-page Word requirements
   export complete. No further project implementation is authorized.
4. **Constraints:** preserve all uncommitted work, raw/label/history artifacts and W6
   report; agent silver only; no complete-chain/accuracy claims. One numbered task per
   scheduled run; no Step 2, provider selection, continuous monitoring or real execution.
5. **Next action:** stop. Completed automation deleted by the app tool on October 12
   after final review. Later work needs a new user instruction.
6. **Completion evidence:** outputs/step1_closure_v1/ and
   docs/PROJECT_REQUIREMENTS.docx. All gate/software/fidelity/layout/preservation
   checks recorded; preserve bounded silver/isolation/context/runtime limits.
7. **Resume commands:** run from the repository root; see the commands below and
   architecture. Use existing artifacts and in-memory builders, not writing audit CLIs.
8. **Open issues:** incomplete ancestry, unresolved original Cancel claim judgments,
   incomplete scope model, semantic validation gap, biased exposed split, unmet future
   coverage, client silver acceptance, final runtime and future agent availability.
9. **Required reading:** `AGENTS.md`, requirements, worklog, reusable work prompt,
   this state, architecture/decisions, and `outputs/proposal_pilot_v1/README.md`.
   Do not pass this label-bearing handoff or other history to the fresh proposer.

```sh
cd .
git status --short
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m saferev.pilot_protocol
PYTHONDONTWRITEBYTECODE=1 .venv/bin/pytest -q -p no:cacheprovider tests/test_pilot_protocol.py tests/test_development_packet.py tests/test_proposal_dry_run.py
PYTHONDONTWRITEBYTECODE=1 .venv/bin/pytest -q -p no:cacheprovider
.venv/bin/ruff check --no-cache .
.venv/bin/mypy --cache-dir=/dev/null
git diff --check
```

The final requirements Word export is now maintained at docs/PROJECT_REQUIREMENTS.docx.
One Markdown source and one final Word export are preserved; temporary renders/drafts
remain outside deliverables. The completed automation was deleted by the app tool after final closure review on
October 12; the saved scheduled prompt remains historical procedure only. On October 11,
the user requested scheduling in this chat. The app updated the existing heartbeat
`continue-saferev-project-work` from PAUSED to ACTIVE and attached it to chat
`01a1295d-1034-7602-933c-69317149aecf`, retaining its five-hour cadence and exact
canonical prompt. Stored configuration was read back to verify those fields and
prompt parity. No subtask was executed or advanced during scheduling.

The user subsequently specified adaptive model guidance for scheduled work:
GPT-6.1 medium by default, high or extra-high only when a particular task/subtask/
subagent warrants it; avoid blanket high/extra-high/ultra use. Astra stays at medium.
This is stored in the heartbeat prompt and canonical work prompt, not a verified
scheduler-level model override. The frozen Astra medium proposer is unchanged.
