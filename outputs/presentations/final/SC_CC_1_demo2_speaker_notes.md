# Slide 01 — SafeRev: Evidence-Guided Information Updates

Sai Ujwal
0:30 — CORE
Evidence snapshot: October 24, 2026.

SPEAKER CUES
- Introduce the team and the project focus. The formal research question remains: Can Language Models Understand What an Update Actually Changes?
- The talk emphasizes the software and research infrastructure added since Demo 1, what we can demonstrate, and the next integration milestones.

EVIDENCE
- Project state: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/docs/project/STATE.md.
- Week 6 and Week 8 contribution reports: see Backup 11: #backup-11-contribution-credits-and-client-communication.

# Slide 02 — Four decisions for an incoming update

Sai Ujwal
0:45 — CORE
Evidence snapshot: October 24, 2026.

SPEAKER CUES
- Use one illustrative road-work message: work now ends at 20:00 and a new detour is open. The existing catalog identifies Bridge A, eastbound.
- Add the explicitly stated detour fact; revise the old 18:00 end time to 20:00; retain the location; leave actual reopening unresolved because the message does not establish it.
- ADD concerns a new claim, not merely receiving a new message. This illustration explains decisions; it is not a newly executed real WZDx example. The specific real-domain mapper still has its documented four-field boundary.

EVIDENCE
- Requirements: intended system and boundaries: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/docs/PROJECT_REQUIREMENTS.md.

# Slide 03 — Demo 1: a guarded revision transaction

Sai Ujwal
0:45 — CORE
Evidence snapshot: October 24, 2026.

SPEAKER CUES
- Walk through the Demo 1 transaction: input and existing claims, a proposed operation with its evidence, validation on a copy, and a persisted before-and-after receipt.
- The original controlled scenario supported this transaction. Live NWS retrieval was demonstrated through a separate path. Do not claim a real alert was already driving the controlled revision executor.
- Demo 2 adds source history, broader ingestion, a richer claim contract, durable jobs and evaluation tools to this baseline.

TECHNICAL DETAIL FOR QUESTIONS
- Demo 1 used Pydantic RevisionProposal validation and the copied-state executor. APPLY was all-or-nothing; successful mutations were persisted before session state advanced.
- The explicit deterministic fallback accepted only the exact seeded Zone A scenario after model failure. It was not an automatically fabricated model response.

EVIDENCE
- Original Demo 1 README: https://github.com/Aravind3512/Creative-component/blob/5b5db3b8db26ad53681c4437cbe8882763ee612a/README.md.
- Historical foundation and subsequent milestones: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/docs/PROJECT_WORKLOG.md.

# Slide 04 — Features developed since Demo 1

Sai Ujwal
1:15 — CORE
Evidence snapshot: October 24, 2026.

SPEAKER CUES
- Name the new capabilities directly: four source formats, traceable evidence and relationship inspection, claims with location/time/citations, persistent proposal/review history, and methods with scoped scoring.
- Each following slide covers a distinct developed capability or a concrete engineering issue, rather than restating the update rule.
- The complete real-data model route is still an integration milestone. Demonstrated source tools and supplied test workflows do not constitute a finished real-model study.

TECHNICAL DETAIL FOR QUESTIONS
- Source adapters, relationship policies, scoped comparisons, model interfaces and guarded execution are separate boundaries. SQLite persists jobs, attempts, stage artifacts and transitions.
- General authored execution and the deterministic real-view assessment route have different capabilities. Current real-domain assessment does not authorize application.

EVIDENCE
- Integrated workflow: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/docs/INTEGRATED_WORKFLOW.md.
- Current architecture and later additive boundaries: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/docs/project/ARCHITECTURE.md.
- Research contracts: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/research_contract.py, store: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/research_store.py, worker: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/research_worker.py.

# Slide 05 — One workspace for four source formats

Sai Ujwal
1:00 — CORE
Evidence snapshot: October 24, 2026.

SPEAKER CUES
- We expanded the original weather-only collection path to four source families in one workspace.
- CAP alerts use declared identities and references. Transit records retain affected routes/stops and separate active periods. Road-work records retain event, location, direction and update times.
- Explain how each source identifies events and represents updates. The workspace preserves those source-specific distinctions.

TECHNICAL DETAIL FOR QUESTIONS
- National Weather Service (NWS) and the Federal Emergency Management Agency’s Integrated Public Alert and Warning System (FEMA IPAWS) use Common Alerting Protocol (CAP) identities and references. The FEMA route here is an archive, not live emergency dispatch.
- General Transit Feed Specification Realtime (GTFS-Realtime) retains informed-entity selectors and disjoint active periods. Work Zone Data Exchange (WZDx) retains event identity, geometry, direction and source-clock fields.
- Manual fetches are bounded. A successful connection does not establish freshness or universal geographic coverage. The existing single-alert analysis path can return source quotations, findings and uncertainty.

EVIDENCE
- Adapters: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/sources.py, transit parser: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/transit.py.
- Four-source policy definitions: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/outputs/source_policies_v1/README.md.
- Current application usage: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/README.md.

# Slide 06 — Traceable evidence behind each result

Sai Ujwal
1:00 — CORE
Evidence snapshot: October 24, 2026.

SPEAKER CUES
- The new evidence path makes a result inspectable: the original bytes are retained before processing, their hash identifies the saved content, and later records point back to it.
- This lets the team reproduce a comparison and diagnose whether a problem came from collection, parsing or model output.
- Receipts, normalized records, the dataset registry and the model-attempt ledger have separate responsibilities. A hash checks retained bytes, not the truth of a source claim.

