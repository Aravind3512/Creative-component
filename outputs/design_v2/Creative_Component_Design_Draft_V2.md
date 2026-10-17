# Creative Component - Design Draft Version 2

Date: October 16, 2026


## Requirements and Design - Version 2

October 16, 2026 | Design draft

<b>Can Language Models Understand What an Update Actually Changes?</b><br/>Aravind Adari and Sai Ujwal | Team SC CC 1<br/>Client: Mobina Kashaniyan | Iowa State University

1. Purpose and scope

Build a research prototype that identifies the smallest supported change in an updated public-safety message, preserves unaffected claims and history, and defers ambiguous cases. The system records what sources assert and makes every proposed revision traceable to its evidence.

The scope covers U.S. NWS weather alerts, FEMA IPAWS emergency messages, GTFS-Realtime transit alerts and WZDx road events. Production emergency dispatch, multilingual processing and cross-source conflict resolution are outside this design.

Functional requirements

ID | Requirement
--- | ---
FR1 | Ingest or replay all four source families; retain original payloads, source metadata, timestamps and failures.
FR2 | Link source-specific updates conservatively; expose missing predecessors, ambiguous identities and conflicting chronology.
FR3 | Extract scoped claims and propose evidence-supported additions, replacements, retractions or confirmations.
FR4 | Validate proposals against source evidence and exact prior state; apply a permitted batch atomically or preserve prior state.
FR5 | Display sources, proposals, reviews, current state, history and failure reasons through the research dashboard.
FR6 | Compare five revision methods on a frozen benchmark, reporting semantic outcomes and operational failures.
Design principles

- <b>Evidence and scope:</b> a claim binds entity, value, geography, affected scope, validity and source citations. A quotation proves text presence, not semantic correctness.

- <b>Controlled mutation:</b> models propose changes; validated application code owns execution. Unknown context is explicit, and cancellation alone does not imply an all-clear.

- <b>Reproducibility:</b> retain original inputs, configurations, raw model attempts and failures. Reserve evaluation groups before semantic inspection.

<b>Version 2 direction:</b> retain the implemented Python, Streamlit and SQLite prototype, and qualify a private research server with GPU-backed inference. Cloud access is optional. Resource allocation and server deployment are pending.


## 2. Architecture and data

A modular Python application with a bounded worker and explicit trust boundaries

[Vector architecture diagram is authored in build_design.py.]
The dashed boundary shows the planned server/GPU placement. The application, worker and storage already exist locally; remote access and GPU execution require qualification.

Component | Responsibility
--- | ---
Source and admission layer | Bounded capture, decoding and source-policy checks; conservative grouping, exposure tracking and protected-data admission.
Research application | Streamlit inspection and job controls; a persistent queue and bounded worker coordinate extraction, proposal and review.
Model gateway | Schema-constrained open-weight inference, explicit resource limits and retention of raw responses before validation.
Guarded state engine | Check source bindings, scope, external execution permission and expected prior state before producing an atomic update.
Persistence | SQLite jobs, attempts, artifacts, catalogs and before/after history; separate immutable raw files and exposure registry.
Core data contracts

<b>Source document:</b> source/version identity, raw hash and indexed fields. <b>Scoped claim:</b> stable ID, entity, predicate, value, geography, affected scope, validity periods and citations. <b>Research packet:</b> current/predecessor evidence, prior claims and completeness status. <b>Assessment:</b> decision, lifecycle and proposed operations. <b>Review:</b> verdict bound to the exact assessment. <b>Execution permit:</b> authorized method/catalog, packet hash and expected-state hash.

Claim validity describes when an assertion applies; processing timestamps describe when the system recorded it. Keep SQLite on verified local server storage. Consider PostgreSQL only if shared or multi-host access creates a demonstrated need; a migration is not required for the next milestone.


## 3. Processing and interfaces

The model has no direct database-write authority

Revision workflow

- <b>1. Admit input.</b> Verify source provenance, eligible development access and predecessor context. Shared envelopes containing protected records are blocked before delivery.

- <b>2. Extract and propose.</b> Identify scoped claims and the minimal supported operations. Record the exact request, model configuration and raw response before parsing.

- <b>3. Review.</b> Check the proposal against original source fields and prior claims. Bind the verdict to the exact proposal; a separate call is still fallible model review.

- <b>4. Validate.</b> Require an external execution permit, complete required context, correct citations, known scope/time and an exact expected-state match.

- <b>5. Commit.</b> Atomically save the catalog update, before/after history and terminal job outcome. Reject stale or invalid batches without partial mutation.

Decisions and operations

Operations are <b>ADD, REPLACE, RETRACT and CONFIRM</b>. Claim decisions distinguish <b>APPLY</b>, supported named <b>PRESERVE</b>, uncertainty-driven <b>DEFER</b> and <b>NOT_ASSESSED</b>. Alert cancellation/supersession is tracked separately from physical-world claim changes. The preserve-all baseline records <b>INACTION</b>, not a supported preservation judgment.

