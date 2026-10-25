# Slide 01 — Can Language Models Understand What an Update Actually Changes?

Sai Ujwal
0:30 — CORE
Evidence snapshot: October 24, 2026.

SPEAKER CUES
- Introduce yourself and Aravind: “I’m Sai Ujwal. Aravind Adari and I will present the progress since Demo 1.”
- Explain the focus: the application now connects source history, comparisons, review and recorded outcomes.
- Acknowledge shared development and review. The documented individual contributions are available in Backup 11.

EVIDENCE
- Project state: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/docs/project/STATE.md.
- Week 6 and Week 8 contribution reports: see Backup 11: #backup-11-contribution-credits-and-client-communication.

# Slide 02 — What should an update change?

Sai Ujwal
0:45 — CORE
Evidence snapshot: October 24, 2026.

SPEAKER CUES
- A claim is one stored statement, such as a road-work end date. An update may change that date without changing other information.
- The challenge is deciding which earlier statements the new message affects. Summarizing the latest message does not answer that question.
- “Wait” means make no edit and record the missing evidence. In the software, this outcome is called DEFER.

EVIDENCE
- Requirements: intended system and boundaries: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/docs/PROJECT_REQUIREMENTS.md.

# Slide 03 — What Demo 1 demonstrated

Sai Ujwal
0:45 — CORE
Evidence snapshot: October 24, 2026.

SPEAKER CUES
- Zone A changed from CLOSED to OPEN while B, C and D stayed CLOSED. The presenter inspected the proposal before applying it.
- If any proposed operation failed a check, the original information stayed unchanged. Successful changes were saved with their before-and-after values.
- The weather-alert fetch was a separate feature. Demo 1 did not connect a real alert history to automatic changes in the example zones.

TECHNICAL DETAIL FOR QUESTIONS
- Demo 1 used Pydantic RevisionProposal validation and the copied-state executor. APPLY was all-or-nothing; successful mutations were persisted before session state advanced.
- The explicit deterministic fallback accepted only the exact seeded Zone A scenario after model failure. It was not an automatically fabricated model response.

EVIDENCE
- Original Demo 1 README: https://github.com/Aravind3512/Creative-component/blob/5b5db3b8db26ad53681c4437cbe8882763ee612a/README.md.
- Historical foundation and subsequent milestones: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/docs/PROJECT_WORKLOG.md.

# Slide 04 — How the current application works

Sai Ujwal
1:15 — CORE
Evidence snapshot: October 24, 2026.

SPEAKER CUES
- First, save the incoming messages. Then identify related versions and compare the information they contain.
- The model can propose a change and a separate pass can review it. Application checks control whether a permitted change can be saved.
- The source tools and supplied test workflows work today. The complete real-data model route remains unfinished.

TECHNICAL DETAIL FOR QUESTIONS
- Source adapters, relationship policies, scoped comparisons, model interfaces and guarded execution are separate boundaries. SQLite persists jobs, attempts, stage artifacts and transitions.
- General authored execution and the deterministic real-view assessment route have different capabilities. Current real-domain assessment does not authorize application.

EVIDENCE
- Integrated workflow: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/docs/INTEGRATED_WORKFLOW.md.
- Current architecture and later additive boundaries: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/docs/project/ARCHITECTURE.md.
- Research contracts: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/research_contract.py, store: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/research_store.py, worker: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/research_worker.py.

# Slide 05 — Four sources, different update rules

Sai Ujwal
1:00 — CORE
Evidence snapshot: October 24, 2026.

SPEAKER CUES
- The workspace reads weather alerts, archived emergency alerts, transit notices and road-work feeds. Each source describes updates differently.
- Some alerts explicitly name an earlier message. Other feeds provide snapshots, so the application must check identity and order before treating two records as versions of the same event.
- Preserve the source’s meaning: separate transit operating periods remain separate, and a road restriction remains tied to its location and direction.

