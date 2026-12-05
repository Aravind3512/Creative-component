# Goal-first forward requirements and agile delivery plan

Project: **Can Language Models Understand What an Update Actually Changes?**

Prepared: October 16, 2026 (America/Chicago). Package: `saferev` / SafeRev.

Status: proposed forward specification implementing the user's agreed planning direction.

## 1. Purpose, authority and immediate deliverable

The primary objective is to determine whether an LLM understands what a new message
changes relative to the previous state, including which claims must remain unchanged.
The system must distinguish supported revision, preservation and insufficient evidence.
A successful application demonstration supports this research; it does not establish
semantic accuracy. Negative model findings can complete a valid research study.

Priorities, in order:

1. Measure understanding of previous-to-next state changes and unaffected claims.
2. Design and assess source revision chains, then connect them to extraction,
   proposals, separate review and guarded execution.
3. Deliver reproducible, usable local features through short increments.
4. Prepare optional continuous server operation if suitable resources become available.

The user selected series work and feedback at major releases. Hosting is a conditional
end-of-semester aspiration, not a promised date or prerequisite for research completion.
Frontend redesign is deferred. Scope, evidence validity, resource commitments and
externally visible behavior require clarification when a consequential choice arises.

**Immediate scope is this new document only.** Existing requirements, exports, code,
environment, reports and evidence remain unchanged. The releases below are ordered
future work, not claims of completion or permission to deploy. The next execution unit
is R1 planning/ownership and baseline verification before any physical moves.

This document does not replace frozen protocols or maintain a second progress tracker.
Use the [canonical worklog](../PROJECT_WORKLOG.md) for execution status, the
[shared state](STATE.md) for recovery, [architecture](ARCHITECTURE.md) for commands and
boundaries, and [decisions](DECISIONS.md) for settled choices. Preserve the original
[requirements](../PROJECT_REQUIREMENTS.md) and their Word export as previous copies.
Future requirement changes need explicit cross-references and reasons; research gates
are not weakened to accelerate software delivery.

## 2. Dated baseline and evidence limits

Startup observed local `main` at `b8d967588a24315092cc685a40201286a0d8f2e0`, with
existing modified and untracked work. The retained
[GitHub receipt](../../outputs/integrated_delivery_v1/github_checkpoint.json) records
that checkpoint as pushed and remote-verified; remote HEAD was not freshly checked
for this document. Existing working changes must be understood before staging or moving.

| Measure | Last established evidence | Interpretation |
| --- | --- | --- |
| Complete retained metadata index | 27,397 records, SHA-256 `afab41148f6d57f003d4d96feba1ebacad00962a0052911f76cb207fdd4b4bef` | V7 sealed intake; not eligible-pair or semantic credit |
| Source-ready records | WZDx 6,459; other families zero | Readiness is distinct from eligibility |
| Last bound coverage | 4 eligible pairs / 2 development groups / 2 reserved groups / 0 qualifying sequences | Older five-observation, 25,384-record index; not rebound to V7 |
| Original target, per source | 50 pairs / 10 development groups / 10 reserved groups / 3 sequences of at least 3 versions | Unchanged and unmet for all four families |
| Step status | Step 1 complete; Steps 2.1–2.4 historically verified; 2.5 incomplete; 2.6–2.7 pending | Integrated Steps 3–4 software development may continue alongside research gaps |
| Authored comparison walkthrough | 20 method/case combinations, including 8 guarded applied updates | Development evidence, not real-source performance |
| Model-backed complete workflow | Not established | Retained extraction/review failures must remain visible |
| Test evidence | Saved logs include 875 integrated, 899 final compact, 903 release and 904 reported in the dated summary | Historical stages; no fresh current-tree pass claimed |

Sources: [state](STATE.md), [dated project summary](../../outputs/project_summary_20261016/SUMMARY.md),
[V7 intake evidence](../../outputs/collection_v7_intake_v2/), and
[compact runtime evidence](../../outputs/compact_native_v2/). Do not combine historical
counts into new totals. No semantic inspection of reserved material is needed to plan.