TECHNICAL DETAIL FOR QUESTIONS
- Receipts bind requests, transport/raw hashes and normalization inputs. Source acceptance and benchmark eligibility require additional checks beyond successful capture or parsing.
- Current capture_guard v2 pins the output-bounded decoder and an approved finite collection card. Frozen v1 network paths remain historical reproduction APIs.
- The source store, dataset registry and model-attempt ledger serve different purposes. Registry compare-and-swap checks and lossless snapshots preserve integrity and persistence.

EVIDENCE
- Capture guard: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/capture_guard.py, receipt binding: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/capture_binding.py.
- Registry: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/group_registry.py, membership: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/membership.py.
- Bounded HTTP amendment: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/outputs/bounded_decode_fix_v1/README.md.

# Slide 07 — Message history: connect related versions

Sai Ujwal
1:15 — CORE
Evidence snapshot: October 24, 2026.

SPEAKER CUES
- This is the chain/graph feature. Each node is a message version; a directed connection represents a source-supported candidate relationship to another version.
- The software checks source identity and ordering. Similar wording alone cannot create a link.
- The illustration shows what the logic can diagnose. It is an authored structural example, not evidence that a real three-message chain was recovered or that the current UI is an interactive graph canvas.

TECHNICAL DETAIL FOR QUESTIONS
- CAP lookup is scoped by source, sender, identifier and timestamp. Snapshot relationships depend on source-specific identity, ordering, adjacency and context checks.
- The common inspector diagnoses missing direct context, unknown or missing older ancestry, conflicting version bytes, cross-provider mismatches, branches, merges and cycles.
- Sequence selection uses supplied successor edges and deterministic longest-path selection; it grants zero automatic real-sequence quota credit. Some graph shapes are demonstrated only with authored fixtures.

EVIDENCE
- Reference resolver: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/chains.py, ancestry manifest: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/source_manifest.py.
- General chain inspector: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/revision/chains.py, sequence selector: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/sequence_paths.py.
- Source-protocol UI: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/ui/protocol_inspection.py.

# Slide 08 — Recovering missing alert history

Sai Ujwal
1:15 — EXTENSION; omit in the 20-minute route
Evidence snapshot: October 24, 2026.

SPEAKER CUES
- Explain the reason for the audit first: a later message may depend on an older alert that is absent from our saved collection.
- The historical audit found 15 candidate links and seven pairs with incomplete older history. These are counts of retained records and structural relationships, not accuracy rates.
- Valid header-only cancellations were normalized rather than discarded. Recovery probes found mentions of missing identifiers but not the exact missing message bodies. No three-message path was resolved in this saved corpus.

TECHNICAL DETAIL FOR QUESTIONS
- The historical corpus contains 65 locally classified IPAWS and 48 NWS records, with eight Update links and seven Cancel links. Seven candidate pairs have incomplete declared ancestry.
- Six conservative review groups reduce leakage risk; they are not authenticated physical incidents. Archive and saved-envelope recovery outcomes are bounded observations, not proof that the messages never existed.

EVIDENCE
- CAP audit: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/outputs/CAP_cancellation_audit.json, completeness summary: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/outputs/CAP_source_completeness_groups.json.
- Recovery notes: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/outputs/CAP_saved_envelope_recovery_notes.md, archive-probe notes: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/outputs/CAP_official_archive_probe_notes.md.

# Slide 09 — A richer claim model for place, time and evidence

Sai Ujwal
1:15 — CORE
Evidence snapshot: October 24, 2026.

SPEAKER CUES
- Focus on a concrete data-model change. The earlier prototype used a simpler claim representation; the additive ScopedClaim contract records the context needed for real-source comparison.
- Two directions of the same road or two separate operating periods must not collapse into one undifferentiated status.
- Explain how storing location, active periods and citations prevents unrelated facts from being merged. Unknown fields remain explicit, and legacy artifacts stay unchanged.

TECHNICAL DETAIL FOR QUESTIONS
- ScopedClaim is an additive contract covering entity, predicate/value, geography, affected sub-entities, separate validity periods, source identity/version and indexed citations. Unknown fields remain explicit.
- Legacy unscoped artifacts are preserved. Content, source lifecycle and historical retention are distinct; a citation/provenance refresh is not automatically a semantic mutation.

EVIDENCE
- Scoped contract: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/claim_contract.py, contract evidence: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/outputs/claim_contract_v1/README.md.
- Authored scoped comparison: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/revision/comparison.py.

# Slide 10 — Selecting a record without exposing the evaluation set

Sai Ujwal
1:15 — EXTENSION; omit in the 20-minute route
Evidence snapshot: October 24, 2026.

SPEAKER CUES
- Explain the engineering obstacle: permission to inspect one record did not permit opening every sibling record in the same saved feed.
- The selected-feature view preserves the parent hash, feature identity and transformation history. Admission and pair certification add separate checks.
- The earlier full-envelope denial remains retained. This selection protects evaluation exposure and does not grant new source or model-delivery authority.

TECHNICAL DETAIL FOR QUESTIONS
- The selected-feature view binds the parent capture hash, original feature index/hash, provider/event identity, transformation code and derived bytes.
- Admission rechecks current membership and provenance. Pair certification separately binds the index, group, receipts, adjacency and source policy; a view alone is not a certified pair.
- Reserved data remains sealed. This boundary does not authorize arbitrary real uploads or model delivery.

EVIDENCE
- Feature projection: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/source_views/wzdx.py, admission: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/source_views/admission.py, pair certification: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/source_views/pair.py.
- Admission regressions: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_view_admission.py, actual pair certificate: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/outputs/wzdx_pair_certificate_v1/actual_result.json.

# Slide 11 — Real-data milestone: an Iowa road-work comparison

Sai Ujwal
1:15 — CORE
Evidence snapshot: October 24, 2026.