TECHNICAL DETAIL FOR QUESTIONS
- National Weather Service (NWS) and the Federal Emergency Management Agency’s Integrated Public Alert and Warning System (FEMA IPAWS) use Common Alerting Protocol (CAP) identities and references. The FEMA route here is an archive, not live emergency dispatch.
- General Transit Feed Specification Realtime (GTFS-Realtime) retains informed-entity selectors and disjoint active periods. Work Zone Data Exchange (WZDx) retains event identity, geometry, direction and source-clock fields.
- Manual fetches are bounded. A successful connection does not establish freshness or universal geographic coverage. The existing single-alert analysis path can return source quotations, findings and uncertainty.

EVIDENCE
- Adapters: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/sources.py, transit parser: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/transit.py.
- Four-source policy definitions: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/outputs/source_policies_v1/README.md.
- Current application usage: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/README.md.

# Slide 06 — Keeping source evidence traceable

Sai Ujwal
1:00 — CORE
Evidence snapshot: October 24, 2026.

SPEAKER CUES
- A digital fingerprint, or hash, helps detect whether saved bytes have changed. Retaining the original file makes later comparisons inspectable.
- Record how the data was obtained and processed, including failed attempts. Collection limits prevent an approved task from growing into uncontrolled downloading.
- The dataset registry records versions and which examples have already been seen. Related examples are kept together to reduce leakage between development and evaluation.

TECHNICAL DETAIL FOR QUESTIONS
- Receipts bind requests, transport/raw hashes and normalization inputs. Source acceptance and benchmark eligibility require additional checks beyond successful capture or parsing.
- Current capture_guard v2 pins the output-bounded decoder and an approved finite collection card. Frozen v1 network paths remain historical reproduction APIs.
- The source store, dataset registry and model-attempt ledger serve different purposes. Registry compare-and-swap checks and lossless snapshots preserve integrity and persistence.

EVIDENCE
- Capture guard: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/capture_guard.py, receipt binding: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/capture_binding.py.
- Registry: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/group_registry.py, membership: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/membership.py.
- Bounded HTTP amendment: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/outputs/bounded_decode_fix_v1/README.md.

# Slide 07 — Connecting messages to their earlier versions

Sai Ujwal
1:15 — CORE
Evidence snapshot: October 24, 2026.

SPEAKER CUES
- A graph is a set of points and connections. Here, a point is a message version and a connection is a candidate relationship to an earlier version.
- For an explicit reference, the application checks whether the named earlier message exists and matches the source identity. Similar wording alone is insufficient.
- Missing history stays visible. Finding one earlier message does not prove that the entire chain has been recovered.

TECHNICAL DETAIL FOR QUESTIONS
- CAP lookup is scoped by source, sender, identifier and timestamp. Snapshot relationships depend on source-specific identity, ordering, adjacency and context checks.
- The common inspector diagnoses missing direct context, unknown or missing older ancestry, conflicting version bytes, cross-provider mismatches, branches, merges and cycles.
- Sequence selection uses supplied successor edges and deterministic longest-path selection; it grants zero automatic real-sequence quota credit. Some graph shapes are demonstrated only with authored fixtures.

EVIDENCE
- Reference resolver: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/chains.py, ancestry manifest: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/source_manifest.py.
- General chain inspector: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/revision/chains.py, sequence selector: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/sequence_paths.py.
- Source-protocol UI: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/ui/protocol_inspection.py.

# Slide 08 — What the saved alert history revealed

Sai Ujwal
1:15 — EXTENSION; omit in the 20-minute route
Evidence snapshot: October 24, 2026.

SPEAKER CUES
- These figures describe the original saved CAP collection, not a fresh count of every record collected later.
- The parser was extended to accept valid cancellations without a message body. Ten such records could then be inspected instead of being excluded.
- Recovery attempts found mentions of missing identifiers, but not the exact missing message bodies. That difference prevented us from overstating chain completeness.

TECHNICAL DETAIL FOR QUESTIONS
- The historical corpus contains 65 locally classified IPAWS and 48 NWS records, with eight Update links and seven Cancel links. Seven candidate pairs have incomplete declared ancestry.
- Six conservative review groups reduce leakage risk; they are not authenticated physical incidents. Archive and saved-envelope recovery outcomes are bounded observations, not proof that the messages never existed.

