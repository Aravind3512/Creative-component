# SafeRev - Demo 1 to current progress

Dated October 24, 2026. Code snapshot: b4b114d836e2b5a2be609c801fcd4b355e7dc5f2

Content allocation: 2 overview + 3 Demo 1 + 14 later development + 1 next actions = 20 PDF pages.

## Page 1: From Demo 1 to the current system

Can Language Models Understand What an Update Actually Changes?

### An evidence-based progress report | October 24, 2026

SafeRev is a local research prototype that asks a precise question: when a new public-safety message arrives, which earlier facts should change, which should remain, and when should the system defer? The Python package remains saferev.

> Main finding: we progressed from a controlled four-zone demonstration to a source-backed research workbench with relationship graphs, scoped comparisons, guarded jobs, failure history and outcome scorecards. Successful real-data two-stage model operation and the final study remain incomplete.

| At Demo 1 | At the current checkpoint |
| --- | --- |
| Seeded claims + one supplied update | Four source families + immutable capture and provenance |
| Typed proposal + deterministic apply | Source-specific relationship/ancestry inspection and scoped claim handling |
| Local successful-run history | Persistent jobs, raw attempts, recovery, research history and scorecards |
| Separate live NWS ingestion | Bounded real WZDx pair, readable report and compute-transfer tooling |

### New compute access

The user reports access to ISU Linux servers and the Nova GPU resource. Neither has yet been used to run this project's model workload. Available access is recorded separately from target setup, allocation, model availability, measured speed and successful inference.

### How this report is allocated

20 pages: overview/tracking guide 2; Demo 1 3 (15%); development since Demo 1 14 (70%); proposed biweekly next actions 1 (5%). These are PDF space allocations, not project-completion percentages.

