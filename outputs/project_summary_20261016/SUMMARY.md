# Project summary — October 16, 2026

**Can Language Models Understand What an Update Actually Changes?**

The internal package remains **SafeRev / `saferev`**. We have built a substantial local prototype and research-evidence pipeline. Step 1 is complete; Step 2 benchmark coverage, independent reference production and benchmark closure remain unfinished. Steps 3–4 implementation is now proceeding alongside collection. The software has working authored demonstrations; a successful real-source, model-backed guarded update and a completed research evaluation have not been established.

This is a dated descriptive report, not a new live tracker. `docs/PROJECT_WORKLOG.md` remains the single tracker and `docs/project/STATE.md` the canonical handoff. This report includes newer working files that those records have not yet incorporated. No application code, source evidence, protocol or model result was changed to prepare this summary.

## Evidence and inventory scope

The current checkout is `main` at `b8d967588a24315092cc685a40201286a0d8f2e0` (integrated workflow plus v7 sealed intake). `outputs/integrated_delivery_v1/github_checkpoint.json` records that this commit was pushed and its remote SHA verified; no new remote check or push was performed for this summary. The saved STATE still says the implementation is not checkpointed; that statement is superseded by the commit and receipt. Compact-interface and collection-campaign files remain working changes.

The companion files provide different levels of detail:

- `FILE_INVENTORY.tsv`: 2,396 project file/symlink entries, with repository path, type and byte size at scan time. Includes 756 data entries and 1,458 output entries; no reserved/raw source contents were opened for the inventory.
- `SOURCE_AND_TEST_INDEX.json`: every current package module's docstring, public top-level symbols and line count; every test/support file and its test function names.
- `INVENTORY_METADATA.json`: scan time, branch/HEAD, counts and explicit exclusions.
- `git_status.txt`: the observed working changes, separate from committed delivery.

The inventory excludes `.git`, `.venv`, dependency/cache directories and recognized secret filenames, and does not follow directory symlinks. It is a filesystem snapshot, not an atomic archival manifest or a claim that every evidence file was semantically reviewed. Summary files created after the scan are not all included in that inventory.

Codebase Memory's available graph is dated October 15, 05:20:55 UTC: 860 nodes, 3,655 edges, 62 File nodes and 54 Python language entries. It covers useful legacy structure but omits newer research modules. Coverage checks identified `research_native.py` and `research_worker.py` as not tracked; current source reads and an AST inventory supplied the missing structure. No graph-based completeness or absence-of-bugs claim is made.

AgentsView hybrid search failed because semantic indexing is not configured. Lexical substring searches used SafeRev/saferev, compact native and compression, with active, one-shot and automated sessions included. Results were followed by transcript reads. Search rankings alone were not treated as evidence. This is a bounded history review, not an exhaustive read of every archived message.

## What the system does

The central research question is whether an update should change a particular fact while preserving other facts and their history. Source-message lifecycle (Update/Cancel), claim-level replacement/preservation, and historical retention are separate decisions. An alert cancellation does not establish a physical all-clear. An exact quotation establishes source presence, not semantic entailment.

The system handles four public-source families: NWS weather CAP, FEMA/IPAWS emergency CAP context, GTFS-Realtime transit service alerts, and WZDx road-event feeds. Implementation is Python with Pydantic contracts, HTTPX, SQLite, Streamlit, GTFS-Realtime bindings and local Ollama. The package requires Python 3.11+; the retained development environment is Python 3.14.3. Ruff targets 3.11 and project Mypy checking is strict, with documented third-party import exceptions.

### 1. Original application and controlled executor

The Streamlit application supports manual bounded source fetches, source/message selection, normalized fields, optional local single-alert analysis, connections and saved history. Raw payloads are retained under immutable content naming. Failed refreshes preserve the previous successful batch. Source fingerprints bind normalized content rather than transient raw paths. Changing the selected source content invalidates old analyses and downloads. Successful model analysis is persisted before it becomes visible as a successful UI result.

CAP ingestion preserves explicit references and allows valid header-only Cancel messages while rejecting ordinary bodyless Alert/Update messages. Bodyless cancellation cannot be sent through the text-analysis path. Transit parsing preserves informed entities and independent active periods and rejects unsupported differential-feed semantics.

The original executor supports ADD, REPLACE, RETRACT and CONFIRM, with APPLY/NOOP/DEFER decisions. It revalidates potentially unchecked Pydantic copies, validates evidence and operation shape, works on copied state, and applies the whole proposal or fails. It remains a legacy unscoped/controlled boundary. Scoped research claims are not projected through it.

### 2. Revision research workspace

The research UI exposes explicit-reference inspection, gaps/ambiguity/cycles/chronology diagnostics, provenance-bound annotation draft export, controlled replay and preserve-all scorecards. Six authored cases support deterministic demonstration. The explicit-value fixture adapter checks a complete expected prior claim and paired source evidence before a replacement. It is not general real-source claim extraction.

### 3. Retained CAP research and source-only pilot

Offline tools audit saved CAP, recover predecessor candidates from saved envelopes, build conservative source groups and an exploratory group split, validate original silver annotation runs, and replay saved decisions. Original runs, failed attempts and disagreements are retained.

The source-only development packet contains five NWS targets without loading saved annotation answers. Its dry-run checker verifies exact target coverage, canonical packet binding, explicit values and indexed source quotations. The frozen pilot verifies code/input/environment prerequisites and renders a task; preflight does not invoke a model.

Step 1's file-delivered proposer attempt passed five structural checks. Its actual isolation remained unverified. Separate model review supported narrow local changes but remains correlated silver evidence, not human gold or an independent accuracy estimate. Geographic applicability, lifecycle and claim changes are not inferred merely from matching text.

### 4. Scoped contracts and frozen study definitions

