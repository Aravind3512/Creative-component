# Can Language Models Understand What an Update Actually Changes?

Project requirements and completion roadmap. Version 0.2, October 12, 2026
(America/Chicago). Existing internal prototype/package name: SafeRev.

This document defines the research system we intend to finish, what already exists,
and the evidence required to demonstrate each remaining capability. It is for the
project team and client. The original October 9 authority was **Step 1 only**; the October 16 user decision
authorizes integrated Steps 3–4 development, bounded local Ollama and guarded local
research replay alongside the unfinished Step 2 benchmark. Later exclusions below
are historical; original acceptance targets remain unchanged. Requirements
assigned to Steps 2–4 describe future work and do not authorize starting it.

The system should identify exactly which claims a new message supports changing,
preserve unaffected claims, and defer when evidence is insufficient. The final
deliverable is a local research prototype, benchmark, and inspectable revision
history. It does not issue official public-safety instructions.

## Decisions and boundaries

- All four source families are required: National Weather Service (NWS), Federal
  Emergency Management Agency Integrated Public Alert and Warning System (FEMA
  IPAWS), General Transit Feed Specification Realtime (GTFS-Realtime), and Work Zone
  Data Exchange (WZDx).
- The final benchmark uses **agent-produced silver labels**. The original kickoff
  requested human-verified gold; the user selected silver as the final requirement.
  Client acceptance of that change has not been established. Never describe silver
  agreement as independent semantic accuracy or call these labels human gold.
- The final local application must continuously monitor feeds while its worker and
  computer are running. Collection, recovery, and continuous inference are later
  stages. The project-development automation is not that monitoring worker.
- The final runtime choice between local and hosted models remains deferred to
  Step 4. A bounded Step 1 agent experiment does not select the application provider.
- Milestones have no fixed delivery dates. Effort depends on actual data coverage
  and model availability. No deadline or minimum model-performance score is promised.
- Preserve raw data, original annotations, disagreements, saved analysis history,
  Git history, and the submitted Week 6 report. Do not push, commit, deploy, or work
  on GitLab while the user's deferral remains.
- The existing five-hour in-chat automation must work on one numbered Step 1 subtask
  per run and stop after the final Step 1 evaluation. Partial work resumes next run.

All requirements below are required at their assigned stage unless identified as an
unresolved choice. Capability status is reviewed on October 12, 2026. Live subtask status
belongs only in [PROJECT_WORKLOG.md](PROJECT_WORKLOG.md).

For requirements with separate definition and implementation stages, Step 1 depends
on the referenced **specifications**, not on completing future collection or runtime
work. The eight Step 1 subtask gates below define the actual execution order. Later
implementation gates require the implemented dependencies and their evidence.

## Current implementation and evidence

| Capability | Current status | Evidence and limit |
| --- | --- | --- |
| Four source adapters and single-alert workspace | Present | `sources.py`, `transit.py`, `app.py`; manual bounded fetches and single-alert analysis, not continuous revision. |
| Immutable captures and analysis history | Present | `storage.py`, `data/raw/`; preserve source evidence and saved analyses. |
| CAP reference and context diagnostics | Present | `chains.py` and source manifest; resolved references are candidates, not authenticated complete chains. |
| Deterministic state operations | Present for supplied controlled state | `state.py`; ADD/REPLACE/RETRACT/CONFIRM do not establish semantic support. |
| Expected-state adapter | Partial | `proposal_adapter.py`; fixture-only replacement, deferral and lifecycle metadata. |
| Five-target source-only packet | Present | [Packet notes](../outputs/development_packet_notes.md); curated NWS headline end-time questions, not general claim extraction. |
| Structural proposal checker | Present | [Dry-run notes](../outputs/proposal_dry_run_notes.md); exact source-presence checks leave semantics NOT_EVALUATED. |
| Fresh proposals and separate semantic review | Bounded silver pilot established | October 11 v2 attempt and October 12 separate silver review cover five local headline questions; isolation unverified. No independent accuracy or execution approval. |
| Common scoped claims and four-source relationship policies | Additive contract and four-source policies defined; integration pending | New ScopedClaim and read-only diagnostics preserve explicit dimensions; legacy Claim remains unchanged/unscoped. Four-source policies and bound examples are in outputs/source_policies_v1/; runtime integration remains future. |
| Silver annotations and decision replay | Present, narrow scope | Saved model categories do not establish performance on fresh predictions. |
| Reserved benchmark, continuous monitoring and real-data revision | Pending | Steps 2–4; ingestion alone does not establish these capabilities. |