## 3. Current and remaining features

| Capability | Current implementation/evidence | Remaining feature or verification |
| --- | --- | --- |
| Acquisition and normalization | Four source adapters; bounded captures and immutable source retention | Resolve NWS/IPAWS body/context and transit/version gaps; reassess current coverage |
| Source policies and grouping | CAP, GTFS and WZDx policies; candidate relationships; exposure and reservation machinery | Assess chains, gaps, ambiguous ancestry, mirrors and source-specific continuity |
| Scoped claims and operations | Explicit scope contracts, citations, validity and deterministic validation | Real-source field derivation and prior/current claim correspondence |
| Persistent research workflow | SQLite jobs, permits, stage artifacts, raw attempts and atomic history | Verify newer working changes and eligible real-case integration |
| Compact model interface | Working-tree compact outputs and host-bound provenance | Diagnose review timeouts; qualify a measured bounded runtime |
| Guarded execution | Authored replay, stale-state checks, negative tests and expected-state commits | Eligible real development demonstration; admission v1 remains inspection-only |
| Comparison methods | Preserve-all, metadata-only, direct prompting, structured guarded replay and offline replace-all | Final method freeze and eligible-reference evaluation |
| UI and inspection | Streamlit workspace, Pipeline tab, queue/attempt/history views | Explain revision chains, changed/preserved claims, evidence and deferrals |
| Benchmark and references | Frozen definitions, retained captures and grouping | Coverage, method/input/runtime prerequisites, independent silver passes and closure |
| Continuous operation | Bounded foreground worker and recovery components | Integrated sustained local monitoring/revision with failure and resource measurements |
| Hosted delivery | Planned GPU/server direction in design V2 | Actual allocation, qualification, access control and separate deployment decision |

## 4. Forward requirements and original-ID cross-reference

Forward IDs organize future delivery; original IDs retain their meaning. Current
evidence is summarized above; the acceptance column defines future completion.

| Forward ID / purpose | Original requirement IDs | Current evidence | Dependencies | Acceptance | Release |
| --- | --- | --- | --- | --- | --- |
| F01 — Preserve goal and traceability | REQ-01, REQ-03 | Existing specification and tracker; this forward plan | User scope and baseline | Each increment names goal, requirement, evidence, limits and next action | R0 onward |
| F02 — Preserve reproducibility and isolation | REQ-02, DATA-01, DATA-02 | Raw captures, exposure registry, snapshots and frozen inputs | Immutable identities and access gates | Exact inputs/configuration/attempts/failures traceable; no protected-data leakage or silent resampling | All releases |
| F03 — Organize without changing behavior | QA-01, REQ-02 | Existing src package and canonical maps | Owned changes, source/graph impact map, baseline | Imports, commands, resources and research bindings preserved after each move | R1 |
| F04 — Assess source revision chains | SOURCE-01, SOURCE-02, DATA-01 | Source policies and structural candidates | Source identity, ordering, provenance and gap accounting | Per-source chains distinguish declared/inferred relationships, ambiguity, missing ancestry and assessment limits | R2 |
| F05 — Explain previous-to-next changes | CLAIM-01, CLAIM-02, CLAIM-03 | Scoped contracts and authored replay | F04, safe source views, field binding and target correspondence | Changed/preserved/deferred claims retain entity, geography, affected scope, time and citations; lifecycle changes do not imply all-clear | R2–R3 |
| F06 — Separate model judgments from execution | RUN-02, RUN-03, RUN-04 | Persistent workflow and guarded authored commits | F05, external permits, qualified model boundary | Raw attempts retained; invalid, uncertain, stale and replayed proposals cannot silently apply; atomic history inspectable | R3 |
| F07 — Qualify bounded model operation | MODEL-01 | Local qwen3:4b configuration and retained timeouts | Measured workload and explicit settings | Latency, failures, capacity and settings documented before runtime freeze; failure is an explicit outcome | R3–R4 |
| F08 — Meet benchmark and reference gates | DATA-03, ANN-01, EVAL-01 | Partial coverage and frozen evaluation definitions | Eligible groups, reservation, method/input/runtime prerequisites | Original four-source targets, isolated source-only silver passes, disagreement accounting and immutable manifests | R4 |
| F09 — Evaluate the research question | EVAL-02, EVAL-03 | Five development methods | F05–F08, eligible references | Explicit denominators for change agreement, preservation, over/under-revision, deferral, rejection, delay and resources; bounded conclusions | R4 |
| F10 — Make processing inspectable | UI-01, RUN-04 | Workspace and Pipeline views | F04–F06 | Local user can inspect source chain, prior/next state, proposed/applied change, unchanged claims, evidence and failure reason | R2–R5 |
| F11 — Deliver continuous local workflow | RUN-01, RUN-02, DEL-02 | Foreground worker and recovery components | Verified integration and runtime choice | Bounded sustained local operation, restart/interruption recovery and reproducible handoff | R5 |
| F12 — Prepare conditional hosted pilot | MODEL-01, RUN-01, DEL-02 | Resource plan only | Measured need, actual allocation, separate deployment authorization | Target runtime qualified; private access, storage, recovery and operational limits verified | R6 optional |

