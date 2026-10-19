# Current state and next-session handoff

Project: **Can Language Models Understand What an Update Actually Changes?**
Package: `saferev` / SafeRev. Updated October 17, 2026 (America/Chicago).
Existing checkout/main: `/Users/aravindadari/Documents/Codex/2026-09-20/i-a`.
Verified checkout HEAD at October 16 startup: `b8d967588a24315092cc685a40201286a0d8f2e0`.
The worklog is the single live tracker; this file is the compact recovery summary.

## Week-one implementation — October 18 (current)

Series in the existing main checkout. Accepted contract:
WEEK_ONE_PRD_2026-10-18.md; exact continuation: ../STEP2_WORK_PROMPT.md.
Fixed start **2026-10-18T05:30:32Z**; deadline **2026-10-25T05:30:32Z**
(October 25, 00:30:32 America/Chicago). Do not reset on recovery.
The existing ACTIVE five-hour heartbeat and current-chat destination are verified;
saved prompt exactly matches automation. Receipt: outputs/week_one_setup_v1/.

Verified prior checkpoint25d751e84047690b3c2947c03dd7a3b04f191a83 (remote SHA/tree
matched). Current October19 increment completes authored CAP/GTFS/WZDx API adapters;
protocol UI integration is now verified; real admission remains unfinished. Six GTFS/WZDx saved
input/report pairs round-trip. Snapshot/CAP focused24passed/0.26s and full981/29.98s.

User explicitly approved the bounded recovery proposal:9qualification/95study/104
total; two NEW fixed cases, four calls maximum, context4096/output256. Both must
complete valid LLM annotation and separate LLM verification within job limits; stop
on either failure. Study12authored+up to3real. All W1–W7 gates remain unchanged.
PRD additive amendment, saved prompt and existing five-hour automation match exactly;
receipt in outputs/week_one_runtime_recovery_v1/. No new automation or budget reset.

New append-only budget amendment and compact-lowmem-v3 implementation are tested:
15focused runtime tests/1.73s, full986/35.47s, Ruff and strict Mypy85files pass.
Old interfaces retain >=8192 context; original executed pin files archived byte-for-
byte before changes. Old frozen packets, manifests and failures remain intact.

Model baseline remains FAILED qualification: original cases1,2,4 annotation timeout,
case3 valid annotation/verification disagreement (REJECTED). Five reservations, zero
study attempts, all original catalogs unchanged. Source-index0 rejection was an
observable representation error, not general semantic accuracy. Fresh process proof
2026-10-19T14:15:07Z establishes no Ollama server/runner, no11434listener or prior
log holder. Case4 remains marked unresolved until an explicit receipt is appended;
its failure/count must remain unchanged. No recovery calls yet.

Time: total active work remains UNKNOWN across availability gaps; do not infer it
from wall time. Known earlier gateway durations414.286seconds and complete-response
usage4318input/303outputtokens are partial observations only. Latest checks above
are measured command durations; overlapping work is not additive.24active-hour
budget/20hour feature cutoff and fixed deadline remain; runtime/admission determine
full-delivery feasibility. Reforecast remains conditional; no acceptance waiver.

Recovery update: tested implementation checkpointa18f75e1332eeb91c43c4e6362557221894406e3
pushed; remote SHA/tree074a3cbab7967c713483731f0ae3bb2082326978 matched. Original
DB backed up; approved amendment and fresh prior-completion receipt appended.
Recovery case1 FAILED annotation with ReadTimeout,90.240UTCseconds/90.267monotonic
case seconds,0responsebytes. Owned server cancellation/release/idle receipt retained;
temporary foreground server stopped after idle. Case2 NOT DISPATCHED per approved
stop rule. Six qualification reservations of9,0study of95,6/104total; no retries,
no catalog changes. Recovery protocol is FAILED_STOPPED; no further model calls
under this amendment. Study remains blocked. Evidence:outputs/week_one_runtime_recovery_v1/.