SPEAKER CUES
- This is a real saved Iowa DOT road-work record. Estimated start moved from October19 to October14; estimated end moved from October22 to October16.
- Show UTC and estimated labels beside the dates. These source schedule changes do not establish that work actually began or ended on those dates.
- Six observations contained two distinct versions, producing one bounded development pair. Vehicle impact remained all-lanes-open; event status was not supplied. This did not grant global quota credit or permission to execute a real-domain edit.

TECHNICAL DETAIL FOR QUESTIONS
- Exact 2026 values in UTC: start 2026-10-19T13:00:00Z → 2026-10-14T13:00:00Z; end 2026-10-22T23:00:00Z → 2026-10-16T23:00:00Z. Both date-accuracy fields are estimated.
- Six observations contained two distinct versions. The certificate establishes one bounded real development pair, not a three-version chain, semantic correctness, execution permission or global benchmark quota credit.
- The four-field source report retains unknown older ancestry and applicability. It includes no LLM annotation or separate LLM verification.

EVIDENCE
- Actual readable source report: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/outputs/readable_change_report_v1/real_source_report.md.
- Domain mapper: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/source_views/domain.py, report exporter: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/source_views/report.py.
- Pair certificate: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/outputs/wzdx_pair_certificate_v1/actual_result.json.

# Slide 12 — New inspection tools: compare, explain and export

Sai Ujwal
1:00 — CORE
Evidence snapshot: October 24, 2026.

SPEAKER CUES
- Show the actual scoped comparison interface as a newly developed inspection tool. Explain the row-level outcome, supporting context/citations and export control.
- The captured view uses supplied authored WZDx examples. It demonstrates software behavior without a model call or catalog mutation.
- Conclude Sai Ujwal’s section. Handoff once: Aravind will explain proposal/review stages, execution safeguards, evaluation and the engineering results.

TECHNICAL DETAIL FOR QUESTIONS
- The authored comparator uses unique exact entity/predicate/geography/affected-scope keys and compares value, active status and validity separately. Ambiguous matches defer.
- An unmatched claim is a NEW_CANDIDATE, not an authorized ADD. Missing current claims do not imply RETRACT. The real-domain comparator preserves unknown ancestry and applicability.

EVIDENCE
- Comparison implementation: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/revision/comparison.py, bounded real-domain comparison: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/source_views/domain.py.
- Domain regressions: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_wzdx_domain.py.

# Slide 13 — Proposal and separate verification

Aravind Adari
0:50 — CORE
Evidence snapshot: October 24, 2026.

SPEAKER CUES
- Aravind introduces himself at the single midpoint handoff.
- The first stage produces a candidate change; the second stage evaluates the proposal against source evidence. Separate passes do not guarantee statistically independent judgments.
- Responses are saved before parsing. A verifier’s supporting label is evidence to inspect; it is not permission for the model to write application state.

TECHNICAL DETAIL FOR QUESTIONS
- The native route separates LLM annotation from LLM verification. Verification receives source facts and candidate operations while annotation reasoning is withheld; it cannot silently repair the original response.
- A separate pass may use the same model, so errors can be correlated. The older generic pipeline can also include extraction; it is not identical to every two-stage interface.

EVIDENCE
- Native model contracts: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/research_native.py, verification transform and budgets: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/model_runtime/budget.py.
- Domain workflow: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/source_views/workflow.py.

# Slide 14 — Application safeguards beyond model approval

Aravind Adari
0:50 — CORE
Evidence snapshot: October 24, 2026.

SPEAKER CUES
- Use O1 as a concrete safeguard result. In actual calls on authored tests, a model proposed replacing unchanged content and a verification pass supported it; the host rejected the non-executable operation.
- O1 completed two authored cases/four calls operationally. That is evidence that the host boundary can reject the bad operation, not a model accuracy result.
- Current real-domain assessment remains application-disabled. The general controlled executor and that real-domain path have distinct capabilities.

TECHNICAL DETAIL FOR QUESTIONS
- An external LOCAL_RESEARCH permit binds source/context, configuration, implementation and execution scope. Review and complete expected-catalog checks precede guarded replay.
- SQLite commits state, before/after transition and terminal outcome atomically. Authored generic execution is tested; the current real-domain workflow remains assessment-only with application disabled.

EVIDENCE
- Guarded research contracts: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/research_contract.py, transactional store: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/research_store.py.
- Pipeline guard regressions: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_research_pipeline.py, domain route restrictions: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_domain_workflow.py.

# Slide 15 — Persistent jobs and restart-safe history

Aravind Adari
1:15 — EXTENSION; omit in the 20-minute route
Evidence snapshot: October 24, 2026.

SPEAKER CUES
- SQLite stores job, attempt and transition history. Restart handling identifies the completed stage and reuses its saved artifact.
- Controlled recovery tests verify that completed inference is not repeated and that a completed job returns the same receipt without applying a second edit.
- Failed or partial responses stay visible. Terminal O1/Q2/C2 outcomes cannot be turned into permission to retry by restarting the interface.

TECHNICAL DETAIL FOR QUESTIONS
- ResearchStore persists jobs, attempts, raw chunks, validated artifacts and transitions. The bounded foreground worker supports queue/run/stop/refresh without installing a permanent service.
- Completed artifacts are reused. A prior attempt without a validated artifact prevents automatic resampling. Duplicate/stale jobs and expected-state checks prevent duplicate application.
- The simulated real-view walkthrough ended DEFERRED with identical catalogs; this is software recovery evidence, not actual real-model success.

EVIDENCE
- Store recovery: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/research_store.py, worker: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/research_worker.py.
- History UI: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/ui/domain_history.py, recovery tests: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_domain_workflow.py.

# Slide 16 — Runtime bottlenecks and our response

Aravind Adari
1:00 — CORE
Evidence snapshot: October 24, 2026.

