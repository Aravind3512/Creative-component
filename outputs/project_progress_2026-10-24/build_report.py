"""Rebuild the dated progress PDF from its authored, source-linked report data."""

from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate, Flowable, Frame, KeepTogether, PageBreak,
    PageTemplate, Paragraph, Spacer, Table, TableStyle,
)

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
OUT = ROOT / "output/pdf/SafeRev_Demo1_to_Current_Progress_2026-10-24.pdf"
REV = "b4b114d836e2b5a2be609c801fcd4b355e7dc5f2"
DEMO_REV = "5b5db3b8db26ad53681c4437cbe8882763ee612a"
REPO = "https://github.com/Aravind3512/Creative-component"
NAVY = colors.HexColor("#132E46")
TEAL = colors.HexColor("#087E85")
GRAY = colors.HexColor("#526273")
LIGHT = colors.HexColor("#EDF4F7")
GOLD = colors.HexColor("#B96C16")
FONTDIR = Path("/Users/aravindadari/.cache/codex-runtimes/codex-primary-runtime/dependencies/native/libreoffice-headless/libreoffice/LibreOfficeDev.app/Contents/Resources/fonts/truetype")
for name, filename in [("Body", "LiberationSans-Regular.ttf"), ("BodyBold", "LiberationSans-Bold.ttf"), ("BodyItalic", "LiberationSans-Italic.ttf")]:
    pdfmetrics.registerFont(TTFont(name, str(FONTDIR / filename)))
pdfmetrics.registerFontFamily("Body", normal="Body", bold="BodyBold", italic="BodyItalic", boldItalic="BodyBold")
styles = {
    "body": ParagraphStyle("body", fontName="Body", fontSize=10.1, leading=13.5, textColor=NAVY, spaceAfter=6),
    "small": ParagraphStyle("small", fontName="Body", fontSize=8.2, leading=10.8, textColor=GRAY, spaceAfter=5),
    "table": ParagraphStyle("table", fontName="Body", fontSize=9.1, leading=12.1, textColor=NAVY),
    "th": ParagraphStyle("th", fontName="BodyBold", fontSize=9, leading=11.8, textColor=colors.white),
    "h2": ParagraphStyle("h2", fontName="BodyBold", fontSize=12.4, leading=16, textColor=TEAL, spaceBefore=9, spaceAfter=6),
    "title": ParagraphStyle("title", fontName="BodyBold", fontSize=23, leading=27, textColor=NAVY, spaceAfter=10),
    "deck": ParagraphStyle("deck", fontName="Body", fontSize=12, leading=16.2, textColor=GRAY, spaceAfter=15),
}


def sec(title, text):
    return {"type": "section", "title": title, "text": text}


def table(headers, rows, widths=None):
    return {"type": "table", "headers": headers, "rows": rows, "widths": widths}


def note(text):
    return {"type": "note", "text": text}


def page(title, subtitle, blocks, refs):
    return {"title": title, "subtitle": subtitle, "blocks": blocks, "refs": refs}