UI milestone: Source protocol chains tab recomputes12packaged authored CAP/GTFS/
WZDx inputs, showing version/capture links, context diagnostics and policy fields.
Seven focused tests including Streamlit smoke passed2.37s; full992passed31.65s;
Ruff and strict Mypy87files pass. All12resources load from the installed editable
package outside the checkout. Wheel build unavailable (setuptools absent); no
installation attempted. Evidence:outputs/protocol_inspection_ui_v1/.

Latest checkpoint f120117d491241c89e847921f64175bdb7e0a998 pushed; remote tree
56582225b70c588b94232be99bee590aa9e85849 matched. The user subsequently APPROVED
WEEK_ONE_TIMEOUT_DECISION_2026-10-19.md: explicit same-packet180second experiment,
4callsmaximum,10qualification/94study/104total preserving six old reservations.
365second job bound, stop on first failed case. Study budget3→5active hours using
2hours contingency;1.5hours contingency remains,24total unchanged.

New AttemptBudget.approve_timeout appends immutable experiment identity. It permits
only the explicitly authorized same-packet repeat; existing uniqueness remains
within each experiment and old records are untouched. Tests confirm immutable old
attempts, rejected config/case substitution and no repeat within experiment.
Actual checks13focused/2.22s,993full/36.35s, whole Ruff and strict Mypy87files pass.
PRD/prompt/automation updated, exact saved prompt verified; cadence/destination and
notification preference preserved. No180second calls dispatched yet.

Timeout experiment update: checkpointd68b465bc64030b166e80a16714342e8f56f7918
pushed; remote treeb0324502e1b2f2ea67955e44a1b2add5305fa16e verified. Approved
manifest appended after prior DB snapshot. Case1 FAILED at output limit256tokens,
not180second timeout: complete envelope done:true/done_reason:length, unfinished
model JSON. Raw1640bytes retained/exported,1924input/256output tokens observable.
Case90.386UTC/90.394monotonic seconds. No verification/application. Case2 NOT
DISPATCHED per stop rule. Seven reservations of10qualification,0study of94,7/104total.
Backend complete; owned temporary server stopped after idle. Original six attempts,
contract/phase/recovery records and all catalogs unchanged. Evidence:
outputs/week_one_timeout_v1/. Runtime qualification remains FAILED_STOPPED.

Latest code/evidence checkpoint207497b5336c35cba0942daaca1df2416187e4d3 pushed;
remote SHA/tree da72235876bcf74a88dca48906765ebdf82d75ef matched, checkout clean.
Receipt in outputs/wzdx_feature_view_v1/checkpoint_receipt.json.

W3 prerequisite increment: source_views/wzdx.py now projects one selected feature
and bounded publisher/origin context, binding parent/feature/identity/context/code/
output hashes. It revalidates unchecked copies and recomputes output on verify.
All authored selected geometry, direction, dates/accuracy and unknown feature fields
preserved; sibling records/other origins/header extras excluded. NOT_ADMITTED status;
no file/network/registry/model/UI delivery. Existing real aggregate denial unchanged.
Authored input/output/receipt round-trip exactly in outputs/wzdx_feature_view_v1/.
Actual13focused/0.13s,1006full/29.81s, whole Ruff and strict Mypy89files pass.
No real capture was opened or quota claimed. W3 real admission remains incomplete.

Audited derivation boundary implemented/tested in source_views/admission.py.
ViewProof pins registry/index, selected registered feature/original locator, capture
configuration/receipt, projector and admission code. PROJECTION events distinguish
AUTHORIZED/DELIVERED/FAILED. Only selected record is marked exposed; reserved siblings
stay sealed. Legacy aggregate semantic denial is unchanged; ResearchPacket v1 and
replay are unchanged. Derived AdmittedView verifies against current membership and
exact ledger/output bindings. Failures/interruption retain exception type; no raw
sibling fields enter audit. Old source snapshot retained for historical reproduction.