The scoped claim model adds source identity, raw hashes, geography identifiers, affected sub-entities, validity intervals, indexed citations, lifecycle assessments, complete expected prior snapshots and read-only diagnostics. Unknown scope/time, missing ancestry and ambiguous/conflicting catalog targets remain explicit.

Four-source relationship policies distinguish each provider's identities, clocks, references, static context, duplicates and removals. The evaluation protocol defines pair/group/sequence units, whole-component reservation, leakage/exposure gates, two isolated source-only silver reference passes, five comparison methods, denominators, retry/failure accounting and closure conditions. These definitions are retained; the final methods/input/runtime freeze and completed experiment are pending.

### 5. Capture, source policy, registry and intake

Finite capture workers retain raw attempts, source bytes, hashes and receipts under request/time/byte limits. Current four-root collection uses capture guard v2 and bounded decoding. Static context and advertised NWS CAP bodies have separate explicit contracts. Cards bind exact endpoints, windows, code and aggregate limits; expired or consumed cards are not renewed implicitly.

Offline source decoders preserve CAP fields/carriers, GTFS selectors/periods/static context, WZDx 4.0 features and event-clock issues, formal CAP XSD/WZDx schema checks and conditional IPAWS context requirements. Receipt binding, source-policy acceptance, registry admission and semantic delivery are separate gates.

The append-only registry tracks versions, conservative mechanical links, connected components, exposure and deterministic assignments. The complete metadata index is checked before screening fresh records. Cohort intake rejects prohibited merges and protects reserved/shared aggregates. NWS body attachment is additive and never silently replaces an index stub. Import auditors verify persisted proof, index and ledger facts without repairing them.

Registry snapshots preserve exact oversized `events.jsonl` bytes as content-addressed gzip archives and sidecars because the active ledger exceeds GitHub's 100 MiB file limit. Fresh checkouts must restore the original runtime path before registry use. The active file stays local; published snapshots preserve its bytes.

Sealed membership v2 separates a terminal capture batch from the wider authorization horizon. It binds approved configuration, canonical worker configuration, guard terminal result/failure, retained files and attempts under lock, with a final recheck before commit. Historical membership v1 retains its closed-window behavior.

### 6. Authored transformation prerequisites

A series of bounded synthetic components implements source packet freezing, preserve-all INACTION, exact metadata comparison, typed scalar JSON addresses, container-shape evidence and explicit geography identifier comparison. These preserve unknown/missing/unmapped cases and do not infer natural-language equivalence or award real-source coverage. Scalar selection limits, source bindings and output expansion bounds are explicit.

### 7. Persistent integrated research workflow

The integrated path is retained source documents → scoped extraction → proposal → separate review → validation gate → isolated catalog → visible transition history. SQLite persists catalogs, jobs, external permits, raw response chunks, attempts, validated stage artifacts and atomic before/after transitions. Model judgments cannot grant execution permission.

The foreground worker has bounded jobs/wall time, one model request at a time, launch/stop/refresh controls and crash/interruption handling. A failed attempt cannot be silently resampled. Commits require the expected catalog state and reject stale/duplicate application. The Streamlit Pipeline tab shows queue, attempts, outcome and history.

All five methods have development implementations: preserve-all records INACTION; metadata-only reports exact-field differences and defers; direct prompting and structured guarded replay use their defined paths; replace-all is an isolated offline comparator. The four-family authored walkthrough runs 20 method/case combinations, including eight guarded applied updates. This establishes executable development behavior, not benchmark coverage or semantic accuracy.

Registered development admission checks index completeness, readiness, component assignment, exposure, hashes and exact WZDx feature binding before delivery. The selected real pair was denied before source opening because its envelope was shared with protected records. There were zero model calls for that denied delivery. Real safe-view construction, ancestry mapping and target correspondence remain dependencies; v1 admission is inspection-only.

### 8. Newer uncommitted compact-interface work

`research_native.py` reduces model output to named candidate/target operations and a compact review; the host binds the full scoped provenance. The literal-field extractor supports authored fixtures only and explicitly returns incomplete for real sources. It does not claim a general extraction solution. Decision validation rejects APPLY without operations and PRESERVE without named preservation targets. Lossless source-identity-table input transforms reduce repeated identities and can be expanded explicitly.

`frozen_reproduction.py` prepares an isolated workspace from exact original pinned pilot inputs. Five additional XML files in the runtime raw folder had invalidated whole-folder historical reproduction; the new path retains those captures while reproducing the historical pilot on its original 113 XML inputs. It does not weaken the original freeze or make the new files evaluation-eligible.

`campaign_choice.py` is draft campaign validation/one-choice reservation code. v8 is explicitly superseded, disabled and unapproved because its draft omitted a dependency map and had a narrow window. v9 has proposed finite root captures and mutually exclusive body slots. Its presence is not approval or execution; no completeness or verification claim is made for that draft.

## Actual data and research status

| Item | Last established evidence | Meaning/limit |
|---|---|---|
| Step 1 | Eight gates closed October 12 | Definitions and bounded experiment completed, not overall research closure |
| Steps 2.1–2.4 | Historical audit/capture/policy/reservation gates verified | Real benchmark coverage remains separate |
| Step 2.5 | In progress | Coverage/context shortfalls remain |
| Steps 2.6–2.7 | Pending | Reference production and benchmark freeze/closure unfinished |
| Steps 3–4 | Integrated implementation underway | Final model/runtime selection and research evaluation unfinished |
| Current complete index | 27,397 records; SHA-256 afab41148f6d57f003d4d96feba1ebacad00962a0052911f76cb207fdd4b4bef | v7 sealed intake evidence |
| v7 intake | 2,013 incoming versions, 12,951 links, 10 assignment keys | Separately checked 37 original proof files and zero prohibited merge components |
| Current components | 3,339 quarantined / 277 development / 24 reserved | Component counts are not eligible pairs |
| Source-ready records | WZDx 6,459; other families zero | Readiness does not imply pair eligibility or accuracy |
| Last bound coverage | 4 eligible pairs / 2 development groups / 2 reserved groups / 0 qualifying sequences | Belongs to the prior 25,384-record, five-observation index; do not apply automatically to v7 |
| Quarantine | 67 local pairs in 24 components | All plausible mirrors; five also identity/clock flags |
| Context shortfalls | Retained counts: NWS 580 body stubs, IPAWS 100 context gaps, GTFS 126 static-version gaps | Historical cohort diagnostics, not new totals for v7 |
| Per-source targets | 50 pairs / 10 development groups / 10 reserved groups / 3 sequences of ≥3 versions | Unchanged and unmet |