Interface | Contract
--- | ---
Admission -> queue | A typed ResearchPacket plus external ResearchPermit. Validate packet/prior-state bindings and return a stable job ID.
Worker -> model gateway | Stage, source/prior context, response schema, timeout and raw-response sink; return a validated value or retained failure.
Proposal -> guard -> store | Assessment and source-bound review; produce a copied after-state and commit only if the saved state still matches.
Dashboard -> history/control | Read sources, jobs, attempts, state and transitions; queue work, refresh results and request a bounded stop.
Failure and recovery

Malformed output, unsupported proposals, missing context, timeouts and stale state remain distinct outcomes. Preserve prior state and retain the failure evidence. Duplicate admission does not repeat application; failed stages are not silently resampled. Worker recovery records interruptions, and stop controls prevent the next job from being claimed.

Interfaces are currently internal typed Python calls. The compact model-output interface names supplied targets while the host binds full provenance; it remains experimental. General real-source extraction and target mapping are unfinished. No public REST API is required for this draft.


## 4. Infrastructure and operation

Planned research server and GPU access; optional cloud resources

Resource plan

Request server and GPU access from the client first. If suitable resources are unavailable, approach Dr. Mitra. Prefer a private research host with the application, worker, durable storage and GPU inference runtime. If a scheduled GPU cluster is provided, adapt bounded jobs to that environment. Use cloud resources only when a specific workload requires them.

Resource | Purpose and decisions needed
--- | ---
Research server | Stable experiments and private demonstrations. Confirm operating system, account/access method, session policy and durable storage.
GPU compute | Run open-weight inference and measure capacity. Confirm GPU/VRAM, runtime compatibility, allocation hours and permitted model use.
Storage and backup | Retain approved source bytes, registry snapshots, model attempts and run artifacts. Set quotas and verify backup/restore.
Optional cloud | Additional or fallback compute. Agree provider, data location, access rules, spending limit and shutdown responsibility before use.
Qualification before evaluation

- <b>Establish the environment:</b> record hardware, drivers, Python/dependency versions, model/quantization and exact configuration. Verify private access and storage permissions.

- <b>Run a bounded pilot:</b> use authored or explicitly admitted development data; measure cold/warm completion, per-stage latency, peak memory where observable and failures.

- <b>Select the runtime:</b> retain qwen3:4b as the current development baseline. Evaluate any approved alternative using development evidence; freeze the chosen model and limits before reserved evaluation.

- <b>Start conservatively:</b> one inference request at a time, explicit job/time/input/output limits, no hidden retries or fallback. Increase concurrency only after measurement.

Access and data boundaries

Use an institution-approved private access method. Keep model and database services off public interfaces; if inference runs on another host, define authenticated internal communication first. Transfer only approved data, keep development and sealed evaluation material separate, and verify source hashes and registry snapshots after restore.

Latency, throughput and memory targets will be set after hardware allocation and the capacity pilot. Additional compute can address runtime limits; it does not resolve missing source context, incorrect interpretations or benchmark leakage. This draft specifies the target environment without claiming that access or deployment is complete.


## 5. Evaluation and delivery

Software functionality and research readiness are assessed separately

Method | Comparison purpose
--- | ---
Preserve-all | Leave prior state unchanged to measure preservation and missed required revisions.
Metadata-only | Compare predeclared typed fields; defer changes requiring unmapped language or context.
Direct prompting | Request a scoped revision in one fixed task and apply the common validation boundary.
Structured guarded revision | Use staged extraction, proposal and separate review before guarded replay.
Replace-all, offline | Replace the current catalog aggressively in an isolated comparison to expose over-revision.
Benchmark and measures

Retain the original per-source targets: <b>50 eligible pairs, 10 development groups, 10 reserved groups and 3 sequences of at least 3 versions</b>. Keep correlated/mirrored records in conservative groups. Freeze inputs, methods and runtime before producing two isolated source-only silver-reference passes; preserve disagreements and disclose unresolved exclusions.

Measure decision/operation agreement, intended and applied state agreement, unaffected-claim preservation, unsupported changes, required-change misses, latency and failure rates. Report local update tasks separately from sequential replay. Disclose denominators and undefined metrics; timeouts are failures, not semantic deferrals. Silver references do not establish human-gold accuracy.

Current status

The local application, persistent guarded workflow and five development method paths are implemented. An authored walkthrough exercises 20 source/method combinations, including eight guarded updates. The integrated checkpoint records 875 passing tests plus Ruff and strict Mypy checks; these are software results, not semantic accuracy. Real model attempts have encountered rejected output and review timeouts. Real-source extraction, safe-view/target mapping, benchmark coverage, final references and evaluation remain incomplete.

Next delivery gates

- Obtain resource access and qualify the server/GPU runtime with a reproducible development pilot.

- Complete a source-bound real development workflow and verify rejection/recovery behavior.

- Verify current eligible coverage, freeze the study and produce independent source-only reference passes.

- Run the declared comparisons and deliver the prototype, results, failure analysis and reproducible handoff.