Actual85focused/6.12s,1017full/28.71s; whole Ruff and strict Mypy90files pass.
Retained synthetic capture/index/registry/proof/view round-trip in
outputs/wzdx_view_admission_v1/AUTHORED_ONLY; no real quota credit. All11new tests
cover reserved/identity/locator/index/code denials before body open, failed/interrupt
receipts, output tamper, later membership change and unchanged legacy denial.

Real retained-data milestone: both previously selected WZDx development features
now admitted/reverified through the NEW audited projector boundary. Derived views
1557/1552bytes; elapsed324.466seconds for two including full integrity scans, exact
snapshots and independent view verification. No new source collection or model calls.
Evidence: outputs/wzdx_real_views_v1/. Original189441245byte registry prefix is
unchanged. New suffix contains only STRUCTURAL ACCESS and selected-only PROJECTION
events; no version/link/assignment/context changes or protected sibling delivery.
Code checkpoint1da73c03c4aea00363fd164e4d0c3722bff50fb1 pushed; remote tree
54a1e3792e02cb1448619d2d1a82213914c19543 matched.

W3 is partial: safely admitted feature views exist; domain-bound ResearchPacket/
ancestry/target integration is unfinished. The views share event/origin/geometry/
direction/road names, have equal vehicle impact and estimated date accuracy; dates
differ and event_status is absent. This is selected-field inspection, not claims,
semantic accuracy or pair eligibility. View numbering is selection order only; no
prior/next chain has been established. Initial preflight mislabeled selection order
prior/next; corrected labels with original draft retained and explicit limitation.

Next immediate action: source-clock/policy-bound ordering and domain mapping for
vehicle_impact/event_status/scheduled start/end; missing status and unsupported
correspondence must defer. Keep geometry/direction/date accuracy/citations bound.
Avoid rederivation/reindexing of consumed inputs; reuse saved admitted views and
verify current membership when delivered. Full registry scans are materially slow;
measure reuse cost before freezing study runtime. Do not inflate eligible quotas.

Model gate remains failed after7/104attempts; case2 never dispatched. Further local
qualification needs a new approved protocol. The180second experiment demonstrates
output-cap failure, so a longer timeout or more hardware alone does not resolve it.
Do not automatically expand output cap, repair JSON or resample. Software partial,
study not started, original research gates open. Fixed deadline unchanged; prior
active time unknown. Measured checks/call durations retained separately.

## Active continuation and R2 — October 17

The user requested every-five-hour continuation and immediate start. ACTIVE thread
heartbeat: continue-saferev-goal-first-delivery, current chat. Old automation was
reported absent by the app; it was replaced, not duplicated. The exact saved prompt
is docs/STEP2_WORK_PROMPT.md. This supersedes older hourly/other-chat references.

R2 includes read-only supplied-context chain inspection plus an authored scoped
previous/current comparison and visible Scoped changes tab in Revision research.
The view demonstrates changed access with preserved signage, unchanged updates and
context/scope deferrals across four authored source-family examples. Matching is
mechanical; no chronology, semantics or real eligibility is established. Real material
is rejected by the new comparison API. No model/execution integration was added.
Design: docs/REVISION_CHAIN_DESIGN.md. Evidence: outputs/scoped_change_view_v1/ and
the unchanged original outputs/revision_chain_inspection_v1/.

Fresh full 947 tests passed in 41.57s, focused comparison/UI 35 in 12.08s; whole Ruff
and strict Mypy (80 files) pass. Sixteen new authored reports are retained. Existing
non-UI package/schema bytes and failed attempts remain unchanged. No source/model
calls, catalog writes or reserved semantic access. R1 complete; R2 remains partial.

Next: source-policy-bound adapters using authored CAP/GTFS/WZDx payloads, then real
safe-view/field derivation and target admission before real comparison. The authored
view is not an LLM evaluation or proof of source semantic support. Original failures,
campaign approval and benchmark/reference/runtime gates remain intact.

## Latest release checkpoint — October 17: R1 baseline complete

