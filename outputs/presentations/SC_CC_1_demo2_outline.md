# Demo 2 content base — SC_CC_1

**Project:** Can Language Models Understand What an Update Actually Changes?

**Presentation date:** Tuesday, October 27, 2026

**Content verified through:** October 24, 2026; refresh evidence before presenting

**Language and structure refined:** October 25, 2026; research results remain those of the stated evidence snapshot

**Presenters:** Sai Ujwal, followed by Aravind Adari

**Format:** Reviewed Markdown content base; English visual deck and exports created October 25, 2026

**Preparation baseline:** 25:00, including a 2:40 demonstration

**Required delivery route:** 20:00, omitting four explicitly marked extension slides

**Exports:** [Presentation PDF](final/SC_CC_1_demo2_slides.pdf), [editable PowerPoint](final/SC_CC_1_demo2_slides.pptx), and [English speaker notes](final/SC_CC_1_demo2_speaker_notes.md)

## Authoring and delivery rules

- Render only **On-slide bullets** and the specified visual on each slide. Use the plain-language labels consistently.
- Keep speaker cues, technical details, citations, timing and production instructions off the slide canvas unless a citation or limitation must be visible.
- Use one principal message per slide; explain the visual rather than reading bullets.
- Sai Ujwal presents Slides 01–12. Aravind Adari presents Slides 13–24.
- Use exactly one handoff: after Slide 12, at 10:00 in the required route or 12:30 in the preparation baseline.
- Sai introduces himself and names the team on Slide 01; Aravind briefly introduces himself on Slide 13. No additional speaker switches are needed.
- Presenting a component does not imply sole development ownership. Contribution credits follow the reports, with shared review acknowledged.
- Omit Slides **08, 10, 17 and 20** for the 20-minute route. Each contributes 1:15 of optional explanation; neither presenter loses more speaking time than the other.
- Keep the demonstration at 2:40 in both routes; hard stop at 3:00.
- Treat all times as rehearsal targets, not measured speaking performance. Rehearse the required route toward 18:30–19:00 if the 20-minute slot must also absorb delays or questions.
- Keep the detailed reference slides after **Thank You / Questions**. Backup material is not included in either timed route.
- Use business-casual dress; verify the local display, demo fallback and presenter handoff before the session.
- Do not accelerate a 25-minute talk into a 20-minute slot. Use the explicit cut plan.

## Audience language guide — not a slide

- **Slide bullets:** state the purpose or result in ordinary language. Explain a technical term before relying on it.
- **Speaker cues:** give the short explanation the whole audience needs. Use the figures and examples to make the behavior concrete.
- **Technical detail for questions:** retain exact contracts, algorithms, counts and limitations for technical reviewers. These notes are not additional required narration.
- **Production notes:** contain editing, rehearsal and submission instructions. Do not read them aloud or render them on the slide canvas.
- **Backup slides:** support deeper questions without expanding the main talk or repeating its bullets.

| Term in the implementation | Plain-language meaning |
| --- | --- |
| Claim | One stored statement about an event or situation. |
| Scope | The place, entities and time periods to which a statement applies. |
| Provenance | The record of where information came from and how it was processed. |
| Hash/checksum | A digital fingerprint used to check whether bytes changed; it does not prove the source is true. |
| Graph node / edge | A point representing a message version / a connection representing a candidate relationship. |
| Ancestry | Earlier versions or messages needed to understand the current one. |
| Catalog / state | The application's current stored set of claims. |
| Guard / admission check | A rule that must pass before data is used or a change is saved. |
| Atomic transaction | Save the whole permitted change and its history, or save none of that change. |
| Authored fixture | A supplied test example created to check software behavior. |
| Simulated response | A controlled stand-in for a model answer, not an actual inference result. |
| Silver reference | An LLM-produced reference judgment; it is not human gold or an independent accuracy guarantee. |
| Qualification | A bounded test of whether the chosen runtime/model can complete the intended workload. |
| Freeze | Record and pin the procedure, inputs, methods and settings before the study. |

**Abbreviations:** LLM = large language model; UI = user interface; UTC = Coordinated Universal Time; GPU = graphics processing unit. Source-format abbreviations are expanded in Slide 05's technical notes. Introduce Iowa State University (ISU) when discussing server access.

## Timing and order

| Slide | Topic | Speaker | Duration | 20-minute route | 25-minute baseline |
| --- | --- | --- | --- | --- | --- |
| 01 | Title and team | Sai Ujwal | 0:30 | 00:00–00:30 | 00:00–00:30 |
| 02 | The update decision | Sai Ujwal | 0:45 | 00:30–01:15 | 00:30–01:15 |
| 03 | Demo 1 baseline | Sai Ujwal | 0:45 | 01:15–02:00 | 01:15–02:00 |
| 04 | Application workflow | Sai Ujwal | 1:15 | 02:00–03:15 | 02:00–03:15 |
| 05 | Source-specific rules | Sai Ujwal | 1:00 | 03:15–04:15 | 03:15–04:15 |
| 06 | Traceable source evidence | Sai Ujwal | 1:00 | 04:15–05:15 | 04:15–05:15 |
| 07 | Message relationships | Sai Ujwal | 1:15 | 05:15–06:30 | 05:15–06:30 |
| 08 | Historical alert findings | Sai Ujwal | 1:15 | Extension — omit | 06:30–07:45 |
| 09 | Where and when facts apply | Sai Ujwal | 1:15 | 06:30–07:45 | 07:45–09:00 |
| 10 | Protecting reserved examples | Sai Ujwal | 1:15 | Extension — omit | 09:00–10:15 |
| 11 | Real road-work example | Sai Ujwal | 1:15 | 07:45–09:00 | 10:15–11:30 |
| 12 | Comparison and uncertainty | Sai Ujwal | 1:00 | 09:00–10:00 | 11:30–12:30 |
| 13 | Proposal and separate review | Aravind Adari | 0:55 | 10:00–10:55 | 12:30–13:25 |
| 14 | Checks before saving changes | Aravind Adari | 0:55 | 10:55–11:50 | 13:25–14:20 |
| 15 | Restart and recovery | Aravind Adari | 0:45 | 11:50–12:35 | 14:20–15:05 |
| 16 | Actual model outcomes | Aravind Adari | 1:00 | 12:35–13:35 | 15:05–16:05 |
| 17 | Five update strategies | Aravind Adari | 1:15 | Extension — omit | 16:05–17:20 |
| 18 | Useful changes and unwanted edits | Aravind Adari | 0:50 | 13:35–14:25 | 17:20–18:10 |
| 19 | Demonstration | Aravind Adari | 2:40 | 14:25–17:05 | 18:10–20:50 |
| 20 | Three defects corrected | Aravind Adari | 1:15 | Extension — omit | 20:50–22:05 |
| 21 | Development checks | Aravind Adari | 0:45 | 17:05–17:50 | 22:05–22:50 |
| 22 | Working features and remaining gaps | Aravind Adari | 0:50 | 17:50–18:40 | 22:50–23:40 |
| 23 | Proposed timeline | Aravind Adari | 1:10 | 18:40–19:50 | 23:40–24:50 |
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