PAGES = [
page("From Demo 1 to the current system", "Can Language Models Understand What an Update Actually Changes?", [
    sec("An evidence-based progress report | October 24, 2026", "SafeRev is a local research prototype that asks a precise question: when a new public-safety message arrives, which earlier facts should change, which should remain, and when should the system defer? The Python package remains saferev."),
    note("Main finding: we progressed from a controlled four-zone demonstration to a source-backed research workbench with relationship graphs, scoped comparisons, guarded jobs, failure history and outcome scorecards. Successful real-data two-stage model operation and the final study remain incomplete."),
    table(["At Demo 1", "At the current checkpoint"], [
        ["Seeded claims + one supplied update", "Four source families + immutable capture and provenance"],
        ["Typed proposal + deterministic apply", "Source-specific relationship/ancestry inspection and scoped claim handling"],
        ["Local successful-run history", "Persistent jobs, raw attempts, recovery, research history and scorecards"],
        ["Separate live NWS ingestion", "Bounded real WZDx pair, readable report and compute-transfer tooling"],
    ]),
    sec("New compute access", "The user reports access to ISU Linux servers and the Nova GPU resource. Neither has yet been used to run this project's model workload. Available access is recorded separately from target setup, allocation, model availability, measured speed and successful inference."),
    sec("How this report is allocated", "20 pages: overview/tracking guide 2; Demo 1 3 (15%); development since Demo 1 14 (70%); proposed biweekly next actions 1 (5%). These are PDF space allocations, not project-completion percentages."),
], ["docs/project/STATE.md", "docs/project/WEEK_ONE_READINESS_2026-10-24.md", "AGENTS.md"]),
page("How to read and track this report", "Stable IDs, explicit status and clickable evidence", [
    table(["Pages", "Topic", "Tracking IDs"], [
        ["3-5", "Demo 1 behavior, architecture and limits", "F01-F05"],
        ["6-7", "Sources, ingestion, capture and registries", "F06-F09"],
        ["8-9", "Chain/graph construction, policies and sequence inspection", "F10-F14"],
        ["10-11", "Scoped claims and bounded real WZDx comparison", "F15-F18"],
        ["12-15", "Model stages, execution, evaluation and ISU tooling", "F19-F26"],
        ["16-17", "Resolved defects and what each fix protects", "B01-B14"],
        ["18-19", "Open bottlenecks and acceptance tracker", "R01-R08 / W1-W7"],
        ["20", "Proposed two-week windows and exit evidence", "A01-A04"],
    ], [42, 350, 132]),
    sec("Status language", "TESTED SOFTWARE means implementation plus saved automated checks. REAL SOURCE means retained public input was processed within the stated scope. AUTHORED/SIMULATED means a supplied fixture or deterministic stand-in. PARTIAL means a required end-to-end gate remains. OPEN means no acceptance evidence yet."),
    sec("Traceability", "Each feature page names the relevant code, tests and evidence. Blue/teal evidence labels link to the private GitHub repository at the evaluated commit. The readiness assessment was an existing untracked local snapshot at recovery; its label links to the local file. Historical Demo 1 is identified by its original commit. Report source, file hashes and build/QA receipts accompany the PDF in the repository."),
    sec("Important terms", "CAP: Common Alerting Protocol. Scoped claim: a fact tied to identity, geography, affected entities and validity time. Silver reference: an LLM-produced judgment, not human gold. Guard: a deterministic condition that must pass before local research state can change. A separate LLM verifier is fallible and may agree with a wrong proposal."),
    note("Evidence snapshot: code HEAD b4b114d836e2 (main). Latest saved full check: 1,264 passed, 1 Linux-only skipped, 21 subtests; Ruff passed; strict Mypy passed over 112 files. These are historical implementation results, not fresh tests run for this report or semantic accuracy measurements."),
], ["outputs/scoped_outcome_scorecard_v1/README.md", "docs/PROJECT_WORKLOG.md", "docs/project/WEEK_ONE_READINESS_2026-10-24.md"]),
page("Demo 1: the controlled revision", "F01-F02 | Foundation before the later research additions", [
    sec("The problem it demonstrated", "Imagine four stored claims: Zones A, B, C and D are CLOSED. A new message says 'Zone A has reopened.' The desired outcome is A=OPEN while B/C/D remain CLOSED. Changing every claim, accepting an unknown target or applying half a failed batch would violate the core invariant."),
    sec("F01 | Typed model proposal and explicit user action", "Local Ollama/qwen3:4b generated a structured RevisionProposal. The user first inspected the proposal, target, operation and quotation, then selected Validate and apply. Model generation by itself did not write state or SQLite. Pydantic rejected malformed structures; deterministic checks rejected invalid targets/evidence."),
    sec("F02 | Atomic deterministic revision", "ADD, REPLACE, RETRACT and CONFIRM were typed operations. APPLY ran against a deep copy; failure of an operation rejected the batch instead of partially changing the original. NOOP and DEFER returned an equivalent copied state. Unaffected claims had to survive unchanged."),
    table(["Stage", "Observable result"], [
        ["Seed", "A/B/C/D all CLOSED"],
        ["Propose", "REPLACE zone-a-status with OPEN; exact update quotation"],
        ["Validate", "Schema, active target, permitted operation and evidence checks"],
        ["Apply", "A OPEN; B/C/D CLOSED; preservation check displayed"],
        ["Persist", "Successful mutation record saved before UI state advanced"],
    ], [95, 429]),
    sec("What this established", "The software could enforce a bounded, inspectable state transition in a controlled example. It did not establish that the model generally understood public-safety changes or could reconstruct a real source's revision chain."),
], ["src/saferev/schemas.py", "src/saferev/state.py", "tests/test_state.py", "docs/PROJECT_WORKLOG.md"]),
page("Demo 1: evidence, history and fallback", "F03-F05 | A local demonstration with visible failure behavior", [
    sec("F03 | Separate live NWS CAP ingestion", "A separate UI action fetched an NWS active-alert index entry and its individual CAP XML. Exact XML bytes were retained before normalization, with a raw path and SHA-256 checksum. The normalized record made source identity, timestamps and message content inspectable. This path was independent of the seeded zone revision."),
    sec("F04 | Successful-run persistence and session UI", "SQLite stored the successful proposal and before/after state with source message identity and creation time. Streamlit displayed the current copied state and preservation result. Reset restored the original four claims. A storage failure could not be presented as a successfully advanced session state."),
    sec("F05 | Explicit, narrow fallback", "If Ollama failed, the UI exposed a separately labeled deterministic fallback. It was never automatic and accepted only the exact seeded Zone A sentence while that claim was active. This allowed a predictable software demonstration without inventing a model response."),
    table(["Failure", "Demo 1 behavior"], [
        ["Model unavailable or invalid JSON", "Visible error; previous state retained"],
        ["Wrong/unknown/inactive target", "Revision rejected"],
        ["Evidence span absent from the update", "Revision rejected"],
        ["One invalid operation in a batch", "All-or-nothing rejection"],
        ["CAP/network/XML failure", "Visible ingestion error; no fabricated alert"],
    ], [220, 304]),
    note("The current Alert workspace no longer presents the four-zone demo as its main interface. Legacy executor/fallback behavior remains controlled infrastructure. Current selected-alert analysis displays actual failures and does not fabricate fallback findings."),
], ["src/saferev/storage.py", "src/saferev/ollama_client.py", "src/saferev/cap.py", "tests/test_analysis.py", "README.md"]),
page("Demo 1: architecture and honest limits", "Historical anchor: commit 5b5db3b8db26ad53681c4437cbe8882763ee612a", [
    sec("The two independent paths", "Revision: seeded state + supplied update -> local LLM -> typed proposal -> explicit validation/apply -> copied state -> SQLite -> Streamlit.\n\nIngestion: NWS index -> one CAP message -> immutable XML -> normalized message -> Streamlit. Ingestion did not automatically feed a live alert into the seeded executor."),
    table(["Available at Demo 1", "Added or pursued later"], [
        ["One controlled revision scenario", "Source-bound pairs, scoped claims and multiple outcome types"],
        ["NWS raw capture and normalization", "Four-family adapters, source policies and collection receipts"],
        ["Typed operations and successful-run history", "Separate verification, persisted stage attempts and guarded research catalogs"],
        ["Exact quotation checks", "Ancestry diagnostics, selected-view custody and scoped evidence mapping"],
        ["Local manual interaction", "Bounded foreground workers and interruption/restart handling"],
    ], [262, 262]),
    sec("What Demo 1 could not claim", "It did not reconstruct real alert chains, monitor all feeds continuously, resolve temporal validity in a general claim model, authenticate source relationships, produce a reserved benchmark or measure semantic accuracy. Repeated edits to a session state were not evidence of a real multi-message source chain."),
    sec("Why the foundation still matters", "Later work reused the separation between a model suggestion and deterministic state authority, plus typed validation, evidence preservation and atomic transitions. The project expanded the evidence and scope boundaries rather than treating a convincing text response as permission to execute."),
    note("Exact quotations establish that text appears in a source. They do not prove that a proposed OPEN/CLOSED value, geography or time interpretation follows from that text. This remains a current limitation."),
], ["src/saferev/state.py", "src/saferev/schemas.py", "docs/PROJECT_WORKLOG.md", "docs/project/DECISIONS.md"]),
page("Four-source alert workspace", "F06-F07 | The application expanded beyond the seeded scenario", [
    sec("F06 | Four source adapters with retained source detail", "The workspace can manually fetch NWS weather alerts, FEMA IPAWS archive alerts, GTFS-Realtime transit alerts and WZDx road-work feeds. Bounded normalization retains source-specific structured fields instead of flattening all messages into a paragraph. Fetching a source is separate from analyzing or changing claims."),
    table(["Source", "Important retained meaning"], [
        ["NWS / IPAWS CAP", "Sender/identifier/time, explicit references, areas, body and cancellation lifecycle"],
        ["GTFS-Realtime", "Publisher and alert identity; route/stop/trip selectors; separate active periods"],
        ["WZDx", "Publisher/event identity, geometry, direction, lane/restriction details and schedule fields"],
    ], [120, 404]),
    sec("F07 | Evidence-backed selected-alert analysis", "The user selects a fetched message, reviews its raw/provenance details, then optionally requests local Ollama analysis. Structured findings include exact source excerpts and uncertainty. Successful analyses are fingerprint-bound and persisted. Selecting a different source/content invalidates stale analysis and exports."),
    sec("Usability delivered", "Alert workspace, API connection/error view, analysis history, normalized-record download and analysis download are available. A failed refresh preserves the previous successful snapshot with a visible warning. Feed timestamps are source facts; a connection success does not establish freshness."),
    note("Scope: manual bounded snapshots, not an installed always-on monitoring service. The default feeds do not provide universal geographic coverage. FEMA IPAWS here is a delayed archive. Real-time operational alerting and autonomous public instructions are outside this local research product."),
], ["src/saferev/sources.py", "src/saferev/transit.py", "src/saferev/ollama_client.py", "app.py", "tests/test_sources.py", "tests/test_app.py"]),
page("Capture, provenance and collection registry", "F08-F09 | Trustworthy inputs before model interpretation", [
    sec("F08 | Bounded capture and source acceptance", "Capture tooling records exact requests, attempts, original payloads and receipts. Current capture_guard v2 pins the decoder and enforces approved finite endpoints, windows and aggregate bounds. Source-policy inspection checks format, identity, clocks and context. CAP body acquisition and binding support retained NWS evidence without replacing source bytes."),
    sec("F09 | Registry, grouping, reservation and snapshot persistence", "The registry records versions, conservative related components, exposure, assignments and accesses. Metadata/index bindings prevent an unscreened or stale view from being treated as current. Development, reserved and quarantined material remain distinct. Registry changes are integrity-bound; denied access is also preserved."),
    table(["Mechanism", "Why it matters"], [
        ["Immutable raw and transport receipts", "Trace each derived judgment back to actual bytes"],
        ["Source acceptance and static context", "A syntactically parsed record is not automatically policy eligible"],
        ["Grouping and exposure history", "Related versions/copies should not leak across evaluation boundaries"],
        ["Lossless registry snapshots", "Persist a growing ledger beyond GitHub's single-file size limit"],
    ], [193, 331]),
    sec("What actually happened", "Approved finite capture/intake runs and conservative real imports were retained. WZDx coverage audits established some current-group-bound pairs, with exclusions and zero qualifying three-version sequences at the saved five-observation audit. Counts from older indexes cannot simply be added to newer counts."),
    note("These features protect evidence handling. They do not make all captures quota eligible, establish independent physical incidents or satisfy the final four-source coverage targets. Historical v1 direct network APIs remain reproduction-only; new live work uses the current guard."),
], ["src/saferev/capture_guard.py", "src/saferev/bounded_http.py", "src/saferev/group_registry.py", "src/saferev/membership.py", "src/saferev/registry_snapshot.py", "outputs/real_wzdx_five_capture_v1/coverage_checkpoint.json"]),
page("Chain and graph: real relationship work", "F10-F11 | Source versions are nodes; candidate relationships are edges", [
    sec("F10 | Explicit-reference graph construction", "chains.inspect_references resolves source-scoped message identities and CAP sender/identifier/sent tuples. Parent-to-child links are built only when the reference resolves without ambiguity and passes checks. It diagnoses missing references, conflicting versions, self-links and invalid chronology. Similar wording or nearby timestamps alone do not create a link."),
    sec("F11 | Ancestor completeness and conservative review groups", "source_manifest walks beyond the immediate parent. A resolved direct edge can still have older missing history. The manifest retains direct versus ancestral gaps and coarse review groups used as leakage guards. A group is not an authenticated physical incident."),
    table(["Saved CAP evidence", "Observed result"], [
        ["Original saved XML corpus", "113/113 parsed: 65 locally classified IPAWS, 48 NWS"],
        ["Candidate reference links", "15: 8 Update and 7 Cancel links"],
        ["Incomplete declared ancestry", "7 candidate pairs"],
        ["Review groups", "6 conservative groups"],
        ["Resolved three-message chain", "None in this saved original graph"],
    ], [205, 319]),
    sec("What a graph edge means", "A link records a source-declared or policy-qualified candidate relationship. It is not a semantic label saying what changed. Cancellation may change alert lifecycle while incident facts remain unresolved. Missing parent bodies stay missing, even when their identifiers appear inside another message's references."),
    note("The table is the historical original CAP audit, not a new scan of the complete current collection. Later real WZDx pair evidence is separate (page 11). We built useful graph machinery; we have not demonstrated a complete real multi-version semantic revision study."),
], ["src/saferev/chains.py", "src/saferev/source_manifest.py", "outputs/CAP_source_completeness_groups.json", "outputs/CAP_cancellation_audit.json", "tests/test_chains.py"]),
page("Chain inspection, policies and sequences", "F12-F14 | More than a linear list of messages", [
    sec("F12 | Source-specific policy adapters", "NWS/IPAWS use CAP reference rules. GTFS and WZDx use their own identity, source-clock, snapshot and adjacency rules. Authored policy adapters project qualified relationships into a common SourceContext/ChainInspection. Repeats, conflicts, disappearance, scope drift and missing context remain visible; they are not silently converted into an update."),
    sec("F13 | General graph diagnostics and sequence selection", "revision.chains.inspect_chain retains supplied contexts and candidate edges, reporting branches, merges, cycles, conflicting bytes, namespace mismatches and unknown older ancestry. sequence_paths selects one deterministic longest successor path per source/component when at least three versions exist. It rejects cycles and cross-component identity conflicts; lexical keys break ties rather than establish chronology."),
    sec("F14 | Inspectable source-protocol UI", "Revision research includes Source protocol chains. A user chooses a family and authored situation, sees predecessor/next versions and capture hashes, inspects chain/policy diagnostics and downloads a report. Separate scoped-change examples show how relationship uncertainty affects comparison."),
    table(["Implemented/tested behavior", "Remaining limitation"], [
        ["All four families represented by authored examples", "Not general real-data source-chain admission"],
        ["Branch/merge/cycle and missing-parent checks", "No proof of complete older real history"],
        ["Three-or-more-version path selector", "Zero automatic real sequence quota credit"],
        ["Visible links and downloadable diagnostics", "No semantic change or execution authority from a link"],
    ], [270, 254]),
    note("The graph index used for code lookup was older than several newer adapters. Those newer implementation files were read directly for this report; no claim of exhaustive graph-index coverage is made."),
], ["src/saferev/revision/chains.py", "src/saferev/revision/cap_adapter.py", "src/saferev/revision/snapshot_adapters.py", "src/saferev/sequence_paths.py", "src/saferev/ui/protocol_inspection.py", "tests/test_revision_chains.py"]),
page("Scoped claims and bounded comparison", "F15-F16 | 'What fact, for whom, where and when?'", [
    sec("F15 | An additive scoped-claim contract", "ScopedClaim represents entity, predicate/value, geography, affected sub-entities, independent validity periods, source/provider/version identity and field citations. It preserves missing/unknown dimensions explicitly. Source lifecycle, current claim truth and historical retention are separate. Legacy Claim artifacts and frozen interfaces remain intact."),
    table(["Dimension", "Easy example / protection"], [
        ["Entity + predicate", "A particular road event's vehicle impact, not every road's status"],
        ["Geography + affected scope", "A selected segment/direction or lane, not an invented citywide restriction"],
        ["Validity periods", "Separate intervals stay separate; a gap is not silently active time"],
        ["Source version + citation", "An exact value can be traced to the specific source field/version"],
        ["Missing context", "DEFER/NOT_ASSESSED rather than invented certainty"],
    ], [170, 354]),
    sec("F16 | Authored prior/current scoped comparison", "The comparator matches unique exact identity/scope keys, then examines value, active status and validity independently. Provenance-only refreshes are retained without automatically becoming content changes. Missing current claims do not imply retraction. Unmatched unique claims are new candidates; ambiguous correspondence, unknown scope/time and context gaps defer."),
    sec("What users can inspect", "The Scoped changes UI shows prior/current values, changed/preserved/deferred outcomes, reasons, chain issues and evidence. Sixteen authored family/situation examples exercise a supported change, an unaffected claim and uncertainty. This is deterministic comparison of supplied fields, not a model performance result."),
    note("A mechanical PRESERVED result means compared scoped content stayed the same. It does not prove that preserving that content is semantically justified in the real world."),
], ["src/saferev/claim_contract.py", "src/saferev/revision/comparison.py", "src/saferev/revision/demo.py", "src/saferev/ui/change_inspection.py", "tests/test_claim_contract.py", "tests/test_claim_comparison.py"]),
page("Bounded real WZDx workflow and report", "F17-F18 | A concrete real-data increment with explicit limits", [
    sec("F17 | Selected-feature safe views and pair certification", "Full-feed captures can contain protected sibling records. The safe-view boundary binds one permitted WZDx feature to its parent hash, feature identity/index, transformation code and derived bytes. Admission rechecks current custody and membership. A later certificate establishes one bounded real development pair from six observations containing two distinct versions."),
    sec("F18 | Four-field real mapping and readable export", "The maintained domain maps vehicle_impact, event_status, scheduled_start and scheduled_end. Publisher/event identity, geometry, direction and date accuracy constrain correspondence. Changed geometry, missing status, uncertain order or applicability remain blockers/deferrals. A readable Markdown report complements technical JSON and includes values, reasons, quotations and provenance."),
    table(["Actual saved pair/report outcome", "Interpretation"], [
        ["2 changed scheduled-date candidates", "Source fields differ; semantic application is still gated"],
        ["1 preserved vehicle-impact candidate", "Same compared source value"],
        ["1 deferred event status", "Absent field was not inferred from the schedule"],
        ["6 observations / 2 distinct versions", "One certified bounded pair, not a three-version chain"],
    ], [259, 265]),
    sec("Visible and measured", "Revision research -> Development fields -> Inspect saved development views -> Download readable change report. The saved actual app verification/export took 65.83 seconds and produced 5,752 bytes. No model call, claim application or registry write occurred in that report demonstration."),
    note("Earlier NOT_ESTABLISHED pair notes were superseded by the later certificate. The certificate still does not establish semantic correctness, complete older ancestry, current fresh delivery permission, execution authority or global benchmark quota credit."),
], ["src/saferev/source_views/wzdx.py", "src/saferev/source_views/admission.py", "src/saferev/source_views/domain.py", "src/saferev/source_views/report.py", "outputs/wzdx_pair_certificate_v1/actual_result.json", "outputs/readable_change_report_v1/README.md"]),
page("Two-stage model workflow and runtime guards", "F19-F20 | Operational success and semantic success are different", [
    sec("F19 | Annotation followed by separate verification", "The current native workflow asks an LLM to propose scoped changes/preservation and then asks a separate LLM verification pass to inspect original evidence and the candidate. Verification input withholds annotation reasoning. Both raw outputs, disagreements and failures are retained. An older generic pipeline can also include a separate extraction stage; it is not identical to this native two-stage route."),
    sec("F20 | Durable attempt budgets and finite experiments", "Reservations are persisted before dispatch. A process lock prevents overlapping research requests. Inputs/configurations are pinned; incomplete server work blocks further inference until accounted for. Failed/interrupted attempts consume their reservations. Restart does not reset counters or silently resample a failed stage."),
    table(["Actual experiment", "Retained result"], [
        ["O1: authored operation", "2 cases / 4 calls completed; operational-only pass. One unchanged-content REPLACE was also judged SUPPORTED by verification; host rejected it."],
        ["Q2: real input", "6,085 input tokens + 512 output fit 8,192. Annotation timed out around 180 seconds with 0 response bytes; verification never ran."],
        ["C2: authored cloud connectivity", "HTTP 401 Unauthorized. Authentication failure; no speed or semantic result."],
    ], [143, 381]),
    sec("Current accounting", "Latest saved read-only audit: 14 qualification reservations, 0 study; caps 16 qualification / 88 study / 104 total. C2 row 14's rejection/completion accounting remains unresolved. Historical O1 caps in its original receipt are superseded by later approved totals, not rewritten."),
    note("Model agreement can be wrong. Access to a local API or configured cloud model does not prove a qualified project endpoint. New ISU/Nova access may address compute limitations, but only measured target qualification will establish that."),
], ["src/saferev/research_native.py", "src/saferev/model_runtime/budget.py", "outputs/week_one_operational_o1/summary.json", "outputs/week_one_context_q2/summary.json", "outputs/ollama_cloud_c2_connectivity_v1/result.json", "tests/test_model_budget.py"]),
page("Guarded execution, history and recovery", "F21-F22 | State authority stays outside model output", [
    sec("F21 | Persistent jobs and atomic research state", "ResearchStore keeps jobs, original raw chunks, stage artifacts, attempts and terminal outcomes. The worker validates context/configuration and a complete expected catalog before a transition. External LOCAL_RESEARCH permits constrain execution to an isolated research catalog. State, before/after history and terminal outcome commit together; stale jobs cannot overwrite newer state."),
    sec("F22 | Restartable worker and inspection UI", "Bounded foreground work can queue, run, stop after a job, refresh and inspect history. A validated saved stage is reused on restart. An interrupted raw prefix remains a failed/interrupted attempt and cannot be sampled again automatically. UI pages expose source evidence, stages, reasons and failures; no permanent service was installed."),
    table(["Software scenario tested", "Protected behavior"], [
        ["Duplicate job / completed-job delivery", "No duplicate application or repeated inference"],
        ["Stale catalog / altered configuration", "Reject before overwriting or dispatching"],
        ["One invalid operation / negative verification", "Atomic rejection; prior catalog retained"],
        ["Crash after valid annotation", "Reuse saved stage; do not repeat the call"],
        ["Partial response / malformed output", "Retain original bytes and terminal failure"],
    ], [240, 284]),
    sec("What the real-view walkthrough proved", "A saved real selected-view packet passed through deterministic simulated annotation/verification and ended DEFERRED with identical before/after catalogs. A separate-process resume returned the same result without repeating stages. Its UI labels the stages as simulated. The current domain-specific gateway is deterministic-only and application-disabled."),
    note("This is evidence of software plumbing, custody and recovery. It is not successful real LLM annotation/verification or applied real-source revision. Integration of a qualified live model into this domain route remains work."),
], ["src/saferev/research_store.py", "src/saferev/research_worker.py", "src/saferev/source_views/workflow.py", "src/saferev/ui/domain_history.py", "tests/test_research_pipeline.py", "tests/test_domain_workflow.py"]),
page("Evaluation machinery and outcome scorecards", "F23-F25 | Measure required changes as well as preservation", [
    sec("F23 | Silver references, pilot and frozen definitions", "The project retains early LLM annotation passes, disagreements, audit tools, source-only development packets and separate semantic review. A five-target NWS headline pilot and Step 1 contracts/protocol definitions were completed. They are narrow exposed development evidence. They are neither independent accuracy estimates nor the final reserved reference set."),
    sec("F24 | Five runnable development comparison methods", "Preserve-all makes no mutations. Metadata-only compares a bounded field subset and defers semantic mapping. Direct prompting and structured proposals use guarded research replay. Replace-all is an isolated aggressive offline comparison. Their existence does not mean a final pinned study was run; current method/input/runtime/reference gates remain open."),
    sec("F25 | New offline scoped outcome scorecard", "The scorer uses supplied authored prior/expected/intended/recorded catalogs with stable IDs. It accounts for geography, affected scope, validity and activity; keeps rejected intent distinct from recorded state; retains failed/unrun cases; and reports undefined ratios rather than inventing perfect scores. CLI plus Streamlit tables and JSON/Markdown downloads are usable without a server/model."),
    table(["Supplied WZDx profile", "Required changes", "Unaffected preserved", "Decision + state"], [
        ["Expected outcomes", "1/1", "5/5", "3/3"],
        ["Preserve everything", "0/1", "5/5", "1/3"],
        ["Change unaffected claim", "1/1", "4/5", "2/3"],
        ["Rejected / failed / pending", "0/1 measured", "1/1; 4 unmeasured", "0/3"],
    ], [179, 103, 137, 105]),
    note("All rows are authored supplied demonstrations. Preserving everything can look safe while missing the required change. The scorecard exposes that tradeoff; it does not supply actual model performance or fill missing study cases. Final study dispatch remains zero."),
], ["src/saferev/decision_replay.py", "src/saferev/pilot_protocol.py", "src/saferev/revision/scorecard.py", "src/saferev/revision/scorecard_demo.py", "outputs/scoped_outcome_scorecard_v1/README.md", "tests/test_scoped_scorecard.py"]),
page("ISU Linux and Nova: access versus readiness", "F26 | Setup tooling delivered; target workload has not run", [
    sec("New user-provided status | October 24", "Access to ISU Linux servers and the Nova GPU resource is now available. The user states these have not yet been used and will be used to finish the project. This supersedes a generic 'no compute access' description. It does not establish a GPU model/VRAM allocation, scheduler job, permitted run window or inference speed."),
    sec("F26 | Isolated ISU runtime bundle", "A code-only standalone Python 3.9-compatible bundle provides guarded init, selftest, doctor, runtime install, temporary serve and health commands. It separates runtime, model volume, identity, cache, configuration and outputs; pins the runtime archive's size/hash; bounds extraction and server duration; and refuses an unsandboxed fallback. Runbook and exact transfer/checksum instructions are included."),
    table(["Already verified locally", "Still to verify on target"], [
        ["Final ZIP extraction, file hashes and exported selftests on Mac", "Actual Linux namespace/bwrap and resource behavior"],
        ["Python 3.9 grammar and stdlib-only code boundary", "Actual target Python/runtime installation and dependencies"],
        ["Mocked safe download/extraction and owned lifecycle", "Temporary server, localhost tunnel, health and cleanup"],
        ["Code-only archive, no data/models/keys", "Approved model staging, GPU route and bounded qualification"],
    ], [259, 265]),
    sec("How Nova changes the next step", "First establish the actual Nova allocation, scheduler/environment, permitted storage, GPU visibility and model route. Then decide whether to adapt the existing bundle or use an approved cluster-native runtime. The current bwrap/foreground ISU design must not be assumed to match Nova's GPU/scheduler requirements."),
    note("No target login, GPU job, model download or inference is performed for this report. The previous Mac model failures remain retained. Access is promising infrastructure; real two-stage operation, semantic quality and study completion still require evidence."),
], ["src/saferev/model_runtime/isu_bundle/__init__.py", "src/saferev/model_runtime/isu_bundle/server.py", "docs/maintenance/ISU_ISOLATED_INFERENCE_README.md", "outputs/isu_inference_bundle_v1/README.md", "tests/test_isu_bundle.py"]),
page("Resolved bugs: identity, graphs and transactions", "B01-B07 | Concrete fixes, not a claim that all defects are gone", [
    table(["ID / problem", "Fix and practical protection", "Evidence"], [
        ["B01 | Cross-source reference lookup", "Include source in message/CAP identity. Prevents a reference from resolving to a similarly named message from another family.", "chains.py; test_chains.py"],
        ["B02 | Raw path changed fingerprint", "Use content-bound identity rather than transient capture path. Same message at a different file path is not a new semantic version.", "storage.py; test_chains.py"],
        ["B03 | Header-only Cancel rejected", "Normalize permitted CAP cancellation separately while rejecting malformed bodyless Alert/Update. No reopening/all-clear is invented.", "cap.py; test_cap.py"],
        ["B04 | Graph component counting", "Correct the summary to count qualifying components; add a three-message fixture. Prevents overstating real multi-message chain coverage.", "source_manifest.py; test_source_manifest.py"],
        ["B05 | Stale UI/export and shared inputs", "Defensive copies plus selection/content invalidation. Prevents old analysis/exports from appearing attached to new source content.", "UI + annotations; AppTest regressions"],
        ["B06 | Registry race (P1)", "Pin before screening; compare-and-swap access/commit heads and lock-bound receipts. Concurrent unscreened writes cannot silently become the accepted registry.", "membership.py; group_registry.py; interleaving tests"],
        ["B07 | NWS pending-reason classification", "Use removable pending-context prefixes; keep context gaps separate from hard failures. A later valid context proof can clear the right issue without erasing identity/schema failures.", "nws_attachment.py; test_nws_attachment.py"],
    ], [135, 269, 120]),
    sec("What 'resolved' means here", "Each item has a documented correction and regression evidence. Registry interleavings and HTTP defects were reproduced with synthetic temporary inputs; the report does not assert that existing research data was contaminated. Original failures, source preimages and frozen evidence were retained."),
    note("B01-B05 originate in the early research work; B06-B07 were later formal-review/intake corrections. Their dates and historical verification counts remain in the single worklog, rather than being reclassified as fresh report-time tests."),
], ["docs/project/DECISIONS.md", "outputs/registry_race_fix_v1/verification.json", "docs/PROJECT_WORKLOG.md", "tests/test_membership.py", "tests/test_nws_attachment.py"]),
page("Resolved bugs: transport, scope and accounting", "B08-B14 | Guard failures remain visible after remediation", [
    table(["ID / problem", "Fix and practical protection", "Evidence"], [
        ["B08 | Decode before byte limit (P1)", "Output-bounded decoder enforces limits during decompression. A tiny compressed response cannot allocate its entire expanded body before the retained-byte check.", "bounded_http.py; decoder regressions"],
        ["B09 | Incomplete gzip accepted (P2)", "Check encoding EOF, checksum/trailer, trailing data and supported encoding. Truncated compressed content cannot become a usable capture.", "test_bounded_http.py; capture-guard tests"],
        ["B10 | Decode failure refunded budget", "Map buffered decoding failures to a read failure and retain the pending charge. Prevents failed output from freeing capacity for extra requests.", "capture_guard.py; bounded_decode_fix_v1"],
        ["B11 | Scope drift / oversized packet", "Block geometry/scope mismatch; reject over-cap packets without silent truncation. New context/protocol pins are required for revised preparation.", "source_views/packet.py; test_domain_packet.py"],
        ["B12 | Permission denial became FAILED", "Classify custody PermissionError as REJECTED before broad OSError handling. Distinguishes a guard refusal from an operational failure.", "source_views/workflow.py; domain tests"],
        ["B13 | Scorecard hid missed/failing cases", "Separate required-change, unaffected, intended/recorded and measured/unmeasured counts; invalidate stale UI exports. Preserve-all can no longer look complete from preservation alone.", "revision/scorecard.py; scorer/UI tests"],
        ["B14 | Transfer command / stale test count", "Pass ZIP SHA explicitly instead of interactive heredoc input; check exact extraction. Read cumulative phase counts from a copied ledger rather than a hardcoded old total.", "ISU runbook; transfer/context tests"],
    ], [135, 269, 120]),
    sec("Preservation and limits", "New v2 transport code routes current feeds/model HTTP safely while frozen v1 bytes remain historical. Output bounds do not guarantee total process memory. B14 fixed a test assumption after a legitimate new reservation; it did not edit the inference ledger or restore spent capacity."),
    note("O1's wrong proposal, Q2's timeout and C2's 401 are retained negative outcomes, not bugs declared solved by these code fixes. Current open blockers are listed separately on the next page."),
], ["outputs/bounded_decode_fix_v1/README.md", "tests/test_bounded_http.py", "tests/test_capture_guard.py", "docs/PROJECT_WORKLOG.md", "outputs/isu_inference_bundle_v1/README.md", "outputs/scoped_outcome_scorecard_v1/README.md"]),
page("Main bottlenecks still open", "R01-R08 | What blocks a stronger completion claim", [
    table(["ID / priority", "Current bottleneck", "Evidence needed to close it"], [
        ["R01 | Critical", "ISU/Nova access exists; usable project runtime is unqualified.", "Allocation/environment/model digest, target selftests, bounded endpoint and measured two-stage workload."],
        ["R02 | Critical", "Actual real annotation + separate verification is incomplete; domain route remains deterministic-only.", "Qualified live bridge, eligible real input, retained raw stages and valid guarded terminal disposition."],
        ["R03 | High", "C2 HTTP401 row has unresolved backend completion/rejection accounting.", "Supported immutable rejection/completion evidence and additive handling before new inference; no counter reset."],
        ["R04 | High", "Final study/method/input/runtime/reference freeze and results absent; study calls = 0.", "Approved in-cap case selection, isolated LLM reference stages, five methods and every scheduled outcome retained."],
        ["R05 | High", "Original four-source coverage and context/sequence/reference gates remain open.", "Auditable eligible pairs/groups/sequences per source; preserve quarantine and missing-context reasons."],
        ["R06 | High", "Semantic reliability unestablished; same-model verification agreed with an incorrect authored REPLACE.", "Study failures/disagreements and scoped accuracy limits; model agreement alone cannot close this."],
        ["R07 | High", "Fresh install, target Linux/GPU and final real end-to-end recovery unverified.", "Clean target reproduction with dependencies, interruption, stale-state and no-duplicate-apply evidence."],
        ["R08 | Planning", "Historical active time unknown; source availability and compute setup constrain schedule.", "Prospective active-time/attempt accounting and conditional reforecast; no inferred deadline extension."],
    ], [91, 212, 221]),
    sec("Budget nuance", "Current study cap is 88 calls. Fifteen cases at a maximum six calls need 90 and do not fit; twelve authored plus one eligible real pair would need at most 78 and can fit arithmetically. This is a planning option, not a frozen selection or dispatch approval. Qualification headroom may still need a concrete amendment."),
    note("Original targets remain per source: 50 eligible real pairs, 10 development groups, 10 reserved groups and 3 sequences of at least 3 real versions. Fixtures cannot fill them. New GPU access may ease runtime limits; it does not solve missing source history or reference independence."),
], ["docs/project/WEEK_ONE_READINESS_2026-10-24.md", "docs/project/WEEK_ONE_PRD_2026-10-18.md", "docs/project/STATE.md", "outputs/week_one_operational_o1/summary.json", "docs/PROJECT_REQUIREMENTS.md"]),
page("Trackable acceptance and milestone ledger", "Snapshot only | Canonical live tracker stays in docs/PROJECT_WORKLOG.md", [
    table(["Gate / features", "Evidence-supported status", "Remaining acceptance / next owner"], [
        ["Demo 1 / F01-F05", "Controlled demo established", "Historical baseline only"],
        ["W1 / F10-F14", "Met: authored protocol scope", "Broader real chains/context remain open"],
        ["W2 / F15-F18", "Met: bounded four-field mapping", "Unknown semantic support stays explicit"],
        ["W3 / F17", "Met: saved real view/pair boundary", "Recheck custody before fresh delivery"],
        ["W4 / F19-F20", "PARTIAL: authored operation only", "R01-R03: compute setup + qualification"],
        ["W5 / F21-F22", "PARTIAL: inspection/simulated history", "R02: actual real stages + disposition"],
        ["W6 / F23-F25", "OPEN: methods exist, study = 0", "R04/R06: frozen study + references"],
        ["W7 / F26 + recovery", "PARTIAL: deterministic/source proof", "R07: fresh target + real reproduction"],
        ["Original closure", "OPEN: quotas/references unchanged", "R05: four-source coverage + closure review"],
    ], [121, 188, 215]),
    sec("Milestones already in the record", "Before Oct 2: Demo 1. Oct 2-7: reference inspector, cancellation support, silver pilots, controlled replay and source-only packet. Oct 9-12: proposal contract, separate pilot review, scoped contract and frozen evaluation definitions; Step 1 closed. Oct 13-16: capture/intake/registry, formal defects and fixes, real structural pairs and integrated pipeline. Oct 17-24: chain UI, real selected views, WZDx comparison, operational/failure runs, readable report, ISU bundle and scoped scorecard."),
    sec("Verification and reproducibility", "Latest saved full suite: 1,264 passed / 1 Linux-only skipped / 21 subtests, 40.25 seconds; Ruff and strict Mypy (112 files) passed. Existing clean-source evidence reproduced 16 authored family/profile combinations and four WZDx scorecards using installed Mac dependencies. Fresh wheel installation and target Linux/Nova remain unverified. Report-time checks validate this PDF and its citations, not model quality."),
    note("The accepted week-one deadline remains October 25, 2026 at 00:30:32 America/Chicago. Missing gates require a partial outcome at that deadline. The following future planning windows do not silently extend the contract or turn partial delivery into full release."),
], ["docs/PROJECT_WORKLOG.md", "docs/project/WEEK_ONE_READINESS_2026-10-24.md", "outputs/scoped_outcome_scorecard_v1/README.md", "docs/project/WEEK_ONE_PRD_2026-10-18.md"]),
page("Proposed biweekly next actions", "Final 5% of this PDF | Conditional plan, not scheduled jobs or promised dates", [
    table(["Window / ID", "Work and proposed owner", "Exit evidence"], [
        ["Oct 25-Nov 7\nA01: qualify compute", "User: establish ISU/Nova allocation, scheduler/GPU environment, storage and allowed runtime. Project: test the chosen route, resolve R03 and pin a new finite qualification protocol. Do not restart terminal Q2/C2.", "Target setup/doctor/selftest, model digest + GPU/runtime metadata, measured actual real annotation and separate verification; retained raw outputs and complete accounting."],
        ["Nov 8-Nov 21\nA02: integrate and freeze", "Project: connect the qualified endpoint to the bounded real domain route; validate guard/history/recovery. Freeze deterministic case selection, five methods, runtime and separate LLM reference annotation/verification within approved caps.", "Real two-stage result and guarded disposition; source/custody/permit pins; every selected case and reference eligibility recorded. Approval before new bounded dispatch."],
        ["Nov 22-Dec 5\nA03: study and coverage", "Project: run the approved fixed study once; retain failures/disagreements and explicit denominators. In parallel as evidence permits, pursue only separately approved finite collection campaigns and source-context gaps for original quotas.", "Five-method results + resource accounting; quota ledger tied to current source/group/sequence proofs. Study result may be negative; unmet coverage remains open."],
        ["Dec 6-Dec 19\nA04: reproduce and close", "Project + user: clean target installation, real end-to-end interruption/restart and no duplicate application; final inspectable demo, bounded conclusions, reproducible handoff and closure audit.", "Target reproduction and verified GitHub checkpoint; W1-W7 + original gates reviewed separately. Full closure only if all required evidence exists."],
    ], [112, 218, 194]),
    sec("Critical dependency", "Access -> permitted target/model route -> complete call accounting -> qualified real two-stage operation -> frozen study -> actual results -> reproduction/closure. If a gate fails, retain the result and reforecast the following windows; do not spend stopped slots again or weaken acceptance."),
    note("Dates are proposed two-week checkpoints starting October 25, 2026, not an approved deadline extension. The October 25 week-one outcome is still reported complete/partial against its original contract. Original four-source quotas may take longer than these windows. Server access alone does not guarantee speed, data coverage or completion."),
], ["docs/project/WEEK_ONE_PRD_2026-10-18.md", "docs/project/WEEK_ONE_READINESS_2026-10-24.md", "docs/PROJECT_REQUIREMENTS.md", "docs/maintenance/ISU_ISOLATED_INFERENCE_README.md"]),
]