Current series workflow completed R1 using physical UI grouping plus explicit
feature ownership/retain-in-place decisions for pinned core modules. This section
supersedes older R1-in-progress/unstaged-baseline statements below. Module map:
docs/maintenance/MODULE_OWNERSHIP.tsv; reasons: BOUNDARY_BASELINE_R1.md in that folder.
All75package modules and64test/support files are mapped; source hashes, assets,
CLI/import/config paths and original requirements/evidence remain preserved.

Retained compact-native, frozen-reproduction and draft campaign code/config/tests,
design documents and original failures are now adopted into the reproducible
development baseline, not promoted to semantic success or campaign approval.
No runtime implementation was changed in this closing boundary audit. Original
per-source targets, reserved-access gates and final-runtime prerequisites stay open.

Fresh isolated staged-source export:907tests passed/31.08s; whole Ruff passes with
the documented exact archived-driver E501 exception; strict Mypy75files passes;
worker CLI help and candidate-source/resource imports pass. Existing venv reused;
wheel/new-environment/server qualification remains untested. Tested candidate tree:
bc8e7fb087a7d19045b8b739155350c1b94254e0; final source/test/resource/config bytes match.
Evidence: outputs/restructure_r1_baseline_v3/. Historical raw-output whitespace is
retained separately from maintained-code/doc diff checks.

Next immediate step: R2 source revision-chain design and assessment. Reuse policies
and structural paths, expose missing/ambiguous ancestry, then bind previous/current
scoped claims and show changed/preserved/deferred outcomes. Begin with authored
source-only cases; real development inputs still require safe-view/target admission.
Do not repeat retained failed model runs or execute unapproved/expired campaigns.
Further physical moves are feature-driven, not a prerequisite cleanup project.

## Current startup checkpoint — October 16

The user explicitly selected **series work** in this chat. Owner: current project-start
workflow; workspace/branch: existing checkout above, `main`. Startup scope is recovery
and next-step identification; no implementation, model run or collection was dispatched.
Existing modified/untracked code, tests, registry archives and design artifacts are
preserved; their ownership is not inferred from Git status. The separate hourly
continuation's saved chat identity and authority are unchanged.

Fresh read-only checks verified Git status/HEAD and read retained evidence. The saved
GitHub receipt records b8d9675 as pushed/remote-verified; the older not-checkpointed
paragraph below is superseded, without a fresh remote check here. Compact native work
already exists in the working tree, superseding the older instruction to implement
it from scratch. Saved test logs differ by stage (899 final, 903 release, later 904
reported in the summary); none was rerun at startup or establishes the current tree's
status. Next gate: establish ownership of the unfinished compact changes, reconcile
their actual verification against current bytes and retained review failures, then
resume a bounded development increment under the existing delivery authority.

## Active authority

The user approved the integrated delivery plan on October 16: develop Steps 3–4
alongside unfinished Step 2, use bounded existing local Ollama, and apply guarded
updates only into isolated local research catalogs. Software usability and benchmark
readiness are separate gates. Earlier Step-2-only restrictions are superseded.

Do not poll account usage or enforce percentage stops. Never buy/reset credits,
incur hosted inference charges, download/substitute models automatically, deploy,
use GitLab, change accounts/credentials, or edit the submitted Week 6 report.
No installed permanent service/new chat/tracker is authorized. Use series mode and
preserve concurrent work. Keep raw attempts, failures, source bytes and history.

Current automation `continue-saferev-goal-first-delivery`, named **Continue SafeRev —
goal-first delivery**, is ACTIVE every five hours in this chat
`01a1480f-fcef-77b2-997c-6f4c95b54cf1`, per the October 17 user request.
The app reported the former `continue-saferev-usage-reserves` absent when asked to
update it; a new thread heartbeat was therefore created. No additional standalone
task/service was created. Exact prompt: `docs/STEP2_WORK_PROMPT.md`.
It ends only at independently verified overall project closure/reproducible handoff.
Report meaningful results/action only; keep unchanged/non-actionable wakes quiet.
The prompt's model guidance is not a verified scheduler-level override.

