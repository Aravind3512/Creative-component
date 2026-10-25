# Demo 2 content base — SC_CC_1

**Project:** Can Language Models Understand What an Update Actually Changes?

**Presentation date:** Tuesday, October 27, 2026

**Content verified through:** October 24, 2026; refresh evidence before presenting

**Presenters:** Sai Ujwal, followed by Aravind Adari

**Format:** Markdown content draft; slide artwork and final deck are not created yet

**Preparation baseline:** 25:00, including a 2:40 demonstration

**Required delivery route:** 20:00, omitting four explicitly marked extension slides

**Future submission filename:** `SC_CC_1_demo2_slides.pdf` or `SC_CC_1_demo2_slides.pptx`

## Authoring and delivery rules

- Render only **On-slide bullets** and the specified visual on each slide.
- Keep speaker cues, citations, timing and production instructions off the slide canvas.
- Use one principal message per slide; explain the visual rather than reading bullets.
- Sai Ujwal presents Slides 01–12. Aravind Adari presents Slides 13–24.
- Use exactly one handoff: after Slide 12, at 10:00 in the required route or 12:30 in the preparation baseline.
- Sai introduces himself and names the team on Slide 01; Aravind briefly introduces himself on Slide 13. No additional speaker switches are needed.
- Presenting a component does not imply sole development ownership. Contribution credits follow the reports, with shared review acknowledged.
- Omit Slides **08, 10, 17 and 20** for the 20-minute route. Each contributes 1:15 of optional explanation; neither presenter loses more speaking time than the other.
- Keep the demonstration at 2:40 in both routes; hard stop at 3:00.
- Treat all times as rehearsal targets, not measured speaking performance. Rehearse the required route toward 18:30–19:00 if the 20-minute slot must also absorb delays or questions.
- Keep additional technical detail after **Thank You / Questions**. Backup material is not included in either timed route.
- Use business-casual dress; verify the local display, demo fallback and presenter handoff before the session.
- Do not accelerate a 25-minute talk into a 20-minute slot. Use the explicit cut plan.

## Timing and order

| Slide | Topic | Speaker | Duration | 20-minute route | 25-minute baseline |
| --- | --- | --- | --- | --- | --- |
| 01 | Title and team | Sai Ujwal | 0:30 | 00:00–00:30 | 00:00–00:30 |
| 02 | The decision problem | Sai Ujwal | 0:45 | 00:30–01:15 | 00:30–01:15 |
| 03 | Demo 1 boundary and new scope | Sai Ujwal | 0:45 | 01:15–02:00 | 01:15–02:00 |
| 04 | Current architecture | Sai Ujwal | 1:15 | 02:00–03:15 | 02:00–03:15 |
| 05 | Four source interpretations | Sai Ujwal | 1:00 | 03:15–04:15 | 03:15–04:15 |
| 06 | Capture and provenance | Sai Ujwal | 1:00 | 04:15–05:15 | 04:15–05:15 |
| 07 | Relationship graph design | Sai Ujwal | 1:15 | 05:15–06:30 | 05:15–06:30 |
| 08 | Historical graph findings | Sai Ujwal | 1:15 | Extension — omit | 06:30–07:45 |
| 09 | Scoped claim representation | Sai Ujwal | 1:15 | 06:30–07:45 | 07:45–09:00 |
| 10 | Selected-feature admission | Sai Ujwal | 1:15 | Extension — omit | 09:00–10:15 |
| 11 | Real WZDx example | Sai Ujwal | 1:15 | 07:45–09:00 | 10:15–11:30 |
| 12 | Comparison and deferral rules | Sai Ujwal | 1:00 | 09:00–10:00 | 11:30–12:30 |
| 13 | Annotation and verification | Aravind Adari | 0:55 | 10:00–10:55 | 12:30–13:25 |
| 14 | Execution authority | Aravind Adari | 0:55 | 10:55–11:50 | 13:25–14:20 |
| 15 | Persistence and recovery | Aravind Adari | 0:45 | 11:50–12:35 | 14:20–15:05 |
| 16 | Actual model findings | Aravind Adari | 1:00 | 12:35–13:35 | 15:05–16:05 |
| 17 | Five comparison methods | Aravind Adari | 1:15 | Extension — omit | 16:05–17:20 |
| 18 | Outcome scoring | Aravind Adari | 0:50 | 13:35–14:25 | 17:20–18:10 |
| 19 | Demonstration | Aravind Adari | 2:40 | 14:25–17:05 | 18:10–20:50 |
| 20 | Major defects corrected | Aravind Adari | 1:15 | Extension — omit | 20:50–22:05 |
| 21 | Development and verification practices | Aravind Adari | 0:45 | 17:05–17:50 | 22:05–22:50 |
| 22 | Current state and bottlenecks | Aravind Adari | 0:50 | 17:50–18:40 | 22:50–23:40 |
| 23 | Remaining-work timeline | Aravind Adari | 1:10 | 18:40–19:50 | 23:40–24:50 |
| 24 | Thank You / Questions | Aravind Adari | 0:10 | 19:50–20:00 | 24:50–25:00 |

**Equal participation:** 10:00 each in the required route; 12:30 each in the preparation baseline. Questions follow the main talk unless the instructor includes them inside the slot.

---

## Slide 01: Can Language Models Understand What an Update Actually Changes?

**Presenter:** Sai Ujwal

**Duration:** 0:30 — CORE

**Purpose:** Establish the team and the specific focus of Demo 2.

### On-slide bullets

- Demo 2: progress beyond the controlled prototype
- SC_CC_1 · Sai Ujwal · Aravind Adari
- October 27, 2026

### Speaker cues

- Introduce yourself and name Aravind as the second presenter.
- State that this presentation focuses on new engineering and research progress, not the project's full origin story.
- Briefly acknowledge shared implementation and review. Detailed, report-backed contribution credits are in Backup 11.

### Visual placeholder

- Clean title treatment; a small source-document-to-revised-claim motif. Avoid an unexplained emergency-response photograph.

### Evidence