SPEAKER CUES
- Explain what each experiment taught us. O1 exercised the two-stage software on authored cases. Q2 accepted the full input within context but returned zero bytes before the180second timeout. C2 failed authentication with HTTP401.
- Q2 used6,085input tokens plus512reserved output within8,192context; this retained attempt did not fail because the declared packet exceeded that context. The runtime cause has not been proven.
- The response is staged qualification: the isolated ISU bundle/runbook is prepared, Linux/Nova access is secured, and target runtime/model qualification is the next step. C2 rejection/completion accounting remains unresolved. No server or GPU workload is claimed as already run.

TECHNICAL DETAIL FOR QUESTIONS
- O1 completed two authored cases/four calls. An unchanged-content REPLACE received a SUPPORTED verification judgment; host binding returned REJECTED_NONEXECUTABLE. The result is operational-only, not semantic accuracy.
- Q2 preflight: 6,085 input tokens + 512 reserved output tokens within an 8,192-token context window. Annotation timed out around 180 seconds with zero response bytes; verification/control were not dispatched.
- C2 returned HTTP 401. Its terminal protocol remains stopped and rejection/completion accounting requires supported resolution before a new bounded experiment.

EVIDENCE
- O1 actual summary: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/outputs/week_one_operational_o1/summary.json.
- Q2 actual summary: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/outputs/week_one_context_q2/summary.json.
- C2 actual result: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/outputs/ollama_cloud_c2_connectivity_v1/result.json.

# Slide 17 — Five methods prepared for comparison

Aravind Adari
1:15 — EXTENSION; omit in the 20-minute route
Evidence snapshot: October 24, 2026.

SPEAKER CUES
- These are five implemented comparison methods, not five demonstrated successful real-model strategies.
- The controlled development harness exercised20family/method combinations, with8fixture updates applied. The study remains to be frozen and run.
- The replace-all method is confined to the isolated offline comparison. It is not an automatic production action.

TECHNICAL DETAIL FOR QUESTIONS
- The five development methods are preserve-all, metadata-only, direct prompting, structured guarded revision and offline replace-all.
- The integrated deterministic walkthrough exercised 20 authored source/method combinations, including eight applied fixture updates. These are software demonstrations, not measured model-study results.
- The final method/input/runtime/reference freeze and fixed study remain incomplete.

EVIDENCE
- Implemented workflow and method behavior: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/docs/INTEGRATED_WORKFLOW.md.
- Development fixtures: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/research_demo.py, method execution: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/research_worker.py.

# Slide 18 — Scorecard: missed changes and collateral edits

Aravind Adari
0:45 — CORE
Evidence snapshot: October 24, 2026.

SPEAKER CUES
- Show the supplied WZDx scorecard profiles. Expected outcomes achieve1/1required change and preserve5/5unaffected claims. Preserve everything achieves0/1and5/5. Changing an unaffected claim achieves1/1but preserves only4/5.
- The point is practical: leaving everything untouched avoids collateral edits but misses the required revision; changing an unrelated fact is a different error.
- These are supplied authored outcomes and structural measurements. They are not measured LLM semantic accuracy. Decision/state agreement and unmeasured outcomes are retained separately.

TECHNICAL DETAIL FOR QUESTIONS
- Stable supplied claim IDs bind correspondence. Scoring compares scoped content, including geography, affected scope, validity and activity, rather than citation/provenance refreshes alone.
- Intended and recorded states are separate. Failed/unrun after-states are unmeasured; zero-denominator ratios are undefined. Rejection with unchanged state is not successful execution.
- Earlier silver-label pilots, packet checks and saved decision replay remain development evidence; they are not the final reserved reference set.

EVIDENCE
- Scoped scorecard: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/revision/scorecard.py, UI: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/ui/scoped_scorecard.py.
- Profile evidence and limitations: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/outputs/scoped_outcome_scorecard_v1/README.md.

# Slide 19 — Demonstration: inspect a result end to end

Aravind Adari
2:40 — CORE
Evidence snapshot: October 24, 2026.

SPEAKER CUES
- Keep the demo to2:40:0:00–0:50saved real report;0:50–1:45scorecard;1:45–2:40retained Q2 metadata.
- Preload permitted views; use the saved report if a current admission check fails. Do not expose reserved siblings, start a fresh capture, or rerun a stopped model experiment.
- Show what the interface records and how a reviewer can inspect it, rather than repeating the general update rules.

TECHNICAL DETAIL FOR QUESTIONS
- The saved source-view verification took 65.83 seconds. This is software/custody-check time, not model-inference time.
- The test scorecard contrasts 5/5 unaffected claims retained with 0/1 required changes achieved. Expected supplied outcomes achieve 1/1; these are authored profiles, not inference results.
- The Q2 view should show zero response bytes, verification NOT_DISPATCHED and unchanged catalog state. Do not restart the stopped experiment.

EVIDENCE
- Saved real report: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/outputs/readable_change_report_v1/real_source_report.md.
- Inspection/reproduction guide: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/docs/maintenance/LOCAL_INSPECTION_REPRODUCTION.md.
- Scorecard profiles: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/outputs/scoped_outcome_scorecard_v1/README.md, actual Q2 outcome: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/outputs/week_one_context_q2/summary.json.

# Slide 20 — Major bugs fixed and why they mattered

Aravind Adari
1:15 — CORE
Evidence snapshot: October 24, 2026.

SPEAKER CUES
- Explain four concrete corrections. Source-scoped identity fixes cross-source resolution. Header-only cancellation normalization retains valid notices. Registry pins and compare-and-swap reject changes made after screening. Decoder v2 bounds decompressed output, verifies stream completion and preserves budget charges on failure.
- For each correction, connect the trigger to its user consequence: wrong history, discarded cancellation records, invalid dataset selection, or excessive/invalid input.
- This slide is required in the20minute route. The complete14item register and the distinction between fixed defects and instrumentation gaps remain in Backup7.