EVIDENCE
- CAP audit: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/outputs/CAP_cancellation_audit.json, completeness summary: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/outputs/CAP_source_completeness_groups.json.
- Recovery notes: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/outputs/CAP_saved_envelope_recovery_notes.md, archive-probe notes: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/outputs/CAP_official_archive_probe_notes.md.

# Slide 09 — Recording where and when a fact applies

Sai Ujwal
1:15 — CORE
Evidence snapshot: October 24, 2026.

SPEAKER CUES
- A road-work statement concerns a particular event, road section and direction. Its validity may also be limited to certain times.
- We added these details to the claim representation so that a change affecting one place or period does not automatically affect others.
- Keep the notice’s status separate from the situation it describes. Withdrawing an alert does not by itself show that a road reopened.

TECHNICAL DETAIL FOR QUESTIONS
- ScopedClaim is an additive contract covering entity, predicate/value, geography, affected sub-entities, separate validity periods, source identity/version and indexed citations. Unknown fields remain explicit.
- Legacy unscoped artifacts are preserved. Content, source lifecycle and historical retention are distinct; a citation/provenance refresh is not automatically a semantic mutation.

EVIDENCE
- Scoped contract: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/claim_contract.py, contract evidence: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/outputs/claim_contract_v1/README.md.
- Authored scoped comparison: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/revision/comparison.py.

# Slide 10 — Selecting data without exposing reserved examples

Sai Ujwal
1:15 — EXTENSION; omit in the 20-minute route
Evidence snapshot: October 24, 2026.

SPEAKER CUES
- A feed contains many records. Even when one record is usable for development, others in the same file may be reserved for later evaluation.
- The original loader correctly blocked a file containing protected examples. We retained that refusal and added a controlled way to select the permitted feature.
- This is about preventing evaluation leakage. It does not turn an unapproved source record into an eligible example.

TECHNICAL DETAIL FOR QUESTIONS
- The selected-feature view binds the parent capture hash, original feature index/hash, provider/event identity, transformation code and derived bytes.
- Admission rechecks current membership and provenance. Pair certification separately binds the index, group, receipts, adjacency and source policy; a view alone is not a certified pair.
- Reserved data remains sealed. This boundary does not authorize arbitrary real uploads or model delivery.

EVIDENCE
- Feature projection: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/source_views/wzdx.py, admission: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/source_views/admission.py, pair certification: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/source_views/pair.py.
- Admission regressions: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_view_admission.py, actual pair certificate: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/outputs/wzdx_pair_certificate_v1/actual_result.json.

# Slide 11 — A real road-work update

Sai Ujwal
1:15 — CORE
Evidence snapshot: October 24, 2026.

SPEAKER CUES
- The example is a retained Iowa DOT record for eastbound IA-92. We compare the same selected feature across two distinct versions.
- The estimated start moved from October 19 to October 14; the estimated end moved from October 22 to October 16. These are source schedule changes, not observations that work actually began or ended.
- Vehicle impact stayed all-lanes-open. Event status was absent, so the application left it unresolved instead of inferring a value.

TECHNICAL DETAIL FOR QUESTIONS
- Exact 2026 values in UTC: start 2026-10-19T13:00:00Z → 2026-10-14T13:00:00Z; end 2026-10-22T23:00:00Z → 2026-10-16T23:00:00Z. Both date-accuracy fields are estimated.
- Six observations contained two distinct versions. The certificate establishes one bounded real development pair, not a three-version chain, semantic correctness, execution permission or global benchmark quota credit.
- The four-field source report retains unknown older ancestry and applicability. It includes no LLM annotation or separate LLM verification.

EVIDENCE
- Actual readable source report: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/outputs/readable_change_report_v1/real_source_report.md.
- Domain mapper: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/source_views/domain.py, report exporter: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/source_views/report.py.
- Pair certificate: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/outputs/wzdx_pair_certificate_v1/actual_result.json.