- Introduce yourself and Aravind: “I’m Sai Ujwal. Aravind Adari and I will present the progress since Demo 1.”
- Explain the focus: the application now connects source history, comparisons, review and recorded outcomes.
- Acknowledge shared development and review. The documented individual contributions are available in Backup 11.

### Visual placeholder

- Clean title treatment; a small source-document-to-revised-claim motif. Avoid an unexplained emergency-response photograph.

### Evidence

- [Project state](../../docs/project/STATE.md).
- Week 6 and Week 8 contribution reports: see [Backup 11](#backup-11-contribution-credits-and-client-communication).

---

## Slide 02: What should an update change?

**Presenter:** Sai Ujwal

**Duration:** 0:45 — CORE

**Purpose:** Give the minimum problem statement needed for the new work.

### On-slide bullets

- Change only the facts supported by the new message.
- Keep unrelated information unchanged.
- Wait when the available evidence does not support a decision.

### Speaker cues

- A claim is one stored statement, such as a road-work end date. An update may change that date without changing other information.
- The challenge is deciding which earlier statements the new message affects. Summarizing the latest message does not answer that question.
- “Wait” means make no edit and record the missing evidence. In the software, this outcome is called DEFER.

### Visual placeholder

- One update beside three claim cards: change, preserve, unresolved. Label this conceptual illustration as authored.

### Evidence

- [Requirements: intended system and boundaries](../../docs/PROJECT_REQUIREMENTS.md).

---

## Slide 03: What Demo 1 demonstrated

**Presenter:** Sai Ujwal

**Duration:** 0:45 — CORE

**Purpose:** Establish the baseline once, then move to subsequent work.

### On-slide bullets

- Four example zones; only Zone A changed.
- The application checked the proposal before saving it.
- Live weather-alert collection was demonstrated separately.

### Speaker cues

- Zone A changed from CLOSED to OPEN while B, C and D stayed CLOSED. The presenter inspected the proposal before applying it.
- If any proposed operation failed a check, the original information stayed unchanged. Successful changes were saved with their before-and-after values.
- The weather-alert fetch was a separate feature. Demo 1 did not connect a real alert history to automatic changes in the example zones.

### Technical detail for questions

- Demo 1 used Pydantic RevisionProposal validation and the copied-state executor. APPLY was all-or-nothing; successful mutations were persisted before session state advanced.
- The explicit deterministic fallback accepted only the exact seeded Zone A scenario after model failure. It was not an automatically fabricated model response.

### Visual placeholder

- Compact before/after strip for Zones A–D, beside a small “Demo 1 baseline” label. Do not repeat this example elsewhere in the main talk.

### Evidence

- [Original Demo 1 README](https://github.com/Aravind3512/Creative-component/blob/5b5db3b8db26ad53681c4437cbe8882763ee612a/README.md).
- [Historical foundation and subsequent milestones](../../docs/PROJECT_WORKLOG.md).

---

## Slide 04: How the current application works

**Presenter:** Sai Ujwal

**Duration:** 1:15 — CORE

**Purpose:** Give the audience a map for the technical discussion.

### On-slide bullets

- Collect → connect → compare → review → update or wait.
- Save source records and processing history.
- Inspect each stage in the local application.

### Speaker cues

- First, save the incoming messages. Then identify related versions and compare the information they contain.
- The model can propose a change and a separate pass can review it. Application checks control whether a permitted change can be saved.
- The source tools and supplied test workflows work today. The complete real-data model route remains unfinished.

### Technical detail for questions

- Source adapters, relationship policies, scoped comparisons, model interfaces and guarded execution are separate boundaries. SQLite persists jobs, attempts, stage artifacts and transitions.
- General authored execution and the deterministic real-view assessment route have different capabilities. Current real-domain assessment does not authorize application.

### Production note

- Show a legend distinguishing implemented source/software paths, supplied or simulated test paths, and the incomplete real-model route.
- Describe the application as a bounded local research tool. The recurring development chat is not a continuously running feed-monitoring service.

### Visual placeholder

- Architecture figure with five boxes and a persistent-evidence rail. Solid lines: demonstrated source/software path; amber: supplied/simulated demonstrations; dashed lines: incomplete real-model route. Include a small legend.

### Evidence

- [Integrated workflow](../../docs/INTEGRATED_WORKFLOW.md).
- [Current architecture and later additive boundaries](../../docs/project/ARCHITECTURE.md).
- [Research contracts](../../src/saferev/research_contract.py), [store](../../src/saferev/research_store.py), [worker](../../src/saferev/research_worker.py).

---

## Slide 05: Four sources, different update rules

**Presenter:** Sai Ujwal

**Duration:** 1:00 — CORE

**Purpose:** Explain why one generic text-difference rule was insufficient.

### On-slide bullets

- Weather and emergency alerts: declared links and cancellations.
- Transit alerts: affected routes, stops and time periods.
- Road-work alerts: event, location, direction and update time.

### Speaker cues

- The workspace reads weather alerts, archived emergency alerts, transit notices and road-work feeds. Each source describes updates differently.
- Some alerts explicitly name an earlier message. Other feeds provide snapshots, so the application must check identity and order before treating two records as versions of the same event.
- Preserve the source’s meaning: separate transit operating periods remain separate, and a road restriction remains tied to its location and direction.

### Technical detail for questions

- National Weather Service (NWS) and the Federal Emergency Management Agency’s Integrated Public Alert and Warning System (FEMA IPAWS) use Common Alerting Protocol (CAP) identities and references. The FEMA route here is an archive, not live emergency dispatch.
- General Transit Feed Specification Realtime (GTFS-Realtime) retains informed-entity selectors and disjoint active periods. Work Zone Data Exchange (WZDx) retains event identity, geometry, direction and source-clock fields.
- Manual fetches are bounded. A successful connection does not establish freshness or universal geographic coverage. The existing single-alert analysis path can return source quotations, findings and uncertainty.

### Visual placeholder

- Four source icons feeding three policy lanes: CAP (two families), transit and road work. Put the differing identity/scope fields inside each lane.

### Evidence

- [Adapters](../../src/saferev/sources.py), [transit parser](../../src/saferev/transit.py).
- [Four-source policy definitions](../source_policies_v1/README.md).
- [Current application usage](../../README.md).

---

## Slide 06: Keeping source evidence traceable

**Presenter:** Sai Ujwal

**Duration:** 1:00 — CORE

**Purpose:** Explain the evidence and dataset-management design.

### On-slide bullets

- Keep original files and their digital fingerprints.
- Record collection limits, failures and processing steps.
- Track which examples are available for development or evaluation.

### Speaker cues

- A digital fingerprint, or hash, helps detect whether saved bytes have changed. Retaining the original file makes later comparisons inspectable.
- Record how the data was obtained and processed, including failed attempts. Collection limits prevent an approved task from growing into uncontrolled downloading.
- The dataset registry records versions and which examples have already been seen. Related examples are kept together to reduce leakage between development and evaluation.

### Technical detail for questions

- Receipts bind requests, transport/raw hashes and normalization inputs. Source acceptance and benchmark eligibility require additional checks beyond successful capture or parsing.
- Current capture_guard v2 pins the output-bounded decoder and an approved finite collection card. Frozen v1 network paths remain historical reproduction APIs.
- The source store, dataset registry and model-attempt ledger serve different purposes. Registry compare-and-swap checks and lossless snapshots preserve integrity and persistence.

### Visual placeholder

- Evidence chain: request → raw bytes → checksum/receipt → normalized version → registry group. Show the failed attempt as a retained record beside the successful path.

### Evidence

- [Capture guard](../../src/saferev/capture_guard.py), [receipt binding](../../src/saferev/capture_binding.py).
- [Registry](../../src/saferev/group_registry.py), [membership](../../src/saferev/membership.py).
- [Bounded HTTP amendment](../bounded_decode_fix_v1/README.md).

---

## Slide 07: Connecting messages to their earlier versions

**Presenter:** Sai Ujwal

**Duration:** 1:15 — CORE

**Purpose:** Make the chain/graph contribution explicit.

### On-slide bullets

- Represent each message version as a point in a graph.
- Link versions only when source rules support the relationship.
- Show missing history, conflicting links and unusual paths.

### Speaker cues

- A graph is a set of points and connections. Here, a point is a message version and a connection is a candidate relationship to an earlier version.
- For an explicit reference, the application checks whether the named earlier message exists and matches the source identity. Similar wording alone is insufficient.
- Missing history stays visible. Finding one earlier message does not prove that the entire chain has been recovered.

### Technical detail for questions

- CAP lookup is scoped by source, sender, identifier and timestamp. Snapshot relationships depend on source-specific identity, ordering, adjacency and context checks.
- The common inspector diagnoses missing direct context, unknown or missing older ancestry, conflicting version bytes, cross-provider mismatches, branches, merges and cycles.
- Sequence selection uses supplied successor edges and deterministic longest-path selection; it grants zero automatic real-sequence quota credit. Some graph shapes are demonstrated only with authored fixtures.

### Production note

- The current UI presents relationship tables and diagnostic exports. A node-link illustration on the future slide must not imply that an interactive graph visualization already exists.

### Visual placeholder

- Small authored graph: one resolved edge, one missing predecessor, one branch. Clearly label the graph “illustrative structure,” not a reconstructed real chain.

### Evidence

- [Reference resolver](../../src/saferev/chains.py), [ancestry manifest](../../src/saferev/source_manifest.py).
- [General chain inspector](../../src/saferev/revision/chains.py), [sequence selector](../../src/saferev/sequence_paths.py).
- [Source-protocol UI](../../src/saferev/ui/protocol_inspection.py).

---

## Slide 08: What the saved alert history revealed

**Presenter:** Sai Ujwal

**Duration:** 1:15 — EXTENSION; omit in the 20-minute route

**Purpose:** Present concrete historical graph findings without generalizing them to today's entire collection.

### On-slide bullets

- 113 saved alerts; 15 possible links between versions.
- Seven pairs still had missing earlier history.
- No three-message path was resolved in that saved collection.

### Speaker cues

- These figures describe the original saved CAP collection, not a fresh count of every record collected later.
- The parser was extended to accept valid cancellations without a message body. Ten such records could then be inspected instead of being excluded.
- Recovery attempts found mentions of missing identifiers, but not the exact missing message bodies. That difference prevented us from overstating chain completeness.

### Technical detail for questions

- The historical corpus contains 65 locally classified IPAWS and 48 NWS records, with eight Update links and seven Cancel links. Seven candidate pairs have incomplete declared ancestry.
- Six conservative review groups reduce leakage risk; they are not authenticated physical incidents. Archive and saved-envelope recovery outcomes are bounded observations, not proof that the messages never existed.

### Visual placeholder

- Three metric cards plus a missing-parent fragment. Use a visible “historical saved CAP corpus” caption; no success percentage.

### Evidence

- [CAP audit](../CAP_cancellation_audit.json), [completeness summary](../CAP_source_completeness_groups.json).
- [Recovery notes](../CAP_saved_envelope_recovery_notes.md), [archive-probe notes](../CAP_official_archive_probe_notes.md).

---

## Slide 09: Recording where and when a fact applies

**Presenter:** Sai Ujwal

**Duration:** 1:15 — CORE

**Purpose:** Explain the central representation decision.

### On-slide bullets

- Describe the fact and what it concerns.
- Record its location, affected group and valid times.
- A cancelled alert does not prove the incident ended.

### Speaker cues

- A road-work statement concerns a particular event, road section and direction. Its validity may also be limited to certain times.
- We added these details to the claim representation so that a change affecting one place or period does not automatically affect others.
- Keep the notice’s status separate from the situation it describes. Withdrawing an alert does not by itself show that a road reopened.

### Technical detail for questions

- ScopedClaim is an additive contract covering entity, predicate/value, geography, affected sub-entities, separate validity periods, source identity/version and indexed citations. Unknown fields remain explicit.
- Legacy unscoped artifacts are preserved. Content, source lifecycle and historical retention are distinct; a citation/provenance refresh is not automatically a semantic mutation.

### Visual placeholder

- One annotated claim card with identity, value, location/direction, time and evidence fields. Use a supplied authored example; reserve the actual real values for Slide 11.

### Evidence

- [Scoped contract](../../src/saferev/claim_contract.py), [contract evidence](../claim_contract_v1/README.md).
- [Authored scoped comparison](../../src/saferev/revision/comparison.py).

---

## Slide 10: Selecting data without exposing reserved examples

**Presenter:** Sai Ujwal

**Duration:** 1:15 — EXTENSION; omit in the 20-minute route

**Purpose:** Explain a real admission challenge and the selected-feature design response.

### On-slide bullets

- A saved feed can contain reserved evaluation examples.
- Select only the permitted record and necessary context.
- Check the selection and its history before use.

### Speaker cues

- A feed contains many records. Even when one record is usable for development, others in the same file may be reserved for later evaluation.
- The original loader correctly blocked a file containing protected examples. We retained that refusal and added a controlled way to select the permitted feature.
- This is about preventing evaluation leakage. It does not turn an unapproved source record into an eligible example.

### Technical detail for questions

- The selected-feature view binds the parent capture hash, original feature index/hash, provider/event identity, transformation code and derived bytes.
- Admission rechecks current membership and provenance. Pair certification separately binds the index, group, receipts, adjacency and source policy; a view alone is not a certified pair.
- Reserved data remains sealed. This boundary does not authorize arbitrary real uploads or model delivery.

### Visual placeholder

- Full feed envelope with one permitted feature selected; sibling records remain outside the delivered view. This represents dataset exposure protection, not redaction of private personal information.

### Evidence

- [Feature projection](../../src/saferev/source_views/wzdx.py), [admission](../../src/saferev/source_views/admission.py), [pair certification](../../src/saferev/source_views/pair.py).
- [Admission regressions](../../tests/test_view_admission.py), [actual pair certificate](../wzdx_pair_certificate_v1/actual_result.json).

---

## Slide 11: A real road-work update

**Presenter:** Sai Ujwal

**Duration:** 1:15 — CORE

**Purpose:** Provide one concrete real-data example for the research design.

### On-slide bullets

- Scheduled start and end dates moved earlier.
- The vehicle-impact field kept the same value.
- Event status was missing, so no value was inferred.

### Speaker cues

- The example is a retained Iowa DOT record for eastbound IA-92. We compare the same selected feature across two distinct versions.
- The estimated start moved from October 19 to October 14; the estimated end moved from October 22 to October 16. These are source schedule changes, not observations that work actually began or ended.
- Vehicle impact stayed `all-lanes-open`. Event status was absent, so the application left it unresolved instead of inferring a value.

### Technical detail for questions

- Exact 2026 values in UTC: start 2026-10-19T13:00:00Z → 2026-10-14T13:00:00Z; end 2026-10-22T23:00:00Z → 2026-10-16T23:00:00Z. Both date-accuracy fields are estimated.
- Six observations contained two distinct versions. The certificate establishes one bounded real development pair, not a three-version chain, semantic correctness, execution permission or global benchmark quota credit.
- The four-field source report retains unknown older ancestry and applicability. It includes no LLM annotation or separate LLM verification.

### Visual placeholder

- Before/after four-row table using the exact saved values. Teal: unchanged impact; amber: unknown status; neutral highlight: the two differing dates. Keep UTC and “estimated” visible.

### Evidence

- [Actual readable source report](../readable_change_report_v1/real_source_report.md).
- [Domain mapper](../../src/saferev/source_views/domain.py), [report exporter](../../src/saferev/source_views/report.py).
- [Pair certificate](../wzdx_pair_certificate_v1/actual_result.json).

---

## Slide 12: When the application compares, and when it waits

**Presenter:** Sai Ujwal

**Duration:** 1:00 — CORE; includes the only speaker handoff

**Purpose:** Explain the comparison rules and close the source-focused half.

### On-slide bullets

- Compare the same event, location and affected entities.
- Leave missing or ambiguous information unresolved.
- A detected difference does not authorize an edit.

### Speaker cues

- Before comparing values, check that the records concern the same fact. A changed location or affected group may mean the records no longer match.
- If a fact disappears from the new record, that alone does not justify deleting it. The application records the uncertainty and makes no automatic edit.
- **Handoff:** “We can now identify and explain candidate changes. Aravind will show how proposed edits are reviewed, checked and measured.”

### Technical detail for questions

- The authored comparator uses unique exact entity/predicate/geography/affected-scope keys and compares value, active status and validity separately. Ambiguous matches defer.
- An unmatched claim is a NEW_CANDIDATE, not an authorized ADD. Missing current claims do not imply RETRACT. The real-domain comparator preserves unknown ancestry and applicability.

### Visual placeholder

- Three-way decision junction: compared change candidate / same compared content / unresolved. All remain upstream of execution.

### Evidence

- [Comparison implementation](../../src/saferev/revision/comparison.py), [bounded real-domain comparison](../../src/saferev/source_views/domain.py).
- [Domain regressions](../../tests/test_wzdx_domain.py).

---

## Slide 13: A model proposal followed by a separate review

**Presenter:** Aravind Adari

**Duration:** 0:55 — CORE

**Purpose:** Explain the model-stage design without claiming completed real operation.

### On-slide bullets

- First pass: propose changes using source evidence.
- Second pass: check the proposal against that evidence.
- Save both responses and any disagreements.

### Speaker cues

- Introduce yourself: “I’m Aravind Adari. I’ll cover the review process, execution checks, test findings and remaining work.”
- The first model pass suggests changes or preservation. The second examines the source and the proposed edits separately.
- The review is another recorded judgment, not a guarantee of correctness. Both responses and disagreements remain available for inspection.

### Technical detail for questions

- The native route separates LLM annotation from LLM verification. Verification receives source facts and candidate operations while annotation reasoning is withheld; it cannot silently repair the original response.
- A separate pass may use the same model, so errors can be correlated. The older generic pipeline can also include extraction; it is not identical to every two-stage interface.

### Visual placeholder

- Annotation and verification boxes with separate input arrows. Both raw outputs enter an evidence store; neither has a direct arrow granting execution authority.

### Evidence

- [Native model contracts](../../src/saferev/research_native.py), [verification transform and budgets](../../src/saferev/model_runtime/budget.py).
- [Domain workflow](../../src/saferev/source_views/workflow.py).

---

## Slide 14: Checks before changing stored information

**Presenter:** Aravind Adari

**Duration:** 0:55 — CORE

**Purpose:** Explain the actual authority and transaction boundary.

### On-slide bullets

- Require permission and a match with the expected old values.
- Reject changes that fail evidence or consistency checks.
- Save revised information and its history together.

### Speaker cues

- A model recommendation cannot authorize itself. The application needs permission for the named local research state and must pass its own checks.
- Checking the expected old values prevents an outdated proposal from overwriting newer information.
- Changes are all-or-nothing. A failed check leaves the previous information intact; a successful transaction saves the change and its history together.

### Technical detail for questions

- An external LOCAL_RESEARCH permit binds source/context, configuration, implementation and execution scope. Review and complete expected-catalog checks precede guarded replay.
- SQLite commits state, before/after transition and terminal outcome atomically. Authored generic execution is tested; the current real-domain workflow remains assessment-only with application disabled.

### Visual placeholder

- Permit + proposal + review + expected-state checks entering one gate; pass to an atomic state/history transaction or reject with unchanged state.

### Evidence

- [Guarded research contracts](../../src/saferev/research_contract.py), [transactional store](../../src/saferev/research_store.py).
- [Pipeline guard regressions](../../tests/test_research_pipeline.py), [domain route restrictions](../../tests/test_domain_workflow.py).

---

## Slide 15: Restarting work without losing or repeating it

**Presenter:** Aravind Adari

**Duration:** 0:45 — CORE

**Purpose:** Explain persistent execution behavior and its practical value.

### On-slide bullets

- Resume from saved, completed stages.
- Keep failed or interrupted responses for inspection.
- Avoid repeated calls and duplicate changes.

### Speaker cues

- A restart should not erase the history or repeat a completed model call. The worker saves stage results and resumes from those records.
- An interrupted response is retained as a failure rather than automatically replaced with another answer.
- A walkthrough using a real selected input and simulated responses ended with no edit. Restarting returned the same outcome without repeating stages.

### Technical detail for questions

- ResearchStore persists jobs, attempts, raw chunks, validated artifacts and transitions. The bounded foreground worker supports queue/run/stop/refresh without installing a permanent service.
- Completed artifacts are reused. A prior attempt without a validated artifact prevents automatic resampling. Duplicate/stale jobs and expected-state checks prevent duplicate application.
- The simulated real-view walkthrough ended DEFERRED with identical catalogs; this is software recovery evidence, not actual real-model success.

### Visual placeholder

- One job interrupted between two stages, then resumed from its stored artifact. Show the attempt count staying unchanged for the completed stage.

### Evidence

- [Store recovery](../../src/saferev/research_store.py), [worker](../../src/saferev/research_worker.py).
- [History UI](../../src/saferev/ui/domain_history.py), [recovery tests](../../tests/test_domain_workflow.py).

---

## Slide 16: What happened in the model experiments

**Presenter:** Aravind Adari

**Duration:** 1:00 — CORE

**Purpose:** Present the actual model findings, including negative outcomes.

### On-slide bullets

- Test examples: two cases completed; an incorrect change was rejected.
- Real input: the model timed out before returning an answer.
- Cloud attempt: authentication failed; no model answer was obtained.

### Speaker cues

- Two supplied test cases completed actual model proposal and review calls. In one case, both passes supported an unnecessary change, but the application rejected it.
- The real-input request fit within the context limit but timed out with no answer. Its review stage never began.
- A separate cloud attempt failed authentication. These are different outcomes, so they do not form a common accuracy or speed score.

### Technical detail for questions

- O1 completed two authored cases/four calls. An unchanged-content REPLACE received a SUPPORTED verification judgment; host binding returned REJECTED_NONEXECUTABLE. The result is operational-only, not semantic accuracy.
- Q2 preflight: 6,085 input tokens + 512 reserved output tokens within an 8,192-token context window. Annotation timed out around 180 seconds with zero response bytes; verification/control were not dispatched.
- C2 returned HTTP 401. Its terminal protocol remains stopped and rejection/completion accounting requires supported resolution before a new bounded experiment.

### Visual placeholder

- Three outcome cards labeled “actual model calls on test examples,” “actual real-input timeout,” and “actual authentication failure.”

### Evidence

- [O1 actual summary](../week_one_operational_o1/summary.json).
- [Q2 actual summary](../week_one_context_q2/summary.json).
- [C2 actual result](../ollama_cloud_c2_connectivity_v1/result.json).

---

## Slide 17: Five ways to handle an update

**Presenter:** Aravind Adari

**Duration:** 1:15 — EXTENSION; omit in the 20-minute route

**Purpose:** Explain the experimental comparison design.

### On-slide bullets

- Keep everything; compare selected source fields.
- Ask directly; request a structured proposal.
- Replace everything in an isolated offline comparison.

### Speaker cues

- The first two methods are simple comparisons: make no changes, or compare a selected set of source fields.
- The model methods compare direct prompting with a structured proposal format. Both face the same execution checks.
- Replace-all is an intentionally aggressive comparison in a separate offline result. It does not replace the shared research state.

### Technical detail for questions

- The five development methods are preserve-all, metadata-only, direct prompting, structured guarded revision and offline replace-all.
- The integrated deterministic walkthrough exercised 20 authored source/method combinations, including eight applied fixture updates. These are software demonstrations, not measured model-study results.
- The final method/input/runtime/reference freeze and fixed study remain incomplete.

### Visual placeholder

- Five compact strategy cards across conservative → model-based → aggressive, with an “offline only” badge on replace-all.

### Evidence

- [Implemented workflow and method behavior](../../docs/INTEGRATED_WORKFLOW.md).
- [Development fixtures](../../src/saferev/research_demo.py), [method execution](../../src/saferev/research_worker.py).

---

## Slide 18: Measuring useful changes and unwanted edits

**Presenter:** Aravind Adari

**Duration:** 0:50 — CORE

**Purpose:** Explain what the newer scoped scorecard measures.

### On-slide bullets

- Did the required changes happen?
- Did unrelated facts stay unchanged?
- Were failures and rejected changes counted?

### Speaker cues

- A method that changes nothing can preserve unrelated facts perfectly and still miss the update we needed.
- The scorecard separates the proposed result from what was actually recorded. It also retains rejected, failed and unrun cases.
- The demonstration uses supplied test outcomes so we can inspect how the scorer behaves. Those numbers are not model-accuracy results.

### Technical detail for questions

- Stable supplied claim IDs bind correspondence. Scoring compares scoped content, including geography, affected scope, validity and activity, rather than citation/provenance refreshes alone.
- Intended and recorded states are separate. Failed/unrun after-states are unmeasured; zero-denominator ratios are undefined. Rejection with unchanged state is not successful execution.
- Earlier silver-label pilots, packet checks and saved decision replay remain development evidence; they are not the final reserved reference set.

### Visual placeholder

- Three metric groups: required change achieved; unaffected content retained; outcome status/coverage. Keep example numbers for the live demonstration rather than duplicating them here.

### Evidence

- [Scoped scorecard](../../src/saferev/revision/scorecard.py), [UI](../../src/saferev/ui/scoped_scorecard.py).
- [Profile evidence and limitations](../scoped_outcome_scorecard_v1/README.md).

---

## Slide 19: Demonstration: comparison, scoring and failure history

**Presenter/operator:** Aravind Adari

**Duration:** 2:40 — CORE; hard stop at 3:00

**Purpose:** Show current working behavior without relying on fresh inference.

### On-slide bullets

- Compare two saved road-work observations.
- Inspect supplied test outcomes in the scorecard.
- Review an actual model timeout and its history.

### Demonstration sequence

| Elapsed | Action | What the audience should see |
| --- | --- | --- |
| 0:00–0:20 | Open the prepared Development fields result or saved readable report. | Saved real Iowa DOT record, with its source and selected-event details. |
| 0:20–1:05 | Point to the two date differences, unchanged impact and missing status. | Two changed dates, one unchanged impact value and one unknown status; no saved claim edit. |
| 1:05–1:55 | Open Scoped outcome scorecard; contrast Preserve everything with Expected outcomes. | Supplied test outcomes: keeping everything preserves 5/5 unrelated claims but makes 0/1 required changes; expected supplied outcomes achieve 1/1. These are not model-accuracy scores. |
| 1:55–2:25 | Open the saved Q2 failure inspection/history. | Actual timeout on real input: zero response bytes, no review call and unchanged stored claims. |
| 2:25–2:40 | Return to the deck. | Briefly state what was demonstrated, then return to the next slide; no new model request or retry. |

### Speaker cues

- Name each evidence type as the view changes: real source comparison, supplied test outcomes, then an actual saved model failure.
- Show how the application explains a difference, a missed required change and an unfinished model step.
- The demonstration uses retained evidence. It does not claim that a live model successfully revised this real pair.

### Technical detail for questions

- The saved source-view verification took 65.83 seconds. This is software/custody-check time, not model-inference time.
- The test scorecard contrasts 5/5 unaffected claims retained with 0/1 required changes achieved. Expected supplied outcomes achieve 1/1; these are authored profiles, not inference results.
- The Q2 view should show zero response bytes, verification NOT_DISPATCHED and unchanged catalog state. Do not restart the stopped experiment.

### Production note

- Keep the existing 2:40 sequence and 3:00 hard stop. Complete current admission checks before the timed demo; if a check fails, retain the refusal and use a clearly dated saved report or screenshot.
- Do not run a new capture, model request or retry during the presentation. Label screenshots or recordings with their date and evidence type.

### Visual placeholder

- Three prepared screenshots/tabs with evidence-type labels. Capture them later from the exact allowed views; no new screenshot or video is claimed in this draft.

### Evidence

- [Saved real report](../readable_change_report_v1/real_source_report.md).
- [Inspection/reproduction guide](../../docs/maintenance/LOCAL_INSPECTION_REPRODUCTION.md).
- [Scorecard profiles](../scoped_outcome_scorecard_v1/README.md), [actual Q2 outcome](../week_one_context_q2/summary.json).

---

## Slide 20: Three defects and how we fixed them

**Presenter:** Aravind Adari

**Duration:** 1:15 — EXTENSION; omit in the 20-minute route

**Purpose:** Give three concrete problem → fix → protection examples.

### On-slide bullets

- Simultaneous updates: detect changes made after screening.
- Compressed responses: limit expansion while reading.
- Incomplete responses: reject unfinished compressed content.

### Speaker cues

- First, another process could change the dataset registry after it was checked. The fix detects that change instead of accepting unscreened data.
- Second, a small compressed response could expand before its size was checked. We now enforce the output limit during decompression.
- Third, unfinished compressed content could appear usable. Completion checks now reject it. Each fix has a targeted regression case.

### Technical detail for questions

- Registry race (P1): pin before screening, compare-and-swap access/commit heads and retain lock-bound receipts; deterministic interleaving tests reproduce the trigger.
- Decoder issues (P1/P2): output-bounded zlib decoding plus EOF/checksum/trailer/trailing-stream validation. Decode failures retain pending byte charges when HTTPX discards a buffered prefix.
- These defects were reproduced with synthetic temporary inputs. No actual source contamination or out-of-memory incident was established. Full B01–B14 coverage remains in Backup 07.

### Visual placeholder

- Three-row problem/fix/protection graphic; one small decompression illustration. Cite the retained reproducer, not a fabricated live incident.

### Evidence

- [Registry correction](../registry_race_fix_v1/verification.json), [membership regressions](../../tests/test_membership.py).
- [HTTP correction and review limits](../bounded_decode_fix_v1/README.md).

---

## Slide 21: How we build and check the software

**Presenter:** Aravind Adari

**Duration:** 0:45 — CORE

**Purpose:** Explain tools, verification and communication through concrete practices.

### On-slide bullets

- Validate data, test failures and check the interface.
- Latest saved checks: 1,264 tests passed; one Linux-only test skipped.
- Save versioned code, reports and failure evidence.

### Speaker cues

- Input checks reject invalid data. Tests reproduce known failure cases, and interface checks verify what users see.
- The latest saved full test run passed 1,264 tests with one Linux-only skip. This supports software behavior, not the model’s understanding of meaning.
- Versioned code, dated reports and preserved failures make progress reviewable. The biweekly updates document each presenter’s reported contributions.

### Technical detail for questions

- Tools: Python/Pydantic contracts, SQLite transactions, Streamlit UI, HTTPX transport and Ollama model interfaces. Pytest includes AppTest; saved Ruff checks passed, and strict Mypy checking passed for 112 source files.
- These results are historical and were not rerun for this writing revision. Source/runtime availability and semantic correctness need separate evidence.
- Current verified checkpoints use private GitHub. Historical reports list GitLab, but current GitLab freshness is unverified. Biweekly agenda items are not proof of client approval.

### Production note

- Confirm the rubric’s GitLab delivery requirement before final submission. No GitLab operation or external client message is part of this content revision.

### Visual placeholder

- Review loop: requirement → bounded change → regression/UI checks → saved evidence → checkpoint. Avoid a decorative wall of tool logos.

### Evidence

- [Latest saved verification](../scoped_outcome_scorecard_v1/README.md).
- [Environment and commands](../../docs/project/ARCHITECTURE.md), [checkpoint policy](../../docs/maintenance/GITHUB_SYNC.md).
- [Canonical worklog](../../docs/PROJECT_WORKLOG.md).

---

## Slide 22: What works and what still needs proof

**Presenter:** Aravind Adari

**Duration:** 0:50 — CORE

**Purpose:** State current readiness and remaining risks without an invented completion percentage.

### On-slide bullets

- Working: source inspection, limited real-data comparison and test scoring.
- Unfinished: real-model integration, final evaluation and repeatable server runs.
- Available but unused: ISU Linux and Nova GPU access.

### Speaker cues

- The local inspection and comparison tools are usable. We still need a complete real-data model workflow and the final evaluation.
- We have access to Iowa State University’s Linux servers and the Nova GPU system, but have not run this workload there. Access alone does not establish runtime readiness or model performance.
- More compute may help runtime limits. It cannot recover missing source history or guarantee that a model’s interpretation is correct.

### Technical detail for questions

- The current real-domain route is deterministic-only and application-disabled. Study dispatch remains zero; original source quotas, isolated reference prerequisites and target reproduction are still open.
- The ISU code-only bundle is locally tested; actual target setup, resource allocation, model digest, endpoint and measured inference remain unqualified. Nova may require a cluster-native route.

### Production note

- Refresh status on October 26 using new retained evidence only. Preserve historical failures if later setup succeeds; do not present expected future success as completed work.

### Visual placeholder

- Readiness board with three rows: usable software / incomplete real-model evidence / available but unqualified compute. Use labels, not a project-completion pie chart.

### Evidence

- [Readiness assessment](../../docs/project/WEEK_ONE_READINESS_2026-10-24.md).
- [Current state and user compute clarification](../../docs/project/STATE.md).
- [ISU bundle verification](../isu_inference_bundle_v1/README.md).

---

## Slide 23: Next steps and proposed timeline

**Presenter:** Aravind Adari

**Duration:** 1:10 — CORE

**Purpose:** Give a concrete proposed timeline anchored to the confirmed presentation date.

### On-slide bullets

- Oct 28–Nov 10: test server and model readiness.
- Nov 11–24: connect the workflow; finalize evaluation setup.
- Nov 25–Dec 8: compare methods; address missing data.
- Dec 9–22: reproduce results; assess release readiness.

### Speaker cues

- First, validate the permitted server environment and run an approved, limited real-input model test.
- Then connect the working model route, finalize the evaluation inputs and methods, and run the agreed comparisons while retaining every outcome.
- Finally, repeat the workflow on the target system and review what is ready to release. These are proposed checkpoints, not promised completion dates.

### Technical detail for questions

- Before new dispatch, resolve C2 accounting and obtain an additive finite qualification protocol. Terminal O1/Q2/C2 experiments do not restart.
- Freeze deterministic case selection, five methods, runtime and separate LLM reference stages within approved caps. Review W1–W7 separately from original coverage/reference/closure requirements.
- The final course deadline is not supplied. Original October 25 week-one acceptance is separate; the proposed post-Demo 2 windows do not retroactively extend it. Coverage may take longer.

### Production note

- Confirm the final course deadline before converting this proposal into committed dates. Keep dependency/exit-evidence labels visible in the final timeline.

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

- Thank the audience and pause for questions.
- Both presenters should be ready to explain the system and their documented individual contributions.

### Visual placeholder

- Clean closing slide; optional small project mark. No new evidence or dense references.

---

# Backup slides — after Thank You / Questions

Use these only when a question requires additional detail. Technical terms below are defined in the audience language guide. The tables below are content references for later visual design, not instructions to put a dense table on every backup slide.

## Backup 01: Operations, decisions and lifecycle

**Question answered:** What exactly can change, and what does deferral mean?

### On-slide bullets

- Add, replace, withdraw or confirm a supported claim.
- Keep change, preservation and uncertainty decisions distinct.
- A cancelled notice does not prove that an incident ended.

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

- Match the source and exact message identity.
- Check ordering and compatibility before linking snapshots.
- A selected path still needs evidence of source eligibility.

### Technical notes

- The common inspector accepts at most 500 contexts and 10,000 predecessor declarations; invalid or duplicate full identities fail rather than being silently merged.
- Source-policy adapters retain missing/ambiguous parents, repeats, conflicts, scope drift, disappearance and unsupported contexts. Some adapter routes accept authored input only.
- Sequence selection uses supplied immediate successor edges, not all transitive pairs. It selects one longest path per source/component with deterministic tie-breaking. The selector rejects cycles and versions assigned to different components.
- Older ancestry remains unknown where not proven. Nodes/edges can establish structural relationships without establishing semantic change, authentication or quota credit.

**Evidence:** [Inspector](../../src/saferev/revision/chains.py), [CAP adapter](../../src/saferev/revision/cap_adapter.py), [snapshot adapters](../../src/saferev/revision/snapshot_adapters.py), [sequence selector](../../src/saferev/sequence_paths.py), [design](../../docs/REVISION_CHAIN_DESIGN.md).

## Backup 03: Pilot annotations and evaluation exposure

**Question answered:** What annotation research existed before the current runtime work?

### On-slide bullets

- Retain separate model judgments and their disagreements.
- Clarify labels when reviewers answer different questions.
- Previously inspected examples remain development data.

### Technical notes

- Two early Astra annotation runs agreed on 8/15 categories; seven cancellation disagreements exposed ambiguity between lifecycle, current claims and retained history.
- Later frozen v2 passes separated those axes and audited exact fields. Agreement remained silver consistency evidence, not human gold or independent semantic accuracy.
- A source-only packet bound five NWS headline end-time questions across ten source records; separate proposal and semantic-review artifacts were retained. Proposer isolation was not established merely by calling the packet source-only.
- The historical exploratory split contained three groups with nine pairs in development and three groups with six pairs in the subset named test. All 15 pairs had been inspected before splitting, so this was not an untouched held-out test.
- Step 1 completed the contracts and evaluation definitions, not the full reserved benchmark. Current maintained documentation uses LLM annotation and separate LLM verification, with no human-annotation dependency.

**Evidence:** [Annotation history](../agent_annotations/README.md), [development packet](../development_packet_notes.md), [pilot review](../proposal_semantic_review_v1/README.md), [split](../CAP_event_split_notes.md), [Step 1 closure](../step1_closure_v1/README.md).

## Backup 04: Collection and original research coverage

**Question answered:** Why do many collected records not imply benchmark completion?

### On-slide bullets

- Count usable revision pairs, related groups and longer sequences.
- Keep related versions together; record prior exposure.
- Test examples and repeated downloads cannot satisfy real-data targets.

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

- Record each attempt before requesting a model answer.
- Keep failed experiments stopped and preserve their results.
- Approve any new protocol without resetting spent capacity.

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

- Link a selected feature back to its original capture.
- Recheck its identity, processing code and permission to use it.
- Keep assessment separate from permission to save changes.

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

- Correct identity, stored-state and evidence-handling defects.
- Limit data expansion and retain resource charges on failure.
- Keep regression tests and the original failed attempts.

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

- Link each reported feature to its code and evidence.
- Use the main talk for decisions and observable behavior.
- Keep implementation details available for technical questions.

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

- Working software and valid research results need different evidence.
- Report negative model outcomes as well as successful runs.
- Keep unmet completion requirements visible.

### Acceptance table

| Gate | Current evidence-supported scope | Remaining acceptance |
| --- | --- | --- |
| W1 | Authored source-policy relationship inspection | Broader real chain/context evidence remains limited. |
| W2 | Bounded WZDx four-field mapping | Semantic applicability and unsupported scope stay explicit. |
| W3 | Saved bounded selected view/real pair | Fresh delivery still requires current custody and authorization. |
| W4 | Actual authored two-stage operation | LLM annotation and separate LLM verification on eligible real input remain incomplete. |
| W5 | Source report, simulated history and actual failure inspection | Real-model history and an eligible guarded outcome remain incomplete. |
| W6 | Methods and offline scoring implemented | Study/input/runtime/reference freeze and scheduled results absent. |
| W7 | Deterministic recovery and clean-source reproduction | Fresh installation, Linux/GPU execution and complete real-workflow reproduction remain unverified. |
| Original research closure | Requirements preserved | Four-source quotas, reference and closure gates remain open. |

### Risk register

- R01: server/model workload has not been qualified despite available access.
- R02: integration of the actual two-stage model route with real-domain assessment is incomplete.
- R03: C2 rejection/completion accounting remains unresolved.
- R04: the fixed study and isolated reference stages have not run.
- R05: source coverage, context and real multi-version sequences remain incomplete.
- R06: correlated LLM judgments do not establish semantic reliability.
- R07: fresh installation and repeatable target-server runs remain unverified.
- R08: source availability and unknown historical active time constrain forecasting.

### Date distinction

- October 25, 00:30:32 America/Chicago: original week-one acceptance deadline.
- October 27: confirmed Demo 2 presentation, not a replacement deadline.
- October 28 onward: proposed planning windows, subject to actual final course deadline and gate evidence.

**Evidence:** [Accepted PRD](../../docs/project/WEEK_ONE_PRD_2026-10-18.md), [readiness assessment](../../docs/project/WEEK_ONE_READINESS_2026-10-24.md), [canonical state](../../docs/project/STATE.md).

## Backup 10: Reproduction, persistence and ISU/Nova setup

**Question answered:** What has been reproduced, and what must happen on the target?

### On-slide bullets

- Retain exact inputs and failed attempts.
- Test the target server before running the study.
- Distinguish setup checks from model and evaluation results.

### Technical notes

- Latest saved product check: 1,264 tests passed, one Linux-only test was skipped, and 21 subtests were reported; Ruff and strict Mypy passed. These are historical Mac implementation checks.
- A clean code snapshot reproduced 16 authored family/profile combinations and four WZDx scorecards using existing installed dependencies. This did not prove a fresh wheel installation or target Linux/Nova execution.
- Exact registry bytes are persisted through content-addressed gzip snapshots because the runtime ledger exceeds GitHub's single-file limit. Restore/check published prefixes before registry use; do not create an empty substitute.
- The isolated ISU bundle is stdlib-only, Python 3.9-compatible, with separated runtime/model/identity/output paths, pinned archive hash/size, bounded extraction, selftest/doctor and temporary localhost serving.
- Actual target installation, namespace isolation, GPU execution and project inference remain unverified. Nova's permitted scheduler/container/GPU route must be established instead of assuming the CPU-server bwrap design transfers unchanged.
- Model staging, endpoint qualification and further calls require a concrete approved finite protocol. Do not auto-download a model, install a permanent service or reset attempt budgets.

**Evidence:** [Local reproduction guide](../../docs/maintenance/LOCAL_INSPECTION_REPRODUCTION.md), [ISU runbook](../../docs/maintenance/ISU_ISOLATED_INFERENCE_README.md), [bundle release evidence](../isu_inference_bundle_v1/README.md), [registry snapshots](../../src/saferev/registry_snapshot.py).

## Backup 11: Contribution credits and client communication

**Question answered:** What did each presenter contribute, and how is progress communicated?

### On-slide bullets

- Aravind: source history, dataset preparation and safeguards.
- Sai Ujwal: interface, model workflow and evaluation methods.
- Shared review, testing and documentation.

### Report-backed contribution record

| Presenter | Week 6 documented emphasis | Week 8 documented emphasis |
| --- | --- | --- |
| Aravind Adari | Reference identity; normalized provenance; annotation records; source-scoped matching, deduplication and exports. Shared replay/test/audit review. | Source-specific validation/relationships; collection/intake checks; grouping, exposure and reserved safeguards; registry race/snapshot/intake verification; documentation and integration review. |
| Sai Ujwal | Research tab; replay views; baseline scorecard; regression validation. Shared provenance, stale-result, test and documentation review. | Persistent extraction/proposal/review/history workflow; Pipeline controls; five development methods; expected-state/failure handling; regression coverage and attempt documentation. |

### Attribution and communication limits

- The maintained Week 6 report describes equal shared work with different emphases. The actual Week 6 and Week 8 PDFs substantiate the areas above; they are historical contribution records, not proof of exclusive ownership of every later feature.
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

- Use saved evidence if live inspection is unavailable.
- Label real inputs, supplied tests and simulated responses.
- Keep the demonstration within three minutes.

### Prepared assets — October 25, 2026

| Asset | Source to use | Required caption |
| --- | --- | --- |
| Current architecture figure | Native editable diagram on Slide 04 | Implemented / supplied-simulated / incomplete path legend |
| Graph example | Native editable diagram on Slide 07 | Illustrative authored structure |
| Real field comparison | Native table on Slide 11 from the saved WZDx report | Real source fields; semantic execution not assessed |
| Scoped comparison screenshot | Actual application capture on Slide 12 | Supplied authored example; no catalog change |
| Scorecard screenshot | Actual Preserve everything profile on Slide 18 | Supplied authored outcomes; not model accuracy |
| Failure-history screenshot | Actual retained Q2 inspection on Slide 19 | Actual real-input timeout; verification not dispatched |

All visible slide text, diagrams, chart labels, captions, reference descriptions and
speaker notes are English. The 36-page native deck has 24 main slides and 12 backups;
the reviewed page images are also saved in the local Codex Slides project. No fallback
video was recorded. The saved figures and screenshots support the same 2:40 demo.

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
| Concise problem/goals | 02 | One brief problem reminder and one Demo 1 baseline slide |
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

- Audience editing: main bullets use plain language; short spoken explanations introduce the concept, and technical Q&A notes preserve implementation detail. Production directions are separate from the spoken cues.
- The principal baseline is the [October 24 progress report source](../project_progress_2026-10-24/REPORT.md) and its [PDF](../../output/pdf/SafeRev_Demo1_to_Current_Progress_2026-10-24.pdf), checked against source files and saved results in the preceding review.
- Presentation logistics and names follow the user's current instructions. Contribution credits were cross-checked against the actual Week 6 and Week 8 PDFs, including rendered contribution pages.
- Main slide bullets do not state an audited project-completion percentage. Earlier percentage bands described PDF space only.
- Every main slide has a distinct purpose: architecture, evidence, graph, scope, admission, example, decision boundary, model stages, execution, recovery, outcomes, methods, measurement, demonstration, fixes, practices, status, timeline.
- Numeric results have a declared context: original CAP corpus, bounded real WZDx pair, authored method walkthrough, actual operational attempts or supplied scorecard profiles. Do not combine their denominators.
- No current source scan, product test run, model call, raw-source/registry operation, target connection, GPU job, new application screenshot, client message or deck rendering was performed to create this Markdown draft. Historical report contribution pages were rendered for reading; required checkpoint snapshotting is a separate project-persistence operation.
- This file is a presentation content artifact, not a replacement for the canonical state/worklog, frozen protocols or original biweekly reports.