TECHNICAL DETAIL FOR QUESTIONS
- Registry race (P1): pin before screening, compare-and-swap access/commit heads and retain lock-bound receipts; deterministic interleaving tests reproduce the trigger.
- Decoder issues (P1/P2): output-bounded zlib decoding plus EOF/checksum/trailer/trailing-stream validation. Decode failures retain pending byte charges when HTTPX discards a buffered prefix.
- These defects were reproduced with synthetic temporary inputs. No actual source contamination or out-of-memory incident was established. Full B01–B14 coverage remains in Backup 07.

EVIDENCE
- Registry correction: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/outputs/registry_race_fix_v1/verification.json, membership regressions: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_membership.py.
- HTTP correction and review limits: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/outputs/bounded_decode_fix_v1/README.md.

# Slide 21 — What the tests protect in practice

Aravind Adari
0:45 — CORE
Evidence snapshot: October 24, 2026.

SPEAKER CUES
- Explain tests as controlled failure scenarios, not a large unexplained number. A batch with one invalid operation must leave the catalog unchanged; a resumed job must reuse completed stages; edited inputs must invalidate stale exports; the scorecard must retain failed/rejected/unrun cases.
- Actual regression entry points: tests/test_state.py::test_unknown_target_raises_without_partial_state; tests/test_research_pipeline.py::test_resume_between_completed_stages_without_repeating_inference and test_duplicate_completed_job_returns_same_receipt_without_reapplication; tests/test_research_ui.py::test_annotation_draft_saves_and_invalidates_export_on_edit; tests/test_scoped_scorecard.py status-accounting cases.
- The latest saved suite had1,264passed,oneLinux-only skip and21subtests; Ruff and strictMypy112files passed. Those are dated software checks, not a fresh run for this slide revision and not a semantic accuracy measurement.

TECHNICAL DETAIL FOR QUESTIONS
- Tools: Python/Pydantic contracts, SQLite transactions, Streamlit UI, HTTPX transport and Ollama model interfaces. Pytest includes AppTest; saved Ruff checks passed, and strict Mypy checking passed for 112 source files.
- These results are historical and were not rerun for this writing revision. Source/runtime availability and semantic correctness need separate evidence.
- Current verified checkpoints use private GitHub. Historical reports list GitLab, but current GitLab freshness is unverified. Biweekly agenda items are not proof of client approval.

EVIDENCE
- Latest saved verification: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/outputs/scoped_outcome_scorecard_v1/README.md.
- Environment and commands: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/docs/project/ARCHITECTURE.md, checkpoint policy: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/docs/maintenance/GITHUB_SYNC.md.
- Canonical worklog: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/docs/PROJECT_WORKLOG.md.
- Atomic execution tests: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_state.py, restart tests: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_research_pipeline.py, stale export tests: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_research_ui.py, outcome accounting tests: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_scoped_scorecard.py.

# Slide 22 — Current delivery and next integration milestones

Aravind Adari
0:45 — CORE
Evidence snapshot: October 24, 2026.

SPEAKER CUES
- Source inspection, controlled guarded workflows and outcome scoring are delivered. The next integration milestone connects both model stages to the real-data assessment route.
- The usable local software can inspect source history, compare a bounded real road-work pair, run controlled guarded workflows, resume jobs and score supplied outcomes.
- Current integration work still includes runtime qualification, C2 accounting, the actual two-stage real-data bridge, frozen evaluation and repeatable target runs. Access is secured; workload execution has not yet occurred. Do not turn positive framing into a completed-study or GPU-performance claim.

TECHNICAL DETAIL FOR QUESTIONS
- The current real-domain route is deterministic-only and application-disabled. Study dispatch remains zero; original source quotas, isolated reference prerequisites and target reproduction are still open.
- The ISU code-only bundle is locally tested; actual target setup, resource allocation, model digest, endpoint and measured inference remain unqualified. Nova may require a cluster-native route.

EVIDENCE
- Readiness assessment: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/docs/project/WEEK_ONE_READINESS_2026-10-24.md.
- Current state and user compute clarification: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/docs/project/STATE.md.
- ISU bundle verification: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/outputs/isu_inference_bundle_v1/README.md.

# Slide 23 — Next steps: proposed biweekly plan

Aravind Adari
1:00 — CORE
Evidence snapshot: October 24, 2026.

SPEAKER CUES
- Present four proposed two-week windows anchored after Demo2. Each window depends on the prior technical gates.
- Target proof precedes the real two-stage integration/freeze; fixed results and coverage evidence precede reproduction and closure review.
- These are planning windows, not an approved final-deadline extension. Confirm the course deadline and delivery requirements. Original research budgets, reserved-data and reference gates remain unchanged.

TECHNICAL DETAIL FOR QUESTIONS
- Before new dispatch, resolve C2 accounting and obtain an additive finite qualification protocol. Terminal O1/Q2/C2 experiments do not restart.
- Freeze deterministic case selection, five methods, runtime and separate LLM reference stages within approved caps. Review W1–W7 separately from original coverage/reference/closure requirements.
- The final course deadline is not supplied. Original October 25 week-one acceptance is separate; the proposed post-Demo 2 windows do not retroactively extend it. Coverage may take longer.

EVIDENCE
- Accepted week-one criteria: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/docs/project/WEEK_ONE_PRD_2026-10-18.md.
- Remaining dependency order: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/docs/project/WEEK_ONE_READINESS_2026-10-24.md.
- Original research requirements: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/docs/PROJECT_REQUIREMENTS.md.

# Slide 24 — Thank You / Questions

Aravind Adari
0:10 — CORE
Evidence snapshot: October 24, 2026.

SPEAKER CUES
- Thank the audience and invite questions about the developed features, engineering decisions, bugs, demonstration or next milestones.
- Both presenters should be ready to discuss documented contributions. Technical backups follow this slide and are outside the timed talk.