PILOT-01, PILOT-02, PILOT-03 and DEL-01 remain completed historical Step 1 obligations;
retain their original limitations and evidence. This plan does not reopen, rewrite or
reinterpret those frozen experiments as fresh evaluation.

## 5. Release sequence and executable increments

### R0 — Forward specification

1. Deliver this separate document with dated inventory, original-ID mapping,
   restructuring contract and release acceptance.
2. Validate local references, requirement-ID coverage and internal consistency.
3. Preserve existing files. No application checks or code changes are needed for R0.

Exit: the future work is explicit and distinguishes implementation, evidence and intent.

### R1 — Organized, stable baseline

1. Inspect staged/unstaged/untracked changes and establish ownership by task and hunk;
   preserve concurrent work. Do not infer ownership from modification time or dirtiness.
2. Run current baseline checks; classify failures before changing anything. Do not
   blindly repeat retained model attempts or execute state-mutating audit builders.
3. Refresh Codebase Memory for the authorized source scope; verify cited-path coverage
   and use direct source/import/caller checks for gaps. Map UI/CLI entry points,
   package resources, subprocess commands, configuration and source-hash dependencies.
4. Produce the exact old-to-new map, compatibility entry points, frozen-path exclusions,
   affected checks and rollback-by-inverse-map procedure before moves.
5. Reorganize one cohesive active group at a time under the contract below; verify
   behavior after each group. Record the actual map and coherent Git checkpoint.

Exit: local application and commands still work; environment and frozen evidence are
intact; architecture and navigation describe the actual layout. Major-release feedback.

### R2 — Revision chains and change assessment

1. Specify chain identity, version order and candidate-edge meaning per source;
   reuse policy implementations rather than inventing a universal source rule.
2. Exercise branching, duplicate versions, wrong identity, missing predecessors,
   conflicting clocks and incomplete context on authored inputs.
3. Bind prior/current source fields to scoped claims and explicit target correspondence.
   Separate initial state, change, preservation, lifecycle transition and deferral.
4. Present the chain and before/after assessment through the existing UI. Add real
   development examples only after safe-view and admission prerequisites pass.

Exit: inspectable positive, ambiguous and incomplete cases have justified outcomes.
A three-version path alone is not a verified semantic chain. Major-release feedback.

### R3 — Qualified local model workflow

1. Reconcile current compact-interface bytes with retained attempts/configurations.
   Diagnose timeouts from measured evidence before changing capacity or prompts.
2. Define the bounded new development attempt and acceptance/failure accounting;
   preserve prior failures without repairing or silently resampling them.
3. Connect extraction, proposal and separate review to host-bound provenance and
   deterministic execution checks. Model output cannot grant execution permission.