The saved CAP corpus has 113 parseable XML records and 15 candidate edges, with no
resolved three-message path. Seven pairs have incomplete declared ancestry. The
five-target packet is in one conservative review group and every target has an
older-history gap. These are previously inspected exploratory inputs, not unseen
evaluation data. The October 12 verified software baseline is 271 passing tests,
including Streamlit AppTest, with Ruff and Mypy passing. These checks do not prove
the absence of every bug, live-source availability, model accuracy, or chain completeness.

## Intended final workflow

```mermaid
flowchart LR
  A[Four public source families] --> B[Immutable capture and normalization]
  B --> C[Relationship and context checks]
  C --> D[Scoped atomic claims]
  D --> E[Model revision proposal]
  E --> F[Separate evidence and semantic review]
  F --> G[Deterministic execution gate]
  G --> H[Local research state and revision history]
  G --> I[Reject or defer with reason]
  H --> J[Inspection, replay and evaluation]
  I --> J
```

Step 1 stops at experiment evidence, contracts, source policies, and a frozen
evaluation protocol. This diagram is a target architecture, not completed behavior.

## Functional and quality requirements

### Requirements and evidence

**REQ-01 — Maintain a traceable specification.** Stage: 1.1. Status: established.
Purpose: make scope and completion reviewable. Acceptance: every requirement has a
stage, purpose, acceptance evidence and dependencies; requirements, tracker and saved
scheduled prompt agree. Dependencies: user decisions and current code/evidence audit.

**REQ-02 — Preserve reproducibility.** Stages: all. Status: established for existing
artifacts; required for new work. Preserve sources/hashes, exact prompts, schemas,
model settings, raw outcomes, failed attempts and reviews. Acceptance: an auditor
can trace each run and reproduce deterministic checks without regenerating model
text. Dependencies: REQ-01 and existing storage/manifests.

**REQ-03 — Advance only after verification.** Stage: 1.1 onward. Status: scheduled
handoff established; gates apply to each later task. Acceptance: each verified tracker
row links to evidence; blocked tasks are not skipped; the automation stops after
Step 1 closure. Dependencies: REQ-01–02.

### Source-only pilot

**PILOT-01 — Freeze the procedure before inference.** Stage: 1.2. Status: established;
October 11 independent review and acceptance evidence are recorded in the worklog.
Preserve packet/schema identities, exact instructions, allowed
inputs, configuration, output handling and one-transient-retry policy. Acceptance:
packet reproduction, five-target coverage, no annotation answers in proposer inputs,
execution disabled. Dependencies: 1.1 and the existing packet/checker.

**PILOT-02 — Preserve a fresh proposal attempt.** Stage: 1.3. Status: established;
October 11 v2 attempt/raw accounting and independent structural/preservation PASS
are in the worklog; isolation remains unverified. Use a
separate proposer context with the frozen inputs. Acceptance: raw response saved
before parsing; all five targets accounted for; failures retained; structural reports
reproducible; zero source/annotation/database/state mutation. Model unavailability
before a usable attempt is a blocker. Dependencies: PILOT-01. Source-only inputs
do not erase prior corpus exposure or establish an independent test set.