Live collection still needs an explicitly approved finite hashed campaign with exact
public endpoints, UTC windows and aggregate request/time/transport/decoded bounds.
Once approved, do not reprompt for each in-budget capture. Never replay or extend old
cards. Four-root live requests use unchanged guard v2 and its pinned bounded decoder.
Keep original per-source targets and frozen protocols intact. Fresh grouping and
reservation precede semantics. Reserved data remains sealed until method/input/runtime
freezes and independent source-only reference prerequisites are satisfied.

## Software implementation

`research_contract.py`, `research_store.py`, `research_model.py`, `research_worker.py`,
`research_demo.py`, `research_admission.py` and `pipeline_ui.py` implement the persistent
local research workflow. `app.py` has a Pipeline tab beside its original four tabs.
Guide/commands: `docs/INTEGRATED_WORKFLOW.md`; development evidence:
`outputs/integrated_delivery_v1/`. Jobs, external permits, scoped state, attempts/raw
chunks, stage artifacts and atomic expected-state/history commits persist in SQLite.
The bounded worker is a foreground CLI, with UI launch/stop/refresh and crash recovery.
No scoped claims are projected through the legacy unscoped executor.

All five comparison paths run on the clearly authored four-family walkthrough:
preserve-all INACTION, metadata exact-field DEFER, direct/structured guarded replay,
and isolated offline replace-all. Twenty cases run, including eight guarded applied
updates. They are development implementations, not a completed research freeze.
Initial walkthrough/code artifacts are retained; the explicit-scope walkthrough binds
geography, affected scope and dates in its source fields.

Actual checks: **875 full tests passed (48.31s)**; focused pipeline/UI/checkpoint tests
50 passed (6.87s), seal/membership 19 passed (4.68s), AppTest queue/run/history checks
2 passed (6.09s). Whole Ruff no-cache and strict Mypy (69 source files) pass. Frozen
pilot preflight passes. Initial full-suite failure (two mocked calls competing with
the real model lock) is retained; mocks now use isolated temporary locks. Final checks
will be revalidated if code changes. These checks do not establish semantic accuracy.

Existing `qwen3:4b` digest is
`359d7dd4bcdab3d86b87d73ac27966f4dbb9f5efdfcc75d34a8764a09474fae7`.
Development config: `data/research_pipeline/model_config.json` (16K context, 4096 output,
90s/call, zero retries). The first actual authored pilot FAILED at extraction with a
ReadTimeout. Original request/attempt/failure are retained, no raw body received and
no resample. Server log confirms client timeout while the model was still loading;
this is not a semantic result or a final runtime-performance measurement. A separate bounded
empty-request preload then succeeded in20.09s with no generated/source text. A NEW
explicit-scope authored case (unchanged model/settings, not a repaired original run)
also timed out at extraction. Both original attempts/failures remain retained. Model
semantics are still unverified; do not blindly resample either case. The next runtime
unit is a compact native-output interface/capacity diagnosis before another workflow
attempt; asking the small model to reproduce full nested provenance is avoidable.

Registered real admission verifies the complete index, readiness, split/protected
aggregate rules, raw hashes and exact WZDx JSON feature bindings. The actual selected
development pair was denied before source delivery (shared protected envelope), with
zero model calls. Do not repeat this unchanged denial. A source-bound safe view and
real ancestry/target mapping remain necessary. Real v1 admission is inspection-only;
it cannot authorize claim application. Model review remains fallible correlated silver.

## Benchmark and retained collection state

