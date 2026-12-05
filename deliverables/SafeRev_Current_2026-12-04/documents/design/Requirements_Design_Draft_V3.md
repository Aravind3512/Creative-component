# Requirements and Design

Draft Version 3 | Team SC CC 1

Can Language Models Understand What an Update Actually Changes?

Aravind Adari and Sai Ujwal<br/>Client: Mobina Kashaniyan | Iowa State University

1. Expected product and scope

A public, read-only research platform that explains what a public-safety update changes, which source-backed facts remain unchanged, and which judgments are uncertain. A large language model (LLM) annotates changes; a separate LLM pass verifies them; application code controls state updates.

The product combines a Streamlit website, durable source and processing history, bounded collection, and GPU-backed batch analysis on Nova. It records source assertions and evidence; it does not issue official emergency advice or dispatch instructions.

Functional requirements

ID | Required behavior

FR1 | Ingest or replay all four source families. Preserve exact raw bytes, identifiers, source links, schema context and collection failures.

FR2 | Resolve updates conservatively within each source. Retain predecessors, scope and ordering; expose missing context and deduplicate unchanged content.

FR3 | Perform LLM annotation and separate LLM verification for admitted core fields. Distinguish changed, supported preserved and deferred judgments.

FR4 | Require host-owned permission, source/scope checks and an exact prior-state match. Commit supported changes atomically; preserve unaffected state.

FR5 | Provide public overview, alert exploration, change details/history, methods/results and processing status, with traceable evidence and uncertainty.

FR6 | Persist leases, model-stage reservations, raw attempts, failures and outcomes. Recover without repeating completed stages or blindly retrying uncertain calls.

FR7 | Compare five declared methods on frozen eligible data. Deliver evaluation results, limitations, an installable package and reproducible operating instructions.

Quality and boundaries

Use typed Python contracts, bounded HTTP decoding, versioned schemas and modular source adapters. Separate public reads from operator writes; retain evidence and verify backup/restore. Execution must respect explicit resource, request, byte and call limits.

Initial operational scope is structured core-field revision from U.S. public sources, not unrestricted text-fact extraction. Cross-source conflict resolution, multilingual processing and production emergency response are excluded. Free web hosting may require idle wake-up; data persistence must not depend on the web process.

# 2. Architecture and data

Separate collection, durable storage, scheduled GPU work and public presentation.

[Vector architecture diagram embedded in the PDF.]

Target topology. Solid arrows carry data; dashed arrows submit or allocate work. The Nova worker uses outbound HTTPS; Streamlit reads only the published projection.

Source domains and initial field coverage

Source | Core fields and required scope

NWS weather / CAP | Event, severity, urgency, certainty, effective time and expiry; provider, area, references and lifecycle. Require the bound CAP body.

FEMA IPAWS archive / CAP | The same CAP fields and context; retain archive status and publication delay.

MBTA / GTFS-Realtime | Cause, effect and active periods; informed entities, service scope and version identity.

Iowa / WZDx | Vehicle impact, event status and start/end; event identity, road names, direction and geometry.

NWS: National Weather Service. FEMA: Federal Emergency Management Agency. IPAWS: Integrated Public Alert and Warning System. CAP: Common Alerting Protocol. GTFS: General Transit Feed Specification. MBTA: Massachusetts Bay Transportation Authority. WZDx: Work Zone Data Exchange.

<b>Observation:</b> identity, raw hash, scoped core values, lifecycle, predecessors and blockers. <b>Fact:</b> field/value, entity, scope, validity and evidence. <b>Work:</b> selected source, prior state, lease and external permission.

<b>Attempt:</b> exact input/configuration, raw output and completion evidence. <b>Review:</b> verdict bound to the annotation. <b>Transition:</b> before/after state and outcome. Keep source, collection, analysis and validity clocks distinct.

# 3. Processing and recovery

Models supply judgments; validated host code owns mutation and publication.

[Vector processing diagram embedded in the PDF.]

Decision rules

Annotation uses admitted evidence, predecessors and exact prior state. Separate verification checks the evidence and candidate without the annotator's reasoning. Retain both raw responses before parsing; bind verification to the exact annotation.

The host checks identity, context, values, geography, validity, permission and expected state. <b>APPLY</b> records a supported change; <b>PRESERVE</b> supports a named unchanged fact; <b>DEFER</b> retains uncertainty. Rejection, failure and <b>NOT_ASSESSED</b> remain distinct.

Research operations: ADD, REPLACE, RETRACT and CONFIRM. Retraction needs explicit admitted support. Omission, expiry or cancellation never imply the opposite fact or all-clear. INACTION is not supported preservation.