# Slide 25 — Operations, decisions and lifecycle

Technical backup; outside timed talk
Evidence snapshot: October 24, 2026.

TECHNICAL NOTES
- ADD needs an explicit new scoped claim and justified identity; it is not inferred merely from an unmatched record.
- REPLACE names the target and expected old state. RETRACT withdraws an assertion with support. CONFIRM adds support and should not be counted as a semantic mutation automatically.
- Executor NOOP/INACTION is not synonymous with a justified PRESERVE judgment.
- Header-only Cancel normalization retains identity/references without fabricating a body. Absent records in a bounded snapshot do not imply incident resolution.
- The legacy fixture adapter has a narrower supported operation set than the general executor. Do not imply every interface supports every operation automatically.

Evidence: Legacy schema/executor: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/schemas.py, state: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/state.py, fixture adapter: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/proposal_adapter.py, scoped contract: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/claim_contract.py.

# Slide 26 — Source-chain algorithms and limits

Technical backup; outside timed talk
Evidence snapshot: October 24, 2026.

TECHNICAL NOTES
- The common inspector accepts at most 500 contexts and 10,000 predecessor declarations; invalid or duplicate full identities fail rather than being silently merged.
- Source-policy adapters retain missing/ambiguous parents, repeats, conflicts, scope drift, disappearance and unsupported contexts. Some adapter routes accept authored input only.
- Sequence selection uses supplied immediate successor edges, not all transitive pairs. It selects one longest path per source/component with deterministic tie-breaking. The selector rejects cycles and versions assigned to different components.
- Older ancestry remains unknown where not proven. Nodes/edges can establish structural relationships without establishing semantic change, authentication or quota credit.

Evidence: Inspector: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/revision/chains.py, CAP adapter: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/revision/cap_adapter.py, snapshot adapters: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/revision/snapshot_adapters.py, sequence selector: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/sequence_paths.py, design: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/docs/REVISION_CHAIN_DESIGN.md.

# Slide 27 — Pilot annotations and evaluation exposure

Technical backup; outside timed talk
Evidence snapshot: October 24, 2026.

TECHNICAL NOTES
- Two early Astra annotation runs agreed on 8/15 categories; seven cancellation disagreements exposed ambiguity between lifecycle, current claims and retained history.
- Later frozen v2 passes separated those axes and audited exact fields. Agreement remained silver consistency evidence, not human gold or independent semantic accuracy.
- A source-only packet bound five NWS headline end-time questions across ten source records; separate proposal and semantic-review artifacts were retained. Proposer isolation was not established merely by calling the packet source-only.
- The historical exploratory split contained three groups with nine pairs in development and three groups with six pairs in the subset named test. All 15 pairs had been inspected before splitting, so this was not an untouched held-out test.
- Step 1 completed the contracts and evaluation definitions, not the full reserved benchmark. Current maintained documentation uses LLM annotation and separate LLM verification, with no human-annotation dependency.

Evidence: Annotation history: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/outputs/agent_annotations/README.md, development packet: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/outputs/development_packet_notes.md, pilot review: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/outputs/proposal_semantic_review_v1/README.md, split: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/outputs/CAP_event_split_notes.md, Step 1 closure: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/outputs/step1_closure_v1/README.md.

# Slide 28 — Collection and original research coverage

Technical backup; outside timed talk
Evidence snapshot: October 24, 2026.

TECHNICAL NOTES
- Original target per source family: 50 eligible real pairs, 10 development groups, 10 reserved groups and three sequences of at least three real versions.
- These counts are not guaranteed independent physical incidents; NWS/IPAWS mirrors require conservative treatment.
- A saved five-observation WZDx audit had four current-group-bound pairs, two development contributors, two reserved contributors and zero qualifying sequences. It belongs to its exact historical index, not a fresh coverage claim.
- The later selected-feature certificate established one bounded development pair from six observations/two versions; it granted zero global benchmark quota credit.
- NWS missing context, IPAWS dissemination/completeness and GTFS static compatibility remain source-specific issues in the retained record. Recompute against current pins before making new counts.
- The Week 8 update reported 27,397 indexed records. That inventory size is not an eligible-pair denominator and should not be plotted as research completion.

Evidence: Requirements: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/docs/PROJECT_REQUIREMENTS.md, five-observation coverage: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/outputs/real_wzdx_five_capture_v1/coverage_checkpoint.json, bounded pair result: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/outputs/wzdx_pair_certificate_v1/actual_result.json, worklog: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/docs/PROJECT_WORKLOG.md.

# Slide 29 — Actual attempts and call-budget accounting

Technical backup; outside timed talk
Evidence snapshot: October 24, 2026.

EVIDENCE TABLE
| Experiment/accounting | Retained fact | What it does not prove |
| --- | --- | --- |
| Early integrated and compact attempts | Loading, output-contract/output-limit and review/timeout failures were retained. | A completed real-model workflow or general speed estimate. |
| O1 | Two authored cases/four calls; host blocked a wrong unchanged-content proposal despite supporting verification. | Semantic accuracy or real-source qualification. |
| Q2 | 6,085 input tokens + 512 reserved output fit 8,192; one real annotation attempt timed out; zero response bytes. | Context overflow, completed verification or study success. |
| C2 | HTTP 401; terminal failure and raw rejection retained. | Cloud inference performance; a successful authenticated model route. |
| Latest cumulative ledger | 14 qualification / 0 study; ceilings 16 / 88 / 104. | Permission to reuse a stopped reservation. |
| Remaining study feasibility | 12 authored + 1 real at at most 6 calls each = 78; 15 × 6 = 90 exceeds 88. | An approved case freeze or automatic dispatch authority. |