v7's approved four-root capture completed October 16 at 22:02:41–22:02:42 UTC: four GETs, four HTTP 200s, 577,831 transport bytes and 5,933,190 decoded bytes. Separate byte audit passed. Capture/intake/audit are consumed and must not be replayed. Unused older windows do not imply permission for replacement captures.

## Bugs, fixes, failed approaches and remaining limits

| Issue | What changed or happened | Current status / evidence |
|---|---|---|
| Cross-family CAP reference resolution | Source family added to local identity lookup | Fixed in original research implementation; October 2 worklog |
| Fingerprint instability from raw paths | Bind content rather than transient raw filename | Fixed; storage/research tests |
| Mutable annotation input and stale UI results | Defensive copying and source-change invalidation | Fixed; annotation/UI regressions |
| Valid header-only Cancel rejected | Accept Cancel identity/references without inventing body/all-clear | Fixed October 3; historical audit improved from 103/113 to 113/113 |
| Registry screening race (P1) | Pin head before screening; compare-and-swap audit/ingest under registry lock; return commit counters under lock | Fixed current path; three interleaving regressions; `registry_race_fix_v1` |
| Compression expands before budget check (P1) | Output-capped zlib decoder, current API routing and v2 capture guard | Fixed current paths; frozen historical APIs retain old behavior |
| Incomplete gzip accepted (P2) | Enforce trailers/checksum/end-of-stream; reject extra/chained/unsupported encodings | Fixed current paths; `bounded_decode_fix_v1` |
| Buffered failed decode could return budget | Preserve pending reservation when output is unobservable | Corrected with regression; no whole-process memory bound claim |
| Old link facts duplicated on later intake | Preserve full screening, append only genuinely new links | Fixed; `membership_delta_links_v1` |
| NWS pending reason could never clear | Use the established typed pending classification | Fixed; hard identity/source failures remain protected |
| NWS policy context treated as permanent hard failure | Split typed context gaps from hard failures | Fixed; no automatic source readiness |
| Post-audit assumed first-cohort count | Correct prior-plus-incoming cardinality and index/component checks | Corrected verifier; actual failed checks retained |
| Oversized active registry cannot be pushed | Exact content-addressed snapshots and restore validation | Implemented; runtime restore remains required |
| Unchecked authored packet copy lost extra fields | Validate before dumping; nested/top-level regressions | Corrected draft before real use |
| Synthetic JSON output could expand excessively | Explicit output-expansion bounds | Corrected and tested |
| Inference mocks collided with real model lock | Separate temporary mock locks, retain real overlap rejection | Corrected; initial failures retained |
| Seal preflight saw config whitespace mismatch | Distinguish approved-file bytes and canonical worker configuration | Corrected binding/regression; initial failure retained |
| First two full-schema local pilots timed out | Raw-unobserved attempts retained; separate empty-request preload succeeded in 20.09s | No semantic result; no silent retry |
| Compact result contradicted decision/operations | Gate rejected catalog mutation; explicit decision rules added | First compact case REJECTED; catalog remained CLOSED |
| Compact review runtime | Two newer variants validated proposal, then review ReadTimeout | Both FAILED; catalogs unchanged; model-backed end-to-end success still unverified |
| Frozen pilot sees growing raw corpus | Isolated exact pinned-input replay | New working implementation; original 113 XML reproduction log passes |
| Current compact Ruff verification | Latest `ruff_verified.txt` reports one combine-with error | Latest working state cannot be called wholly green |
| Filesystem crash after registry commit | Head/index checks detect stale publication; no universal crash-atomic filesystem transaction | Explicit remaining recovery limitation |
| Shared protected envelope | Real development admission denied before source delivery | Safe-view construction and target mapping still required |
| Source identity/clock/mirror ambiguity | Conservative quarantine retained | Unresolved; cannot promote by wording or test count |
| Semantic certainty | Silver labels/review and quotations remain fallible | Human gold/independent semantic accuracy not established |

The October 14 independent Astra review found the three demonstrated race/compression defects. Its report is historical, and its 'open' labels must be read alongside the subsequent amendments. No completed independent re-review of every later change is claimed. Passing checks do not prove an absence of other defects.

## Verification: distinguish saved results from this summary

The coherent integrated checkpoint records **875 full pytest passes in 48.31s**, focused pipeline/UI/checkpoint 50 passes, seal/membership 19 passes, UI AppTest 2 passes, whole Ruff no-cache and strict Mypy covering 69 source files, plus frozen-pilot preflight. These are historical recorded results, not checks rerun for this report.

New compact working evidence contains an initial full run with **31 failures / 865 passes**, followed by full logs with 896, 899, 903 and finally **904 passes in 29.03s**. Its saved strict Mypy log passes on 71 files, and isolated frozen reproduction returns zero on 113 XML inputs. The latest saved Ruff verification log has one error, although earlier release Ruff logs pass. The newly present campaign-choice module is outside any claim of a fully verified compact release. No new full tests, lint, type checks, live collection or inference were run merely to summarize the project.