Failure and recovery behavior

Condition | Required response

Duplicate / missing context | Skip unchanged content; defer ambiguous identity or scope and retain prior values. A genuine later reversion remains new work.

Invalid / disputed output | Retain attempts and verdicts. Reject or defer without partial mutation.

Interrupted / uncertain stage | Reuse validated stages only with identical inputs/configuration. Keep partial bytes; reconcile uncertain completion before redispatch.

Stale state / unavailable service | Reject stale leases or prior-state mismatches. Keep pending work and the last valid publication; show stale or unconfirmed status.

# 4. Public interface and operation

A readable public website with a separate private operating boundary.

[Vector interface diagram embedded in the PDF.]

Conceptual layout; public views have no execution or private-data controls.

Public navigation

View | Visitor can inspect

Overview | Source coverage, recent changes, pending work and the last successful publication.

Alert explorer | Filter/search by source and alert identity; distinguish current feeds from archive observations.

Change details / history | Before, source-now and recorded values; evidence, scope, lifecycle, separate verification and retained versions.

Methods and results | Declared methods, eligible evaluation results, denominators, exclusions and limitations; mark unrun work explicitly.

Processing status | Pending/completed/deferred/rejected/failed work, last successful analysis and unconfirmed or overdue runs.

Access and runtime qualification

Streamlit Community Cloud receives only a sanitized runtime export and public read credential. Operator credentials and row-level policies protect private storage/publication. Keep raw attempts, protected evaluation data and model endpoints outside the public host.

An operator uses SSH to submit finite Nova Slurm jobs; the allocated worker uses the qualified local model and outbound HTTPS, then releases its GPU. Confirm account/partition, GPU memory, existing model, network and storage access. Verify Linux startup, bounded completion and recovery; pin settings and limits. An intake lease never permits inference. No automatic model download or hidden fallback.

# 5. Intermediate steps and acceptance

Implement complete, inspectable increments; verify product behavior and research readiness separately.

Step | Intermediate deliverable | Completion evidence

1. Durable execution | Connect raw vault/intake to hosted stage reservations, catalog and transition history. | Atomic commit, lease protection, unchanged-input recovery and backup/restore checks.

2. Source integration | Connect bounded collectors and all four source-specific context/field adapters. | Raw-byte provenance, duplicate/order tests, missing-context cases and explicit archive labeling.

3. Nova qualification | Prepare the approved environment, pinned runtime and bounded job submission package. | Installed-package startup, measured resource fit, completed stages and verified shutdown.

4. Real revision path | Connect LLM annotation, separate verification and host checks to admitted observations. | Traceable real outcomes; unsupported, stale, interrupted and uncertain-completion cases preserve state.

5. Public release | Connect the five views to safe published results; prepare the reviewed hosting export. | Read-only permission tests, actual-host smoke checks, clear status, source links and publication recovery.

6. Evaluation and handoff | Freeze eligible comparisons; deliver results, limitations, package and operating instructions. | Declared denominators, retained failures, protected-data compliance and reproducible artifacts.

Evaluation contract

Compare <b>preserve-all</b>, <b>metadata-only</b>, <b>direct prompting</b>, <b>structured guarded revision</b> and <b>replace-all in isolated offline evaluation</b>. Keep local update tasks separate from sequential replay.

Retain per-source targets of <b>50 eligible pairs, 10 development groups, 10 reserved groups and 3 sequences of at least 3 versions</b>. Group correlated/mirrored records conservatively and reserve them before semantic inspection. Keep reserved material sealed until frozen admission prerequisites pass. Two isolated source-only LLM passes produce silver references; preserve disagreements and exclusions. No human annotation pipeline is required.

Report decision/operation agreement, intended versus applied state, unaffected-fact preservation, unsupported changes, missed required changes, completion/failure rates, latency and observed memory. Disclose denominators and undefined measures. Silver labels, model agreement and passing software tests do not establish independent semantic accuracy.

Release acceptance and current readiness

Accept the live product only after a usable URL, all-source admitted processing, separate verification, guarded history, public/private permission checks and restart recovery are demonstrated. Accept research results only with frozen eligible inputs and explicit coverage/reference accounting; incomplete gates remain open.

Local UI, authored workflow, raw-vault/intake preparation and installable packaging have software checks. Hosted execution integration, live collectors, Nova qualification, public deployment and final evaluation remain unfinished. Deliver the application, evaluation/exclusions, configuration manifests, test evidence and reproducible setup/recovery instructions.