# Slide 12 — When the application compares, and when it waits

Sai Ujwal
1:00 — CORE; includes the only speaker handoff
Evidence snapshot: October 24, 2026.

SPEAKER CUES
- Before comparing values, check that the records concern the same fact. A changed location or affected group may mean the records no longer match.
- If a fact disappears from the new record, that alone does not justify deleting it. The application records the uncertainty and makes no automatic edit.
- Handoff: “We can now identify and explain candidate changes. Aravind will show how proposed edits are reviewed, checked and measured.”

TECHNICAL DETAIL FOR QUESTIONS
- The authored comparator uses unique exact entity/predicate/geography/affected-scope keys and compares value, active status and validity separately. Ambiguous matches defer.
- An unmatched claim is a NEW_CANDIDATE, not an authorized ADD. Missing current claims do not imply RETRACT. The real-domain comparator preserves unknown ancestry and applicability.

EVIDENCE
- Comparison implementation: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/revision/comparison.py, bounded real-domain comparison: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/source_views/domain.py.
- Domain regressions: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_wzdx_domain.py.

# Slide 13 — A model proposal followed by a separate review

Aravind Adari
0:55 — CORE
Evidence snapshot: October 24, 2026.

SPEAKER CUES
- Introduce yourself: “I’m Aravind Adari. I’ll cover the review process, execution checks, test findings and remaining work.”
- The first model pass suggests changes or preservation. The second examines the source and the proposed edits separately.
- The review is another recorded judgment, not a guarantee of correctness. Both responses and disagreements remain available for inspection.

TECHNICAL DETAIL FOR QUESTIONS
- The native route separates LLM annotation from LLM verification. Verification receives source facts and candidate operations while annotation reasoning is withheld; it cannot silently repair the original response.
- A separate pass may use the same model, so errors can be correlated. The older generic pipeline can also include extraction; it is not identical to every two-stage interface.

EVIDENCE
- Native model contracts: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/research_native.py, verification transform and budgets: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/model_runtime/budget.py.
- Domain workflow: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/source_views/workflow.py.

# Slide 14 — Checks before changing stored information

Aravind Adari
0:55 — CORE
Evidence snapshot: October 24, 2026.

SPEAKER CUES
- A model recommendation cannot authorize itself. The application needs permission for the named local research state and must pass its own checks.
- Checking the expected old values prevents an outdated proposal from overwriting newer information.
- Changes are all-or-nothing. A failed check leaves the previous information intact; a successful transaction saves the change and its history together.

TECHNICAL DETAIL FOR QUESTIONS
- An external LOCAL_RESEARCH permit binds source/context, configuration, implementation and execution scope. Review and complete expected-catalog checks precede guarded replay.
- SQLite commits state, before/after transition and terminal outcome atomically. Authored generic execution is tested; the current real-domain workflow remains assessment-only with application disabled.

EVIDENCE
- Guarded research contracts: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/research_contract.py, transactional store: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/research_store.py.
- Pipeline guard regressions: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_research_pipeline.py, domain route restrictions: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_domain_workflow.py.

# Slide 15 — Restarting work without losing or repeating it

Aravind Adari
0:45 — CORE
Evidence snapshot: October 24, 2026.

SPEAKER CUES
- A restart should not erase the history or repeat a completed model call. The worker saves stage results and resumes from those records.
- An interrupted response is retained as a failure rather than automatically replaced with another answer.
- A walkthrough using a real selected input and simulated responses ended with no edit. Restarting returned the same outcome without repeating stages.

TECHNICAL DETAIL FOR QUESTIONS
- ResearchStore persists jobs, attempts, raw chunks, validated artifacts and transitions. The bounded foreground worker supports queue/run/stop/refresh without installing a permanent service.
- Completed artifacts are reused. A prior attempt without a validated artifact prevents automatic resampling. Duplicate/stale jobs and expected-state checks prevent duplicate application.
- The simulated real-view walkthrough ended DEFERRED with identical catalogs; this is software recovery evidence, not actual real-model success.