- [Project state](../../docs/project/STATE.md).
- Week 6 and Week 8 contribution reports: see [Backup 11](#backup-11-contribution-credits-and-client-communication).

---

## Slide 02: Decide what an update supports changing

**Presenter:** Sai Ujwal

**Duration:** 0:45 — CORE

**Purpose:** Give the minimum problem statement needed for the new work.

### On-slide bullets

- Identify the claims supported for revision.
- Preserve unaffected information.
- Defer when evidence, scope or context is insufficient.

### Speaker cues

- A newer message can change one detail while leaving other facts untouched.
- Explain why summarizing the new message is easier than deciding which stored facts it should modify.
- Define a claim as one stored assertion. Do not introduce the full schema here; Slide 09 handles representation.

### Visual placeholder

- One update beside three claim cards: change, preserve, unresolved. Label this conceptual illustration as authored.

### Evidence

- [Requirements: intended system and boundaries](../../docs/PROJECT_REQUIREMENTS.md).

---

## Slide 03: Demo 1 established a controlled revision boundary

**Presenter:** Sai Ujwal

**Duration:** 0:45 — CORE

**Purpose:** Establish the baseline once, then move to subsequent work.

### On-slide bullets

- Four seeded zone claims; one explicitly targeted change.
- Typed proposals, atomic validation and successful-run history.
- Live NWS ingestion remained a separate path.

### Speaker cues

- Recall the single example: Zone A became OPEN while B/C/D remained CLOSED.
- The user inspected the proposal before applying it. Invalid operations left the original state unchanged; the narrow deterministic fallback was explicit rather than automatic.
- That was a controlled state demonstration, not reconstruction of real alert history. Everything from the next slide onward concerns later development.

### Visual placeholder

- Compact before/after strip for Zones A–D, beside a small “Demo 1 baseline” label. Do not repeat this example elsewhere in the main talk.

### Evidence

- [Original Demo 1 README](https://github.com/Aravind3512/Creative-component/blob/5b5db3b8db26ad53681c4437cbe8882763ee612a/README.md).
- [Historical foundation and subsequent milestones](../../docs/PROJECT_WORKLOG.md).

---

## Slide 04: The application now exposes a staged research workflow

**Presenter:** Sai Ujwal

**Duration:** 1:15 — CORE

**Purpose:** Give the audience a map for the technical discussion.

### On-slide bullets

- Capture → relate → compare → assess → guard.
- Preserve evidence and outcomes at each stage.
- Inspect results through the local research interface.

### Speaker cues

- Source adapters and immutable captures establish the input. Relationship checks identify candidate predecessors. Scoped comparison identifies the fields requiring assessment.
- Model stages and deterministic execution are separate responsibilities. SQLite records jobs, attempts and transitions; Streamlit exposes the evidence.
- In the final diagram, distinguish implemented source/software paths from authored or simulated paths and the incomplete real-model integration. A single solid end-to-end arrow would overstate current readiness.
- The system is a bounded local research application; the scheduled development chat is not a deployed feed-monitoring worker.

### Visual placeholder

- Architecture figure with five boxes and a persistent-evidence rail. Solid lines: demonstrated source/software path; amber: supplied/simulated demonstrations; dashed lines: incomplete real-model route. Include a small legend.

### Evidence

- [Integrated workflow](../../docs/INTEGRATED_WORKFLOW.md).
- [Current architecture and later additive boundaries](../../docs/project/ARCHITECTURE.md).
- [Research contracts](../../src/saferev/research_contract.py), [store](../../src/saferev/research_store.py), [worker](../../src/saferev/research_worker.py).

---

## Slide 05: Four source families require different interpretations

**Presenter:** Sai Ujwal

**Duration:** 1:00 — CORE

**Purpose:** Explain why one generic text-difference rule was insufficient.

### On-slide bullets

- NWS/IPAWS: references, identity and cancellation lifecycle.
- GTFS-Realtime: alert selectors and separate active periods.
- WZDx: event identity, geometry, direction and source clocks.

### Speaker cues

- The workspace expanded to weather, archived emergency, transit and road-work records.
- CAP can declare predecessor references. Snapshot feeds require their own publisher/entity, ordering and context checks; repeated snapshots are not automatically revisions.
- Preserve disjoint transit periods and road-work scope rather than flattening them into a single universal fact.
- FEMA IPAWS is an archive in this application. Configurable agency feeds and visible timestamps clarify geographic coverage and freshness.

### Visual placeholder

- Four source icons feeding three policy lanes: CAP (two families), transit and road work. Put the differing identity/scope fields inside each lane.

### Evidence

- [Adapters](../../src/saferev/sources.py), [transit parser](../../src/saferev/transit.py).
- [Four-source policy definitions](../source_policies_v1/README.md).
- [Current application usage](../../README.md).

---

## Slide 06: Every comparison begins with traceable source bytes

**Presenter:** Sai Ujwal

**Duration:** 1:00 — CORE

**Purpose:** Explain the evidence and dataset-management design.

### On-slide bullets

- Immutable captures, checksums and bound receipts.
- Bounded collection with explicit failure records.
- Version, exposure and group-assignment tracking.

### Speaker cues

- Retain original source data before interpretation; bind derived records to the capture and transformation that produced them.
- Finite collection cards constrain endpoints, windows and aggregate resource use. Current transport decoding is output-bounded; older frozen APIs remain for historical reproduction.
- Conservative grouping and exposure records protect development/reserved separation. Syntactic validity and collection success do not automatically grant benchmark eligibility.
- The raw-source store, dataset registry and model-attempt ledger have different roles; avoid calling all three a single “database.”

### Visual placeholder

- Evidence chain: request → raw bytes → checksum/receipt → normalized version → registry group. Show a failed attempt retained beside the successful path.

### Evidence

- [Capture guard](../../src/saferev/capture_guard.py), [receipt binding](../../src/saferev/capture_binding.py).
- [Registry](../../src/saferev/group_registry.py), [membership](../../src/saferev/membership.py).
- [Bounded HTTP amendment](../bounded_decode_fix_v1/README.md).

---

## Slide 07: Relationship graphs expose missing and conflicting history

**Presenter:** Sai Ujwal

**Duration:** 1:15 — CORE

**Purpose:** Make the chain/graph contribution explicit.

### On-slide bullets

- Nodes represent source-specific message versions.
- Edges record candidate predecessor relationships.
- Diagnose gaps, conflicts, branches, merges and cycles.

### Speaker cues

- Resolve CAP references using source, sender, identifier and timestamp; wording similarity alone does not create an edge.
- The common inspector retains contexts and uncertainty. Source-specific policies determine which snapshot relationships can be supplied.
- Missing direct context and missing older ancestry are distinct. A resolved pair is not necessarily a complete chain.
- A deterministic path selector handles sequences of at least three supplied versions, but gives no automatic real sequence credit. Only authored cases demonstrate some graph shapes.
- The UI provides relationship tables and diagnostic exports; do not describe it as an already-rendered interactive node-link visualization.

### Visual placeholder

- Small authored graph: one resolved edge, one missing predecessor, one branch. Clearly label the graph “illustrative structure,” not a reconstructed real chain.

### Evidence

- [Reference resolver](../../src/saferev/chains.py), [ancestry manifest](../../src/saferev/source_manifest.py).
- [General chain inspector](../../src/saferev/revision/chains.py), [sequence selector](../../src/saferev/sequence_paths.py).
- [Source-protocol UI](../../src/saferev/ui/protocol_inspection.py).

---

## Slide 08: The original corpus revealed a coverage limitation

**Presenter:** Sai Ujwal

**Duration:** 1:15 — EXTENSION; omit in the 20-minute route

**Purpose:** Present concrete historical graph findings without generalizing them to today's entire collection.

### On-slide bullets

- 113 saved CAP records; 15 candidate links.
- Seven pairs retain incomplete declared ancestry.
- No resolved three-message path in that corpus.

### Speaker cues

- This is the historical original CAP audit: 65 locally classified IPAWS and 48 NWS records; eight Update links and seven Cancel links.
- Ten header-only cancellations now parse. Cancellation remains a lifecycle signal; it does not establish reopening or an all-clear.
- Saved-envelope and archive recovery attempts did not recover the missing exact predecessor bodies. A reference mentioning an identifier is not the body itself.
- Conservative review groups support leakage control, but are not verified incident identities. Later WZDx evidence is reported separately rather than added to this old graph count.

### Visual placeholder

- Three metric cards plus a missing-parent fragment. Use a visible “historical saved CAP corpus” caption; no success percentage.

### Evidence

- [CAP audit](../CAP_cancellation_audit.json), [completeness summary](../CAP_source_completeness_groups.json).
- [Recovery notes](../CAP_saved_envelope_recovery_notes.md), [archive-probe notes](../CAP_official_archive_probe_notes.md).

---

## Slide 09: Claims now carry identity, scope and validity

**Presenter:** Sai Ujwal

**Duration:** 1:15 — CORE

**Purpose:** Explain the central representation decision.

### On-slide bullets

- Bind entity, predicate and value.
- Retain geography, affected scope and validity periods.
- Separate lifecycle, current claims and retained history.

### Speaker cues

- A road-work assertion concerns a particular publisher/event, location and direction, not every road or every time.
- The additive ScopedClaim contract preserves citations and source versions, and leaves unknown dimensions explicit. It does not silently migrate old unscoped artifacts.
- Content and provenance are different: a new capture or citation can update support without changing the scoped factual content.
- Distinguishing alert cancellation from incident truth prevents a withdrawn notice from automatically reopening a road.

### Visual placeholder

- One annotated claim card with identity, value, location/direction, time and evidence fields. Use a supplied authored example; reserve the actual real values for Slide 11.

### Evidence

- [Scoped contract](../../src/saferev/claim_contract.py), [contract evidence](../claim_contract_v1/README.md).
- [Authored scoped comparison](../../src/saferev/revision/comparison.py).

---

## Slide 10: Safe views prevent protected sibling records from leaking

**Presenter:** Sai Ujwal

**Duration:** 1:15 — EXTENSION; omit in the 20-minute route

**Purpose:** Explain a real admission challenge and the selected-feature design response.

### On-slide bullets

- A feed capture may contain protected sibling records.
- Deliver one eligible feature with necessary context.
- Bind selection, transformation and current custody.

### Speaker cues

- The earlier full-envelope loader correctly denied a development example because that envelope also held protected material. This was a guard working, not a reason to remove the guard.
- The later view protocol binds parent capture hash, original feature selection, provider/event identity, transformation code and derived bytes.
- Admission rechecks membership and custody. A view is not automatically a certified pair; pair eligibility adds its own index/group/receipt/adjacency/policy proof.
- The selected view supports bounded development inspection. It does not open reserved evaluation data or authorize arbitrary real uploads.

### Visual placeholder

- Full feed envelope with one permitted feature selected; sibling records remain outside the delivered view. This represents dataset exposure protection, not redaction of private personal information.

### Evidence

- [Feature projection](../../src/saferev/source_views/wzdx.py), [admission](../../src/saferev/source_views/admission.py), [pair certification](../../src/saferev/source_views/pair.py).
- [Admission regressions](../../tests/test_view_admission.py), [actual pair certificate](../wzdx_pair_certificate_v1/actual_result.json).

---

## Slide 11: A real road-work pair separates change from uncertainty

**Presenter:** Sai Ujwal

**Duration:** 1:15 — CORE

**Purpose:** Provide one concrete real-data example for the research design.

### On-slide bullets

- Two scheduled-date fields changed.
- Vehicle impact remained unchanged.
- Missing event status remained unresolved.

### Speaker cues

- Use the retained Iowa DOT IA-92 eastbound example. Only an admitted selected feature enters this comparison.
- Scheduled start: October 19, 13:00 UTC → October 14, 13:00 UTC. Scheduled end: October 22, 23:00 UTC → October 16, 23:00 UTC. Both are estimated dates in 2026; say “moved earlier,” not “extended.”
- Vehicle impact is `all-lanes-open` in both observations. Event status is absent in both; the application does not infer it from those fields.
- Six observations contained two distinct versions, producing one certified bounded real development pair. This is a source-field comparison and readable report, not an actual LLM revision or a complete three-version chain.

### Visual placeholder

- Before/after four-row table using the exact saved values. Teal: unchanged impact; amber: unknown status; neutral highlight: the two differing dates. Keep UTC and “estimated” visible.

### Evidence

- [Actual readable source report](../readable_change_report_v1/real_source_report.md).
- [Domain mapper](../../src/saferev/source_views/domain.py), [report exporter](../../src/saferev/source_views/report.py).
- [Pair certificate](../wzdx_pair_certificate_v1/actual_result.json).

---

## Slide 12: A field difference is a candidate, not permission to execute

**Presenter:** Sai Ujwal

**Duration:** 1:00 — CORE; includes the only speaker handoff

**Purpose:** Explain the comparison rules and close the source-focused half.

### On-slide bullets

- Compare unique identities and compatible scopes.
- Keep missing fields and uncertain correspondence unresolved.
- Require additional evidence before real state changes.

### Speaker cues

- Compare values, activity and validity separately. Changed scope or geometry can invalidate correspondence rather than justify replacing a claim.
- A missing current claim does not mean RETRACT; an unmatched claim is only a new candidate until its meaning and identity are established.
- The real mapping retains unknown older ancestry and applicability. The readable report is useful even when execution must remain disabled.
- **Handoff:** “These comparisons identify what needs assessment. Aravind will now explain how proposals are verified, guarded and evaluated.”

### Visual placeholder

- Three-way decision junction: compared change candidate / same compared content / unresolved. All remain upstream of execution.

### Evidence

- [Comparison implementation](../../src/saferev/revision/comparison.py), [bounded real-domain comparison](../../src/saferev/source_views/domain.py).
- [Domain regressions](../../tests/test_wzdx_domain.py).

---

## Slide 13: Annotation and verification have separate responsibilities

**Presenter:** Aravind Adari

**Duration:** 0:55 — CORE

**Purpose:** Explain the model-stage design without claiming completed real operation.

### On-slide bullets

- Annotation proposes scoped changes or preservation.
- Verification checks source evidence and the candidate.
- Retain raw outputs, disagreements and uncertainty.

### Speaker cues

- Briefly introduce yourself. Your documented emphasis includes provenance, dataset preparation and safeguards; this presentation section explains the team's integrated execution/evaluation work.
- The native route has two model stages. Verification receives the source facts and candidate while withholding annotation reasoning.
- Separate verification can disagree but cannot silently repair the first result. The older general pipeline can also have a separate extraction stage; avoid calling every historical interface identical.
- Completed authored operation and incomplete real operation are distinguished in Slide 16.

### Visual placeholder

- Annotation and verification boxes with separate input arrows. Both raw outputs enter an evidence store; neither has a direct arrow granting execution authority.

### Evidence

- [Native model contracts](../../src/saferev/research_native.py), [verification transform and budgets](../../src/saferev/model_runtime/budget.py).
- [Domain workflow](../../src/saferev/source_views/workflow.py).

---

## Slide 14: External permits authorize; deterministic guards enforce

**Presenter:** Aravind Adari

**Duration:** 0:55 — CORE

**Purpose:** Explain the actual authority and transaction boundary.

### On-slide bullets

- Bind permit, source context and expected prior state.
- Reject unsupported, stale or inconsistent batches.
- Commit state and history atomically.

### Speaker cues

- The model may propose an operation; it cannot grant itself an execution permit.
- Research replay requires the externally bounded LOCAL_RESEARCH authorization and source/review/state checks. One failed operation rejects the batch.
- Compare the complete expected catalog immediately before commit. This prevents an old proposal from overwriting a newer state.
- The generic guarded executor is tested on authored paths. The current real domain-specific workflow remains assessment-only with application disabled.

### Visual placeholder

- Permit + proposal + review + expected-state checks entering one gate; pass to an atomic state/history transaction or reject with unchanged state.

### Evidence

- [Guarded research contracts](../../src/saferev/research_contract.py), [transactional store](../../src/saferev/research_store.py).
- [Pipeline guard regressions](../../tests/test_research_pipeline.py), [domain route restrictions](../../tests/test_domain_workflow.py).

---

## Slide 15: Recovery preserves evidence without repeating completed work

**Presenter:** Aravind Adari

**Duration:** 0:45 — CORE

**Purpose:** Explain persistent execution behavior and its practical value.

### On-slide bullets

- Reuse validated stages after restart.
- Retain interrupted responses and terminal failures.
- Prevent duplicate application and automatic resampling.

### Speaker cues

- SQLite stores queued jobs, attempts, raw chunks, artifacts and before/after history. Bounded foreground workers provide queue, run, stop and refresh controls.
- A validated stage is reused; a partial failed attempt is retained rather than retried automatically.
- A saved real-view software walkthrough used simulated stages, ended DEFERRED and retained the same catalog. Its separate-process resume repeated no stages; this demonstrates software recovery, not successful real inference.

### Visual placeholder

- One job interrupted between two stages, then resumed from its stored artifact. Show the attempt count staying unchanged for the completed stage.

### Evidence

- [Store recovery](../../src/saferev/research_store.py), [worker](../../src/saferev/research_worker.py).
- [History UI](../../src/saferev/ui/domain_history.py), [recovery tests](../../tests/test_domain_workflow.py).

---

## Slide 16: Experiments exposed both runtime and reliability limits

**Presenter:** Aravind Adari

**Duration:** 1:00 — CORE

**Purpose:** Present the actual model findings, including negative outcomes.

### On-slide bullets

- Authored: two cases completed; one wrong proposal was blocked.
- Real input: annotation timed out; verification never started.
- Cloud probe: authentication failed before usable model output.

### Speaker cues

- **O1:** Two authored cases completed four actual calls. In one unchanged-content case the model proposed REPLACE and verification said SUPPORTED; the host rejected the non-executable proposal. Completion and agreement did not establish correctness.
- **Q2:** The real input fit the 8,192-token context, but annotation timed out around 180 seconds with zero response bytes. The verifier and control case were not dispatched.
- **C2:** HTTP 401 was an authentication outcome, not a model-speed measurement. The failed protocol stays stopped; accounting needs supported resolution before a new experiment.
- Do not average these into an accuracy or speed chart: their inputs, routes and outcome types differ.

### Visual placeholder

- Three outcome cards labeled “actual authored operation,” “actual real-input timeout,” and “actual authentication failure.”

### Evidence

- [O1 actual summary](../week_one_operational_o1/summary.json).
- [Q2 actual summary](../week_one_context_q2/summary.json).
- [C2 actual result](../ollama_cloud_c2_connectivity_v1/result.json).

---

## Slide 17: Five methods test different revision strategies

**Presenter:** Aravind Adari

**Duration:** 1:15 — EXTENSION; omit in the 20-minute route

**Purpose:** Explain the experimental comparison design.

### On-slide bullets

- Conservative baselines: preserve-all and metadata-only.
- Model methods: direct prompting and structured proposals.
- Aggressive baseline: isolated offline replace-all.

### Speaker cues

- Preserve-all exposes missed required updates; metadata-only tests what bounded source-field differences can support without semantic mapping.
- Direct and structured intentions share guarded execution, allowing the study to examine proposal structure without changing the safety boundary.
- Replace-all constructs a separate aggressive comparison result rather than replacing the shared research catalog.
- The integrated authored walkthrough exercised 20 source/method combinations, including eight bounded applied fixture updates. Those were deterministic development demonstrations, not actual model study scores.
- Runnable methods exist; the final method/input/runtime/reference freeze and fixed study remain incomplete.

### Visual placeholder

- Five compact strategy cards across conservative → model-based → aggressive, with an “offline only” badge on replace-all.

### Evidence

- [Implemented workflow and method behavior](../../docs/INTEGRATED_WORKFLOW.md).
- [Development fixtures](../../src/saferev/research_demo.py), [method execution](../../src/saferev/research_worker.py).

---

## Slide 18: Preservation alone can hide a failed revision

**Presenter:** Aravind Adari

**Duration:** 0:50 — CORE

**Purpose:** Explain what the newer scoped scorecard measures.

### On-slide bullets

- Measure required changes and unaffected claims separately.
- Distinguish intended edits from recorded state.
- Count rejected, failed and unrun cases.

### Speaker cues

- A method that changes nothing can preserve every unaffected claim while missing the intended update.
- Compare explicit scoped content, including geography, time and activity, using stable supplied claim IDs. A provenance refresh is not automatically a factual change.
- Failed/unrun after-states are unmeasured; zero denominators remain undefined. An unchanged state following rejection is not silently called successful execution.
- The next slide demonstrates supplied authored profiles. The scorer itself makes no inference or execution call.

### Visual placeholder

- Three metric groups: required change achieved; unaffected content retained; outcome status/coverage. Keep example numbers for the live demonstration rather than duplicating them here.

### Evidence

- [Scoped scorecard](../../src/saferev/revision/scorecard.py), [UI](../../src/saferev/ui/scoped_scorecard.py).
- [Profile evidence and limitations](../scoped_outcome_scorecard_v1/README.md).

---

## Slide 19: Demonstration — inspect, compare and explain restraint

**Presenter/operator:** Aravind Adari

**Duration:** 2:40 — CORE; hard stop at 3:00

**Purpose:** Show current working behavior without relying on fresh inference.

### On-slide bullets

- Inspect a saved real WZDx comparison.
- Contrast supplied authored scorecard profiles.
- Inspect a retained real-input model failure.

### Demonstration sequence

| Elapsed | Action | What the audience should see |
| --- | --- | --- |
| 0:00–0:20 | Open the prepared Development fields result or saved readable report. | Actual saved Iowa DOT input; source identity and observation scope. |
| 0:20–1:05 | Point to the two date differences, unchanged impact and missing status. | A bounded source comparison; no inferred reopening or executed edit. |
| 1:05–1:55 | Open Scoped outcome scorecard; contrast Preserve everything with Expected outcomes. | Authored profiles: preserve-all retains 5/5 unaffected claims but achieves 0/1 required changes; expected supplied outcomes achieve 1/1. These are not LLM scores. |
| 1:55–2:25 | Open the saved Q2 failure inspection/history. | Actual real-input timeout; zero response bytes; verification not dispatched; catalog unchanged. |
| 2:25–2:40 | Return to the deck. | One sentence on the demonstrated boundary; no new inference or retry. |

### Speaker cues

- State the evidence type when switching views: **real source comparison → authored scorecard → actual saved model failure**.
- Preload any current-custody verification before presenting; the saved source-view check has taken about 66 seconds. Do not let that consume the live-demo budget.
- If preloading fails or source admission is no longer valid, use the saved report and clearly dated screenshots. Do not weaken a guard to make the demo work.
- This is the current software demonstration, not a claim that a live LLM successfully revised this real pair.

### Visual placeholder

- Three prepared screenshots/tabs with evidence-type labels. Capture them later from the exact allowed views; no new screenshot or video is claimed in this draft.

### Evidence

- [Saved real report](../readable_change_report_v1/real_source_report.md).
- [Inspection/reproduction guide](../../docs/maintenance/LOCAL_INSPECTION_REPRODUCTION.md).
- [Scorecard profiles](../scoped_outcome_scorecard_v1/README.md), [actual Q2 outcome](../week_one_context_q2/summary.json).

---

## Slide 20: High-risk defects led to specific design changes

**Presenter:** Aravind Adari

**Duration:** 1:15 — EXTENSION; omit in the 20-minute route

**Purpose:** Give three concrete problem → fix → protection examples.

### On-slide bullets

- Registry race → pinned heads and compare-and-swap.
- Decompression overflow → output-bounded decoding.
- Truncated gzip → explicit completion checks.

### Speaker cues

- A concurrent registry writer could previously enter after screening but before the digest pin. The correction binds screening, access and commit heads; deterministic interleaving tests reproduce the trigger.
- A small compressed payload expanded before the retained-byte cap. The new decoder bounds output during decompression; it also rejects incomplete or trailing encoded data.
- One integration fix retained pending byte charges when HTTPX buffering discarded a failed prefix, preventing failed requests from freeing capacity.
- These were synthetic reproductions and targeted regressions. Do not claim an observed production contamination or out-of-memory incident. The complete defect/limitation register is Backup 07.

### Visual placeholder

- Three-row problem/fix/protection graphic; one small decompression illustration. Cite the retained reproducer, not a fabricated live incident.

### Evidence

- [Registry correction](../registry_race_fix_v1/verification.json), [membership regressions](../../tests/test_membership.py).
- [HTTP correction and review limits](../bounded_decode_fix_v1/README.md).

---

## Slide 21: Development practices make failures reviewable

**Presenter:** Aravind Adari

**Duration:** 0:45 — CORE

**Purpose:** Explain tools, verification and communication through concrete practices.

### On-slide bullets

- Typed Python contracts, regressions and UI checks.
- Latest saved suite: 1,264 passed; one Linux-only skip.
- Versioned code, raw failures and reproducible evidence.

### Speaker cues

- Python/Pydantic define validated boundaries; SQLite provides persistent transactions; Streamlit exposes the workflow; HTTPX and Ollama support bounded transport/model interfaces.
- The latest saved suite includes UI AppTest coverage; Ruff and strict Mypy passed over 112 files. These are historical checks, not newly rerun for this content draft or evidence of semantic accuracy.
- Requirements, dated worklogs, biweekly updates and retained failures make progress and limits reviewable by the client/instructor.
- Private GitHub checkpoints are verified. The rubric requests GitLab updates: confirm the required submission/synchronization arrangement before the final deck. Historical reports list a GitLab URL, but current GitLab freshness is unverified; this draft performs no GitLab action.

### Visual placeholder

- Review loop: requirement → bounded change → regression/UI checks → saved evidence → checkpoint. Avoid a decorative wall of tool logos.

### Evidence

- [Latest saved verification](../scoped_outcome_scorecard_v1/README.md).
- [Environment and commands](../../docs/project/ARCHITECTURE.md), [checkpoint policy](../../docs/maintenance/GITHUB_SYNC.md).
- [Canonical worklog](../../docs/PROJECT_WORKLOG.md).

---

## Slide 22: The critical path is real-model integration and evaluation

**Presenter:** Aravind Adari

**Duration:** 0:50 — CORE

**Purpose:** State current readiness and remaining risks without an invented completion percentage.

### On-slide bullets

- Usable: source inspection, bounded comparison and offline scoring.
- Incomplete: real two-stage workflow and final study.
- ISU/Nova access secured; project workload not yet run.

### Speaker cues

- Access has improved, but the target allocation, environment, model and actual performance still need qualification. The ISU code-only setup bundle is ready for target validation; Nova may require a cluster-native route.
- Semantic reliability and source availability are separate bottlenecks. A GPU cannot restore missing predecessor bodies or make correlated LLM judgments independent.
- The final study has zero dispatched calls. Original source quotas, reference prerequisites and target-machine reproduction remain open.
- Refresh this slide on October 26. If target setup or inference succeeds before Demo 2, replace only the supported status and retain the failed historical runs; do not predict success in advance.

### Visual placeholder

- Readiness board with three rows: usable software / incomplete real-model evidence / available but unqualified compute. Use labels, not a project-completion pie chart.

### Evidence

- [Readiness assessment](../../docs/project/WEEK_ONE_READINESS_2026-10-24.md).
- [Current state and user compute clarification](../../docs/project/STATE.md).
- [ISU bundle verification](../isu_inference_bundle_v1/README.md).

---

## Slide 23: Next work follows four evidence-based checkpoints

**Presenter:** Aravind Adari

**Duration:** 1:10 — CORE

**Purpose:** Give a concrete proposed timeline anchored to the confirmed presentation date.

### On-slide bullets

- Oct 28–Nov 10: qualify compute and real model stages.
- Nov 11–24: integrate the workflow; freeze the study.
- Nov 25–Dec 8: run comparisons; address source-coverage gaps.
- Dec 9–22: reproduce results; review release readiness.

### Speaker cues

- These are proposed two-week checkpoints, not approved completion commitments. The final course/project deadline has not been supplied. Confirm it before finalizing dates.
- First: establish the ISU/Nova allocation and model route; resolve C2 accounting and approve a new finite qualification protocol. Do not restart terminal experiments.
- Next: connect valid real annotation/verification to the guarded domain route, then freeze eligible cases, methods, runtime and separate LLM reference judgments within the existing approved budget.
- Finally: retain all scheduled results and failures, test fresh target reproduction, and review W1–W7 separately from original coverage/closure requirements. Missing gates carry forward; source quotas may take longer.
- The original October 25 week-one deadline remains a distinct acceptance checkpoint. This Demo 2 planning proposal does not retroactively extend it or declare it passed.

### Visual placeholder

- Four milestones with a short exit-evidence label: target proof → real stage history/freeze → fixed results/coverage → reproduction/closure review. Add a small “proposed; dependent on prior gate” caption.

### Evidence

- [Accepted week-one criteria](../../docs/project/WEEK_ONE_PRD_2026-10-18.md).
- [Remaining dependency order](../../docs/project/WEEK_ONE_READINESS_2026-10-24.md).
- [Original research requirements](../../docs/PROJECT_REQUIREMENTS.md).

---

## Slide 24: Thank You / Questions

**Presenter:** Aravind Adari

**Duration:** 0:10 — CORE

**Purpose:** End the main presentation cleanly.

### On-slide bullets

- Thank you.
- Questions and feedback.
- SC_CC_1 · Sai Ujwal · Aravind Adari

### Speaker cues

- Thank the audience and pause. Do not add another spoken summary.
- Both presenters should be prepared to answer questions about the system and their documented individual contributions.

### Visual placeholder

- Clean closing slide; optional small project mark. No new evidence or dense references.

---

# Backup slides — after Thank You / Questions

Use only when a question requires the additional detail. The tables below are content references for later visual design, not instructions to put a dense table on every backup slide.

## Backup 01: Operations, decisions and lifecycle

**Question answered:** What exactly can change, and what does deferral mean?

### On-slide bullets

- Operations: ADD, REPLACE, RETRACT and CONFIRM.
- Decisions: APPLY, PRESERVE, DEFER and NOT_ASSESSED.
- Cancellation updates lifecycle; incident truth needs separate support.

### Technical notes

- ADD needs an explicit new scoped claim and justified identity; it is not inferred merely from an unmatched record.
- REPLACE names the target and expected old state. RETRACT withdraws an assertion with support. CONFIRM adds support and should not be counted as a semantic mutation automatically.
- Executor NOOP/INACTION is not synonymous with a justified PRESERVE judgment.
- Header-only Cancel normalization retains identity/references without fabricating a body. Absent records in a bounded snapshot do not imply incident resolution.
- The legacy fixture adapter has a narrower supported operation set than the general executor. Do not imply every interface supports every operation automatically.

**Evidence:** [Legacy schema/executor](../../src/saferev/schemas.py), [state](../../src/saferev/state.py), [fixture adapter](../../src/saferev/proposal_adapter.py), [scoped contract](../../src/saferev/claim_contract.py).

## Backup 02: Source-chain algorithms and limits

**Question answered:** How are links and longer sequences checked?

### On-slide bullets

- CAP identity includes source, sender, identifier and time.
- Snapshot links require source-specific order and compatibility.
- Path selection does not confer source eligibility.

### Technical notes

- The common inspector accepts at most 500 contexts and 10,000 predecessor declarations; invalid or duplicate full identities fail rather than being silently merged.
- Source-policy adapters retain missing/ambiguous parents, repeats, conflicts, scope drift, disappearance and unsupported contexts. Some adapter routes accept authored input only.
- Sequence selection uses supplied immediate successor edges, not all transitive pairs. It selects one longest path per source/component with deterministic tie-breaking; cycles and cross-component identity reuse reject.
- Older ancestry remains unknown where not proven. Nodes/edges can establish structural relationships without establishing semantic change, authentication or quota credit.

**Evidence:** [Inspector](../../src/saferev/revision/chains.py), [CAP adapter](../../src/saferev/revision/cap_adapter.py), [snapshot adapters](../../src/saferev/revision/snapshot_adapters.py), [sequence selector](../../src/saferev/sequence_paths.py), [design](../../docs/REVISION_CHAIN_DESIGN.md).

## Backup 03: Pilot annotations and evaluation exposure

**Question answered:** What annotation research existed before the current runtime work?

### On-slide bullets

- Retained independent passes, failures and disagreements.
- Refined the rubric after ambiguous cancellation judgments.
- Earlier exposed examples remain development evidence.

### Technical notes

- Two early Astra annotation runs agreed on 8/15 categories; seven cancellation disagreements exposed ambiguity between lifecycle, current claims and retained history.
- Later frozen v2 passes separated those axes and audited exact fields. Agreement remained silver consistency evidence, not human gold or independent semantic accuracy.
- A source-only packet bound five NWS headline end-time questions across ten source records; separate proposal and semantic-review artifacts were retained. Proposer isolation was not established merely by calling the packet source-only.
- The historical exploratory split contained three groups/nine pairs in development and three groups/six pairs in the subset named test. All 15 pairs had been inspected before splitting, so this was not an untouched held-out test.
- Step 1 completed the contracts and evaluation definitions, not the full reserved benchmark. Current maintained documentation uses LLM annotation and separate LLM verification, with no human-annotation dependency.

**Evidence:** [Annotation history](../agent_annotations/README.md), [development packet](../development_packet_notes.md), [pilot review](../proposal_semantic_review_v1/README.md), [split](../CAP_event_split_notes.md), [Step 1 closure](../step1_closure_v1/README.md).

## Backup 04: Collection and original research coverage

**Question answered:** Why do many collected records not imply benchmark completion?

### On-slide bullets

- Count eligible revision pairs, groups and sequences.
- Keep related versions together and exposure explicit.
- Fixtures and repeated captures do not fill real-data quotas.

### Technical notes

- Original target **per source family**: 50 eligible real pairs, 10 development groups, 10 reserved groups and three sequences of at least three real versions.
- These counts are not guaranteed independent physical incidents; NWS/IPAWS mirrors require conservative treatment.
- A saved five-observation WZDx audit had four current-group-bound pairs, two development contributors, two reserved contributors and zero qualifying sequences. It belongs to its exact historical index, not a fresh coverage claim.
- The later selected-feature certificate established one bounded development pair from six observations/two versions; it granted zero global benchmark quota credit.
- NWS missing context, IPAWS dissemination/completeness and GTFS static compatibility remain source-specific issues in the retained record. Recompute against current pins before making new counts.
- The Week 8 update reported 27,397 indexed records. That inventory size is not an eligible-pair denominator and should not be plotted as research completion.

**Evidence:** [Requirements](../../docs/PROJECT_REQUIREMENTS.md), [five-observation coverage](../real_wzdx_five_capture_v1/coverage_checkpoint.json), [bounded pair result](../wzdx_pair_certificate_v1/actual_result.json), [worklog](../../docs/PROJECT_WORKLOG.md).

## Backup 05: Actual attempts and call-budget accounting

**Question answered:** What was measured, and can failed experiments simply be rerun?

### On-slide bullets

- Reserve attempts before dispatch; retain terminal outcomes.
- Stop on unresolved backend activity or protocol failure.
- New capacity requires an additive approved decision.

### Evidence table

| Experiment/accounting | Retained fact | What it does not prove |
| --- | --- | --- |
| Early integrated and compact attempts | Loading, output-contract/output-limit and review/timeout failures were retained. | A completed real-model workflow or general speed estimate. |
| O1 | Two authored cases/four calls; host blocked a wrong unchanged-content proposal despite supporting verification. | Semantic accuracy or real-source qualification. |
| Q2 | 6,085 input tokens + 512 reserved output fit 8,192; one real annotation attempt timed out; zero response bytes. | Context overflow, completed verification or study success. |
| C2 | HTTP 401; terminal failure and raw rejection retained. | Cloud inference performance; a successful authenticated model route. |
| Latest cumulative ledger | 14 qualification / 0 study; ceilings 16 / 88 / 104. | Permission to reuse a stopped reservation. |
| Remaining study feasibility | 12 authored + 1 real at at most 6 calls each = 78; 15 × 6 = 90 exceeds 88. | An approved case freeze or automatic dispatch authority. |

### Technical notes

- C2 row 14 requires explicit supported rejection/completion accounting before further inference; do not clear it by assertion.
- Terminal resume should return retained outcomes without repeating HTTP/model stages. An aborted backend is not a completed model response.
- Historical active work time is unknown; waiting gaps and five-hour recurrence do not measure active research time.

**Evidence:** [Runtime budget](../../src/saferev/model_runtime/budget.py), [O1](../week_one_operational_o1/summary.json), [Q2](../week_one_context_q2/summary.json), [C2](../ollama_cloud_c2_connectivity_v1/result.json), [readiness accounting](../../docs/project/WEEK_ONE_READINESS_2026-10-24.md).

## Backup 06: Safe-view and real-domain trust boundaries

**Question answered:** What prevents a permitted feature from carrying unintended data or edits?

### On-slide bullets

- Bind original capture, selected feature and derived bytes.
- Revalidate custody, identity and implementation pins.
- Keep real-domain assessment distinct from application.

### Technical notes

- Projection and admission are separate. The current proof binds provider/event/source context, original feature index/hash, parent capture hash and transformation code.
- Packet preparation retains only source facts for the model, not mechanical change labels or reference answers. Oversized packets fail without silent truncation.
- Geometry/scope changes can block correspondence. Missing status is never filled from descriptive or schedule fields.
- The externally issued domain permit binds the envelope, configuration and code. Current domain gateway is deterministic-only and application-disabled; a live bridge is still required.
- The prior denial of a full protected envelope remains retained even though a later bounded selected-view/pair route was established.

**Evidence:** [View projection](../../src/saferev/source_views/wzdx.py), [admission](../../src/saferev/source_views/admission.py), [packet](../../src/saferev/source_views/packet.py), [workflow](../../src/saferev/source_views/workflow.py), [domain tests](../../tests/test_domain_workflow.py).

## Backup 07: Complete resolved-defect and limitation register

**Question answered:** Which concrete problems did the team address?

### On-slide bullets

- Correct identity, state and evidence handling.
- Bound network decoding and resource accounting.
- Keep regression evidence and original failures.

### Reference table — use selected rows for Q&A

| ID | Trigger/problem | Correction/protection |
| --- | --- | --- |
| B01 | Cross-source reference could resolve to the wrong record. | Include source in lookup identity; test source isolation. |
| B02 | Local raw path made identical content appear different. | Content-bound fingerprints and deduplication. |
| B03 | Valid header-only CAP Cancel was rejected. | Cancellation-specific normalization; reject malformed ordinary bodyless messages. |
| B04 | Component summary overstated qualifying graph coverage. | Correct counting and a three-message regression fixture. |
| B05 | Edited inputs retained stale exports/results. | Defensive copies and input-bound UI invalidation. |
| B06 | Concurrent registry mutation bypassed screened state. | Pre-screen pins, compare-and-swap and lock-bound commit receipts. |
| B07 | NWS pending context could become an uncleared hard reason. | Correct pending prefixes; separate context gaps from hard failures. |
| B08 | Decompression expanded output before checking its cap. | Bound decoder output during decompression. |
| B09 | Incomplete compressed representations could be accepted. | Enforce EOF, checksum/trailer and supported-stream checks. |
| B10 | Buffered decode failure could refund request budget. | Preserve pending charges through the failure boundary. |
| B11 | Scope drift/oversized preparation could undermine mapping. | Block incompatible geometry/scope; reject over-cap packets without truncation. |
| B12 | A permission rejection was classified as operational failure. | Handle custody PermissionError before broad OSError. |
| B13 | Earlier scoring omitted important scoped/outcome distinctions. | New scoped instrumentation separates required changes, intended/recorded states and unmeasured cases. This was an instrumentation gap, not model evidence. |
| B14 | Transfer heredoc input and a stale test-count assumption failed. | Explicit SHA argument/exact extraction tests; read actual phase counts from a copied ledger without changing budgets. |

### Additional implementation notes

- Strict project typing was retained while avoiding incompatible traversal of third-party Streamlit/NumPy stubs; no claim of complete third-party type checking.
- ISU bundle review also addressed archive path/link checks, cleanup races, private-home/run exposure and nested deadline handling; actual target Linux behavior remains unverified.
- “Fixed/tested” refers to the documented correction and regressions, not an exhaustive clean-code verdict.

**Evidence:** [Progress report source, pages 16–17](../project_progress_2026-10-24/REPORT.md), [registry fix](../registry_race_fix_v1/verification.json), [decoder fix](../bounded_decode_fix_v1/README.md), [ISU release review](../isu_inference_bundle_v1/README.md), [worklog](../../docs/PROJECT_WORKLOG.md).

## Backup 08: Feature-to-slide and implementation trace

**Question answered:** Where is each developed capability covered?

### On-slide bullets

- Every reported feature has an implementation/evidence path.
- Main slides prioritize decisions and observable behavior.
- Detailed contracts and historical evidence remain available.

### Coverage register

| Feature ID | Developed capability | Main slide(s) | Code/evidence entry |
| --- | --- | --- | --- |
| F01 | Typed proposal and explicit user apply | 03 | `schemas.py`, `ollama_client.py`; original Demo 1 README |
| F02 | Atomic supplied-state executor | 03, 14 | `state.py`; `test_state.py` |
| F03 | Live NWS CAP ingest and retained XML | 03, 06 | `cap.py`, `sources.py` |
| F04 | Demo successful-run SQLite/UI history | 03, 15 | `storage.py`; original Demo 1 README |
| F05 | Explicit narrow deterministic demo fallback | 03 notes | `state.py`; historical Demo 1 flow |
| F06 | Four-source adapters/workspace | 05 | `sources.py`, `transit.py`, `app.py` |
| F07 | Single-alert evidence-backed analysis/history | 05–06 notes | `ollama_client.py`, `storage.py` |
| F08 | Guarded bounded capture/source acceptance | 06 | `capture_guard.py`, `bounded_http.py`, source acceptance modules |
| F09 | Registry/exposure/grouping/reservation/snapshots | 06, 10 | `group_registry.py`, `membership.py`, `registry_snapshot.py` |
| F10 | Explicit-reference graph | 07–08 | `chains.py` |
| F11 | Ancestor completeness/review grouping | 07–08 | `source_manifest.py` |
| F12 | Source-specific authored chain adapters | 05, 07 | `revision/cap_adapter.py`, `revision/snapshot_adapters.py` |
| F13 | General chain diagnostics/sequence selector | 07 | `revision/chains.py`, `sequence_paths.py` |
| F14 | Source-protocol chain inspection UI | 07 notes | `ui/protocol_inspection.py` |
| F15 | Additive scoped claim contract | 09 | `claim_contract.py` |
| F16 | Authored scoped comparison/UI | 09, 12 | `revision/comparison.py`, `ui/change_inspection.py` |
| F17 | Selected-feature view/admission/pair certificate | 10–11 | `source_views/{wzdx,admission,pair}.py` |
| F18 | Four-predicate real mapping/readable report | 11–12, 19 | `source_views/{domain,report}.py` |
| F19 | Native annotation/separate verification | 13, 16 | `research_native.py`; operational probe |
| F20 | Durable finite attempt/runtime guard | 16 notes, 22 | `model_runtime/budget.py`; qualification/context/cloud probes |
| F21 | Jobs/raw attempts/atomic research store | 14–15 | `research_store.py`, `research_contract.py` |
| F22 | Bounded worker, recovery and history UI | 15, 19 | `research_worker.py`, `source_views/workflow.py`, `ui/domain_history.py` |
| F23 | Silver pilots, source packet and frozen definitions | 18 notes | `pilot_protocol.py`, `development_packet.py`; annotation/closure artifacts |
| F24 | Five development comparison methods | 17 | `research_worker.py`, `research_demo.py` |
| F25 | Scoped outcome scorer/CLI/UI | 18–19 | `revision/{scorecard,scorecard_demo}.py`, `ui/scoped_scorecard.py` |
| F26 | Isolated ISU setup bundle/runbook | 22–23 notes | `model_runtime/isu_bundle/`; runbook and release evidence |

**Evidence:** File paths above are under [src/saferev](../../src/saferev/) unless named otherwise; [tests](../../tests/); [full feature report](../project_progress_2026-10-24/REPORT.md). Braced paths are compact reference notation, not clickable filenames.

## Backup 09: Acceptance gates and remaining risks

**Question answered:** What remains before a full completion claim?

### On-slide bullets

- Software readiness and research validity are separate.
- Negative model findings are reportable outcomes.
- Missing mandatory gates remain incomplete.

### Acceptance table

| Gate | Current evidenced scope | Remaining acceptance |
| --- | --- | --- |
| W1 | Authored source-policy relationship inspection | Broader real chain/context evidence remains limited. |
| W2 | Bounded WZDx four-field mapping | Semantic applicability and unsupported scope stay explicit. |
| W3 | Saved bounded selected view/real pair | Fresh delivery still requires current custody and authorization. |
| W4 | Actual authored two-stage operation | Actual eligible real annotation and separate verification incomplete. |
| W5 | Source report, simulated history and actual failure inspection | Actual real model/replay history with valid guarded disposition incomplete. |
| W6 | Methods and offline scoring implemented | Study/input/runtime/reference freeze and scheduled results absent. |
| W7 | Deterministic recovery and clean-source reproduction | Fresh install, target Linux/GPU and final real end-to-end reproduction unverified. |
| Original research closure | Requirements preserved | Four-source quotas, reference and closure gates remain open. |

### Risk register

- R01: target compute/model unqualified despite access.
- R02: live real-domain two-stage bridge/integration incomplete.
- R03: C2 rejection/completion accounting unresolved.
- R04: fixed study and isolated reference stages not run.
- R05: source coverage, context and real sequences incomplete.
- R06: correlated LLM judgments do not establish semantic reliability.
- R07: fresh target/install reproduction incomplete.
- R08: source availability and unknown historical active time constrain forecasting.

### Date distinction

- October 25, 00:30:32 America/Chicago: original week-one acceptance deadline.
- October 27: confirmed Demo 2 presentation, not a replacement deadline.
- October 28 onward: proposed planning windows, subject to actual final course deadline and gate evidence.

**Evidence:** [Accepted PRD](../../docs/project/WEEK_ONE_PRD_2026-10-18.md), [readiness assessment](../../docs/project/WEEK_ONE_READINESS_2026-10-24.md), [canonical state](../../docs/project/STATE.md).

## Backup 10: Reproduction, persistence and ISU/Nova setup

**Question answered:** What has been reproduced, and what must happen on the target?

### On-slide bullets

- Preserve reproducible inputs and exact failed attempts.
- Validate the target environment before inference.
- Keep setup proof separate from model/study evidence.

### Technical notes

- Latest saved product check: 1,264 passed, one Linux-only skipped and 21 subtests; Ruff and strict Mypy passed. These are historical Mac implementation checks.
- A clean code snapshot reproduced 16 authored family/profile combinations and four WZDx scorecards using existing installed dependencies. This did not prove a fresh wheel installation or target Linux/Nova execution.
- Exact registry bytes are persisted through content-addressed gzip snapshots because the runtime ledger exceeds GitHub's single-file limit. Restore/check published prefixes before registry use; do not create an empty substitute.
- The isolated ISU bundle is stdlib-only, Python 3.9-compatible, with separated runtime/model/identity/output paths, pinned archive hash/size, bounded extraction, selftest/doctor and temporary localhost serving.
- No actual target install, namespace proof, GPU job or project inference has run. Nova's permitted scheduler/container/GPU route must be established instead of assuming the CPU-server bwrap design transfers unchanged.
- Model staging, endpoint qualification and further calls require a concrete approved finite protocol. Do not auto-download a model, install a permanent service or reset attempt budgets.

**Evidence:** [Local reproduction guide](../../docs/maintenance/LOCAL_INSPECTION_REPRODUCTION.md), [ISU runbook](../../docs/maintenance/ISU_ISOLATED_INFERENCE_README.md), [bundle release evidence](../isu_inference_bundle_v1/README.md), [registry snapshots](../../src/saferev/registry_snapshot.py).

## Backup 11: Contribution credits and client communication

**Question answered:** What did each presenter contribute, and how is progress communicated?

### On-slide bullets

- Aravind: provenance, dataset preparation and source safeguards.
- Sai Ujwal: interface, model workflow and evaluation methods.
- Shared review, validation and documentation.

### Report-backed contribution record

| Presenter | Week 6 documented emphasis | Week 8 documented emphasis |
| --- | --- | --- |
| Aravind Adari | Reference identity; normalized provenance; annotation records; source-scoped matching, deduplication and exports. Shared replay/test/audit review. | Source-specific validation/relationships; collection/intake checks; grouping, exposure and reserved safeguards; registry race/snapshot/intake verification; documentation and integration review. |
| Sai Ujwal | Research tab; replay views; baseline scorecard; regression validation. Shared provenance, stale-result, test and documentation review. | Persistent extraction/proposal/review/history workflow; Pipeline controls; five development methods; expected-state/failure handling; regression coverage and attempt documentation. |

### Attribution and communication limits

- Week 6 maintained report describes equal shared work with different emphases. The actual Week 6 and Week 8 PDFs substantiate the areas above; they are historical contribution records, not proof of exclusive ownership of every later feature.
- Later chain UI, scorecard and compute-bundle results remain team-attributed unless the presenters confirm individual ownership.
- Biweekly reports document progress, planned next steps and agenda requests. Do not invent meeting attendance, client approval or accepted milestones from an agenda alone.
- The historical reports name the stakeholder as Mobina PhD and list a university GitLab URL. Current verified checkpoints use private GitHub under the project policy. GitLab update status is unverified and requires a delivery-policy check before submission; no GitLab operation is authorized by this outline.
- Speaker order is the user's instruction: Sai starts; Aravind follows once at the midpoint. It does not reverse the documented contribution credits.

### Source PDFs — local historical originals, unchanged

- [Week 6 report, contribution sections on PDF pages 3–4](</Users/aravindadari/Documents/Codex/2026-09-20/Biweekly/Biweekly_Project_Progress_Week6.pdf>).
- [Week 8 report, contribution sections on PDF pages 3–4](</Users/aravindadari/Documents/Codex/2026-09-20/Biweekly/SC_CC_1_biweekly_update_8.pdf>).
- [Maintained submitted Week 6 Word report](../SafeRev_W6_Biweekly_Project_Progress_Update.docx).

**Local availability note:** The PDF source links above are outside this repository and require the original local collection. Their contribution facts are paraphrased in this outline; no external report was modified or silently uploaded.

## Backup 12: Demo contingency and final-production checklist

**Question answered:** How will the presentation remain clear if the live demo fails?

### On-slide bullets

- Use prepared saved evidence when live inspection is unavailable.
- Label real, authored and simulated material explicitly.
- Preserve the same three-minute demonstration boundary.

### Assets to create later — not claimed as complete

| Asset | Source to use | Required caption |
| --- | --- | --- |
| Current architecture figure | Slide 04 stage specification | Implemented / supplied-simulated / incomplete path legend |
| Graph example | Slide 07 authored topology | Illustrative authored structure |
| Real field comparison | Saved WZDx readable report | Real source fields; semantic execution not assessed |
| Source-protocol inspection screenshot | Existing authored examples UI | Authored protocol example |
| Scorecard screenshot | Preserve everything and Expected outcomes profiles | Supplied authored outcomes; not model accuracy |
| Failure-history screenshot | Retained Q2 inspection | Actual real-input timeout; verification not dispatched |
| Optional short fallback recording | Same allowed views and same 2:40 sequence | Recorded date and evidence type |

### Rehearsal and publication checks

- Refresh source/runtime/status facts on October 26 and reconcile any new evidence with the dated October 24 baseline.
- Verify that only permitted selected real views are visible; never show protected sibling or reserved records.
- Preload admission checks; use a saved report if current verification fails. Do not start a fresh capture, model call or stopped experiment during the presentation.
- Rehearse one midpoint handoff, the 20-minute cut plan and the 3:00 demo hard stop.
- Confirm the final deadline, required GitLab delivery arrangement and final speaker credits with the instructor/team.
- Export the final reviewed deck as `SC_CC_1_demo2_slides.pdf` and/or `.pptx`. A Markdown draft alone is not the required course submission.

---

# Editorial coverage and verification notes — not slides

## Rubric coverage

| Expectation | Main coverage | Supporting detail |
| --- | --- | --- |
| Concise problem/goals | 02 | No repeated full Demo 1 introduction |
| Substantial new progress | 04–15, 18–19 | Feature trace F01–F26 in Backup 08 |
| Major choices and design challenges | 05–07, 09–14 | Source rules, scope, admission and execution boundaries |
| Bugs and mitigation | 20; guard/recovery notes in 14–15 | Complete B01–B14 register in Backup 07 |
| Software practices/tools | 21 | Code, regressions, static checks, evidence/versioning |
| Actual research findings | 11, 16 | Real comparison and retained negative model outcomes |
| Current status/risks | 22 | W1–W7 and R01–R08 in Backup 09 |
| Clear working demonstration | 19 | 2:40 scripted sequence and fallback in Backup 12 |
| Remaining work/timeline | 23 | Four conditional biweekly checkpoints |
| Client communication | 21 notes | Historical reporting and agenda evidence in Backup 11 |
| GitLab updates | 21 notes | Explicit unresolved delivery-policy check; no unsupported update claim |
| Equal sequential participation | Timing table | 10:00/10:00 core; 12:30/12:30 baseline; one handoff |
| Thank You / Questions | 24 | Backups follow the closing slide |

## Evidence and claim discipline

- The principal baseline is the [October 24 progress report source](../project_progress_2026-10-24/REPORT.md) and its [PDF](../../output/pdf/SafeRev_Demo1_to_Current_Progress_2026-10-24.pdf), checked against source files and saved results in the preceding review.
- Presentation logistics and names follow the user's current instructions. Contribution credits were cross-checked against the actual Week 6 and Week 8 PDFs, including rendered contribution pages.
- Main slide bullets do not state an audited project-completion percentage. Earlier percentage bands described PDF space only.
- Every main slide has a distinct purpose: architecture, evidence, graph, scope, admission, example, decision boundary, model stages, execution, recovery, outcomes, methods, measurement, demonstration, fixes, practices, status, timeline.
- Numeric results have a declared context: original CAP corpus, bounded real WZDx pair, authored method walkthrough, actual operational attempts or supplied scorecard profiles. Do not combine their denominators.
- No current source scan, product test run, model call, raw-source/registry operation, target connection, GPU job, new application screenshot, client message or deck rendering was performed to create this Markdown draft. Historical report contribution pages were rendered for reading; required checkpoint snapshotting is a separate project-persistence operation.
- This file is a presentation content artifact, not a replacement for the canonical state/worklog, frozen protocols or original biweekly reports.