**PILOT-03 — Review meaning separately.** Stage: 1.4. Status: established;
October 12 separate silver review, counterexamples and acceptance evidence are in
the worklog. Assess the
fact, values, entity, geography, time, evidence, context and decision justification.
Acceptance: every target has a separate silver review or explicit non-assessment
reason; disagreements remain; quote matching is not semantic proof. Dependencies:
PILOT-02. A failed semantic proposal can complete an experiment, not authorize execution.

### Claims and operations

**CLAIM-01 — Represent scope explicitly.** Definition/validation: 1.5. Runtime
integration: Step 3. Status: definition/validation established October 12; integration
pending. Define an additive versioned contract for
entity, predicate, value, geography, affected sub-entity, separate validity periods,
source/provider/version identity, field citations and context gaps. Acceptance:
machine-readable schema, valid/invalid examples, round trips, unsupported-version
rejection and existing-artifact compatibility. Dependencies: PILOT-03. Do not
migrate the executor or saved history in Step 1.

**CLAIM-02 — Separate lifecycle, current claims and history.** Definition: 1.5.
Integration: Step 3. Status: definition/validation established October 12; runtime
integration pending. Acceptance: a header-only
Cancel can change referenced-alert lifecycle without claiming reopening, retracting
incident facts, or declaring an all-clear. Dependencies: CLAIM-01.

**CLAIM-03 — Define operations and decisions.** Definition: 1.5. Integration:
Step 3. Status: additive shapes/diagnostics established October 12; automatic runtime
mapping remains pending. ADD introduces
a new scoped claim without inventing a predecessor; REPLACE changes a named claim;
RETRACT withdraws it with explicit support; CONFIRM adds support. PRESERVE records
a justified no-change judgment; DEFER means insufficient evidence; NOT_ASSESSED
means no claim judgment. Acceptance: shapes/examples cover new, duplicate, corrected,
conflicting and withdrawn claims, with explicit unsupported-case dispositions.
Semantic duplicates require review/deferral until a documented rule exists.
Dependencies: CLAIM-01–02. Executor NOOP does not establish justified PRESERVE.

### Four-source relationships and data

**SOURCE-01 — Specify source-specific relationship rules.** Definition: 1.6.
Implementation: Step 2. Status: definition established in outputs/source_policies_v1/ with independent review; linking implementation pending.
Cover identity, version ordering, eligible evidence, ambiguity, duplicates and missing
context. Acceptance: official specification references and saved examples/counterexamples
for all four families. Dependencies: CLAIM-01–03. Distinguish declared references,
inferred candidates and semantic judgments.

**SOURCE-02 — Retain source scope and removal meaning.** Definition: 1.6.
Integration: Steps 2–3. Status: scope/removal policy definition established; adapter integration pending. NWS/IPAWS need CAP identity,
references, body fields and areas. Transit needs publisher/alert identity, route/stop/
trip selectors and disjoint active periods. Road work needs publisher/event identity,
spatial scope, direction, lanes, restrictions and times. Acceptance: missing fields
remain explicit; snapshot disappearance is not resolution; bounded fetches cannot
establish global absence. Dependencies: SOURCE-01.

**DATA-01 — Collect immutable revision evidence.** Definition: 1.6–1.7.
Implementation: Step 2. Status: evidence-unit definition established in outputs/evaluation_protocol_v1/; captures exist, collection workflow pending. Audit
existing data first. Acceptance: every eligible pair/sequence is bound to source
versions and capture provenance, with missing predecessors and time ambiguity visible.
Dependencies: SOURCE-01–02 and REQ-02.

**DATA-02 — Reserve fresh groups before tuning.** Definition: 1.7. Implementation:
Step 2. Status: reservation definition frozen; existing split remains exploratory, no fresh reservation completed. Group related versions and cross-source
duplicates conservatively, then reserve fresh evaluation groups before their semantic
inspection/annotation informs development. Acceptance: no prohibited group overlap;
exposure recorded; old inspected cases never renamed unseen. Dependencies: DATA-01.