EVIDENCE
- Store recovery: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/research_store.py, worker: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/research_worker.py.
- History UI: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/ui/domain_history.py, recovery tests: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_domain_workflow.py.

# Slide 16 — What happened in the model experiments

Aravind Adari
1:00 — CORE
Evidence snapshot: October 24, 2026.

SPEAKER CUES
- Two supplied test cases completed actual model proposal and review calls. In one case, both passes supported an unnecessary change, but the application rejected it.
- The real-input request fit within the context limit but timed out with no answer. Its review stage never began.
- A separate cloud attempt failed authentication. These are different outcomes, so they do not form a common accuracy or speed score.

TECHNICAL DETAIL FOR QUESTIONS
- O1 completed two authored cases/four calls. An unchanged-content REPLACE received a SUPPORTED verification judgment; host binding returned REJECTED_NONEXECUTABLE. The result is operational-only, not semantic accuracy.
- Q2 preflight: 6,085 input tokens + 512 reserved output tokens within an 8,192-token context window. Annotation timed out around 180 seconds with zero response bytes; verification/control were not dispatched.
- C2 returned HTTP 401. Its terminal protocol remains stopped and rejection/completion accounting requires supported resolution before a new bounded experiment.

EVIDENCE
- O1 actual summary: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/outputs/week_one_operational_o1/summary.json.
- Q2 actual summary: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/outputs/week_one_context_q2/summary.json.
- C2 actual result: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/outputs/ollama_cloud_c2_connectivity_v1/result.json.

# Slide 17 — Five ways to handle an update

Aravind Adari
1:15 — EXTENSION; omit in the 20-minute route
Evidence snapshot: October 24, 2026.

SPEAKER CUES
- The first two methods are simple comparisons: make no changes, or compare a selected set of source fields.
- The model methods compare direct prompting with a structured proposal format. Both face the same execution checks.
- Replace-all is an intentionally aggressive comparison in a separate offline result. It does not replace the shared research state.

TECHNICAL DETAIL FOR QUESTIONS
- The five development methods are preserve-all, metadata-only, direct prompting, structured guarded revision and offline replace-all.
- The integrated deterministic walkthrough exercised 20 authored source/method combinations, including eight applied fixture updates. These are software demonstrations, not measured model-study results.
- The final method/input/runtime/reference freeze and fixed study remain incomplete.

EVIDENCE
- Implemented workflow and method behavior: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/docs/INTEGRATED_WORKFLOW.md.
- Development fixtures: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/research_demo.py, method execution: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/research_worker.py.

# Slide 18 — Measuring useful changes and unwanted edits

Aravind Adari
0:50 — CORE
Evidence snapshot: October 24, 2026.

SPEAKER CUES
- A method that changes nothing can preserve unrelated facts perfectly and still miss the update we needed.
- The scorecard separates the proposed result from what was actually recorded. It also retains rejected, failed and unrun cases.
- The demonstration uses supplied test outcomes so we can inspect how the scorer behaves. Those numbers are not model-accuracy results.

TECHNICAL DETAIL FOR QUESTIONS
- Stable supplied claim IDs bind correspondence. Scoring compares scoped content, including geography, affected scope, validity and activity, rather than citation/provenance refreshes alone.
- Intended and recorded states are separate. Failed/unrun after-states are unmeasured; zero-denominator ratios are undefined. Rejection with unchanged state is not successful execution.
- Earlier silver-label pilots, packet checks and saved decision replay remain development evidence; they are not the final reserved reference set.

EVIDENCE
- Scoped scorecard: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/revision/scorecard.py, UI: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/ui/scoped_scorecard.py.
- Profile evidence and limitations: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/outputs/scoped_outcome_scorecard_v1/README.md.

# Slide 19 — Demonstration: comparison, scoring and failure history

Aravind Adari
2:40 — CORE; hard stop at 3:00
Evidence snapshot: October 24, 2026.