## Documents, reports and retained artifacts

- `AGENTS.md`, `README.md`, `pyproject.toml`, `requirements-cloud.txt` and `.gitignore`: project rules, setup, dependencies and persistence boundaries.
- `docs/PROJECT_REQUIREMENTS.md` and its final `.docx`: maintained specification and final Word export; the older Step 1-only material is historical where the October 16 authority supersedes it.
- `docs/PROJECT_WORKLOG.md`: chronological implementation/evidence/decisions; the sole live tracker.
- `docs/project/STATE.md`, `ARCHITECTURE.md`, `DECISIONS.md`, `SESSION_LOG.md`: recovery, actual components/commands, settled choices and historical transfer context. Some older sections are time-scoped and not current restrictions.
- `docs/INTEGRATED_WORKFLOW.md`: integrated local workflow commands and guide.
- `docs/FOLDER_MAP.md`: grouped navigation; some status wording predates current authority.
- `docs/PROJECT_WORK_PROMPT.md`: preserved completed Step 1 automation prompt. `docs/STEP2_WORK_PROMPT.md`: current integrated continuation prompt; older schedules in historical notes do not govern current work.
- `docs/maintenance/`: cleanup procedure, organization accounting, GitHub sync procedure, historical GitLab guidance and byte-preserved old STATE. Historical GitLab guidance is not authorization to use GitLab.
- `outputs/SafeRev_Biweekly_Project_Progress_Update.docx` and `outputs/SafeRev_W6_Biweekly_Project_Progress_Update.docx`: retained historical reports; submitted Week 6 report remains unchanged.
- `outputs/presentations/Language_Models_Understanding_Updates.pptx`, speaker guide, slide plan and `presentation_authoring_sources.zip`: canonical deck and rebuild companions. Superseded historical links may refer to removed drafts.
- `outputs/agent_annotations/`: raw silver runs, rubric, target manifest, audit and disagreements.
- `outputs/*_v1`, versioned successors and collection/membership runs: schemas, protocols, pins, cards, attempts, failures, verification and preservation evidence. Different versions are not interchangeable copies.
- `data/raw/`, `data/fixtures/`, versioned collection stores, collection registry and research-pipeline data: original captures, authored fixtures, exposure ledger, exact registry archives, configuration and local state. Database/runtime retention differs from Git retention.
- `scripts/restore_research_data.py`: research-data restore helper; `CODE_REVIEW/`: navigation symlinks to working code rather than a portable duplicate source tree.

## Remaining delivery work

1. Finish and verify the compact model interface/runtime behavior with retained failures and exact configuration/code pins. A proposal response alone is not successful guarded execution.
2. Build a source-bound safe development view and real source extraction, ancestry, target, scope/time/value correspondence without exposing protected aggregates.
3. Rebind sixth-observation pair/sequence coverage through a fresh bounded audit. Preserve quarantines and original per-source targets.
4. Complete any justified finite collection campaign only after its exact endpoints/windows/aggregate bounds are approved. Draft v8/v9 files do not constitute approval.
5. Freeze common inputs, methods and runtime; produce two isolated source-only silver references; retain disagreements; run declared comparisons and metrics.
6. Finish report/figures/failure analysis, runnable four-source walkthrough and reproducible handoff. Retire the existing continuation only at verified overall closure.

No deployment, GitLab work, paid hosted inference, model download, credential change, permanent service or submitted Week 6 revision is included in completed work or authorized by this summary.

## History sources actually read

