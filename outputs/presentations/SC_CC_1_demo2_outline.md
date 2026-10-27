# Demo 2 content base — SC_CC_1

**Project:** Can Language Models Understand What an Update Actually Changes?

**Presentation date:** Tuesday, October 27, 2026

**Research evidence through:** October 24, 2026; repository checked at `ae29fc073b9f3b3dffb9755467f9ecc6e548dcf2`.

**Editorial revision:** October 26, 2026. This Markdown is the revised authoring base; existing PDF/PPTX exports precede this revision and must be regenerated after content review.

**Language, structure and visual review:** revised October 25, 2026 in response to the annotated deck; research results retain the stated evidence snapshot

**Presenters:** Sai Ujwal, followed by Aravind Adari

**Format:** Markdown slide draft with minimal visible bullets, spoken explanations, visual briefs and technical backups.

**Preparation baseline:** 25:00, including a 2:40 demonstration

**Required delivery route:** 20:00, omitting four explicitly marked extension slides

**Exports:** [Presentation PDF](final/SC_CC_1_demo2_slides.pdf), [editable PowerPoint](final/SC_CC_1_demo2_slides.pptx), and [English speaker notes](final/SC_CC_1_demo2_speaker_notes.md)

## Authoring and delivery rules

- Use a pure-white background on every slide. Render only essential audience-facing text and meaningful visuals; move production notes and nonessential caveats off canvas.
- Keep speaker cues, technical detail, references and production instructions in English notes. Keep necessary source/evidence distinctions concise and place them beside the relevant example.
- Use one principal message per slide; explain the visual rather than reading bullets.
- Sai Ujwal presents Slides 01–12. Aravind Adari presents Slides 13–24.
- Use exactly one handoff: after Slide 12, at 10:00 in the required route or 12:30 in the preparation baseline.
- Sai introduces himself and names the team on Slide 01; Aravind briefly introduces himself on Slide 13. No additional speaker switches are needed.
- Presenting a component does not imply sole development ownership. Contribution credits follow the reports, with shared review acknowledged.
- Omit Slides **08, 10, 15 and 17** for the 20-minute route. Each contributes 1:15 of optional explanation; neither presenter loses more speaking time than the other.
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
| 01 | Can LLMs Understand What an Update Changes? | Sai Ujwal | 0:30 | 00:00–00:30 | 00:00–00:30 |
| 02 | Four decisions for an incoming update | Sai Ujwal | 0:45 | 00:30–01:15 | 00:30–01:15 |
| 03 | Demo 1: a guarded revision transaction | Sai Ujwal | 0:45 | 01:15–02:00 | 01:15–02:00 |
| 04 | Features developed since Demo 1 | Sai Ujwal | 1:15 | 02:00–03:15 | 02:00–03:15 |
| 05 | One workspace for four source formats | Sai Ujwal | 1:00 | 03:15–04:15 | 03:15–04:15 |
| 06 | Traceable evidence behind each result | Sai Ujwal | 1:00 | 04:15–05:15 | 04:15–05:15 |
| 07 | Message history: connect related versions | Sai Ujwal | 1:15 | 05:15–06:30 | 05:15–06:30 |
| 08 | Recovering missing alert history | Sai Ujwal | 1:15 | Extension — omit | 06:30–07:45 |
| 09 | A richer claim model for place, time and evidence | Sai Ujwal | 1:15 | 06:30–07:45 | 07:45–09:00 |
| 10 | Selecting a record without exposing the evaluation set | Sai Ujwal | 1:15 | Extension — omit | 09:00–10:15 |
| 11 | Real-data milestone: an Iowa road-work comparison | Sai Ujwal | 1:15 | 07:45–09:00 | 10:15–11:30 |
| 12 | New inspection tools: compare, explain and export | Sai Ujwal | 1:00 | 09:00–10:00 | 11:30–12:30 |
| 13 | Proposal and separate verification | Aravind Adari | 0:50 | 10:00–10:50 | 12:30–13:20 |
| 14 | Application safeguards beyond model approval | Aravind Adari | 0:50 | 10:50–11:40 | 13:20–14:10 |
| 15 | Persistent jobs and restart-safe history | Aravind Adari | 1:15 | Extension — omit | 14:10–15:25 |
| 16 | Runtime bottlenecks and our response | Aravind Adari | 1:00 | 11:40–12:40 | 15:25–16:25 |
| 17 | Five methods prepared for comparison | Aravind Adari | 1:15 | Extension — omit | 16:25–17:40 |
| 18 | Scorecard: missed changes and collateral edits | Aravind Adari | 0:45 | 12:40–13:25 | 17:40–18:25 |
| 19 | Demonstration: inspect evidence, outcomes and failure | Aravind Adari | 2:40 | 13:25–16:05 | 18:25–21:05 |
| 20 | Major bugs fixed and why they mattered | Aravind Adari | 1:15 | 16:05–17:20 | 21:05–22:20 |
| 21 | What the tests protect in practice | Aravind Adari | 0:45 | 17:20–18:05 | 22:20–23:05 |
| 22 | Current delivery and next integration milestones | Aravind Adari | 0:45 | 18:05–18:50 | 23:05–23:50 |
| 23 | Next steps: proposed biweekly plan | Aravind Adari | 1:00 | 18:50–19:50 | 23:50–24:50 |
| 24 | Thank You / Questions | Aravind Adari | 0:10 | 19:50–20:00 | 24:50–25:00 |

**Equal participation:** 10:00 each in the required route; 12:30 each in the preparation baseline. Questions follow the main talk unless the instructor includes them inside the slot.

---

## Slide 01: Can LLMs Understand What an Update Changes?

**Presenter:** Sai Ujwal

**Duration:** 0:30 — CORE

### On-slide bullets