4. Demonstrate a complete authored workflow and, when eligible, a real development
   workflow. Record uncertainty or failure explicitly if semantic success is absent.

Exit: measured runtime behavior and fully inspectable attempts/history; no unsupported
semantic-success claim. Major-release feedback, including resource needs if established.

### R4 — Research evaluation

1. Rebind current-index coverage through a fresh bounded audit; do not reuse old counts.
2. Address source/context gaps through exact finite collection proposals where needed.
   Each campaign needs approved endpoints, windows and aggregate bounds before capture.
3. Complete method/input/runtime prerequisites before protected access. Freeze final
   methods and produce the two independent source-only silver reference passes.
4. Compare the five methods on eligible cases; retain failed attempts, exclusions,
   disagreements, undefined metrics and source/context strata.

Exit: original coverage/reference gates and reproducible evaluation/reporting pass.
Negative findings are acceptable; coverage shortfalls remain explicit blockers rather
than being replaced with fixtures or changed targets. Major-release feedback.

### R5 — Continuous local delivery and handoff

1. Integrate acquisition, queueing, assessment, inference and guarded catalog revision
   while the local worker runs, using the chosen bounded runtime.
2. Verify duplicate delivery, interruption, restart, model unavailability, stale state,
   resource ceilings and visible health under a declared observation window.
3. Deliver setup, configuration, diagrams, manifests, labels, evaluation outputs,
   failure analysis and four-source demonstration. Reproduce deterministic results
   from a clean authorized checkout, restoring the exact registry snapshot first.

Exit: another person can run the workflow and reproduce deterministic evidence.
Overall research closure still requires R4; usable R5 integration may progress while
independent benchmark prerequisites remain blocked. Major-release feedback.

### R6 — Optional hosted pilot

1. Use measured needs to prepare a resource request for the client; Dr. Mitra is the
   fallback contact for unavailable suitable resources. Do not send without authorization.
2. Confirm allocation, GPU/VRAM, scheduler/runtime limits, storage, access, networking
   and data permissions. Cloud remains conditional on an approved need and bounds.
3. Qualify the target model/runtime; prepare private access, recovery and resource
   controls, then obtain separate deployment authorization for the concrete pilot.

Exit: verified private operational readiness on allocated resources. Hosting remains
optional for the primary research conclusion. No purchase, service installation,
account/credential change, model download or deployment follows from this document.

## 6. Restructuring and naming contract

This is a target responsibility map, not an approved file-by-file move manifest.
R1 must derive exact moves from current dependencies before executing them.

| Location/responsibility | Direction |
| --- | --- |
| `src/saferev/` | Preserve package identity; group movable active ingestion, revision assessment, research workflow, model integration and UI code by feature |
| UI rendering/assets | Separate presentation from processing; retain existing Streamlit behavior and thin launch compatibility |
| `tests/` | Group by corresponding feature and integration boundary; preserve frozen fixture paths |
| `docs/` | Maintained specifications, architecture and user/developer guidance; reuse existing canonical records |
| `scripts/` | Thin repeatable orchestration; reusable logic stays in the package |
| `.venv/` and `.git/` | Retain in place; do not rebuild the environment to obtain a tidier tree |
| `data/`, existing databases and evidence | Preserve runtime paths, immutable bytes, source identities and historical references |
| `outputs/` and existing `output/` | Preserve existing artifacts; use documented consistent paths for new deliverables |
| Future nonsecret environment templates | Group setup/configuration explicitly; keep credentials out of Git |

Dependency direction: UI/CLI → application workflow → explicit source/model/persistence
boundaries. Core change assessment must be testable without Streamlit, a database or
network access. Share contracts deliberately and avoid generic `utils` collections,
new frameworks or extra services without a concrete requirement.

Use descriptive `snake_case` Python modules, functions and variables; `PascalCase`
types; `UPPER_SNAKE_CASE` constants. Use descriptive, consistent names for new folders
and run artifacts, with versions/run identity where reproducibility requires them.
Do not rename existing symbols or evidence solely for cosmetic consistency.