Step 1 complete; Step 2.1–2.4 have their historical bounded gate evidence. Step 2.5
coverage/context incomplete; 2.6 reference production and 2.7 benchmark closure pending.
Verified complete index: **27,397 records**, SHA
`afab41148f6d57f003d4d96feba1ebacad00962a0052911f76cb207fdd4b4bef`, at
`outputs/membership_runs/seq3-intake-v7-sealed-v2/metadata_index.jsonl`.
Only WZDx has policy-ready records (6,459). Last verified FIVE-observation coverage:
**4 eligible pairs / 2 development groups / 2 reserved groups / 0 qualifying sequences**.
Those pair/sequence counts belong to the prior 25,384-record index; six-observation
coverage has not yet been rebound and must not be inferred from this intake.
67 local pairs/24 components remain quarantined (all plausible mirrors, five also
identity/clock flags). NWS580 body stubs/IPAWS100 context gaps/GTFS126 version-static
gaps remain. Do not add historical counts or infer semantic accuracy from readiness.
Targets per source remain **50 pairs /10 development /10 reserved /3 >=3-version sequences**.
Two isolated source-only silver reference passes and original closure gates remain.

V5 windows expired unused; v6 capture/intake/audit consumed. V7 approved one-cycle
capture completed October16 22:02:41–22:02:42 UTC: 4GET/4HTTP200, 577,831 transport/
5,933,190 decoded bytes; separate byte audit passed. Store:
`data/collection_v2/seq3-intake-proposed-20261016T152000Z`.
Evidence: `outputs/collection_v7_execution_v1/`. Never recapture or replay its auditor.

New membership v2 separates terminal-batch admission from the wider authorization
horizon. It pins original approved config, canonical worker bytes, guard terminal
result/failure, all attempts and every retained file under a capture lock, with final
recheck before commit. Membership v1 keeps its original closed-window behavior.
An initial real seal preflight found config whitespace/canonicalization differences;
its failure and correction/regression are retained in `outputs/collection_v7_intake_v2/`.

**VERIFIED V7 SEALED INTAKE:** one-time transaction completed before the original
October17 authorization-window end. 2,013 incoming records, 12,951 new links, 10 new
assignment keys; separate corrected post-audit rechecks 37 original proof files,
25,384+2,013=27,397 complete versions, all source/event counters and zero prohibited
merge components. Components: 3,339 quarantined /277 development /24 reserved.
Evidence: `outputs/collection_v7_intake_v2/`; output index as above. No new network,
model or semantic access; no pair/sequence/reference credit. Controller and audit are
consumed. Never restart them. Every registry write has an exact retained snapshot.


## Persistence and next action

Every registry write must have an exact snapshot, including denied/structural accesses.
Never stage the oversized local `data/collection_registry_v1/events.jsonl`; retain
REGISTRY_SNAPSHOT.json and every content-addressed archive/sidecar. Restore published
snapshots before registry use on a fresh checkout. Current marker is authoritative; prior markers/archives remain. Follow
`docs/maintenance/GITHUB_SYNC.md`; fetch/preserve remote history, never force-push.
The current implementation and intake are **not yet checkpointed to GitHub**.

Next: checkpoint the verified software and v7 intake with all exact registry archives.
Then implement/verify compact native model outputs with host-bound provenance, keeping
both failed development pilots, and continue real-view/target-mapping and method/input
prerequisites. Rebind sixth-observation coverage only through a fresh bounded audit. Prepare
one reviewable finite campaign if new source/context evidence requires collection.
Do not let a benchmark blocker stall independent software development.

Navigation: `docs/FOLDER_MAP.md`; architecture: `docs/project/ARCHITECTURE.md`;
settled choices: `docs/project/DECISIONS.md`; single tracker/history:
`docs/PROJECT_WORKLOG.md`; requirements: `docs/PROJECT_REQUIREMENTS.md`.
The prior 1,432-line state is preserved byte-for-byte from the base commit in
`docs/maintenance/STATE_HISTORY_2026-10-16.md`; read only relevant historical sections.

## Dated descriptive inventory — October 16