**DATA-03 — Meet the future coverage targets.** Definition: 1.7. Collection: Step 2.
Status: counting/coverage definition frozen; targets not met. Per source: at least 50 eligible real revision pairs, 10 development
groups, 10 reserved evaluation groups, and three sequences of at least three messages/
versions. Acceptance: auditable per-source and deduplicated counts, memberships,
overlap, source-appropriate cases and gaps. Dependencies: DATA-01–02. Cross-source
copies are not independent trials; the targets do not imply 200 independent examples
or 80 independent physical incidents. Fixtures cannot fill real-data quotas. Shortfalls
remain blockers unless the user changes the target.

**ANN-01 — Produce silver references without forced consensus.** Definition: 1.7.
Implementation: Step 2. Status: blinded silver eligibility definition frozen; narrow CAP pilot exists, full references pending. Use separate passes with
frozen rubrics, sources and retained disagreements. Acceptance: every scored target
has an eligible reference or exclusion; proposer outputs are not reference answers;
same-family model correlations are disclosed. Dependencies: DATA-02, CLAIM-01–03.

### Continuous research system

**RUN-01 — Monitor with bounded resources and recovery.** Capture: Step 2. Revision
integration: Step 3. Status: pending. A local worker polls configured feeds independently
of the UI, retains failures, bounds downloads/retries and recovers after interruptions.
Acceptance: tested repeat capture, outage, restart, stale-data and backlog behavior.
Dependencies: SOURCE-01–02. The computer/worker must be available; hosting is deferred.

**RUN-02 — Prevent repeated application.** Stage: Step 3. Status: pending. Queue
meaningful changed records, distinguish feed timestamps from alert-content changes,
and retain pending/completed/deferred/failed jobs. Acceptance: unchanged snapshots
do not trigger repeated revisions; retries/restarts cannot apply an old change twice.
Dependencies: RUN-01, DATA-01, CLAIM-01–03.

**RUN-03 — Separate proposal, review, gate and execution.** Stage: Step 3. Status:
controlled components only. Acceptance: explicit eligibility, expected-state guards,
provenance, atomic batch rejection and preserved unrelated claims in controlled tests.
Dependencies: CLAIM-01–03, PILOT-03. Agent review is fallible and deterministic checks
do not prove semantic entailment.

**RUN-04 — Preserve an inspectable ledger.** Stage: Step 3. Status: pending for real
revisions. Record source, proposal, review, before/after state, lifecycle and rejection/
deferral reasons. Acceptance: traceable transitions, failed batches leaving prior state
intact, and preserved historical evidence. Dependencies: RUN-02–03 and REQ-02.

**UI-01 — Explain processing and health.** Stage: Step 3. Status: partly present.
Show source/context, claims, proposal, review, local result, freshness, worker status
and failures/backlog. Acceptance: inspectable four-source development walkthroughs,
clear source/model distinction, applicable AppTest/browser checks. Dependencies: RUN-01–04.

**MODEL-01 — Defer the runtime-provider choice.** Stage: Step 4. Status: intentionally
open. Use a provider-neutral boundary earlier. Choose local or hosted inference,
model settings, timeouts/retries, and credentials/spending limits where applicable.
Acceptance: configuration recorded before final evaluation, visible failures, no
silent substitution or hidden hosted spending. Dependencies: RUN-03. Chat-agent access
does not establish availability of that model to a standalone application.

### Evaluation and delivery

**EVAL-01 — Predeclare the protocol.** Definition: 1.7. Execution: Step 4. Status:
definition frozen in outputs/evaluation_protocol_v1/; final study pending. Define units, counting/grouping, reference eligibility,
exposure, baselines, formulas, denominators, exclusions and failure accounting.
Acceptance: examples cover zero denominators, NOT_ASSESSED, unresolved labels and
leakage; every attempt has an outcome. Dependencies: DATA-02–03, ANN-01, CLAIM-01–03.