TECHNICAL NOTES
- C2 row 14 requires explicit supported rejection/completion accounting before further inference; do not clear it by assertion.
- Terminal resume should return retained outcomes without repeating HTTP/model stages. An aborted backend is not a completed model response.
- Historical active work time is unknown; waiting gaps and five-hour recurrence do not measure active research time.

Evidence: Runtime budget: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/model_runtime/budget.py, O1: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/outputs/week_one_operational_o1/summary.json, Q2: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/outputs/week_one_context_q2/summary.json, C2: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/outputs/ollama_cloud_c2_connectivity_v1/result.json, readiness accounting: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/docs/project/WEEK_ONE_READINESS_2026-10-24.md.

# Slide 30 — Safe-view and real-domain trust boundaries

Technical backup; outside timed talk
Evidence snapshot: October 24, 2026.

TECHNICAL NOTES
- Projection and admission are separate. The current proof binds provider/event/source context, original feature index/hash, parent capture hash and transformation code.
- Packet preparation retains only source facts for the model, not mechanical change labels or reference answers. Oversized packets fail without silent truncation.
- Geometry/scope changes can block correspondence. Missing status is never filled from descriptive or schedule fields.
- The externally issued domain permit binds the envelope, configuration and code. Current domain gateway is deterministic-only and application-disabled; a live bridge is still required.
- The prior denial of a full protected envelope remains retained even though a later bounded selected-view/pair route was established.

Evidence: View projection: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/source_views/wzdx.py, admission: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/source_views/admission.py, packet: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/source_views/packet.py, workflow: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/source_views/workflow.py, domain tests: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_domain_workflow.py.

# Slide 31 — Complete resolved-defect and limitation register

Technical backup; outside timed talk
Evidence snapshot: October 24, 2026.

REFERENCE TABLE — USE SELECTED ROWS FOR Q&A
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

ADDITIONAL IMPLEMENTATION NOTES
- Strict project typing was retained while avoiding incompatible traversal of third-party Streamlit/NumPy stubs; no claim of complete third-party type checking.
- ISU bundle review also addressed archive path/link checks, cleanup races, private-home/run exposure and nested deadline handling; actual target Linux behavior remains unverified.
- “Fixed/tested” refers to the documented correction and regressions, not an exhaustive clean-code verdict.

Evidence: Progress report source, pages 16–17: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/outputs/project_progress_2026-10-24/REPORT.md, registry fix: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/outputs/registry_race_fix_v1/verification.json, decoder fix: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/outputs/bounded_decode_fix_v1/README.md, ISU release review: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/outputs/isu_inference_bundle_v1/README.md, worklog: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/docs/PROJECT_WORKLOG.md.

# Slide 32 — Feature-to-slide and implementation trace

Technical backup; outside timed talk
Evidence snapshot: October 24, 2026.

COVERAGE REGISTER
| Feature ID | Developed capability | Main slide(s) | Code/evidence entry |
| --- | --- | --- | --- |
| F01 | Typed proposal and explicit user apply | 03 | schemas.py, ollama_client.py; original Demo 1 README |
| F02 | Atomic supplied-state executor | 03, 14 | state.py; test_state.py |
| F03 | Live NWS CAP ingest and retained XML | 03, 05 | cap.py, sources.py |
| F04 | Demo successful-run SQLite/UI history | 03, 15 | storage.py; original Demo 1 README |
| F05 | Explicit narrow deterministic demo fallback | 03 notes | state.py; historical Demo 1 flow |
| F06 | Four-source adapters/workspace | 05 | sources.py, transit.py, app.py |
| F07 | Single-alert evidence-backed analysis/history | 05–06 notes | ollama_client.py, storage.py |
| F08 | Guarded bounded capture/source acceptance | 06 | capture_guard.py, bounded_http.py, source acceptance modules |
| F09 | Registry/exposure/grouping/reservation/snapshots | 06, 10 | group_registry.py, membership.py, registry_snapshot.py |
| F10 | Explicit-reference graph | 07–08 | chains.py |
| F11 | Ancestor completeness/review grouping | 07–08 | source_manifest.py |
| F12 | Source-specific authored chain adapters | 05, 07 | revision/cap_adapter.py, revision/snapshot_adapters.py |
| F13 | General chain diagnostics/sequence selector | 07 | revision/chains.py, sequence_paths.py |
| F14 | Source-protocol chain inspection UI | 07 and Backup 02 notes | ui/protocol_inspection.py |
| F15 | Additive scoped claim contract | 09 | claim_contract.py |
| F16 | Authored scoped comparison/UI | 09, 12 | revision/comparison.py, ui/change_inspection.py |
| F17 | Selected-feature view/admission/pair certificate | 10–11 | source_views/{wzdx,admission,pair}.py |
| F18 | Four-predicate real mapping/readable report | 11–12, 19 | source_views/{domain,report}.py |
| F19 | Native annotation/separate verification | 13, 16 | research_native.py; operational probe |
| F20 | Durable finite attempt/runtime guard | 16 notes, 22 | model_runtime/budget.py; qualification/context/cloud probes |
| F21 | Jobs/raw attempts/atomic research store | 14–15 | research_store.py, research_contract.py |
| F22 | Bounded worker, recovery and history UI | 15, 19 | research_worker.py, source_views/workflow.py, ui/domain_history.py |
| F23 | Silver pilots, source packet and frozen definitions | Backup 03 notes | pilot_protocol.py, development_packet.py; annotation/closure artifacts |
| F24 | Five development comparison methods | 17 | research_worker.py, research_demo.py |
| F25 | Scoped outcome scorer/CLI/UI | 18–19 | revision/{scorecard,scorecard_demo}.py, ui/scoped_scorecard.py |
| F26 | Isolated ISU setup bundle/runbook | 22–23 notes | model_runtime/isu_bundle/; runbook and release evidence |