- **Read in detail (bounded passages):** project `i_a`, October 16, session `codex:01a13e74-3db2-74b1-bcbf-6bac4ba9c01f`, ordinals 730–742, especially user acceptance at 737. Supports the change from benchmark-blocked sequential development to integrated delivery, local execution scope and current workflow. [Transcript](http://127.0.0.1:8080/sessions/codex/01a13e74-3db2-74b1-bcbf-6bac4ba9c01f).
- **Read in detail (bounded passages; tool commands skimmed):** same project/session, October 16, ordinals 850–881. Supports the frozen-corpus mismatch, retained compact failures and transition to proposed campaigns. Current code/results were checked separately; assistant progress statements alone do not certify completion.
- **Read in detail (bounded passages):** project `i_a`, October 13, session `codex:01a13476-b036-7a22-ade8-769ca56f2791`, ordinals 19–25. Supports historical Step 1 closure/recovery and the user's folder-organization request at 22. Older Step 2-only scope is superseded by the October 16 direct request. [Transcript](http://127.0.0.1:8080/sessions/codex/01a13476-b036-7a22-ade8-769ca56f2791).

Repository source, tests, worklog and retained evidence are the authority for present implementation. Other search snippets were leads only. The full historical conversations were not read exhaustively.

## Every current package file

These descriptions come from current source docstrings, with symbols independently enumerated by AST in the JSON companion. New working files are included; presence does not imply final verification.

| File | Responsibility |
|---|---|
| [__init__.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/__init__.py) | SafeRev Demo-1 package. |
| [agent_annotation_audit.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/agent_annotation_audit.py) | Validate model-produced CAP annotations without treating them as gold labels. |
| [agent_annotation_v2.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/agent_annotation_v2.py) | Versioned shape for agent-only CAP revision annotations. |
| [agent_annotation_v2_audit.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/agent_annotation_v2_audit.py) | Check v2 lifecycle-only Cancel labels against saved CAP source records. |
| [agent_annotation_v2_update_audit.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/agent_annotation_v2_update_audit.py) | Check targeted v2 Update labels against raw CAP records and fixed targets. |
| [annotations.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/annotations.py) | Draft human annotations bound to immutable normalized source snapshots. |
| [authored_geography.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/authored_geography.py) | Authored geography-identifier observations; no semantic claim operations. |
| [authored_json.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/authored_json.py) | Pinned synthetic JSON locators; presence checks only, no real-source loader. |
| [authored_metadata.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/authored_metadata.py) | Authored identity/relationship-only metadata differences, with no entailment. |
| [authored_preserve_all.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/authored_preserve_all.py) | Authored preserve-all intention only; INACTION is not semantic PRESERVE. |
| [authored_structure.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/authored_structure.py) | Additive synthetic container evidence, bound to the unchanged scalar reader. |
| [benchmark.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/benchmark.py) | Controlled revision fixtures, offline replay, and an honest preserve-all baseline. |
| [bounded_http.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/bounded_http.py) | Output-capped content decoding for current HTTP boundaries; no network on import. |
| [campaign_choice.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/campaign_choice.py) | Validate a finite campaign and durably reserve its one-of-many body slot. |
| [cap.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/cap.py) | Bounded, immutable NWS CAP 1.2 ingestion. |
| [cap_carrier.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/cap_carrier.py) | Receipt-bound CAP carrier inspection; no requests, claims or eligibility decision. |
| [cap_policy.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/cap_policy.py) | Additive offline CAP decoding/strict-reference checkpoint for Step 2.3. |
| [cap_validation.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/cap_validation.py) | Conservative CAP field checks beside the immutable structural decoder. |
| [capture_binding.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/capture_binding.py) | Read-only capture receipt binding, separate from frozen capture and source policy. |
| [capture_guard.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/capture_guard.py) | One bounded four-source cycle with durable pre-decoding transport evidence. |
| [capture_worker.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/capture_worker.py) | Bounded capture-only worker; immutable content and durable attempt receipts. |
| [chains.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/chains.py) | Conservative, bounded linking of source messages by explicit references. |
| [checkpoint_registry.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/checkpoint_registry.py) | Registry boundary that persists exact bytes after each public write operation. |
| [claim_contract.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/claim_contract.py) | Additive scoped-claim v1 contracts and read-only structural diagnostics. |
| [corpus_audit.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/corpus_audit.py) | Read-only audit of saved CAP XML and candidate reference links. |
| [decision_replay.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/decision_replay.py) | Compare preserve-all behavior with saved silver decisions, without scoring accuracy. |
| [development_packet.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/development_packet.py) | Build source-only development inputs; never load annotation decisions or execute edits. |
| [eval_split.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/eval_split.py) | Freeze a conservative, source-manifest-bound CAP candidate split. |
| [fresh_intake.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/fresh_intake.py) | Logged receipt-bound structural metadata, separate from reservation/semantics. |
| [frozen_reproduction.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/frozen_reproduction.py) | Replay original pinned pilot inputs separately from a growing runtime corpus. |
| [group_registry.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/group_registry.py) | Exact frozen v1 assignment and append-only conservative exposure registry. |
| [gtfs_policy.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/gtfs_policy.py) | Source-aware GTFS service-alert snapshots and conservative adjacent candidates. |
| [http.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/http.py) | Small bounded HTTP boundary shared by source adapters. |
| [ipaws_context.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/ipaws_context.py) | Explicit conditional IPAWS field checks; unknown dissemination stays unknown. |
| [mechanical_groups.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/mechanical_groups.py) | Preregistered metadata-only grouping and complete exposed-raw bootstrap. |
| [membership.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/membership.py) | Closed-cohort policy/exposure transaction with pinned inputs and retained receipts. |
| [metadata_index.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/metadata_index.py) | Pinned complete metadata-index screening; no decoding or automatic assignment. |
| [nws_attachment.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/nws_attachment.py) | Read-only NWS body metadata assessment; retained index stubs are never replaced. |
| [nws_body.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/nws_body.py) | Bounded advertised NWS CAP-body plans and capture receipts; no semantic access. |
| [nws_body_binding.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/nws_body_binding.py) | Read-only binding of sealed NWS body receipts; no policy/assignment/semantic delivery. |
| [nws_cohort.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/nws_cohort.py) | Closed NWS cohort conservative import; no readiness promotion or new assignment. |
| [nws_cohort_audit.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/nws_cohort_audit.py) | Read-only verification of a completed conservative NWS import, never recovery. |
| [ollama_client.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/ollama_client.py) | Minimal synchronous client for schema-constrained Ollama revisions. |
| [pilot_protocol.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/pilot_protocol.py) | Preflight frozen pilot inputs and render a source-only task; never run a model. |
| [pipeline_ui.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/pipeline_ui.py) | Inspect and control bounded local research jobs from Streamlit. |
| [policy_inventory.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/policy_inventory.py) | Cross-source local-pair policy gate; no quota, split, label or claim execution. |
| [proposal_adapter.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/proposal_adapter.py) | Explicit-value adapter v1 for controlled fixtures, not real CAP claim extraction. |
| [proposal_dry_run.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/proposal_dry_run.py) | Read-only structural checks for supplied proposals on the five-target pilot. |
| [recovery_audit.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/recovery_audit.py) | Check saved NWS feed envelopes for exact missing CAP predecessors. |
| [registry_snapshot.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/registry_snapshot.py) | Lossless GitHub storage for a large append-only ledger; active path stays local. |
| [research_admission.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/research_admission.py) | Fail-closed registered development delivery; never open protected aggregate bytes. |
| [research_contract.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/research_contract.py) | Development pipeline contracts; model judgments never grant execution authority. |
| [research_demo.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/research_demo.py) | Four clearly authored source fixtures and a source-derived deterministic walkthrough. |
| [research_model.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/research_model.py) | Bounded provider-neutral inference, with durable raw bytes before parsing. |
| [research_native.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/research_native.py) | Compact model-native decisions with explicit host-side scoped provenance binding. |
| [research_store.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/research_store.py) | SQLite job/attempt/state ledger for the isolated local research workflow. |
| [research_ui.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/research_ui.py) | Streamlit views for bounded, offline revision research. |
| [research_worker.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/research_worker.py) | Bounded, restartable foreground research worker; no installed service or feed loop. |
| [schemas.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/schemas.py) | Typed boundary models for SafeRev Demo-1. |
| [scoped_packet.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/scoped_packet.py) | Offline authored input packets; no extraction, inference, delivery or execution. |
| [sealed_membership.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/sealed_membership.py) | Versioned terminal-batch sealing, separate from a capture authorization horizon. |
| [sequence_paths.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/sequence_paths.py) | Frozen protocol §2 path selection, not real-source eligibility verification. |
| [source_acceptance.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/source_acceptance.py) | Recomputed receipt-bound source-policy decisions; membership remains separate. |
| [source_manifest.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/source_manifest.py) | Saved-CAP reference completeness and conservative evaluation review groups. |
| [source_schema.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/source_schema.py) | Pinned offline CAP XSD and WZDx 4.0 JSON Schema checks. |
| [sources.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/sources.py) | Public alert feeds normalized into one inspectable message format. |
| [state.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/state.py) | Deterministic, all-or-nothing claim state transitions. |
| [static_acceptance.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/static_acceptance.py) | Pinned static acquisition and explicit fresh GTFS version acceptance; no network. |
| [static_context.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/static_context.py) | One explicitly approved bounded static-context acquisition; no realtime worker. |
| [storage.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/storage.py) | Small sqlite3 persistence boundary for successful Demo-1 revisions. |
| [transit.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/transit.py) | Decode GTFS-Realtime service alerts, retaining routes, stops and time windows. |
| [wzdx_policy.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/src/saferev/wzdx_policy.py) | Version-specific WZDx 4.0 raw-envelope recovery and event-clock diagnostics. |

## Every test/support file

This lists defined test functions rather than expanded parametrized case totals. Passing status comes only from the saved execution logs described above.

| File | Defined tests | Scope |
|---|---|---|
| [conftest.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/conftest.py) | 0 | Frozen pilot tests explicitly replay their original manifest, never the live corpus. |
| [test_agent_annotation_audit.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_agent_annotation_audit.py) | 4 | Model labels remain auditable without being promoted to ground truth. |
| [test_agent_annotation_v2.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_agent_annotation_v2.py) | 6 | The frozen silver-label shape keeps lifecycle and claim decisions distinct. |
| [test_agent_annotation_v2_audit.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_agent_annotation_v2_audit.py) | 4 | A v2 Cancel label must match the raw CAP relationship it describes. |
| [test_agent_annotation_v2_update_audit.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_agent_annotation_v2_update_audit.py) | 4 | Targeted Update labels need exact linkage, context, and paired source evidence. |
| [test_analysis.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_analysis.py) | 6 | Ensure model output is bound to evidence and durable source snapshots. |
| [test_annotations.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_annotations.py) | 6 | Regression coverage for annotations. |
| [test_app.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_app.py) | 4 | UI integration checks for selection isolation and recoverable failures. |
| [test_authored_geography.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_authored_geography.py) | 9 | Authored machine-selector metadata, not reference claims or semantic proof. |
| [test_authored_json.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_authored_json.py) | 12 | Synthetic presence/provenance boundaries, never semantic evaluation. |
| [test_authored_metadata.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_authored_metadata.py) | 7 | Only authored fixture metadata; no real source, labels, models or replay. |
| [test_authored_preserve_all.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_authored_preserve_all.py) | 6 | Synthetic prior-state intentions; no sources, models, reference labels or replay. |
| [test_authored_structure.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_authored_structure.py) | 8 | Authored container evidence only; no semantic selector mapping. |
| [test_benchmark.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_benchmark.py) | 7 | Offline scoring tests check outcomes, not model or real-world performance. |
| [test_bounded_http.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_bounded_http.py) | 4 | Compression boundary regressions: authored bytes and mock HTTP only. |
| [test_cap.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_cap.py) | 7 | Tests for offline CAP normalization and bounded NWS ingestion. |
| [test_cap_carrier.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_cap_carrier.py) | 14 | Carrier provenance and failure retention through the frozen worker, offline only. |
| [test_cap_policy.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_cap_policy.py) | 21 | Negative and preservation checks for the additive CAP structural checkpoint. |
| [test_cap_validation.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_cap_validation.py) | 12 | CAP field/profile diagnostics retain evidence and avoid conformance claims. |
| [test_capture_binding.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_capture_binding.py) | 9 | Offline receipt binding checks, using the unchanged worker and mock transport. |
| [test_capture_guard.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_capture_guard.py) | 9 | Durable partials and bounds around the unchanged capture worker. |
| [test_capture_worker.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_capture_worker.py) | 19 | Capture-only worker boundary tests use controlled HTTP transports and temp stores. |
| [test_chains.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_chains.py) | 7 | Regression coverage for chains. |
| [test_checkpoint_registry.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_checkpoint_registry.py) | 1 | Every public registry write, including denied access, has an exact snapshot. |
| [test_claim_contract.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_claim_contract.py) | 37 | Authored synthetic contract examples, not real-source extraction or silver labels. |
| [test_corpus_audit.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_corpus_audit.py) | 2 | The saved-corpus audit reports candidates without inventing chain verification. |
| [test_decision_replay.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_decision_replay.py) | 9 | Decision replay must expose gaps and avoid turning lifecycle labels into claim scores. |
| [test_development_packet.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_development_packet.py) | 4 | Source packets must retain provenance and exclude saved model answers. |
| [test_eval_split.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_eval_split.py) | 5 | A source-bound split must keep review groups intact and preserve missing context. |
| [test_fresh_intake.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_fresh_intake.py) | 17 | Receipt-to-metadata integration uses only mock HTTP and temporary stores. |
| [test_group_registry.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_group_registry.py) | 19 | Synthetic metadata exercises v1 bytes/inheritance; no production quota records. |
| [test_gtfs_policy.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_gtfs_policy.py) | 14 | Source-specific snapshot diagnostics and conservative GTFS ordering, offline. |
| [test_ipaws_context.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_ipaws_context.py) | 6 | Conditional IPAWS requirements require explicit context, not inferred channels. |
| [test_mechanical_groups.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_mechanical_groups.py) | 13 | Structural grouping fixtures never contribute to real benchmark coverage. |
| [test_membership.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_membership.py) | 10 | Closed-cohort transaction integration; every store/assignment is synthetic. |
| [test_metadata_index.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_metadata_index.py) | 8 | Pinned index and complete old/fresh screening, using temporary synthetic records. |
| [test_nws_attachment.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_nws_attachment.py) | 9 | Authored captures only: advertisement attachments cannot bypass quarantine. |
| [test_nws_body.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_nws_body.py) | 8 | NWS endpoint expansion is proposed-only until separately authorized. |
| [test_nws_body_binding.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_nws_body_binding.py) | 6 | Typed body provenance: authored temporary captures, no live or semantic review. |
| [test_nws_cohort.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_nws_cohort.py) | 8 | Closed cohort transaction tests use authored captures and isolated ledgers only. |
| [test_nws_cohort_audit.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_nws_cohort_audit.py) | 5 | Post-import verification uses authored captures and temporary ledgers only. |
| [test_pilot_protocol.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_pilot_protocol.py) | 9 | Freeze identity and isolation checks; no fresh model predictions are generated here. |
| [test_pipeline_ui.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_pipeline_ui.py) | 2 | AppTest smoke of the persistent workflow and isolated source walkthrough. |
| [test_policy_inventory.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_policy_inventory.py) | 9 | Integrated schema/provenance/relationship gates do not create quotas or labels. |
| [test_proposal_adapter.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_proposal_adapter.py) | 15 | Controlled execution and rejection cases; none measures real-data model accuracy. |
| [test_proposal_dry_run.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_proposal_dry_run.py) | 8 | Contract tests use authored inputs, not fresh model predictions. |
| [test_recovery_audit.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_recovery_audit.py) | 4 | Saved-envelope recovery audit distinguishes content from a pointer to content. |
| [test_registry_snapshot.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_registry_snapshot.py) | 6 | Lossless checkpoint safety uses temporary authored bytes and no network. |
| [test_research_native.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_research_native.py) | 11 | Compact native outputs are bound explicitly; earlier raw failures are never repaired. |
| [test_research_pipeline.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_research_pipeline.py) | 23 | Stateful end-to-end and adversarial boundaries for the local research pipeline. |
| [test_research_ui.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_research_ui.py) | 5 | Offline Streamlit checks for revision research views. |
| [test_restore_research_data.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_restore_research_data.py) | 5 | Migration-only source-bundle trust-boundary checks. |
| [test_scoped_packet.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_scoped_packet.py) | 19 | Authored fixtures only; no real/reserved material, labels, inference or execution. |
| [test_sealed_membership.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_sealed_membership.py) | 5 | Early admission requires a separately pinned complete terminal-batch seal. |
| [test_sequence_paths.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_sequence_paths.py) | 10 | Source-free graph tests; structural paths cannot manufacture real quota credit. |
| [test_source_acceptance.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_source_acceptance.py) | 8 | Source-to-policy integration; existing decoder tests cover low-level details. |
| [test_source_manifest.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_source_manifest.py) | 4 | Source closure and leakage groups are distinct from semantic chain verification. |
| [test_source_schema.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_source_schema.py) | 8 | Pinned offline source schemas cannot fetch hints or conceal invalid structures. |
| [test_sources.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_sources.py) | 10 | Cross-source normalization and failure boundaries, without live network access. |
| [test_state.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_state.py) | 13 | Tests for deterministic revision, preservation, and the Ollama boundary. |
| [test_static_acceptance.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_static_acceptance.py) | 15 | Pinned static context acceptance with mock acquisitions and temporary feeds. |
| [test_static_context.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_static_context.py) | 10 | Offline tests of the separately approved, finite static context boundary. |
| [test_wzdx_policy.py](/Users/aravindadari/Documents/Codex/2026-09-20/i-a/tests/test_wzdx_policy.py) | 13 | WZDx version, provenance, independent clocks and conservative continuity. |

## Output directory map

Each file is individually listed in FILE_INVENTORY.tsv. The table below identifies evidence groups by their retained README heading when available; groups without README headings remain identified by their actual directory name. This is navigation metadata, not semantic inspection of protected evidence.

| Directory | README title, where available |
|---|---|
| `agent_annotations/` | SafeRev agent annotation pilot |
| `authored_geography_v1/` | Authored machine-geography subset — offline prerequisite |
| `authored_json_v1/` | Authored JSON locator boundary — offline prerequisite |
| `authored_metadata_v1/` | Authored identity/relationship metadata subset — offline prerequisite |
| `authored_preserve_all_v1/` | Authored preserve-all intention — narrow offline prerequisite |
| `authored_structure_v1/` | Authored container structure — offline prerequisite |
| `bounded_decode_fix_v1/` | Bounded HTTP decoding amendment — October14, 2026 |
| `capture_worker_v1/` | Step 2.2 — Capture-only worker definition and offline verification |
| `claim_contract_v1/` | Additive scoped-claim contract v1 |
| `cloud_migration_v1/` |  |
| `code_review_20261014/` |  |
| `collection_approved_v3/` | Approved single four-root capture — waiting for its window |
| `collection_approved_v4/` | Human-approved additive v4 capture card |
| `collection_approved_v5/` | Three approved finite capture cycles — waiting for their windows |
| `collection_approved_v6/` | Explicitly approved v6 single capture |
| `collection_approved_v7/` | Approved v7 capture — consumed once |
| `collection_campaign_v8_proposed/` | Superseded before user review |
| `collection_campaign_v9_proposed/` |  |
| `collection_context_v1/` | Proposed MBTA static-context acquisition — October 13, 2026 |
| `collection_proposal_v3/` | Proposed later four-root observation — disabled |
| `collection_proposal_v4/` | Next bounded observation — disabled proposal v4 |
| `collection_proposal_v5/` | Three finite future capture cycles — disabled, awaiting approval |
| `collection_proposal_v6/` | New finite capture proposal — disabled pending explicit approval |
| `collection_proposal_v7/` | Proposed single capture — disabled, explicit approval pending |
| `collection_v1/` |  |
| `collection_v2/` |  |
| `collection_v3_execution_v1/` | Approved third four-root capture — actual execution October 15, 2026 |
| `collection_v4_execution_v1/` | Fourth approved bounded capture and intake — current status below |
| `collection_v4_post_audit_v2/` | Fourth-cohort intake audit v2 — PASS, original audit failure retained |
| `collection_v5_execution_v1/` | Approved v5 capture verification — prepared before the windows |
| `collection_v6_execution_v1/` | Approved v6 capture and fifth intake — verified |
| `collection_v7_execution_v1/` | V7 capture and separate byte audit — verified, not intaken |
| `collection_v7_intake_v2/` | V7 terminal-batch intake — metadata verified |
| `compact_native_v2/` |  |
| `evaluation_protocol_v1/` | Later evaluation protocol v1 — Step 1.7 |
| `existing_capture_audit_v1/` | Step 2.1 — Existing exposed capture audit |
| `fresh_intake_v1/` | Step 2.4 — Receipt-bound structural intake checkpoint |
| `group_registry_v1/` | Step 2.4 — Conservative registry checkpoint |
| `guarded_capture_v1/` | Step 2.4 — Bounded capture with durable transport evidence |
| `integrated_delivery_v1/` | Integrated delivery implementation — October 16 |
| `membership_delta_links_v1/` | General membership delta-link persistence correction |
| `membership_runs/` |  |
| `membership_v1/` | Step 2.4 — Recomputed source acceptance and closed-cohort membership |
| `nws_attachment_v1/` | Step2.5 read-only NWS attachment assessment |
| `nws_body_binding_v1/` | Read-only NWS body receipt binding — October14 |
| `nws_body_capture_v1/` | Step 2.5 — Proposed bounded NWS CAP-body collection |
| `nws_body_capture_v2/` | Replacement bounded NWS body run |
| `nws_cohort_audit_v1/` | Step2.5 read-only verification after conservative NWS import |
| `nws_cohort_execution_v1/` | Actual conservative NWS import — October15,2026 |
| `nws_cohort_runs/` |  |
| `nws_cohort_v1/` | Step2.5 closed NWS conservative cohort import |
| `nws_context_gap_audit_v1/` | Retained NWS context-gap audit — October 15, 2026 |
| `nws_context_gap_fix_v1/` |  |
| `nws_context_provenance_v1/` | Retained NWS context provenance — October 15, 2026 |
| `nws_metadata_preflight_v1/` |  |
| `nws_pending_reason_fix_v1/` | NWS pending admission marker correction |
| `presentations/` |  |
| `project_summary_20261016/` |  |
| `proposal_pilot_delivery_v2/` | Source-only file delivery v2 |
| `proposal_pilot_v1/` | Frozen source-only proposal pilot |
| `proposal_semantic_review_v1/` | Step 1.4 — Separate silver semantic review |
| `real_wzdx_five_capture_v1/` | Five retained WZDx observations — current coverage verified |
| `real_wzdx_four_capture_v1/` | Four retained WZDx observations — current coverage verified |
| `real_wzdx_pair_audit_v1/` | Step2.5 real WZDx pair inventory and current group gate |
| `real_wzdx_three_capture_v1/` | Three real WZDx observations — current group-bound coverage |
| `registry_race_fix_v1/` | Registry race correction — October 14, 2026 |
| `registry_snapshot_v1/` | Lossless checkpoint storage for the oversized active ledger |
| `runtime_github_transfer_v1/` | Runtime-only GitHub transfer |
| `scoped_packet_prerequisite_v1/` | Authored scoped input/prior-state boundary — narrow offline prerequisite |
| `selector_interface_preflight_v1/` |  |
| `semantic_access_v1/` | Shared-parent semantic access guard |
| `sequence_paths_v1/` |  |
| `source_decoding_v1/` | Step 2.3 — CAP structural decoding checkpoint |
| `source_policies_v1/` | Four-source relationship policy v1 |
| `static_acceptance_v1/` | Step 2.4 — Evidence-backed GTFS static context acceptance |
| `step1_closure_v1/` | Step 1 closure evidence |
| `step2_4_closure_v1/` | Step 2.4 — First actual intake and reservation gate verified |
| `step2_closure_assessment_v1/` | Step 2 closure assessment — October 16, 2026 |
| `step2_source_blockers_v1/` |  |
| `typed_mapping_plan_v1/` |  |
| `wzdx_coverage_v1/` |  |
| `wzdx_group_rebind_v1/` | Current-index WZDx group rebind — October 15, 2026 |
| `wzdx_mirror_provenance_v1/` | Bounded mirror provenance — metadata/byte evidence, no resolution |
| `wzdx_quarantine_diagnostic_v1/` | WZDx quarantine metadata diagnostic — no promotion |
| `wzdx_quarantine_diagnostic_v2/` | Current five-observation WZDx quarantine codes |