class Bookmark(Flowable):
    def __init__(self, key, title, index):
        super().__init__()
        self.key, self.title, self.index = key, title, index
        self.width = self.height = 0

    def draw(self):
        self.canv.bookmarkPage(self.key)
        self.canv.addOutlineEntry(f"{self.index:02d}  {self.title}", self.key, 0)


def para(text, kind="body"):
    return Paragraph(text.replace("\n", "<br/>"), styles[kind])


def make_table(block):
    values = [[para(escape(str(v)), "th") for v in block["headers"]]]
    for row in block["rows"]:
        cells = []
        for i, v in enumerate(row):
            text = escape(str(v))
            if block["headers"][0] == "Pages" and i == 0:
                number = int(str(v).split("-")[0])
                text = f'<a href="#p{number:02d}" color="#087E85">{text}</a>'
            cells.append(para(text, "table"))
        values.append(cells)
    widths = block["widths"] or [524 / len(block["headers"])] * len(block["headers"])
    result = Table(values, colWidths=widths, hAlign="LEFT", repeatRows=1)
    result.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT]),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LINEBELOW", (0, 0), (-1, 0), 0.6, NAVY),
    ]))
    return result


def evidence(path):
    if path == "docs/project/WEEK_ONE_READINESS_2026-10-24.md":
        return (ROOT / path).as_uri()
    return f"{REPO}/blob/{REV}/{path}"