Evidence: File paths above are under src/saferev: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev unless named otherwise; tests: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests; full feature report: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/outputs/project_progress_2026-10-24/REPORT.md. Braced paths are compact reference notation, not clickable filenames.

# Slide 33 — Acceptance gates and remaining risks

Technical backup; outside timed talk
Evidence snapshot: October 24, 2026.

ACCEPTANCE TABLE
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

RISK REGISTER
- R01: server/model workload has not been qualified despite available access.
- R02: integration of the actual two-stage model route with real-domain assessment is incomplete.
- R03: C2 rejection/completion accounting remains unresolved.
- R04: the fixed study and isolated reference stages have not run.
- R05: source coverage, context and real multi-version sequences remain incomplete.
- R06: correlated LLM judgments do not establish semantic reliability.
- R07: fresh installation and repeatable target-server runs remain unverified.
- R08: source availability and unknown historical active time constrain forecasting.

DATE DISTINCTION
- October 25, 00:30:32 America/Chicago: original week-one acceptance deadline.
- October 27: confirmed Demo 2 presentation, not a replacement deadline.
- October 28 onward: proposed planning windows, subject to actual final course deadline and gate evidence.

Evidence: Accepted PRD: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/docs/project/WEEK_ONE_PRD_2026-10-18.md, readiness assessment: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/docs/project/WEEK_ONE_READINESS_2026-10-24.md, canonical state: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/docs/project/STATE.md.

# Slide 34 — Reproduction, persistence and ISU/Nova setup

Technical backup; outside timed talk
Evidence snapshot: October 24, 2026.

TECHNICAL NOTES
- Latest saved product check: 1,264 tests passed, one Linux-only test was skipped, and 21 subtests were reported; Ruff and strict Mypy passed. These are historical Mac implementation checks.
- A clean code snapshot reproduced 16 authored family/profile combinations and four WZDx scorecards using existing installed dependencies. This did not prove a fresh wheel installation or target Linux/Nova execution.
- Exact registry bytes are persisted through content-addressed gzip snapshots because the runtime ledger exceeds GitHub's single-file limit. Restore/check published prefixes before registry use; do not create an empty substitute.
- The isolated ISU bundle is stdlib-only, Python 3.9-compatible, with separated runtime/model/identity/output paths, pinned archive hash/size, bounded extraction, selftest/doctor and temporary localhost serving.
- Actual target installation, namespace isolation, GPU execution and project inference remain unverified. Nova's permitted scheduler/container/GPU route must be established instead of assuming the CPU-server bwrap design transfers unchanged.
- Model staging, endpoint qualification and further calls require a concrete approved finite protocol. Do not auto-download a model, install a permanent service or reset attempt budgets.

Evidence: Local reproduction guide: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/docs/maintenance/LOCAL_INSPECTION_REPRODUCTION.md, ISU runbook: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/docs/maintenance/ISU_ISOLATED_INFERENCE_README.md, bundle release evidence: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/outputs/isu_inference_bundle_v1/README.md, registry snapshots: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/registry_snapshot.py.

# Slide 35 — Contribution credits and client communication

Technical backup; outside timed talk
Evidence snapshot: October 24, 2026.

REPORT-BACKED CONTRIBUTION RECORD
| Presenter | Week 6 documented emphasis | Week 8 documented emphasis |
| --- | --- | --- |
| Aravind Adari | Reference identity; normalized provenance; annotation records; source-scoped matching, deduplication and exports. Shared replay/test/audit review. | Source-specific validation/relationships; collection/intake checks; grouping, exposure and reserved safeguards; registry race/snapshot/intake verification; documentation and integration review. |
| Sai Ujwal | Research tab; replay views; baseline scorecard; regression validation. Shared provenance, stale-result, test and documentation review. | Persistent extraction/proposal/review/history workflow; Pipeline controls; five development methods; expected-state/failure handling; regression coverage and attempt documentation. |

ATTRIBUTION AND COMMUNICATION LIMITS
- The maintained Week 6 report describes equal shared work with different emphases. The actual Week 6 and Week 8 PDFs substantiate the areas above; they are historical contribution records, not proof of exclusive ownership of every later feature.
- Later chain UI, scorecard and compute-bundle results remain team-attributed unless the presenters confirm individual ownership.
- Biweekly reports document progress, planned next steps and agenda requests. Do not invent meeting attendance, client approval or accepted milestones from an agenda alone.
- The historical reports name the stakeholder as Mobina PhD and list a university GitLab URL. Current verified checkpoints use private GitHub under the project policy. GitLab update status is unverified and requires a delivery-policy check before submission; no GitLab operation is authorized by this outline.
- Speaker order is the user's instruction: Sai starts; Aravind follows once at the midpoint. It does not reverse the documented contribution credits.

SOURCE PDFS — LOCAL HISTORICAL ORIGINALS, UNCHANGED
- Week 6 report, contribution sections on PDF pages 3–4: /Users/aravindadari/Documents/Codex/2026-09-20/Biweekly/Biweekly_Project_Progress_Week6.pdf.
- Week 8 report, contribution sections on PDF pages 3–4: /Users/aravindadari/Documents/Codex/2026-09-20/Biweekly/SC_CC_1_biweekly_update_8.pdf.
- Maintained submitted Week 6 Word report: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/outputs/SafeRev_W6_Biweekly_Project_Progress_Update.docx.

Local availability note: The PDF source links above are outside this repository and require the original local collection. Their contribution facts are paraphrased in this outline; no external report was modified or silently uploaded.

# Slide 36 — Retained model history for the demo

Technical backup; outside timed talk
Evidence snapshot: October 24, 2026.

DEMO FALLBACK
Use the saved real-source field table, supplied-outcome scorecard and actual Q2 failure screenshot. Keep the 2:40 sequence and stop by 3:00. Do not start a new model attempt or source capture during the talk.