User-requested project summary: `outputs/project_summary_20261016/SUMMARY.md`, with
2,396 metadata-only file entries, all72package modules/63test-support files and135
verified local links. This is a dated report, not a replacement tracker. It distinguishes
newer uncommitted compact-interface/campaign work from this saved handoff and identifies
`outputs/integrated_delivery_v1/github_checkpoint.json`'s b8d9675 pushed/remote-verified
receipt, which supersedes the older not-checkpointed statement above. Newer compact
logs include proposal success/review timeouts and unchanged catalogs; no model-backed
end-to-end success is established. Saved904test passes and a latest Ruff error are
reported as retained evidence, not checks rerun for the summary. No source/code/model/
collection action was performed by this documentation task; next development authority
and benchmark gates are unchanged. See the dated worklog entry for scope and limits.

## Design Version 2 — October 16

Independent user-requested draft: `output/pdf/Creative_Component_Design_Draft_V2.pdf`
(5pages; compact revision, rendered/layout/text checks pass). Editable authoring and verification:
`outputs/design_v2/`. Original September13 Draft1 PDF preserved unchanged. User plans
to request GPU and server access, cloud if necessary: V2 describes that future target,
client first then Dr.Mitra if unavailable, while access/hardware remain unconfirmed.
This is planning authority, not provisioning/deployment/purchases or automatic model
changes. Current implementation remains local Streamlit/SQLite; future server model/
runtime qualification and any database migration have explicit gates. Next design
step is user/client review and exact resource assumptions; existing research status
is unchanged. See the dated live-worklog entry for verification and retained limits.

## R1 checkpoint — October 16: first UI group

Current series workflow follows docs/project/FORWARD_REQUIREMENTS_AND_DELIVERY_PLAN_2026-10-16.md.
Moved only Pipeline presentation into src/saferev/ui/pipeline.py; the former module
re-exports its supported imports. Existing app launch, worker CLI, data/config paths
and environment remain unchanged. Exact impact/rollback map: docs/maintenance/RESTRUCTURE_R1_MAP.md.
No compact-model, guarded execution, source, frozen-input or prior test code changed.

Fresh dirty-workspace checks: baseline904tests/51.26s; post-move906tests/56.49s;
focused UI4tests/9.74s; strict Mypy74source files passes; changed-file Ruff passes.
Whole Ruff retains exactly127pre-existing output-script findings (byte-identical
baseline/final report), so R1 overall is not green or complete. Static package discovery
configuration and installed imports outside checkout pass; setuptools itself is absent,
so no direct discovery/build/wheel claim is made. Evidence: outputs/restructure_r1_v1/.

Owned checkpoint excludes pre-existing compact/campaign/design implementation changes;
full-suite results describe the dirty workspace, not an isolated committed-tree run.
The latest exact registry snapshot was regenerated without semantic inspection before
checkpointing. Next: reconcile output-script lint ownership/frozen-byte constraints,
then map the research workspace UI before the next bounded move. Source-chain design
and assessment remain the next feature release after R1; research gates stay open.

## October 17 — R1 presentation milestone verified

Series workflow reached a bounded organization milestone: both Pipeline and offline
research presentation now live under src/saferev/ui, with legacy imports preserved.
research_ui.py implementation moved byte-for-byte to ui/research.py. Existing UI,
worker invocation, source/model code, environment, data paths and frozen evidence
are retained. Forward requirements remain the guide; R1 overall is still in progress.

Fresh current-workspace results:907tests passed/31.71s; focused UI10passed/5.97s;
strict Mypy75files passes; whole Ruff passes after draft authoring formatting and one
exact-file E501 exception for the unchanged executed lossless_input_v4 driver. Original
and formatted draft-builder bytes are retained; no builder or experiment was rerun.
Evidence: outputs/restructure_r1_ui_v2/. Tests include older uncommitted work; no clean
committed-tree pass, semantic accuracy or model-runtime success is asserted.

Owned code checkpoint excludes prior compact/campaign/design bundles. The two locally
formatted draft builders remain with those unstaged bundles; their exact before/after
bytes are saved as .py.txt evidence in the checkpoint. Next: map frozen/pinned boundaries
and decide the smallest remaining R1 groups; preserve source-hash bindings rather than
bulk-moving. R2 then prioritizes source revision chains and previous/next assessment.