def furniture(canvas, doc):
    n = doc.page
    canvas.setFillColor(TEAL)
    canvas.rect(0, 779, 612, 13, fill=1, stroke=0)
    canvas.setFont("BodyBold", 8)
    canvas.setFillColor(GRAY)
    canvas.drawString(44, 758, "SAFEREV  /  DEVELOPMENT & RESEARCH PROGRESS")
    canvas.setStrokeColor(colors.HexColor("#D5E1E7"))
    canvas.line(44, 43, 568, 43)
    canvas.setFont("Body", 8)
    canvas.drawString(44, 29, "October 24, 2026  |  Code snapshot b4b114d836e2  |  Evidence-linked report")
    canvas.drawRightString(568, 29, f"{n:02d} / 20")
    canvas.setTitle("SafeRev: Demo 1 to Current Development, Bottlenecks and Next Actions")
    canvas.setAuthor("SafeRev project")
    canvas.setSubject("Evidence-based project progress as of October 24, 2026")


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc = BaseDocTemplate(str(OUT), pagesize=(612, 792), leftMargin=44, rightMargin=44,
                          topMargin=52, bottomMargin=54, allowSplitting=1)
    doc.addPageTemplates([PageTemplate(id="report", frames=[Frame(44, 54, 524, 686,
                            leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)], onPage=furniture)])
    story = []
    for n, p in enumerate(PAGES, 1):
        story.extend([Bookmark(f"p{n:02d}", p["title"], n), Spacer(1, 6), para(escape(p["title"]), "title"), para(escape(p["subtitle"]), "deck")])
        for b in p["blocks"]:
            if b["type"] == "section":
                story.append(KeepTogether([para(escape(b["title"]), "h2"), para(escape(b["text"]))]))
            elif b["type"] == "table":
                story.extend([Spacer(1, 5), make_table(b), Spacer(1, 7)])
            elif b["type"] == "note":
                t = Table([[para(escape(b["text"]), "small")]], colWidths=[524])
                t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), LIGHT), ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#C6DCE2")), ("LEFTPADDING", (0, 0), (-1, -1), 10), ("RIGHTPADDING", (0, 0), (-1, -1), 10), ("TOPPADDING", (0, 0), (-1, -1), 8), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
                story.extend([Spacer(1, 6), t, Spacer(1, 5)])
        links = []
        for path in p["refs"]:
            url = evidence(path)
            links.append(f'<a href="{escape(url, {chr(34): "&quot;"})}" color="#087E85">{escape(path)}</a>')
        if 3 <= n <= 5:
            links.insert(0, f'<a href="{REPO}/blob/{DEMO_REV}/README.md" color="#087E85">Original Demo 1 README (5b5db3b)</a>')
        story.extend([Spacer(1, 8), para("<b>Trace this page:</b> " + " | ".join(links), "small")])
        if n != len(PAGES):
            story.append(PageBreak())
    doc.build(story)
    (HERE / "report_content.json").write_text(json.dumps({"snapshot": REV, "date": "2026-10-24", "pages": PAGES}, indent=2) + "\n")
    md = ["# SafeRev - Demo 1 to current progress", "", "Dated October 24, 2026. Code snapshot: " + REV, "", "Content allocation: 2 overview + 3 Demo 1 + 14 later development + 1 next actions = 20 PDF pages.", ""]
    for n, p in enumerate(PAGES, 1):
        md += [f'## Page {n}: {p["title"]}', "", p["subtitle"], ""]
        for b in p["blocks"]:
            if b["type"] == "section":
                md += [f'### {b["title"]}', "", b["text"], ""]
            elif b["type"] == "note":
                md += ["> " + b["text"], ""]
            else:
                md += ["| " + " | ".join(b["headers"]) + " |", "| " + " | ".join(["---"] * len(b["headers"])) + " |"]
                md += ["| " + " | ".join(row).replace("\n", " ") + " |" for row in b["rows"]]
                md.append("")
        md += ["Evidence: " + ", ".join(f"[{p}]({evidence(p)})" for p in p["refs"]), ""]
    (HERE / "REPORT.md").write_text("\n".join(md))
    all_refs = sorted({p for page in PAGES for p in page["refs"]})
    manifest = {"evaluated_commit": REV, "pdf": str(OUT.relative_to(ROOT)), "user_compute_update": "ISU Linux and Nova GPU access reported; not yet used for project inference", "sources": []}
    for rel in all_refs:
        p = ROOT / rel
        if not p.is_file():
            raise FileNotFoundError(rel)
        manifest["sources"].append({"path": rel, "sha256": hashlib.sha256(p.read_bytes()).hexdigest(), "url": evidence(rel), "tracked_at_snapshot": subprocess.run(["git", "cat-file", "-e", f"{REV}:{rel}"], cwd=ROOT, capture_output=True).returncode == 0})
    manifest["pdf_sha256"] = hashlib.sha256(OUT.read_bytes()).hexdigest()
    original = subprocess.run(["git", "show", f"{DEMO_REV}:README.md"], cwd=ROOT, capture_output=True, check=True).stdout
    manifest["historical_sources"] = [{"path": "README.md", "commit": DEMO_REV, "sha256": hashlib.sha256(original).hexdigest(), "url": f"{REPO}/blob/{DEMO_REV}/README.md"}]
    (HERE / "SOURCE_MANIFEST.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(OUT)


if __name__ == "__main__":
    main()