DEMONSTRATION SEQUENCE
| Elapsed | Action | What the audience should see |
| --- | --- | --- |
| 0:00–0:20 | Open the prepared Development fields result or saved readable report. | Saved real Iowa DOT record, with its source and selected-event details. |
| 0:20–1:05 | Point to the two date differences, unchanged impact and missing status. | Two changed dates, one unchanged impact value and one unknown status; no saved claim edit. |
| 1:05–1:55 | Open Scoped outcome scorecard; contrast Preserve everything with Expected outcomes. | Supplied test outcomes: keeping everything preserves 5/5 unrelated claims but makes 0/1 required changes; expected supplied outcomes achieve 1/1. These are not model-accuracy scores. |
| 1:55–2:25 | Open the saved Q2 failure inspection/history. | Actual timeout on real input: zero response bytes, no review call and unchanged stored claims. |
| 2:25–2:40 | Return to the deck. | Briefly state what was demonstrated, then return to the next slide; no new model request or retry. |

SPEAKER CUES
- Name each evidence type as the view changes: real source comparison, supplied test outcomes, then an actual saved model failure.
- Show how the application explains a difference, a missed required change and an unfinished model step.
- The demonstration uses retained evidence. It does not claim that a live model successfully revised this real pair.

TECHNICAL DETAIL FOR QUESTIONS
- The saved source-view verification took 65.83 seconds. This is software/custody-check time, not model-inference time.
- The test scorecard contrasts 5/5 unaffected claims retained with 0/1 required changes achieved. Expected supplied outcomes achieve 1/1; these are authored profiles, not inference results.
- The Q2 view should show zero response bytes, verification NOT_DISPATCHED and unchanged catalog state. Do not restart the stopped experiment.

EVIDENCE
- Saved real report: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/outputs/readable_change_report_v1/real_source_report.md.
- Inspection/reproduction guide: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/docs/maintenance/LOCAL_INSPECTION_REPRODUCTION.md.
- Scorecard profiles: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/outputs/scoped_outcome_scorecard_v1/README.md, actual Q2 outcome: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/outputs/week_one_context_q2/summary.json.

# Slide 20 — Three defects and how we fixed them

Aravind Adari
1:15 — EXTENSION; omit in the 20-minute route
Evidence snapshot: October 24, 2026.

SPEAKER CUES
- First, another process could change the dataset registry after it was checked. The fix detects that change instead of accepting unscreened data.
- Second, a small compressed response could expand before its size was checked. We now enforce the output limit during decompression.
- Third, unfinished compressed content could appear usable. Completion checks now reject it. Each fix has a targeted regression case.

TECHNICAL DETAIL FOR QUESTIONS
- Registry race (P1): pin before screening, compare-and-swap access/commit heads and retain lock-bound receipts; deterministic interleaving tests reproduce the trigger.
- Decoder issues (P1/P2): output-bounded zlib decoding plus EOF/checksum/trailer/trailing-stream validation. Decode failures retain pending byte charges when HTTPX discards a buffered prefix.
- These defects were reproduced with synthetic temporary inputs. No actual source contamination or out-of-memory incident was established. Full B01–B14 coverage remains in Backup 07.

EVIDENCE
- Registry correction: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/outputs/registry_race_fix_v1/verification.json, membership regressions: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_membership.py.
- HTTP correction and review limits: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/outputs/bounded_decode_fix_v1/README.md.

# Slide 21 — How we build and check the software

Aravind Adari
0:45 — CORE
Evidence snapshot: October 24, 2026.

SPEAKER CUES
- Input checks reject invalid data. Tests reproduce known failure cases, and interface checks verify what users see.
- The latest saved full test run passed 1,264 tests with one Linux-only skip. This supports software behavior, not the model’s understanding of meaning.
- Versioned code, dated reports and preserved failures make progress reviewable. The biweekly updates document each presenter’s reported contributions.