**EVAL-02 — Compare meaningful methods.** Definition: 1.7. Execution: Step 4.
Status: five comparison-method definitions frozen; preserve-all fixture baseline exists, runnable final methods pending. Compare preserve-all, metadata-only
differences, direct prompting and structured proposals with guarded replay. Use
replace-all only as an offline aggressive comparison. Acceptance: pinned methods
and cases, preserved outputs/failures. Dependencies: EVAL-01 and MODEL-01.

**EVAL-03 — Report bounded conclusions.** Definition: 1.7. Execution: Step 4.
Status: metric/denominator definition frozen; existing replay is narrow, final measurements pending. Report silver-reference decision/change agreement,
unaffected-claim preservation, over/under-revision, deferral, rejection, delay, and
resource use/cost where observable. Acceptance: explicit numerators/denominators;
undefined metrics stay undefined; separate source/context strata; no independent
accuracy or operational-safety claim from silver. Dependencies: EVAL-01–02. Negative
findings can complete the research; no invented accuracy threshold applies.

**QA-01 — Verify every increment proportionately.** Stages: all. Status: baseline
established; required for changes. Run focused and applicable full tests, Ruff, Mypy,
diff checks and smoke checks. Acceptance: exact outcomes/limits recorded; failed gates
block advancement. Documents need factual/traceability checks and final Word render
inspection; do not create tests merely to mirror reversible prose edits. Dependencies:
the current subtask acceptance criteria.

**DEL-01 — Independently close Step 1.** Stage: 1.8. Status: closure evidence is maintained in outputs/step1_closure_v1/; final acceptance is recorded in the live worklog. A separate
reviewer compares actual artifacts and evidence with every gate. Acceptance: eight
verified subtasks, preserved evidence, reproducible deterministic results, applicable
code checks, and one visually reviewed final Word requirements export. Dependencies:
all Step 1 gates.

**DEL-02 — Hand off the final project.** Stage: Step 4. Status: pending. Deliver
code, setup/configuration, manifests, labels, experiments, figures, failure analysis,
report, diagrams and a four-source demonstration. Acceptance: another person can run
the local workflow and reproduce deterministic results. Dependencies: DATA-03, UI-01,
MODEL-01, EVAL-01–03, QA-01. No GitLab or publication action is authorized here.

## Step 1 execution contract

Use the live tracker in [PROJECT_WORKLOG.md](PROJECT_WORKLOG.md). Statuses are
`pending`, `in progress`, `blocked`, and `verified`. Each subtask depends on the
previous gate passing. Verify only after recording evidence. One numbered subtask
per scheduled run; resume partial work rather than advancing or duplicating it.

### **Step 1 · Sub-step 1.1 — Establish requirements and progress tracking**

Deliver this requirements source, the eight-row tracker, reusable execution prompt,
and updated instructions for the existing five-hour automation. Acceptance: scope,
deliverables, dependencies and gates agree across documents and saved automation;
independent review finds no blocker. The final Word export is due at 1.8, not as an
extra draft now. Requirements: REQ-01–03. Dependencies: user decisions/current audit.

### **Step 1 · Sub-step 1.2 — Freeze the five-target experiment procedure**

Reuse the packet/checker. Record hashes, exact instructions, allowed inputs, recorded
high-capability agent configuration, output handling and retry rules before inference.
Exclude silver answers and annotation explanations. Allow one retry only for a transient
execution failure, preserving the original. Acceptance: packet rebuild, exact five-target
coverage, answer exclusion and execution-disabled checks. Requirement: PILOT-01.
Dependency: 1.1. This experiment does not choose the final runtime provider.

### **Step 1 · Sub-step 1.3 — Run and preserve fresh proposals**

Use a separate proposer context. Save raw responses before parsing, failures/retries
and structural reports. Acceptance: all five targets accounted for; packet, target,
field and evidence bindings checked; no source/annotation/database/state mutation.
Invalid output is retained; no usable attempt due to model availability is a blocker.
Requirement: PILOT-02. Dependency: 1.2.