- Demo 2: source history, guarded revision and outcome evaluation
- SC_CC_1 · Sai Ujwal · Aravind Adari
- October 27, 2026

### Speaker cues

- Introduce the team and the project focus. The formal research question remains: Can Language Models Understand What an Update Actually Changes?
- The talk emphasizes the software and research infrastructure added since Demo 1, what we can demonstrate, and the next integration milestones.

### Visual placeholder

- White cover with a clear title and one meaningful subtitle; no dark background.

### Evidence

- [Project state](../../docs/project/STATE.md).
- Week 6 and Week 8 contribution reports: see [Backup 11](#backup-11-contribution-credits-and-client-communication).

---

## Slide 02: Four decisions for an incoming update

**Presenter:** Sai Ujwal

**Duration:** 0:45 — CORE

### On-slide bullets

- ADD a new, explicitly supported fact.
- REVISE an existing fact; PRESERVE unrelated facts.
- DEFER a decision when essential context is missing.

### Speaker cues

- Use one illustrative road-work message: work now ends at 20:00 and a new detour is open. The existing catalog identifies Bridge A, eastbound.
- Add the explicitly stated detour fact; revise the old 18:00 end time to 20:00; retain the location; leave actual reopening unresolved because the message does not establish it.
- ADD concerns a new claim, not merely receiving a new message. This illustration explains decisions; it is not a newly executed real WZDx example. The specific real-domain mapper still has its documented four-field boundary.

### Visual placeholder

- One illustrative message above four decision rows, with concrete outputs. Explain the update concept here once.

### Evidence

- [Requirements: intended system and boundaries](../../docs/PROJECT_REQUIREMENTS.md).

---

## Slide 03: Demo 1: a guarded revision transaction

**Presenter:** Sai Ujwal

**Duration:** 0:45 — CORE

### On-slide bullets

- A typed proposal identified the action, target and evidence.
- Application checks ran before any state change.
- Successful edits saved the before-and-after record in SQLite.

### Speaker cues

- Walk through the Demo 1 transaction: input and existing claims, a proposed operation with its evidence, validation on a copy, and a persisted before-and-after receipt.
- The original controlled scenario supported this transaction. Live NWS retrieval was demonstrated through a separate path. Do not claim a real alert was already driving the controlled revision executor.
- Demo 2 adds source history, broader ingestion, a richer claim contract, durable jobs and evaluation tools to this baseline.

### Technical detail for questions

- Demo 1 used Pydantic RevisionProposal validation and the copied-state executor. APPLY was all-or-nothing; successful mutations were persisted before session state advanced.
- The explicit deterministic fallback accepted only the exact seeded Zone A scenario after model failure. It was not an automatically fabricated model response.

### Visual placeholder

- Four-stage transaction with the concrete information produced at each stage; no repeated road or zone before/after example.

### Evidence

- [Original Demo 1 README](https://github.com/Aravind3512/Creative-component/blob/5b5db3b8db26ad53681c4437cbe8882763ee612a/README.md).
- [Historical foundation and subsequent milestones](../../docs/PROJECT_WORKLOG.md).

---

## Slide 04: Features developed since Demo 1

**Presenter:** Sai Ujwal

**Duration:** 1:15 — CORE

### On-slide bullets

- Capture four source formats in one workspace.
- Trace message history and compare scoped facts.
- Inspect durable workflows and measure revision outcomes.

### Speaker cues

- Name the new capabilities directly: four source formats, traceable evidence and relationship inspection, claims with location/time/citations, persistent proposal/review history, and methods with scoped scoring.
- Each following slide covers a distinct developed capability or a concrete engineering issue, rather than restating the update rule.
- The complete real-data model route is still an integration milestone. Demonstrated source tools and supplied test workflows do not constitute a finished real-model study.

### Technical detail for questions

- Source adapters, relationship policies, scoped comparisons, model interfaces and guarded execution are separate boundaries. SQLite persists jobs, attempts, stage artifacts and transitions.
- General authored execution and the deterministic real-view assessment route have different capabilities. Current real-domain assessment does not authorize application.

### Visual placeholder

- A flat feature overview: source workspace, history inspection, scoped data model, durable pipeline, evaluation. Each has one concrete user benefit.

### Evidence

- [Integrated workflow](../../docs/INTEGRATED_WORKFLOW.md).
- [Current architecture and later additive boundaries](../../docs/project/ARCHITECTURE.md).
- [Research contracts](../../src/saferev/research_contract.py), [store](../../src/saferev/research_store.py), [worker](../../src/saferev/research_worker.py).

---

## Slide 05: One workspace for four source formats

**Presenter:** Sai Ujwal

**Duration:** 1:00 — CORE

### On-slide bullets

- NWS: weather alerts and declared message references.
- FEMA IPAWS: archived emergency alerts.
- GTFS-Realtime and WZDx: transit notices and road work.

### Speaker cues

- We expanded the original weather-only collection path to four source families in one workspace.
- CAP alerts use declared identities and references. Transit records retain affected routes/stops and separate active periods. Road-work records retain event, location, direction and update times.
- Explain how each source identifies events and represents updates. The workspace preserves those source-specific distinctions.

### Technical detail for questions

- National Weather Service (NWS) and the Federal Emergency Management Agency’s Integrated Public Alert and Warning System (FEMA IPAWS) use Common Alerting Protocol (CAP) identities and references. The FEMA route here is an archive, not live emergency dispatch.
- General Transit Feed Specification Realtime (GTFS-Realtime) retains informed-entity selectors and disjoint active periods. Work Zone Data Exchange (WZDx) retains event identity, geometry, direction and source-clock fields.
- Manual fetches are bounded. A successful connection does not establish freshness or universal geographic coverage. The existing single-alert analysis path can return source quotations, findings and uncertainty.

### Visual placeholder

- Four clean source blocks, without decorative boxes or a footnote. Put archive context inside the IPAWS description.

### Evidence

- [Adapters](../../src/saferev/sources.py), [transit parser](../../src/saferev/transit.py).
- [Four-source policy definitions](../source_policies_v1/README.md).
- [Current application usage](../../README.md).

---

## Slide 06: Traceable evidence behind each result

**Presenter:** Sai Ujwal

**Duration:** 1:00 — CORE

### On-slide bullets

- Save the original source and its digital fingerprint.
- Trace each result back to the exact input.
- Retain failures alongside successful attempts.

### Speaker cues

- The new evidence path makes a result inspectable: the original bytes are retained before processing, their hash identifies the saved content, and later records point back to it.
- This lets the team reproduce a comparison and diagnose whether a problem came from collection, parsing or model output.
- Receipts, normalized records, the dataset registry and the model-attempt ledger have separate responsibilities. A hash checks retained bytes, not the truth of a source claim.

### Technical detail for questions

- Receipts bind requests, transport/raw hashes and normalization inputs. Source acceptance and benchmark eligibility require additional checks beyond successful capture or parsing.
- Current capture_guard v2 pins the output-bounded decoder and an approved finite collection card. Frozen v1 network paths remain historical reproduction APIs.
- The source store, dataset registry and model-attempt ledger serve different purposes. Registry compare-and-swap checks and lossless snapshots preserve integrity and persistence.

### Visual placeholder

- A full-width evidence chain with five labeled artifacts; one practical benefit below, with no repeated global application workflow.

### Evidence

- [Capture guard](../../src/saferev/capture_guard.py), [receipt binding](../../src/saferev/capture_binding.py).
- [Registry](../../src/saferev/group_registry.py), [membership](../../src/saferev/membership.py).
- [Bounded HTTP amendment](../bounded_decode_fix_v1/README.md).

---

## Slide 07: Message history: connect related versions

**Presenter:** Sai Ujwal

**Duration:** 1:15 — CORE

### On-slide bullets

- Link versions using source identities and update rules.
- Expose missing history, conflicting versions and cycles.
- Prepare comparisons only when the relationship is supported.

### Speaker cues

- This is the chain/graph feature. Each node is a message version; a directed connection represents a source-supported candidate relationship to another version.
- The software checks source identity and ordering. Similar wording alone cannot create a link.
- The illustration shows what the logic can diagnose. It is an authored structural example, not evidence that a real three-message chain was recovered or that the current UI is an interactive graph canvas.

### Technical detail for questions

- CAP lookup is scoped by source, sender, identifier and timestamp. Snapshot relationships depend on source-specific identity, ordering, adjacency and context checks.
- The common inspector diagnoses missing direct context, unknown or missing older ancestry, conflicting version bytes, cross-provider mismatches, branches, merges and cycles.
- Sequence selection uses supplied successor edges and deterministic longest-path selection; it grants zero automatic real-sequence quota credit. Some graph shapes are demonstrated only with authored fixtures.

### Visual placeholder

- One large editable graph with a linked pair, branch and missing predecessor. Label it simply as a message-linking example.

### Evidence

- [Reference resolver](../../src/saferev/chains.py), [ancestry manifest](../../src/saferev/source_manifest.py).
- [General chain inspector](../../src/saferev/revision/chains.py), [sequence selector](../../src/saferev/sequence_paths.py).
- [Source-protocol UI](../../src/saferev/ui/protocol_inspection.py).

---

## Slide 08: Recovering missing alert history

**Presenter:** Sai Ujwal

**Duration:** 1:15 — EXTENSION; omit in the 20-minute route

### On-slide bullets

- An update can name an earlier message that was not collected.
- We audited 113 saved alerts and their declared references.
- Missing history is now visible before comparison.

### Speaker cues

- Explain the reason for the audit first: a later message may depend on an older alert that is absent from our saved collection.
- The historical audit found 15 candidate links and seven pairs with incomplete older history. These are counts of retained records and structural relationships, not accuracy rates.
- Valid header-only cancellations were normalized rather than discarded. Recovery probes found mentions of missing identifiers but not the exact missing message bodies. No three-message path was resolved in this saved corpus.

### Technical detail for questions

- The historical corpus contains 65 locally classified IPAWS and 48 NWS records, with eight Update links and seven Cancel links. Seven candidate pairs have incomplete declared ancestry.
- Six conservative review groups reduce leakage risk; they are not authenticated physical incidents. Archive and saved-envelope recovery outcomes are bounded observations, not proof that the messages never existed.

### Visual placeholder

- Problem → audit → result. Use 113 records,15 candidate links and7 context gaps with words explaining each count; remove the unhelpful NWS/IPAWS bar chart.

### Evidence

- [CAP audit](../CAP_cancellation_audit.json), [completeness summary](../CAP_source_completeness_groups.json).
- [Recovery notes](../CAP_saved_envelope_recovery_notes.md), [archive-probe notes](../CAP_official_archive_probe_notes.md).

---

## Slide 09: A richer claim model for place, time and evidence

**Presenter:** Sai Ujwal

**Duration:** 1:15 — CORE

### On-slide bullets

- Represent what happened, where and when.
- Keep affected entities and time periods distinct.
- Attach evidence to each claim.

### Speaker cues

- Focus on a concrete data-model change. The earlier prototype used a simpler claim representation; the additive ScopedClaim contract records the context needed for real-source comparison.
- Two directions of the same road or two separate operating periods must not collapse into one undifferentiated status.
- Explain how storing location, active periods and citations prevents unrelated facts from being merged. Unknown fields remain explicit, and legacy artifacts stay unchanged.

### Technical detail for questions

- ScopedClaim is an additive contract covering entity, predicate/value, geography, affected sub-entities, separate validity periods, source identity/version and indexed citations. Unknown fields remain explicit.
- Legacy unscoped artifacts are preserved. Content, source lifecycle and historical retention are distinct; a citation/provenance refresh is not automatically a semantic mutation.

### Visual placeholder

- Before/now data-model comparison with a compact field map and the practical result: different places and time windows stay distinct.

### Evidence

- [Scoped contract](../../src/saferev/claim_contract.py), [contract evidence](../claim_contract_v1/README.md).
- [Authored scoped comparison](../../src/saferev/revision/comparison.py).

---

## Slide 10: Selecting a record without exposing the evaluation set

**Presenter:** Sai Ujwal

**Duration:** 1:15 — EXTENSION; omit in the 20-minute route

### On-slide bullets

- A saved feed can contain both development and reserved records.
- Deliver only the permitted feature and required context.
- Bind that view to its original capture and current permissions.

### Speaker cues

- Explain the engineering obstacle: permission to inspect one record did not permit opening every sibling record in the same saved feed.
- The selected-feature view preserves the parent hash, feature identity and transformation history. Admission and pair certification add separate checks.
- The earlier full-envelope denial remains retained. This selection protects evaluation exposure and does not grant new source or model-delivery authority.

### Technical detail for questions

- The selected-feature view binds the parent capture hash, original feature index/hash, provider/event identity, transformation code and derived bytes.
- Admission rechecks current membership and provenance. Pair certification separately binds the index, group, receipts, adjacency and source policy; a view alone is not a certified pair.
- Reserved data remains sealed. This boundary does not authorize arbitrary real uploads or model delivery.

### Visual placeholder

- One source envelope, one selected development feature and reserved siblings left outside the delivered view.

### Evidence

- [Feature projection](../../src/saferev/source_views/wzdx.py), [admission](../../src/saferev/source_views/admission.py), [pair certification](../../src/saferev/source_views/pair.py).
- [Admission regressions](../../tests/test_view_admission.py), [actual pair certificate](../wzdx_pair_certificate_v1/actual_result.json).

---

## Slide 11: Real-data milestone: an Iowa road-work comparison

**Presenter:** Sai Ujwal

**Duration:** 1:15 — CORE

### On-slide bullets

- Compared the same IA-92 eastbound feature across two versions.
- Two estimated schedule fields changed; vehicle impact stayed unchanged.
- Missing event status remained unresolved.

### Speaker cues

- This is a real saved Iowa DOT road-work record. Estimated start moved from October 19 to October 14; estimated end moved from October 22 to October 16.
- Show UTC and estimated labels beside the dates. These source schedule changes do not establish that work actually began or ended on those dates.
- Six observations contained two distinct versions, producing one bounded development pair. Vehicle impact remained all-lanes-open; event status was not supplied. This did not grant global quota credit or permission to execute a real-domain edit.

### Technical detail for questions

- Exact 2026 values in UTC: start 2026-10-19T13:00:00Z → 2026-10-14T13:00:00Z; end 2026-10-22T23:00:00Z → 2026-10-16T23:00:00Z. Both date-accuracy fields are estimated.
- Six observations contained two distinct versions. The certificate establishes one bounded real development pair, not a three-version chain, semantic correctness, execution permission or global benchmark quota credit.
- The four-field source report retains unknown older ancestry and applicability. It includes no LLM annotation or separate LLM verification.

### Visual placeholder

- A clean two-version comparison with exact saved UTC dates. Keep source identity, estimated dates, vehicle impact and absent status visible.

### Evidence

- [Actual readable source report](../readable_change_report_v1/real_source_report.md).
- [Domain mapper](../../src/saferev/source_views/domain.py), [report exporter](../../src/saferev/source_views/report.py).
- [Pair certificate](../wzdx_pair_certificate_v1/actual_result.json).

---

## Slide 12: New inspection tools: compare, explain and export

**Presenter:** Sai Ujwal

**Duration:** 1:00 — CORE

### On-slide bullets

- Inspect each comparison and its supporting evidence.
- See unresolved context beside the result.
- Export a readable report or technical JSON.

### Speaker cues

- Show the actual scoped comparison interface as a newly developed inspection tool. Explain the row-level outcome, supporting context/citations and export control.
- The captured view uses supplied authored WZDx examples. It demonstrates software behavior without a model call or catalog mutation.
- Conclude Sai Ujwal’s section. Handoff once: Aravind will explain proposal/review stages, execution safeguards, evaluation and the engineering results.

### Technical detail for questions

- The authored comparator uses unique exact entity/predicate/geography/affected-scope keys and compares value, active status and validity separately. Ambiguous matches defer.
- An unmatched claim is a NEW_CANDIDATE, not an authorized ADD. Missing current claims do not imply RETRACT. The real-domain comparator preserves unknown ancestry and applicability.

### Visual placeholder

- Large genuine comparison screenshot with three short callouts: row-level reasons, context/citations, export. No repeated decision-flow diagram.

### Evidence

- [Comparison implementation](../../src/saferev/revision/comparison.py), [bounded real-domain comparison](../../src/saferev/source_views/domain.py).
- [Domain regressions](../../tests/test_wzdx_domain.py).

---

## Slide 13: Proposal and separate verification

**Presenter:** Aravind Adari

**Duration:** 0:50 — CORE

### On-slide bullets

- One model pass proposes evidence-based changes.
- A separate pass checks the proposal.
- Retain both responses, including disagreement.

### Speaker cues

- Aravind introduces himself at the single midpoint handoff.
- The first stage produces a candidate change; the second stage evaluates the proposal against source evidence. Separate passes do not guarantee statistically independent judgments.
- Responses are saved before parsing. A verifier’s supporting label is evidence to inspect; it is not permission for the model to write application state.

### Technical detail for questions

- The native route separates LLM annotation from LLM verification. Verification receives source facts and candidate operations while annotation reasoning is withheld; it cannot silently repair the original response.
- A separate pass may use the same model, so errors can be correlated. The older generic pipeline can also include extraction; it is not identical to every two-stage interface.

### Visual placeholder

- Two distinct input/output lanes for proposal and verification, feeding retained records and a host-controlled application gate.

### Evidence

- [Native model contracts](../../src/saferev/research_native.py), [verification transform and budgets](../../src/saferev/model_runtime/budget.py).
- [Domain workflow](../../src/saferev/source_views/workflow.py).

---

## Slide 14: Application safeguards beyond model approval

**Presenter:** Aravind Adari

**Duration:** 0:50 — CORE

### On-slide bullets

- Check permission, source evidence and expected old values.
- Save the permitted change and history together.
- Reject unsupported or non-executable operations.

### Speaker cues

- Use O1 as a concrete safeguard result. In actual calls on authored tests, a model proposed replacing unchanged content and a verification pass supported it; the host rejected the non-executable operation.
- O1 completed two authored cases/four calls operationally. That is evidence that the host boundary can reject the bad operation, not a model accuracy result.
- Current real-domain assessment remains application-disabled. The general controlled executor and that real-domain path have distinct capabilities.

### Technical detail for questions

- An external LOCAL_RESEARCH permit binds source/context, configuration, implementation and execution scope. Review and complete expected-catalog checks precede guarded replay.
- SQLite commits state, before/after transition and terminal outcome atomically. Authored generic execution is tested; the current real-domain workflow remains assessment-only with application disabled.

### Visual placeholder

- Three host checks, followed by a compact O1 evidence strip: unchanged content → proposed REPLACE → verifier support → host rejection.

### Evidence

- [Guarded research contracts](../../src/saferev/research_contract.py), [transactional store](../../src/saferev/research_store.py).
- [Pipeline guard regressions](../../tests/test_research_pipeline.py), [domain route restrictions](../../tests/test_domain_workflow.py).

---

## Slide 15: Persistent jobs and restart-safe history

**Presenter:** Aravind Adari

**Duration:** 1:15 — EXTENSION; omit in the 20-minute route

### On-slide bullets

- Save stage artifacts, raw attempts and job transitions.
- Reuse a completed stage after an interruption.
- Prevent duplicate model calls and repeated application.

### Speaker cues

- SQLite stores job, attempt and transition history. Restart handling identifies the completed stage and reuses its saved artifact.
- Controlled recovery tests verify that completed inference is not repeated and that a completed job returns the same receipt without applying a second edit.
- Failed or partial responses stay visible. Terminal O1/Q2/C2 outcomes cannot be turned into permission to retry by restarting the interface.

### Technical detail for questions

- ResearchStore persists jobs, attempts, raw chunks, validated artifacts and transitions. The bounded foreground worker supports queue/run/stop/refresh without installing a permanent service.
- Completed artifacts are reused. A prior attempt without a validated artifact prevents automatic resampling. Duplicate/stale jobs and expected-state checks prevent duplicate application.
- The simulated real-view walkthrough ended DEFERRED with identical catalogs; this is software recovery evidence, not actual real-model success.

### Visual placeholder

- A horizontal stage timeline interrupted once, then resumed from its stored artifact; a preserved attempt count makes the benefit concrete.

### Evidence

- [Store recovery](../../src/saferev/research_store.py), [worker](../../src/saferev/research_worker.py).
- [History UI](../../src/saferev/ui/domain_history.py), [recovery tests](../../tests/test_domain_workflow.py).

---

## Slide 16: Runtime bottlenecks and our response

**Presenter:** Aravind Adari

**Duration:** 1:00 — CORE

### On-slide bullets

- Authored cases: both model stages completed.
- Real input: context fit; inference timed out.
- Cloud request: authentication failed; follow-up remains.

### Speaker cues

- Explain what each experiment taught us. O1 exercised the two-stage software on authored cases. Q2 accepted the full input within context but returned zero bytes before the 180second timeout. C2 failed authentication with HTTP 401.
- Q2 used 6,085 input tokens plus512reserved output within 8,192 context; this retained attempt did not fail because the declared packet exceeded that context. The runtime cause has not been proven.
- The response is staged qualification: the isolated ISU bundle/runbook is prepared, Linux/Nova access is secured, and target runtime/model qualification is the next step. C2 rejection/completion accounting remains unresolved. No server or GPU workload is claimed as already run.

### Technical detail for questions

- O1 completed two authored cases/four calls. An unchanged-content REPLACE received a SUPPORTED verification judgment; host binding returned REJECTED_NONEXECUTABLE. The result is operational-only, not semantic accuracy.
- Q2 preflight: 6,085 input tokens + 512 reserved output tokens within an 8,192-token context window. Annotation timed out around 180 seconds with zero response bytes; verification/control were not dispatched.
- C2 returned HTTP 401. Its terminal protocol remains stopped and rejection/completion accounting requires supported resolution before a new bounded experiment.

### Visual placeholder

- Experiment → observed bottleneck → next response. Use a small context-fit arithmetic diagram and a concrete compute/connection action, not three unexplained experiment IDs.

### Evidence

- [O1 actual summary](../week_one_operational_o1/summary.json).
- [Q2 actual summary](../week_one_context_q2/summary.json).
- [C2 actual result](../ollama_cloud_c2_connectivity_v1/result.json).

---

## Slide 17: Five methods prepared for comparison

**Presenter:** Aravind Adari

**Duration:** 1:15 — EXTENSION; omit in the 20-minute route

### On-slide bullets

- Preserve all and metadata-only baselines.
- Direct prompting and structured proposals.
- Aggressive replace-all as an isolated offline stress comparison.

### Speaker cues

- These are five implemented comparison methods, not five demonstrated successful real-model strategies.
- The controlled development harness exercised20family/method combinations, with 8fixture updates applied. The study remains to be frozen and run.
- The replace-all method is confined to the isolated offline comparison. It is not an automatic production action.

### Technical detail for questions

- The five development methods are preserve-all, metadata-only, direct prompting, structured guarded revision and offline replace-all.
- The integrated deterministic walkthrough exercised 20 authored source/method combinations, including eight applied fixture updates. These are software demonstrations, not measured model-study results.
- The final method/input/runtime/reference freeze and fixed study remain incomplete.

### Visual placeholder

- Five flat strategy lanes with one short behavior each; group the two baselines, two model methods and offline stress method without card clutter.

### Evidence

- [Implemented workflow and method behavior](../../docs/INTEGRATED_WORKFLOW.md).
- [Development fixtures](../../src/saferev/research_demo.py), [method execution](../../src/saferev/research_worker.py).

---

## Slide 18: Scorecard: missed changes and collateral edits

**Presenter:** Aravind Adari

**Duration:** 0:45 — CORE

### On-slide bullets

- Measure required changes and unaffected claims separately.
- Distinguish proposed edits from recorded outcomes.
- Account for rejected, failed and unrun cases.

### Speaker cues

- Show the supplied WZDx scorecard profiles. Expected outcomes achieve 1/1 required change and preserve5/5 unaffected claims. Preserve everything achieves 0/1and5/5. Changing an unaffected claim achieves 1/1but preserves only 4/5.
- The point is practical: leaving everything untouched avoids collateral edits but misses the required revision; changing an unrelated fact is a different error.
- These are supplied authored outcomes and structural measurements. They are not measured LLM semantic accuracy. Decision/state agreement and unmeasured outcomes are retained separately.

### Technical detail for questions

- Stable supplied claim IDs bind correspondence. Scoring compares scoped content, including geography, affected scope, validity and activity, rather than citation/provenance refreshes alone.
- Intended and recorded states are separate. Failed/unrun after-states are unmeasured; zero-denominator ratios are undefined. Rejection with unchanged state is not successful execution.
- Earlier silver-label pilots, packet checks and saved decision replay remain development evidence; they are not the final reserved reference set.

### Visual placeholder

- One editable grouped bar chart with explicit count denominators: required changes(out of1) and unrelated claims preserved(out of5), comparing the three supplied profiles.

### Evidence

- [Scoped scorecard](../../src/saferev/revision/scorecard.py), [UI](../../src/saferev/ui/scoped_scorecard.py).
- [Profile evidence and limitations](../scoped_outcome_scorecard_v1/README.md).

---

## Slide 19: Demonstration: inspect evidence, outcomes and failure

**Presenter:** Aravind Adari

**Duration:** 2:40 — CORE

### On-slide bullets

- Inspect a saved real road-work comparison.
- Contrast supplied scorecard outcomes.
- Review the retained model timeout.

### Speaker cues

- Keep the demo to2:40:0:00–0:50saved real report;0:50–1:45scorecard;1:45–2:40retained Q2 metadata.
- Preload permitted views; use the saved report if a current admission check fails. Do not expose reserved siblings, start a fresh capture, or rerun a stopped model experiment.
- Show what the interface records and how a reviewer can inspect it, rather than repeating the general update rules.

### Technical detail for questions

- The saved source-view verification took 65.83 seconds. This is software/custody-check time, not model-inference time.
- The test scorecard contrasts 5/5 unaffected claims retained with 0/1 required changes achieved. Expected supplied outcomes achieve 1/1; these are authored profiles, not inference results.
- The Q2 view should show zero response bytes, verification NOT_DISPATCHED and unchanged catalog state. Do not restart the stopped experiment.

### Visual placeholder

- A readable genuine scorecard screenshot and a small timed route. Retained failure-history screenshot can support the final demo step or backup.

### Evidence

- [Saved real report](../readable_change_report_v1/real_source_report.md).
- [Inspection/reproduction guide](../../docs/maintenance/LOCAL_INSPECTION_REPRODUCTION.md).
- [Scorecard profiles](../scoped_outcome_scorecard_v1/README.md), [actual Q2 outcome](../week_one_context_q2/summary.json).

---

## Slide 20: Major bugs fixed and why they mattered

**Presenter:** Aravind Adari

**Duration:** 1:15 — CORE

### On-slide bullets

- Correct source identity and header-only cancellation handling.
- Reject registry writes when screened data changes.
- Bound decoding and reject incomplete responses.

### Speaker cues

- Explain four concrete corrections. Source-scoped identity fixes cross-source resolution. Header-only cancellation normalization retains valid notices. Registry pins and compare-and-swap reject changes made after screening. Decoder v2 bounds decompressed output, verifies stream completion and preserves budget charges on failure.
- For each correction, connect the trigger to its user consequence: wrong history, discarded cancellation records, invalid dataset selection, or excessive/invalid input.
- This slide is required in the 20minute route. The complete14item register and the distinction between fixed defects and instrumentation gaps remain in Backup7.

### Technical detail for questions

- Registry race (P1): pin before screening, compare-and-swap access/commit heads and retain lock-bound receipts; deterministic interleaving tests reproduce the trigger.
- Decoder issues (P1/P2): output-bounded zlib decoding plus EOF/checksum/trailer/trailing-stream validation. Decode failures retain pending byte charges when HTTPX discards a buffered prefix.
- These defects were reproduced with synthetic temporary inputs. No actual source contamination or out-of-memory incident was established. Full B01–B14 coverage remains in Backup 07.

### Visual placeholder

- Four concise issue/fix/benefit rows. Emphasize practical protection and keep implementation terms such as compare-and-swap in notes.

### Evidence

- [Registry correction](../registry_race_fix_v1/verification.json), [membership regressions](../../tests/test_membership.py).
- [HTTP correction and review limits](../bounded_decode_fix_v1/README.md).

---

## Slide 21: What the tests protect in practice

**Presenter:** Aravind Adari

**Duration:** 0:45 — CORE

### On-slide bullets

- Test invalid edits, interrupted jobs and stale results.
- Check code quality and retain reproducible evidence.
- Track contributions, client questions and submission readiness.

### Speaker cues

- Name the working tools briefly: Python and Pydantic for validated data, SQLite for durable history, Streamlit for inspection, and pytest, Ruff and Mypy for checks.
- Show the latest dated progress report and identify the next client decision: confirm the acceptable study scope and delivery timeline. Reports demonstrate communication artifacts; they do not prove client acceptance.
- State repository status accurately: private GitHub checkpoints are verified; current GitLab updates and the course submission arrangement still require confirmation.
- Explain tests as controlled failure scenarios, not a large unexplained number. A batch with one invalid operation must leave the catalog unchanged; a resumed job must reuse completed stages; edited inputs must invalidate stale exports; the scorecard must retain failed/rejected/unrun cases.
- Actual regression entry points: tests/test_state.py::test_unknown_target_raises_without_partial_state; tests/test_research_pipeline.py::test_resume_between_completed_stages_without_repeating_inference and test_duplicate_completed_job_returns_same_receipt_without_reapplication; tests/test_research_ui.py::test_annotation_draft_saves_and_invalidates_export_on_edit; tests/test_scoped_scorecard.py status-accounting cases.
- The latest saved suite had 1,264 passed,oneLinux-only skip and21subtests; Ruff and strictMypy112files passed. Those are dated software checks, not a fresh run for this slide revision and not a semantic accuracy measurement.

### Technical detail for questions

- Tools: Python/Pydantic contracts, SQLite transactions, Streamlit UI, HTTPX transport and Ollama model interfaces. Pytest includes AppTest; saved Ruff checks passed, and strict Mypy checking passed for 112 source files.
- These results are historical and were not rerun for this writing revision. Source/runtime availability and semantic correctness need separate evidence.
- Current verified checkpoints use private GitHub. Historical reports list GitLab, but current GitLab freshness is unverified. Biweekly agenda items are not proof of client approval.

### Visual placeholder

- Four failure scenarios paired with the practical protection each test checks. Keep the historical suite count secondary.

### Evidence

- [Latest saved verification](../scoped_outcome_scorecard_v1/README.md).
- [Environment and commands](../../docs/project/ARCHITECTURE.md), [checkpoint policy](../../docs/maintenance/GITHUB_SYNC.md).
- [Canonical worklog](../../docs/PROJECT_WORKLOG.md).
- [Atomic execution tests](../../tests/test_state.py), [restart tests](../../tests/test_research_pipeline.py), [stale export tests](../../tests/test_research_ui.py), [outcome accounting tests](../../tests/test_scoped_scorecard.py).

---

## Slide 22: Current delivery and next integration milestones

**Presenter:** Aravind Adari

**Duration:** 0:45 — CORE

### On-slide bullets

- Working: source inspection, controlled workflows and scoring.
- Next: qualify compute and connect the real model workflow.
- Pending: frozen study, broader coverage and reproduction.

### Speaker cues

- Source inspection, controlled guarded workflows and outcome scoring are delivered. The next integration milestone connects both model stages to the real-data assessment route.
- The usable local software can inspect source history, compare a bounded real road-work pair, run controlled guarded workflows, resume jobs and score supplied outcomes.
- Current integration work still includes runtime qualification, C2 accounting, the actual two-stage real-data bridge, frozen evaluation and repeatable target runs. Access is secured; workload execution has not yet occurred. Do not turn positive framing into a completed-study or GPU-performance claim.

### Technical detail for questions

- The current real-domain route is deterministic-only and application-disabled. Study dispatch remains zero; original source quotas, isolated reference prerequisites and target reproduction are still open.
- The ISU code-only bundle is locally tested; actual target setup, resource allocation, model digest, endpoint and measured inference remain unqualified. Nova may require a cluster-native route.

### Visual placeholder

- A delivery ladder: Demonstrable today → Next integrated run → Compute qualification. Use precise milestones rather than Needs proof or Available, unused.

### Evidence

- [Readiness assessment](../../docs/project/STATE.md).
- [Current state and user compute clarification](../../docs/project/STATE.md).
- [ISU bundle verification](../isu_inference_bundle_v1/README.md).

---

## Slide 23: Next steps: proposed biweekly plan

**Presenter:** Aravind Adari

**Duration:** 1:00 — CORE

### On-slide bullets

- Oct 28–Nov10: qualify the server and model workload.
- Nov11–24: connect the workflow and freeze evaluation.
- Nov25–Dec8: run comparisons and address data gaps.
- Dec9–22: reproduce results and review release readiness.

### Speaker cues

- Present four proposed two-week windows anchored after Demo2. Each window depends on the prior technical gates.
- Target proof precedes the real two-stage integration/freeze; fixed results and coverage evidence precede reproduction and closure review.
- These are planning windows, not an approved final-deadline extension. Confirm the course deadline and delivery requirements. Original research budgets, reserved-data and reference gates remain unchanged.

### Technical detail for questions

- Proposed checkpoint artifacts: Oct 28–Nov 10, target environment and completed workload receipt; Nov 11–24, real workflow demonstration and frozen study manifest; Nov 25–Dec 8, comparison table with failures and coverage accounting; Dec 9–22, reproducible release package and client review record.
- Review scope, blockers and the next acceptance decision with the client at each checkpoint. These dates are proposals, not recorded client commitments.
- Before new dispatch, resolve C2 accounting and obtain an additive finite qualification protocol. Terminal O1/Q2/C2 experiments do not restart.
- Freeze deterministic case selection, five methods, runtime and separate LLM reference stages within approved caps. Review W1–W7 separately from original coverage/reference/closure requirements.
- The final course deadline is not supplied. Original October 25 week-one acceptance is separate; the proposed post-Demo 2 windows do not retroactively extend it. Coverage may take longer.

### Visual placeholder

- A four-step roadmap with dates, one action and one tangible exit artifact per window. Put detailed scheduling qualifications in notes.

### Evidence

- [Accepted week-one criteria](../../docs/project/WEEK_ONE_PRD_2026-10-18.md).
- [Remaining dependency order](../../docs/project/STATE.md).
- [Original research requirements](../../docs/PROJECT_REQUIREMENTS.md).

---

## Slide 24: Thank You / Questions

**Presenter:** Aravind Adari

**Duration:** 0:10 — CORE

### On-slide bullets

- SC_CC_1 · Sai Ujwal · Aravind Adari
- Questions and feedback

### Speaker cues

- Thank the audience and invite questions about the developed features, engineering decisions, bugs, demonstration or next milestones.
- Both presenters should be ready to discuss documented contributions. Technical backups follow this slide and are outside the timed talk.

### Visual placeholder

- White closing slide, navy title and teal team names; no new claims or dense text.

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

**Evidence:** [Runtime budget](../../src/saferev/model_runtime/budget.py), [O1](../week_one_operational_o1/summary.json), [Q2](../week_one_context_q2/summary.json), [C2](../ollama_cloud_c2_connectivity_v1/result.json), [readiness accounting](../../docs/project/STATE.md).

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
| F03 | Live NWS CAP ingest and retained XML | 03, 05 | `cap.py`, `sources.py` |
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
| F14 | Source-protocol chain inspection UI | 07 and Backup 02 notes | `ui/protocol_inspection.py` |
| F15 | Additive scoped claim contract | 09 | `claim_contract.py` |
| F16 | Authored scoped comparison/UI | 09, 12 | `revision/comparison.py`, `ui/change_inspection.py` |
| F17 | Selected-feature view/admission/pair certificate | 10–11 | `source_views/{wzdx,admission,pair}.py` |
| F18 | Four-predicate real mapping/readable report | 11–12, 19 | `source_views/{domain,report}.py` |
| F19 | Native annotation/separate verification | 13, 16 | `research_native.py`; operational probe |
| F20 | Durable finite attempt/runtime guard | 16 notes, 22 | `model_runtime/budget.py`; qualification/context/cloud probes |
| F21 | Jobs/raw attempts/atomic research store | 14–15 | `research_store.py`, `research_contract.py` |
| F22 | Bounded worker, recovery and history UI | 15, 19 | `research_worker.py`, `source_views/workflow.py`, `ui/domain_history.py` |
| F23 | Silver pilots, source packet and frozen definitions | Backup 03 notes | `pilot_protocol.py`, `development_packet.py`; annotation/closure artifacts |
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

**Evidence:** [Accepted PRD](../../docs/project/WEEK_ONE_PRD_2026-10-18.md), [readiness assessment](../../docs/project/STATE.md), [canonical state](../../docs/project/STATE.md).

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

## Backup 12: Retained model history for the demo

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

## Rehearsal priorities — not additional slides

- Use the 20-minute route for delivery; the 25-minute version is preparation material. Fast speech is not a substitute for the cut plan.
- Rehearse each presenter to 9:30, keeping one minute total for navigation and the handoff. The timing table is the maximum planned allocation, not a measured rehearsal result.
- Spend the main narration on the reason for each design choice and its practical consequence. Use technical notes only when asked.
- For Slide 21, cover tools, one failure-test example, and reporting/submission status. Keep exact test names in notes.
- Confirm the course deadline and whether current GitHub evidence must also be submitted through GitLab. Do not claim GitLab freshness without checking it.
- Keep the demo entirely within prepared inspection paths. If loading is slow, switch immediately to the retained screenshot or report.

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
| Client communication | 21 bullets and cues | Historical reporting and agenda evidence in Backup 11 |
| GitLab updates | 21 cues; rehearsal checklist | Explicit unresolved delivery-policy check; no unsupported update claim |
| Equal sequential participation | Timing table | 10:00/10:00 core; 12:30/12:30 baseline; one handoff |
| Thank You / Questions | 24 | Backups follow the closing slide |

## Evidence and claim discipline

- Audience editing: main bullets use plain language; short spoken explanations introduce the concept, and technical Q&A notes preserve implementation detail. Production directions are separate from the spoken cues.
- The principal baseline is the [October 24 progress report source](../project_progress_2026-10-24/REPORT.md) and its [PDF](../../output/pdf/SafeRev_Demo1_to_Current_Progress_2026-10-24.pdf), checked against source files and saved results in the preceding review.
- Presentation logistics and names follow the user's current instructions. Contribution credits were cross-checked against the actual Week 6 and Week 8 PDFs, including rendered contribution pages.
- Main slide bullets do not state an audited project-completion percentage. Earlier percentage bands described PDF space only.
- Every main slide has a distinct purpose: architecture, evidence, graph, scope, admission, example, decision boundary, model stages, execution, recovery, outcomes, methods, measurement, demonstration, fixes, practices, status, timeline.
- Numeric results have a declared context: original CAP corpus, bounded real WZDx pair, authored method walkthrough, actual operational attempts or supplied scorecard profiles. Do not combine their denominators.
- This editorial revision inspected repository text and saved results. It performed no source collection, model inference, target-server operation, application test rerun, screenshot capture or slide rendering. Contribution descriptions are retained from the earlier report-backed outline; the external source PDFs were not reread in this revision.
- This file is a presentation content artifact, not a replacement for the canonical state/worklog, frozen protocols or original biweekly reports.