TECHNICAL DETAIL FOR QUESTIONS
- Tools: Python/Pydantic contracts, SQLite transactions, Streamlit UI, HTTPX transport and Ollama model interfaces. Pytest includes AppTest; saved Ruff checks passed, and strict Mypy checking passed for 112 source files.
- These results are historical and were not rerun for this writing revision. Source/runtime availability and semantic correctness need separate evidence.
- Current verified checkpoints use private GitHub. Historical reports list GitLab, but current GitLab freshness is unverified. Biweekly agenda items are not proof of client approval.

EVIDENCE
- Latest saved verification: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/outputs/scoped_outcome_scorecard_v1/README.md.
- Environment and commands: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/docs/project/ARCHITECTURE.md, checkpoint policy: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/docs/maintenance/GITHUB_SYNC.md.
- Canonical worklog: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/docs/PROJECT_WORKLOG.md.

# Slide 22 — What works and what still needs proof

Aravind Adari
0:50 — CORE
Evidence snapshot: October 24, 2026.

SPEAKER CUES
- The local inspection and comparison tools are usable. We still need a complete real-data model workflow and the final evaluation.
- We have access to Iowa State University’s Linux servers and the Nova GPU system, but have not run this workload there. Access alone does not establish runtime readiness or model performance.
- More compute may help runtime limits. It cannot recover missing source history or guarantee that a model’s interpretation is correct.

TECHNICAL DETAIL FOR QUESTIONS
- The current real-domain route is deterministic-only and application-disabled. Study dispatch remains zero; original source quotas, isolated reference prerequisites and target reproduction are still open.
- The ISU code-only bundle is locally tested; actual target setup, resource allocation, model digest, endpoint and measured inference remain unqualified. Nova may require a cluster-native route.

EVIDENCE
- Readiness assessment: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/docs/project/WEEK_ONE_READINESS_2026-10-24.md.
- Current state and user compute clarification: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/docs/project/STATE.md.
- ISU bundle verification: /Users/aravindadari/Documents/Codex/2026-09-20/i-a/outputs/isu_inference_bundle_v1/README.md.

# Slide 23 — Next steps and proposed timeline

Aravind Adari
1:10 — CORE
Evidence snapshot: October 24, 2026.

SPEAKER CUES
- First, validate the permitted server environment and run an approved, limited real-input model test.
- Then connect the working model route, finalize the evaluation inputs and methods, and run the agreed comparisons while retaining every outcome.
- Finally, repeat the workflow on the target system and review what is ready to release. These are proposed checkpoints, not promised completion dates.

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
- Thank the audience and pause for questions.
- Both presenters should be ready to explain the system and their documented individual contributions.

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
| F03 | Live NWS CAP ingest and retained XML | 03, 06 | cap.py, sources.py |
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
| F14 | Source-protocol chain inspection UI | 07 notes | ui/protocol_inspection.py |
| F15 | Additive scoped claim contract | 09 | claim_contract.py |
| F16 | Authored scoped comparison/UI | 09, 12 | revision/comparison.py, ui/change_inspection.py |
| F17 | Selected-feature view/admission/pair certificate | 10–11 | source_views/{wzdx,admission,pair}.py |
| F18 | Four-predicate real mapping/readable report | 11–12, 19 | source_views/{domain,report}.py |
| F19 | Native annotation/separate verification | 13, 16 | research_native.py; operational probe |
| F20 | Durable finite attempt/runtime guard | 16 notes, 22 | model_runtime/budget.py; qualification/context/cloud probes |
| F21 | Jobs/raw attempts/atomic research store | 14–15 | research_store.py, research_contract.py |
| F22 | Bounded worker, recovery and history UI | 15, 19 | research_worker.py, source_views/workflow.py, ui/domain_history.py |
| F23 | Silver pilots, source packet and frozen definitions | 18 notes | pilot_protocol.py, development_packet.py; annotation/closure artifacts |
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

# Slide 36 — Demo contingency and final-production checklist

Technical backup; outside timed talk
Evidence snapshot: October 24, 2026.

DEMO FALLBACK
Use the saved real-source field table, supplied-outcome scorecard and actual Q2 failure screenshot. Keep the 2:40 sequence and stop by 3:00. Do not start a new model attempt or source capture during the talk.