### **Step 1 · Sub-step 1.4 — Review semantic meaning separately**

A separate reviewer assesses meaning/scope, context and decision justification.
Include whole-headline-as-deadline, wrong-location quotation and unsupported-preservation
failure patterns. Acceptance: every target has a silver assessment or explicit reason
for non-assessment; disagreements remain; structure, semantics and eligibility stay
separate. Requirement: PILOT-03. Dependency: 1.3. No real execution is authorized.

### **Step 1 · Sub-step 1.5 — Define and validate the common claim contract**

Deliver additive versioned contracts, machine-readable schemas, examples and current
executor compatibility, including NOOP versus PRESERVE. Do not migrate state/history
or wire real execution. Acceptance: round trips, malformed/unsupported inputs, missing
scope, new/duplicate/conflicting claims, retraction and cancellation cases have tested
validation outcomes; old artifacts and applicable full checks pass. Requirements:
CLAIM-01–03. Dependency: 1.4.

### **Step 1 · Sub-step 1.6 — Specify revision rules for all four sources**

Deliver specification-backed policies and available saved examples/counterexamples:
identities, versions, chronology, relationships, context, duplicates, ambiguity and
removal/cancellation. Preserve separate transit periods and road/lane/direction scope.
Acceptance: every family covered; unsupported cases explicit; no fabricated links or
all-clear inference. Requirements: SOURCE-01–02. Dependency: 1.5. Full collection and
linking implementation remain Step 2.

### **Step 1 · Sub-step 1.7 — Freeze the later evaluation protocol**

Define pair/group/sequence counts, overlap, agreed future coverage, reservation before
tuning, reference production, baselines, formulas, exclusions and failure accounting.
Acceptance: worked checks cover zero denominators, NOT_ASSESSED, unresolved silver,
cross-source duplicates and leakage. Later changes require versioned reasons, not
quiet changes after results. Requirements: DATA-02–03, ANN-01, EVAL-01–03. Dependency:
1.6. Final runtime choice remains in Step 4; full collection is not Step 1 work.

### **Step 1 · Sub-step 1.8 — Independently evaluate and close Step 1**

Review every gate against artifacts/evidence; fix blockers and repeat affected checks.
Finalize one Word export from this source and visually inspect every page. Run full
tests, Ruff, Mypy, diff checks, applicable CLI smoke checks and existing Streamlit
coverage; use a browser walkthrough if UI behavior changed. Verify protected data,
original annotations, deterministic experiment reproduction and evidence for every
verified row. Append closure to the worklog, then delete the completed automation.
Requirements: DEL-01, QA-01. Dependency: 1.7. Do not start Step 2.

## Later roadmap and completion gates

```mermaid
flowchart LR
  S1[Step 1: pilot, contracts and protocol] --> S2[Step 2: corpus and silver references]
  S2 --> S3[Step 3: continuous monitoring and guarded revision]
  S3 --> S4[Step 4: runtime choice, evaluation and handoff]
```

**Step 2 — Dataset and benchmark.** Audit captures; implement capture-only monitoring;
identify revisions; group/reserve fresh data before tuning; label separately; freeze
manifests. Completion requires DATA-03 and no prohibited split overlap. Shortfalls
must be reported, not replaced with invented chains or fixtures. Development authorized by the October 16 amendment; research-release prerequisites remain.

**Step 3 — Integrated system.** Add persistent jobs, scoped initial claims, provider-neutral
proposals, separate review, guarded atomic execution, ledger and health/inspection UI.
Completion requires a four-source development walkthrough and negative tests for scope,
stale/replayed state, gaps, malformed output, outages and restart. Continuous inference
waits for the runtime choice. Development authorized by the October 16 amendment; research-release prerequisites remain.