Allowed move-related edits are import updates, package/resource resolution, supported
entry points and concrete path assumptions. Preserve public imports and CLI commands
with small compatibility entry points when needed. Hash-pinned source/configuration
changes require additive versioning and accurate provenance; frozen bytes remain intact.
Do not claim modules are independent merely because directories changed.

## 7. Verification, feedback and Git delivery

Each increment begins with a goal, requirement IDs, inputs/outputs, dependencies and
observable acceptance. Use the installed coding-practices, how-to-code, Python and
code-review-testing skills; use project-structure and Codebase Memory for moves.

Automated/self-review must answer: Does this change help assess previous-to-next state
or enable a necessary dependency? Is there a smaller complete solution? Is evidence
preserved? Are correctness claims supported? Defer unrelated work. Self-review is not
an independent research reference or independent closure review.

For code changes, run focused checks followed by required full pytest, Ruff, strict
Mypy and diff checks using the no-cache commands in the canonical architecture.
Include applicable Streamlit smoke coverage for UI changes. Moves additionally need
installed-package/import, CLI/subprocess, packaged-resource, path and frozen-evidence
preservation checks. Run from the root with `.venv/bin/` tools. Do not rerun unchanged
checks for prose-only saves or equate passing checks with semantic correctness.

Research reporting covers silver-reference change/decision agreement, unaffected-claim
preservation, over/under-revision, deferral, rejection, latency and observed resources.
Use explicit numerators/denominators and undefined values when appropriate. Silver
agreement is not independent accuracy, and quotation matching proves presence only.

At meaningful future increments, update the existing worklog/state before reporting;
record architecture/decisions only when affected. Request user feedback at major
releases; routine fixes continue autonomously. Ask sooner for consequential scope,
evidence, resource or externally visible behavior decisions. Keep source/model and
collection permissions separate from ordinary local code verification.

Follow [GitHub sync policy](../maintenance/GITHUB_SYNC.md) for coherent checkpoints
to the existing private repository. Inspect/fetch remote state, retain concurrent and
remote-only work, never force-push, and verify the pushed SHA. After every registry
write, retain exact content-addressed snapshots before checkpointing; never stage
the oversized active ledger. Repository transfer does not authorize sealed access.
R0's explicit new-document-only scope leaves existing records and Git index untouched;
include this document in the next authorized coherent checkpoint rather than staging
unowned working changes to satisfy a save ceremony.

## 8. Risks, resource decisions and completion gates

| Risk or unknown | Required response |
| --- | --- |
| Older graph omits new pipeline modules | Refresh at R1; check path coverage and direct source/callers before moves |
| Uncommitted work and overlapping ownership | Establish ownership before edits/staging; isolate only a genuine collision |
| Paths, subprocess commands or source hashes change on relocation | Inspect bindings first; keep frozen code in place; use compatibility boundaries and additive versions |
| Local model review timeouts | Diagnose bounded capacity/latency; preserve failures; do not blindly retry or download replacements |
| Data quotas/context and reference prerequisites unmet | Preserve original targets; pursue approved finite evidence work alongside independent software increments |
| GPU/server access unavailable | Keep local reproducible delivery viable; record the measured need and resource request draft |
| Frontend or systems-learning scope expands | Defer until it supports a stated requirement or receives separate prioritization |

Hardware, GPU memory/hours, access method, server allocation, persistent storage and
permitted deployment model are **unknown until confirmed**. Prepare resource requests
as soon as measurement supports them; do not delay unrelated local development while
waiting. No specific GPU, cloud provider, performance threshold or semester date is promised.

Research completion requires the preserved coverage/reference/evaluation gates and
bounded conclusions. Software completion requires usable, reproducible local behavior
and handoff. Hosted operation has a separate optional readiness gate. Retire the existing
continuation only at verified overall project closure under the established policy;
this document does not alter its schedule or create another service, chat or tracker.