Evidence: [docs/project/STATE.md](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/docs/project/STATE.md), [docs/project/WEEK_ONE_READINESS_2026-10-24.md](file:///Users/aravindadari/Documents/Codex/2026-09-20/i-a/docs/project/WEEK_ONE_READINESS_2026-10-24.md), [AGENTS.md](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/AGENTS.md)

## Page 2: How to read and track this report

Stable IDs, explicit status and clickable evidence

| Pages | Topic | Tracking IDs |
| --- | --- | --- |
| 3-5 | Demo 1 behavior, architecture and limits | F01-F05 |
| 6-7 | Sources, ingestion, capture and registries | F06-F09 |
| 8-9 | Chain/graph construction, policies and sequence inspection | F10-F14 |
| 10-11 | Scoped claims and bounded real WZDx comparison | F15-F18 |
| 12-15 | Model stages, execution, evaluation and ISU tooling | F19-F26 |
| 16-17 | Resolved defects and what each fix protects | B01-B14 |
| 18-19 | Open bottlenecks and acceptance tracker | R01-R08 / W1-W7 |
| 20 | Proposed two-week windows and exit evidence | A01-A04 |

### Status language

TESTED SOFTWARE means implementation plus saved automated checks. REAL SOURCE means retained public input was processed within the stated scope. AUTHORED/SIMULATED means a supplied fixture or deterministic stand-in. PARTIAL means a required end-to-end gate remains. OPEN means no acceptance evidence yet.

### Traceability

Each feature page names the relevant code, tests and evidence. Blue/teal evidence labels link to the private GitHub repository at the evaluated commit. The readiness assessment was an existing untracked local snapshot at recovery; its label links to the local file. Historical Demo 1 is identified by its original commit. Report source, file hashes and build/QA receipts accompany the PDF in the repository.

### Important terms

CAP: Common Alerting Protocol. Scoped claim: a fact tied to identity, geography, affected entities and validity time. Silver reference: an LLM-produced judgment, not human gold. Guard: a deterministic condition that must pass before local research state can change. A separate LLM verifier is fallible and may agree with a wrong proposal.

> Evidence snapshot: code HEAD b4b114d836e2 (main). Latest saved full check: 1,264 passed, 1 Linux-only skipped, 21 subtests; Ruff passed; strict Mypy passed over 112 files. These are historical implementation results, not fresh tests run for this report or semantic accuracy measurements.

Evidence: [outputs/scoped_outcome_scorecard_v1/README.md](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/outputs/scoped_outcome_scorecard_v1/README.md), [docs/PROJECT_WORKLOG.md](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/docs/PROJECT_WORKLOG.md), [docs/project/WEEK_ONE_READINESS_2026-10-24.md](file:///Users/aravindadari/Documents/Codex/2026-09-20/i-a/docs/project/WEEK_ONE_READINESS_2026-10-24.md)

## Page 3: Demo 1: the controlled revision

F01-F02 | Foundation before the later research additions

### The problem it demonstrated

Imagine four stored claims: Zones A, B, C and D are CLOSED. A new message says 'Zone A has reopened.' The desired outcome is A=OPEN while B/C/D remain CLOSED. Changing every claim, accepting an unknown target or applying half a failed batch would violate the core invariant.

### F01 | Typed model proposal and explicit user action

Local Ollama/qwen3:4b generated a structured RevisionProposal. The user first inspected the proposal, target, operation and quotation, then selected Validate and apply. Model generation by itself did not write state or SQLite. Pydantic rejected malformed structures; deterministic checks rejected invalid targets/evidence.

### F02 | Atomic deterministic revision

ADD, REPLACE, RETRACT and CONFIRM were typed operations. APPLY ran against a deep copy; failure of an operation rejected the batch instead of partially changing the original. NOOP and DEFER returned an equivalent copied state. Unaffected claims had to survive unchanged.

| Stage | Observable result |
| --- | --- |
| Seed | A/B/C/D all CLOSED |
| Propose | REPLACE zone-a-status with OPEN; exact update quotation |
| Validate | Schema, active target, permitted operation and evidence checks |
| Apply | A OPEN; B/C/D CLOSED; preservation check displayed |
| Persist | Successful mutation record saved before UI state advanced |

### What this established

The software could enforce a bounded, inspectable state transition in a controlled example. It did not establish that the model generally understood public-safety changes or could reconstruct a real source's revision chain.

Evidence: [src/saferev/schemas.py](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/src/saferev/schemas.py), [src/saferev/state.py](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/src/saferev/state.py), [tests/test_state.py](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/tests/test_state.py), [docs/PROJECT_WORKLOG.md](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/docs/PROJECT_WORKLOG.md)

## Page 4: Demo 1: evidence, history and fallback

F03-F05 | A local demonstration with visible failure behavior

### F03 | Separate live NWS CAP ingestion

A separate UI action fetched an NWS active-alert index entry and its individual CAP XML. Exact XML bytes were retained before normalization, with a raw path and SHA-256 checksum. The normalized record made source identity, timestamps and message content inspectable. This path was independent of the seeded zone revision.

### F04 | Successful-run persistence and session UI

SQLite stored the successful proposal and before/after state with source message identity and creation time. Streamlit displayed the current copied state and preservation result. Reset restored the original four claims. A storage failure could not be presented as a successfully advanced session state.

### F05 | Explicit, narrow fallback

If Ollama failed, the UI exposed a separately labeled deterministic fallback. It was never automatic and accepted only the exact seeded Zone A sentence while that claim was active. This allowed a predictable software demonstration without inventing a model response.

| Failure | Demo 1 behavior |
| --- | --- |
| Model unavailable or invalid JSON | Visible error; previous state retained |
| Wrong/unknown/inactive target | Revision rejected |
| Evidence span absent from the update | Revision rejected |
| One invalid operation in a batch | All-or-nothing rejection |
| CAP/network/XML failure | Visible ingestion error; no fabricated alert |

> The current Alert workspace no longer presents the four-zone demo as its main interface. Legacy executor/fallback behavior remains controlled infrastructure. Current selected-alert analysis displays actual failures and does not fabricate fallback findings.

Evidence: [src/saferev/storage.py](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/src/saferev/storage.py), [src/saferev/ollama_client.py](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/src/saferev/ollama_client.py), [src/saferev/cap.py](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/src/saferev/cap.py), [tests/test_analysis.py](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/tests/test_analysis.py), [README.md](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/README.md)

## Page 5: Demo 1: architecture and honest limits

Historical anchor: commit 5b5db3b8db26ad53681c4437cbe8882763ee612a

### The two independent paths

Revision: seeded state + supplied update -> local LLM -> typed proposal -> explicit validation/apply -> copied state -> SQLite -> Streamlit.

Ingestion: NWS index -> one CAP message -> immutable XML -> normalized message -> Streamlit. Ingestion did not automatically feed a live alert into the seeded executor.

| Available at Demo 1 | Added or pursued later |
| --- | --- |
| One controlled revision scenario | Source-bound pairs, scoped claims and multiple outcome types |
| NWS raw capture and normalization | Four-family adapters, source policies and collection receipts |
| Typed operations and successful-run history | Separate verification, persisted stage attempts and guarded research catalogs |
| Exact quotation checks | Ancestry diagnostics, selected-view custody and scoped evidence mapping |
| Local manual interaction | Bounded foreground workers and interruption/restart handling |

### What Demo 1 could not claim

It did not reconstruct real alert chains, monitor all feeds continuously, resolve temporal validity in a general claim model, authenticate source relationships, produce a reserved benchmark or measure semantic accuracy. Repeated edits to a session state were not evidence of a real multi-message source chain.

### Why the foundation still matters

Later work reused the separation between a model suggestion and deterministic state authority, plus typed validation, evidence preservation and atomic transitions. The project expanded the evidence and scope boundaries rather than treating a convincing text response as permission to execute.

> Exact quotations establish that text appears in a source. They do not prove that a proposed OPEN/CLOSED value, geography or time interpretation follows from that text. This remains a current limitation.

Evidence: [src/saferev/state.py](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/src/saferev/state.py), [src/saferev/schemas.py](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/src/saferev/schemas.py), [docs/PROJECT_WORKLOG.md](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/docs/PROJECT_WORKLOG.md), [docs/project/DECISIONS.md](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/docs/project/DECISIONS.md)

## Page 6: Four-source alert workspace

F06-F07 | The application expanded beyond the seeded scenario

### F06 | Four source adapters with retained source detail

The workspace can manually fetch NWS weather alerts, FEMA IPAWS archive alerts, GTFS-Realtime transit alerts and WZDx road-work feeds. Bounded normalization retains source-specific structured fields instead of flattening all messages into a paragraph. Fetching a source is separate from analyzing or changing claims.

| Source | Important retained meaning |
| --- | --- |
| NWS / IPAWS CAP | Sender/identifier/time, explicit references, areas, body and cancellation lifecycle |
| GTFS-Realtime | Publisher and alert identity; route/stop/trip selectors; separate active periods |
| WZDx | Publisher/event identity, geometry, direction, lane/restriction details and schedule fields |

### F07 | Evidence-backed selected-alert analysis

The user selects a fetched message, reviews its raw/provenance details, then optionally requests local Ollama analysis. Structured findings include exact source excerpts and uncertainty. Successful analyses are fingerprint-bound and persisted. Selecting a different source/content invalidates stale analysis and exports.

### Usability delivered

Alert workspace, API connection/error view, analysis history, normalized-record download and analysis download are available. A failed refresh preserves the previous successful snapshot with a visible warning. Feed timestamps are source facts; a connection success does not establish freshness.

> Scope: manual bounded snapshots, not an installed always-on monitoring service. The default feeds do not provide universal geographic coverage. FEMA IPAWS here is a delayed archive. Real-time operational alerting and autonomous public instructions are outside this local research product.

Evidence: [src/saferev/sources.py](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/src/saferev/sources.py), [src/saferev/transit.py](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/src/saferev/transit.py), [src/saferev/ollama_client.py](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/src/saferev/ollama_client.py), [app.py](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/app.py), [tests/test_sources.py](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/tests/test_sources.py), [tests/test_app.py](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/tests/test_app.py)

## Page 7: Capture, provenance and collection registry

F08-F09 | Trustworthy inputs before model interpretation

### F08 | Bounded capture and source acceptance

Capture tooling records exact requests, attempts, original payloads and receipts. Current capture_guard v2 pins the decoder and enforces approved finite endpoints, windows and aggregate bounds. Source-policy inspection checks format, identity, clocks and context. CAP body acquisition and binding support retained NWS evidence without replacing source bytes.

### F09 | Registry, grouping, reservation and snapshot persistence

The registry records versions, conservative related components, exposure, assignments and accesses. Metadata/index bindings prevent an unscreened or stale view from being treated as current. Development, reserved and quarantined material remain distinct. Registry changes are integrity-bound; denied access is also preserved.

| Mechanism | Why it matters |
| --- | --- |
| Immutable raw and transport receipts | Trace each derived judgment back to actual bytes |
| Source acceptance and static context | A syntactically parsed record is not automatically policy eligible |
| Grouping and exposure history | Related versions/copies should not leak across evaluation boundaries |
| Lossless registry snapshots | Persist a growing ledger beyond GitHub's single-file size limit |

### What actually happened

Approved finite capture/intake runs and conservative real imports were retained. WZDx coverage audits established some current-group-bound pairs, with exclusions and zero qualifying three-version sequences at the saved five-observation audit. Counts from older indexes cannot simply be added to newer counts.

> These features protect evidence handling. They do not make all captures quota eligible, establish independent physical incidents or satisfy the final four-source coverage targets. Historical v1 direct network APIs remain reproduction-only; new live work uses the current guard.

Evidence: [src/saferev/capture_guard.py](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/src/saferev/capture_guard.py), [src/saferev/bounded_http.py](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/src/saferev/bounded_http.py), [src/saferev/group_registry.py](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/src/saferev/group_registry.py), [src/saferev/membership.py](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/src/saferev/membership.py), [src/saferev/registry_snapshot.py](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/src/saferev/registry_snapshot.py), [outputs/real_wzdx_five_capture_v1/coverage_checkpoint.json](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/outputs/real_wzdx_five_capture_v1/coverage_checkpoint.json)

## Page 8: Chain and graph: real relationship work

F10-F11 | Source versions are nodes; candidate relationships are edges

### F10 | Explicit-reference graph construction

chains.inspect_references resolves source-scoped message identities and CAP sender/identifier/sent tuples. Parent-to-child links are built only when the reference resolves without ambiguity and passes checks. It diagnoses missing references, conflicting versions, self-links and invalid chronology. Similar wording or nearby timestamps alone do not create a link.

### F11 | Ancestor completeness and conservative review groups

source_manifest walks beyond the immediate parent. A resolved direct edge can still have older missing history. The manifest retains direct versus ancestral gaps and coarse review groups used as leakage guards. A group is not an authenticated physical incident.

| Saved CAP evidence | Observed result |
| --- | --- |
| Original saved XML corpus | 113/113 parsed: 65 locally classified IPAWS, 48 NWS |
| Candidate reference links | 15: 8 Update and 7 Cancel links |
| Incomplete declared ancestry | 7 candidate pairs |
| Review groups | 6 conservative groups |
| Resolved three-message chain | None in this saved original graph |

### What a graph edge means

A link records a source-declared or policy-qualified candidate relationship. It is not a semantic label saying what changed. Cancellation may change alert lifecycle while incident facts remain unresolved. Missing parent bodies stay missing, even when their identifiers appear inside another message's references.

> The table is the historical original CAP audit, not a new scan of the complete current collection. Later real WZDx pair evidence is separate (page 11). We built useful graph machinery; we have not demonstrated a complete real multi-version semantic revision study.

Evidence: [src/saferev/chains.py](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/src/saferev/chains.py), [src/saferev/source_manifest.py](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/src/saferev/source_manifest.py), [outputs/CAP_source_completeness_groups.json](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/outputs/CAP_source_completeness_groups.json), [outputs/CAP_cancellation_audit.json](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/outputs/CAP_cancellation_audit.json), [tests/test_chains.py](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/tests/test_chains.py)

## Page 9: Chain inspection, policies and sequences

F12-F14 | More than a linear list of messages

### F12 | Source-specific policy adapters

NWS/IPAWS use CAP reference rules. GTFS and WZDx use their own identity, source-clock, snapshot and adjacency rules. Authored policy adapters project qualified relationships into a common SourceContext/ChainInspection. Repeats, conflicts, disappearance, scope drift and missing context remain visible; they are not silently converted into an update.

### F13 | General graph diagnostics and sequence selection

revision.chains.inspect_chain retains supplied contexts and candidate edges, reporting branches, merges, cycles, conflicting bytes, namespace mismatches and unknown older ancestry. sequence_paths selects one deterministic longest successor path per source/component when at least three versions exist. It rejects cycles and cross-component identity conflicts; lexical keys break ties rather than establish chronology.

### F14 | Inspectable source-protocol UI

Revision research includes Source protocol chains. A user chooses a family and authored situation, sees predecessor/next versions and capture hashes, inspects chain/policy diagnostics and downloads a report. Separate scoped-change examples show how relationship uncertainty affects comparison.

| Implemented/tested behavior | Remaining limitation |
| --- | --- |
| All four families represented by authored examples | Not general real-data source-chain admission |
| Branch/merge/cycle and missing-parent checks | No proof of complete older real history |
| Three-or-more-version path selector | Zero automatic real sequence quota credit |
| Visible links and downloadable diagnostics | No semantic change or execution authority from a link |

> The graph index used for code lookup was older than several newer adapters. Those newer implementation files were read directly for this report; no claim of exhaustive graph-index coverage is made.

Evidence: [src/saferev/revision/chains.py](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/src/saferev/revision/chains.py), [src/saferev/revision/cap_adapter.py](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/src/saferev/revision/cap_adapter.py), [src/saferev/revision/snapshot_adapters.py](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/src/saferev/revision/snapshot_adapters.py), [src/saferev/sequence_paths.py](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/src/saferev/sequence_paths.py), [src/saferev/ui/protocol_inspection.py](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/src/saferev/ui/protocol_inspection.py), [tests/test_revision_chains.py](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/tests/test_revision_chains.py)

## Page 10: Scoped claims and bounded comparison

F15-F16 | 'What fact, for whom, where and when?'

### F15 | An additive scoped-claim contract

ScopedClaim represents entity, predicate/value, geography, affected sub-entities, independent validity periods, source/provider/version identity and field citations. It preserves missing/unknown dimensions explicitly. Source lifecycle, current claim truth and historical retention are separate. Legacy Claim artifacts and frozen interfaces remain intact.

| Dimension | Easy example / protection |
| --- | --- |
| Entity + predicate | A particular road event's vehicle impact, not every road's status |
| Geography + affected scope | A selected segment/direction or lane, not an invented citywide restriction |
| Validity periods | Separate intervals stay separate; a gap is not silently active time |
| Source version + citation | An exact value can be traced to the specific source field/version |
| Missing context | DEFER/NOT_ASSESSED rather than invented certainty |

### F16 | Authored prior/current scoped comparison

The comparator matches unique exact identity/scope keys, then examines value, active status and validity independently. Provenance-only refreshes are retained without automatically becoming content changes. Missing current claims do not imply retraction. Unmatched unique claims are new candidates; ambiguous correspondence, unknown scope/time and context gaps defer.

### What users can inspect

The Scoped changes UI shows prior/current values, changed/preserved/deferred outcomes, reasons, chain issues and evidence. Sixteen authored family/situation examples exercise a supported change, an unaffected claim and uncertainty. This is deterministic comparison of supplied fields, not a model performance result.

> A mechanical PRESERVED result means compared scoped content stayed the same. It does not prove that preserving that content is semantically justified in the real world.

Evidence: [src/saferev/claim_contract.py](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/src/saferev/claim_contract.py), [src/saferev/revision/comparison.py](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/src/saferev/revision/comparison.py), [src/saferev/revision/demo.py](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/src/saferev/revision/demo.py), [src/saferev/ui/change_inspection.py](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/src/saferev/ui/change_inspection.py), [tests/test_claim_contract.py](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/tests/test_claim_contract.py), [tests/test_claim_comparison.py](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/tests/test_claim_comparison.py)

## Page 11: Bounded real WZDx workflow and report

F17-F18 | A concrete real-data increment with explicit limits

### F17 | Selected-feature safe views and pair certification

Full-feed captures can contain protected sibling records. The safe-view boundary binds one permitted WZDx feature to its parent hash, feature identity/index, transformation code and derived bytes. Admission rechecks current custody and membership. A later certificate establishes one bounded real development pair from six observations containing two distinct versions.

### F18 | Four-field real mapping and readable export

The maintained domain maps vehicle_impact, event_status, scheduled_start and scheduled_end. Publisher/event identity, geometry, direction and date accuracy constrain correspondence. Changed geometry, missing status, uncertain order or applicability remain blockers/deferrals. A readable Markdown report complements technical JSON and includes values, reasons, quotations and provenance.

| Actual saved pair/report outcome | Interpretation |
| --- | --- |
| 2 changed scheduled-date candidates | Source fields differ; semantic application is still gated |
| 1 preserved vehicle-impact candidate | Same compared source value |
| 1 deferred event status | Absent field was not inferred from the schedule |
| 6 observations / 2 distinct versions | One certified bounded pair, not a three-version chain |

### Visible and measured

Revision research -> Development fields -> Inspect saved development views -> Download readable change report. The saved actual app verification/export took 65.83 seconds and produced 5,752 bytes. No model call, claim application or registry write occurred in that report demonstration.

> Earlier NOT_ESTABLISHED pair notes were superseded by the later certificate. The certificate still does not establish semantic correctness, complete older ancestry, current fresh delivery permission, execution authority or global benchmark quota credit.

Evidence: [src/saferev/source_views/wzdx.py](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/src/saferev/source_views/wzdx.py), [src/saferev/source_views/admission.py](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/src/saferev/source_views/admission.py), [src/saferev/source_views/domain.py](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/src/saferev/source_views/domain.py), [src/saferev/source_views/report.py](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/src/saferev/source_views/report.py), [outputs/wzdx_pair_certificate_v1/actual_result.json](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/outputs/wzdx_pair_certificate_v1/actual_result.json), [outputs/readable_change_report_v1/README.md](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/outputs/readable_change_report_v1/README.md)

## Page 12: Two-stage model workflow and runtime guards

F19-F20 | Operational success and semantic success are different

### F19 | Annotation followed by separate verification

The current native workflow asks an LLM to propose scoped changes/preservation and then asks a separate LLM verification pass to inspect original evidence and the candidate. Verification input withholds annotation reasoning. Both raw outputs, disagreements and failures are retained. An older generic pipeline can also include a separate extraction stage; it is not identical to this native two-stage route.

### F20 | Durable attempt budgets and finite experiments

Reservations are persisted before dispatch. A process lock prevents overlapping research requests. Inputs/configurations are pinned; incomplete server work blocks further inference until accounted for. Failed/interrupted attempts consume their reservations. Restart does not reset counters or silently resample a failed stage.

| Actual experiment | Retained result |
| --- | --- |
| O1: authored operation | 2 cases / 4 calls completed; operational-only pass. One unchanged-content REPLACE was also judged SUPPORTED by verification; host rejected it. |
| Q2: real input | 6,085 input tokens + 512 output fit 8,192. Annotation timed out around 180 seconds with 0 response bytes; verification never ran. |
| C2: authored cloud connectivity | HTTP 401 Unauthorized. Authentication failure; no speed or semantic result. |

### Current accounting

Latest saved read-only audit: 14 qualification reservations, 0 study; caps 16 qualification / 88 study / 104 total. C2 row 14's rejection/completion accounting remains unresolved. Historical O1 caps in its original receipt are superseded by later approved totals, not rewritten.

> Model agreement can be wrong. Access to a local API or configured cloud model does not prove a qualified project endpoint. New ISU/Nova access may address compute limitations, but only measured target qualification will establish that.

Evidence: [src/saferev/research_native.py](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/src/saferev/research_native.py), [src/saferev/model_runtime/budget.py](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/src/saferev/model_runtime/budget.py), [outputs/week_one_operational_o1/summary.json](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/outputs/week_one_operational_o1/summary.json), [outputs/week_one_context_q2/summary.json](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/outputs/week_one_context_q2/summary.json), [outputs/ollama_cloud_c2_connectivity_v1/result.json](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/outputs/ollama_cloud_c2_connectivity_v1/result.json), [tests/test_model_budget.py](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/tests/test_model_budget.py)

## Page 13: Guarded execution, history and recovery

F21-F22 | State authority stays outside model output

### F21 | Persistent jobs and atomic research state

ResearchStore keeps jobs, original raw chunks, stage artifacts, attempts and terminal outcomes. The worker validates context/configuration and a complete expected catalog before a transition. External LOCAL_RESEARCH permits constrain execution to an isolated research catalog. State, before/after history and terminal outcome commit together; stale jobs cannot overwrite newer state.

### F22 | Restartable worker and inspection UI

Bounded foreground work can queue, run, stop after a job, refresh and inspect history. A validated saved stage is reused on restart. An interrupted raw prefix remains a failed/interrupted attempt and cannot be sampled again automatically. UI pages expose source evidence, stages, reasons and failures; no permanent service was installed.

| Software scenario tested | Protected behavior |
| --- | --- |
| Duplicate job / completed-job delivery | No duplicate application or repeated inference |
| Stale catalog / altered configuration | Reject before overwriting or dispatching |
| One invalid operation / negative verification | Atomic rejection; prior catalog retained |
| Crash after valid annotation | Reuse saved stage; do not repeat the call |
| Partial response / malformed output | Retain original bytes and terminal failure |

### What the real-view walkthrough proved

A saved real selected-view packet passed through deterministic simulated annotation/verification and ended DEFERRED with identical before/after catalogs. A separate-process resume returned the same result without repeating stages. Its UI labels the stages as simulated. The current domain-specific gateway is deterministic-only and application-disabled.

> This is evidence of software plumbing, custody and recovery. It is not successful real LLM annotation/verification or applied real-source revision. Integration of a qualified live model into this domain route remains work.

Evidence: [src/saferev/research_store.py](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/src/saferev/research_store.py), [src/saferev/research_worker.py](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/src/saferev/research_worker.py), [src/saferev/source_views/workflow.py](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/src/saferev/source_views/workflow.py), [src/saferev/ui/domain_history.py](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/src/saferev/ui/domain_history.py), [tests/test_research_pipeline.py](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/tests/test_research_pipeline.py), [tests/test_domain_workflow.py](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/tests/test_domain_workflow.py)

## Page 14: Evaluation machinery and outcome scorecards

F23-F25 | Measure required changes as well as preservation

### F23 | Silver references, pilot and frozen definitions

The project retains early LLM annotation passes, disagreements, audit tools, source-only development packets and separate semantic review. A five-target NWS headline pilot and Step 1 contracts/protocol definitions were completed. They are narrow exposed development evidence. They are neither independent accuracy estimates nor the final reserved reference set.

### F24 | Five runnable development comparison methods

Preserve-all makes no mutations. Metadata-only compares a bounded field subset and defers semantic mapping. Direct prompting and structured proposals use guarded research replay. Replace-all is an isolated aggressive offline comparison. Their existence does not mean a final pinned study was run; current method/input/runtime/reference gates remain open.

### F25 | New offline scoped outcome scorecard

The scorer uses supplied authored prior/expected/intended/recorded catalogs with stable IDs. It accounts for geography, affected scope, validity and activity; keeps rejected intent distinct from recorded state; retains failed/unrun cases; and reports undefined ratios rather than inventing perfect scores. CLI plus Streamlit tables and JSON/Markdown downloads are usable without a server/model.

| Supplied WZDx profile | Required changes | Unaffected preserved | Decision + state |
| --- | --- | --- | --- |
| Expected outcomes | 1/1 | 5/5 | 3/3 |
| Preserve everything | 0/1 | 5/5 | 1/3 |
| Change unaffected claim | 1/1 | 4/5 | 2/3 |
| Rejected / failed / pending | 0/1 measured | 1/1; 4 unmeasured | 0/3 |

> All rows are authored supplied demonstrations. Preserving everything can look safe while missing the required change. The scorecard exposes that tradeoff; it does not supply actual model performance or fill missing study cases. Final study dispatch remains zero.

Evidence: [src/saferev/decision_replay.py](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/src/saferev/decision_replay.py), [src/saferev/pilot_protocol.py](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/src/saferev/pilot_protocol.py), [src/saferev/revision/scorecard.py](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/src/saferev/revision/scorecard.py), [src/saferev/revision/scorecard_demo.py](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/src/saferev/revision/scorecard_demo.py), [outputs/scoped_outcome_scorecard_v1/README.md](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/outputs/scoped_outcome_scorecard_v1/README.md), [tests/test_scoped_scorecard.py](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/tests/test_scoped_scorecard.py)

## Page 15: ISU Linux and Nova: access versus readiness

F26 | Setup tooling delivered; target workload has not run

### New user-provided status | October 24

Access to ISU Linux servers and the Nova GPU resource is now available. The user states these have not yet been used and will be used to finish the project. This supersedes a generic 'no compute access' description. It does not establish a GPU model/VRAM allocation, scheduler job, permitted run window or inference speed.

### F26 | Isolated ISU runtime bundle

A code-only standalone Python 3.9-compatible bundle provides guarded init, selftest, doctor, runtime install, temporary serve and health commands. It separates runtime, model volume, identity, cache, configuration and outputs; pins the runtime archive's size/hash; bounds extraction and server duration; and refuses an unsandboxed fallback. Runbook and exact transfer/checksum instructions are included.

| Already verified locally | Still to verify on target |
| --- | --- |
| Final ZIP extraction, file hashes and exported selftests on Mac | Actual Linux namespace/bwrap and resource behavior |
| Python 3.9 grammar and stdlib-only code boundary | Actual target Python/runtime installation and dependencies |
| Mocked safe download/extraction and owned lifecycle | Temporary server, localhost tunnel, health and cleanup |
| Code-only archive, no data/models/keys | Approved model staging, GPU route and bounded qualification |

### How Nova changes the next step

First establish the actual Nova allocation, scheduler/environment, permitted storage, GPU visibility and model route. Then decide whether to adapt the existing bundle or use an approved cluster-native runtime. The current bwrap/foreground ISU design must not be assumed to match Nova's GPU/scheduler requirements.

> No target login, GPU job, model download or inference is performed for this report. The previous Mac model failures remain retained. Access is promising infrastructure; real two-stage operation, semantic quality and study completion still require evidence.

Evidence: [src/saferev/model_runtime/isu_bundle/__init__.py](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/src/saferev/model_runtime/isu_bundle/__init__.py), [src/saferev/model_runtime/isu_bundle/server.py](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/src/saferev/model_runtime/isu_bundle/server.py), [docs/maintenance/ISU_ISOLATED_INFERENCE_README.md](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/docs/maintenance/ISU_ISOLATED_INFERENCE_README.md), [outputs/isu_inference_bundle_v1/README.md](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/outputs/isu_inference_bundle_v1/README.md), [tests/test_isu_bundle.py](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/tests/test_isu_bundle.py)

## Page 16: Resolved bugs: identity, graphs and transactions

B01-B07 | Concrete fixes, not a claim that all defects are gone

| ID / problem | Fix and practical protection | Evidence |
| --- | --- | --- |
| B01 | Cross-source reference lookup | Include source in message/CAP identity. Prevents a reference from resolving to a similarly named message from another family. | chains.py; test_chains.py |
| B02 | Raw path changed fingerprint | Use content-bound identity rather than transient capture path. Same message at a different file path is not a new semantic version. | storage.py; test_chains.py |
| B03 | Header-only Cancel rejected | Normalize permitted CAP cancellation separately while rejecting malformed bodyless Alert/Update. No reopening/all-clear is invented. | cap.py; test_cap.py |
| B04 | Graph component counting | Correct the summary to count qualifying components; add a three-message fixture. Prevents overstating real multi-message chain coverage. | source_manifest.py; test_source_manifest.py |
| B05 | Stale UI/export and shared inputs | Defensive copies plus selection/content invalidation. Prevents old analysis/exports from appearing attached to new source content. | UI + annotations; AppTest regressions |
| B06 | Registry race (P1) | Pin before screening; compare-and-swap access/commit heads and lock-bound receipts. Concurrent unscreened writes cannot silently become the accepted registry. | membership.py; group_registry.py; interleaving tests |
| B07 | NWS pending-reason classification | Use removable pending-context prefixes; keep context gaps separate from hard failures. A later valid context proof can clear the right issue without erasing identity/schema failures. | nws_attachment.py; test_nws_attachment.py |

### What 'resolved' means here

Each item has a documented correction and regression evidence. Registry interleavings and HTTP defects were reproduced with synthetic temporary inputs; the report does not assert that existing research data was contaminated. Original failures, source preimages and frozen evidence were retained.

> B01-B05 originate in the early research work; B06-B07 were later formal-review/intake corrections. Their dates and historical verification counts remain in the single worklog, rather than being reclassified as fresh report-time tests.

Evidence: [docs/project/DECISIONS.md](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/docs/project/DECISIONS.md), [outputs/registry_race_fix_v1/verification.json](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/outputs/registry_race_fix_v1/verification.json), [docs/PROJECT_WORKLOG.md](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/docs/PROJECT_WORKLOG.md), [tests/test_membership.py](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/tests/test_membership.py), [tests/test_nws_attachment.py](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/tests/test_nws_attachment.py)

## Page 17: Resolved bugs: transport, scope and accounting

B08-B14 | Guard failures remain visible after remediation

| ID / problem | Fix and practical protection | Evidence |
| --- | --- | --- |
| B08 | Decode before byte limit (P1) | Output-bounded decoder enforces limits during decompression. A tiny compressed response cannot allocate its entire expanded body before the retained-byte check. | bounded_http.py; decoder regressions |
| B09 | Incomplete gzip accepted (P2) | Check encoding EOF, checksum/trailer, trailing data and supported encoding. Truncated compressed content cannot become a usable capture. | test_bounded_http.py; capture-guard tests |
| B10 | Decode failure refunded budget | Map buffered decoding failures to a read failure and retain the pending charge. Prevents failed output from freeing capacity for extra requests. | capture_guard.py; bounded_decode_fix_v1 |
| B11 | Scope drift / oversized packet | Block geometry/scope mismatch; reject over-cap packets without silent truncation. New context/protocol pins are required for revised preparation. | source_views/packet.py; test_domain_packet.py |
| B12 | Permission denial became FAILED | Classify custody PermissionError as REJECTED before broad OSError handling. Distinguishes a guard refusal from an operational failure. | source_views/workflow.py; domain tests |
| B13 | Scorecard hid missed/failing cases | Separate required-change, unaffected, intended/recorded and measured/unmeasured counts; invalidate stale UI exports. Preserve-all can no longer look complete from preservation alone. | revision/scorecard.py; scorer/UI tests |
| B14 | Transfer command / stale test count | Pass ZIP SHA explicitly instead of interactive heredoc input; check exact extraction. Read cumulative phase counts from a copied ledger rather than a hardcoded old total. | ISU runbook; transfer/context tests |

### Preservation and limits

New v2 transport code routes current feeds/model HTTP safely while frozen v1 bytes remain historical. Output bounds do not guarantee total process memory. B14 fixed a test assumption after a legitimate new reservation; it did not edit the inference ledger or restore spent capacity.

> O1's wrong proposal, Q2's timeout and C2's 401 are retained negative outcomes, not bugs declared solved by these code fixes. Current open blockers are listed separately on the next page.

Evidence: [outputs/bounded_decode_fix_v1/README.md](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/outputs/bounded_decode_fix_v1/README.md), [tests/test_bounded_http.py](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/tests/test_bounded_http.py), [tests/test_capture_guard.py](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/tests/test_capture_guard.py), [docs/PROJECT_WORKLOG.md](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/docs/PROJECT_WORKLOG.md), [outputs/isu_inference_bundle_v1/README.md](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/outputs/isu_inference_bundle_v1/README.md), [outputs/scoped_outcome_scorecard_v1/README.md](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/outputs/scoped_outcome_scorecard_v1/README.md)

## Page 18: Main bottlenecks still open

R01-R08 | What blocks a stronger completion claim

| ID / priority | Current bottleneck | Evidence needed to close it |
| --- | --- | --- |
| R01 | Critical | ISU/Nova access exists; usable project runtime is unqualified. | Allocation/environment/model digest, target selftests, bounded endpoint and measured two-stage workload. |
| R02 | Critical | Actual real annotation + separate verification is incomplete; domain route remains deterministic-only. | Qualified live bridge, eligible real input, retained raw stages and valid guarded terminal disposition. |
| R03 | High | C2 HTTP401 row has unresolved backend completion/rejection accounting. | Supported immutable rejection/completion evidence and additive handling before new inference; no counter reset. |
| R04 | High | Final study/method/input/runtime/reference freeze and results absent; study calls = 0. | Approved in-cap case selection, isolated LLM reference stages, five methods and every scheduled outcome retained. |
| R05 | High | Original four-source coverage and context/sequence/reference gates remain open. | Auditable eligible pairs/groups/sequences per source; preserve quarantine and missing-context reasons. |
| R06 | High | Semantic reliability unestablished; same-model verification agreed with an incorrect authored REPLACE. | Study failures/disagreements and scoped accuracy limits; model agreement alone cannot close this. |
| R07 | High | Fresh install, target Linux/GPU and final real end-to-end recovery unverified. | Clean target reproduction with dependencies, interruption, stale-state and no-duplicate-apply evidence. |
| R08 | Planning | Historical active time unknown; source availability and compute setup constrain schedule. | Prospective active-time/attempt accounting and conditional reforecast; no inferred deadline extension. |

### Budget nuance

Current study cap is 88 calls. Fifteen cases at a maximum six calls need 90 and do not fit; twelve authored plus one eligible real pair would need at most 78 and can fit arithmetically. This is a planning option, not a frozen selection or dispatch approval. Qualification headroom may still need a concrete amendment.

> Original targets remain per source: 50 eligible real pairs, 10 development groups, 10 reserved groups and 3 sequences of at least 3 real versions. Fixtures cannot fill them. New GPU access may ease runtime limits; it does not solve missing source history or reference independence.

Evidence: [docs/project/WEEK_ONE_READINESS_2026-10-24.md](file:///Users/aravindadari/Documents/Codex/2026-09-20/i-a/docs/project/WEEK_ONE_READINESS_2026-10-24.md), [docs/project/WEEK_ONE_PRD_2026-10-18.md](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/docs/project/WEEK_ONE_PRD_2026-10-18.md), [docs/project/STATE.md](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/docs/project/STATE.md), [outputs/week_one_operational_o1/summary.json](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/outputs/week_one_operational_o1/summary.json), [docs/PROJECT_REQUIREMENTS.md](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/docs/PROJECT_REQUIREMENTS.md)

## Page 19: Trackable acceptance and milestone ledger

Snapshot only | Canonical live tracker stays in docs/PROJECT_WORKLOG.md

| Gate / features | Evidence-supported status | Remaining acceptance / next owner |
| --- | --- | --- |
| Demo 1 / F01-F05 | Controlled demo established | Historical baseline only |
| W1 / F10-F14 | Met: authored protocol scope | Broader real chains/context remain open |
| W2 / F15-F18 | Met: bounded four-field mapping | Unknown semantic support stays explicit |
| W3 / F17 | Met: saved real view/pair boundary | Recheck custody before fresh delivery |
| W4 / F19-F20 | PARTIAL: authored operation only | R01-R03: compute setup + qualification |
| W5 / F21-F22 | PARTIAL: inspection/simulated history | R02: actual real stages + disposition |
| W6 / F23-F25 | OPEN: methods exist, study = 0 | R04/R06: frozen study + references |
| W7 / F26 + recovery | PARTIAL: deterministic/source proof | R07: fresh target + real reproduction |
| Original closure | OPEN: quotas/references unchanged | R05: four-source coverage + closure review |

### Milestones already in the record

Before Oct 2: Demo 1. Oct 2-7: reference inspector, cancellation support, silver pilots, controlled replay and source-only packet. Oct 9-12: proposal contract, separate pilot review, scoped contract and frozen evaluation definitions; Step 1 closed. Oct 13-16: capture/intake/registry, formal defects and fixes, real structural pairs and integrated pipeline. Oct 17-24: chain UI, real selected views, WZDx comparison, operational/failure runs, readable report, ISU bundle and scoped scorecard.

### Verification and reproducibility

Latest saved full suite: 1,264 passed / 1 Linux-only skipped / 21 subtests, 40.25 seconds; Ruff and strict Mypy (112 files) passed. Existing clean-source evidence reproduced 16 authored family/profile combinations and four WZDx scorecards using installed Mac dependencies. Fresh wheel installation and target Linux/Nova remain unverified. Report-time checks validate this PDF and its citations, not model quality.

> The accepted week-one deadline remains October 25, 2026 at 00:30:32 America/Chicago. Missing gates require a partial outcome at that deadline. The following future planning windows do not silently extend the contract or turn partial delivery into full release.

Evidence: [docs/PROJECT_WORKLOG.md](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/docs/PROJECT_WORKLOG.md), [docs/project/WEEK_ONE_READINESS_2026-10-24.md](file:///Users/aravindadari/Documents/Codex/2026-09-20/i-a/docs/project/WEEK_ONE_READINESS_2026-10-24.md), [outputs/scoped_outcome_scorecard_v1/README.md](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/outputs/scoped_outcome_scorecard_v1/README.md), [docs/project/WEEK_ONE_PRD_2026-10-18.md](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/docs/project/WEEK_ONE_PRD_2026-10-18.md)

## Page 20: Proposed biweekly next actions

Final 5% of this PDF | Conditional plan, not scheduled jobs or promised dates

| Window / ID | Work and proposed owner | Exit evidence |
| --- | --- | --- |
| Oct 25-Nov 7 A01: qualify compute | User: establish ISU/Nova allocation, scheduler/GPU environment, storage and allowed runtime. Project: test the chosen route, resolve R03 and pin a new finite qualification protocol. Do not restart terminal Q2/C2. | Target setup/doctor/selftest, model digest + GPU/runtime metadata, measured actual real annotation and separate verification; retained raw outputs and complete accounting. |
| Nov 8-Nov 21 A02: integrate and freeze | Project: connect the qualified endpoint to the bounded real domain route; validate guard/history/recovery. Freeze deterministic case selection, five methods, runtime and separate LLM reference annotation/verification within approved caps. | Real two-stage result and guarded disposition; source/custody/permit pins; every selected case and reference eligibility recorded. Approval before new bounded dispatch. |
| Nov 22-Dec 5 A03: study and coverage | Project: run the approved fixed study once; retain failures/disagreements and explicit denominators. In parallel as evidence permits, pursue only separately approved finite collection campaigns and source-context gaps for original quotas. | Five-method results + resource accounting; quota ledger tied to current source/group/sequence proofs. Study result may be negative; unmet coverage remains open. |
| Dec 6-Dec 19 A04: reproduce and close | Project + user: clean target installation, real end-to-end interruption/restart and no duplicate application; final inspectable demo, bounded conclusions, reproducible handoff and closure audit. | Target reproduction and verified GitHub checkpoint; W1-W7 + original gates reviewed separately. Full closure only if all required evidence exists. |

### Critical dependency

Access -> permitted target/model route -> complete call accounting -> qualified real two-stage operation -> frozen study -> actual results -> reproduction/closure. If a gate fails, retain the result and reforecast the following windows; do not spend stopped slots again or weaken acceptance.

> Dates are proposed two-week checkpoints starting October 25, 2026, not an approved deadline extension. The October 25 week-one outcome is still reported complete/partial against its original contract. Original four-source quotas may take longer than these windows. Server access alone does not guarantee speed, data coverage or completion.

Evidence: [docs/project/WEEK_ONE_PRD_2026-10-18.md](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/docs/project/WEEK_ONE_PRD_2026-10-18.md), [docs/project/WEEK_ONE_READINESS_2026-10-24.md](file:///Users/aravindadari/Documents/Codex/2026-09-20/i-a/docs/project/WEEK_ONE_READINESS_2026-10-24.md), [docs/PROJECT_REQUIREMENTS.md](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/docs/PROJECT_REQUIREMENTS.md), [docs/maintenance/ISU_ISOLATED_INFERENCE_README.md](https://github.com/Aravind3512/Creative-component/blob/b4b114d836e2b5a2be609c801fcd4b355e7dc5f2/docs/maintenance/ISU_ISOLATED_INFERENCE_README.md)