**Step 4 — Evaluation and delivery.** Resolve MODEL-01, validate continuous operation,
freeze configurations, execute predeclared comparisons on reserved data, report every
outcome/denominator, analyze failures and deliver DEL-02. Changes informed by evaluation
need a separately versioned follow-up experiment. Completion requires reproducibility,
not favorable scores. Development authorized by the October 16 amendment; research-release prerequisites remain.

## Original deliverable traceability

The original client kickoff (`LLMUPEQT3.pdf`, especially slides 5 and 9–18) is design
context. Current user choices above govern implementation; client acceptance is not
invented by this document.

| Original deliverable | Requirement coverage | Stage and current limit |
| --- | --- | --- |
| Data pipeline and feasibility report | SOURCE-01–02, DATA-01, RUN-01 | Steps 1–2; adapters are a foundation. |
| Normalized pairs and chains | DATA-01–03, CLAIM-01 | Step 2; saved CAP graph has no resolved three-message path. |
| Gold benchmark, guide and agreement report | ANN-01, DATA-02–03, EVAL-03 | User-selected silver replacement; human gold is not claimed. |
| Model/metadata baselines and stress tests | EVAL-01–02, QA-01 | Protocol Step 1; experiments Step 4. |
| Safety-oriented evaluation | EVAL-01–03 | Step 4; silver does not prove operational safety. |
| State engine and provenance | CLAIM-01–03, RUN-02–04 | Controlled engine exists; integration Step 3. |
| Tables, figures, docs and pipeline diagram | REQ-01, DEL-01–02 | Requirements Step 1; final report/handoff Step 4. |

## Risks and unresolved choices

- Exact quotations can accompany semantically wrong edits. Keep counterexamples,
  separate review status, and execution disabled throughout Step 1.
- Real sequence coverage may be insufficient. Report missing context and actual
  recovery attempts; never infer completeness to satisfy a quota.
- Agents and mirrored source records are correlated. Preserve configurations,
  disagreements, conservative grouping and honest silver-reference terminology.
- Model/quota unavailability is a checkpointed blocker, not permission to fabricate
  output or skip the ordered gate. One recorded transient retry is the pilot limit.
- Runtime model choice remains Step 4. No hidden spending, permanent service or
  always-on capability is delivered by writing these requirements.
- Step 1 schemas/policies do not authorize the full collector, queue, benchmark or
  live claim revision. Scope changes require a new user instruction.

## Evidence index and glossary

- [Worklog and live tracker](PROJECT_WORKLOG.md)
- [Scheduled execution prompt](PROJECT_WORK_PROMPT.md)
- [Folder map](FOLDER_MAP.md) and [current application](../README.md)
- [Week 6 implementation evidence](../outputs/W6_implementation_notes.md)
- [Frozen silver rubric](../outputs/agent_annotations/RUBRIC_v2.md)
- [Source completeness](../outputs/CAP_source_completeness_notes.md)
- [Exploratory split](../outputs/CAP_event_split_notes.md)
- [Saved replay](../outputs/CAP_decision_replay_notes.md)
- [Fixture adapter limitation](../outputs/explicit_value_adapter_notes.md)
- [Development packet](../outputs/development_packet_notes.md)
- [Structural checker](../outputs/proposal_dry_run_notes.md)
- [Scoped claim definition and validation](../outputs/claim_contract_v1/README.md)
- [Four-source relationship policies](../outputs/source_policies_v1/README.md)
- [Frozen later evaluation protocol](../outputs/evaluation_protocol_v1/README.md)
- [Step 1 closure evidence](../outputs/step1_closure_v1/README.md)

**CAP:** Common Alerting Protocol. **Atomic claim:** one scoped fact. **Silver:**
model-produced reference data. **Provenance:** trace to source and processing history.
**Denominator:** eligible cases counted for a metric. **AppTest:** Streamlit behavior
checks. **Ruff:** Python code-quality checks. **Mypy:** Python type checks. Software
verification does not establish that a model interpretation is true.
