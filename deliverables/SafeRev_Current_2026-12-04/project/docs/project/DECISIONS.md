# Decisions, failed approaches and remaining choices

Project: **Can Language Models Understand What an Update Actually Changes?**
Checkpoint: October 10, 2026. This is an index of significant decisions, not a new
requirements list. Dated evidence and the original discussion outcomes remain in
[PROJECT_WORKLOG.md](../PROJECT_WORKLOG.md). [STATE.md](STATE.md) identifies what is
actually complete. Historical experiments do not establish current live availability.

## November 22 — Raw-vault retention decision

Retain raw operational bytes by content hash in a fixed private Supabase bucket, with
create-only uploads and exact readback before issuing a receipt. No overwrite, signed
public URL, anonymous access, automatic bucket provisioning or blind write retry.
A restrictive bucket policy composes safely with broader permissive Storage policies.
Operator credentials remain separate from the public projection reader; the adapter
has no source/collection/research admission authority. Campaign accounting includes
verification reads. Provider gateway behavior still requires actual-project tests.

## November 22 — Public release decisions

The user selected series delivery, public read-only access, redesigned Streamlit,
all four source families/core fields, free external hosting with idle wake-up accepted,
and a November29 target. Selected topology: Community Cloud read-only projection,
Supabase durable operations/object vault, lightweight collectors and finite Nova Slurm
analysis windows. This is additive scope; previous PARTIAL research outcome and gates
remain. No framework/backend rewrite or frozen artifact migration was authorized.

Separate the webpage, collection clock and GPU clock so queued work survives absent
GPU allocation. Proposed local windows06/14/22 Chicago are converted to UTC; actual
resource names, scheduler semantics and finite hashed operating bounds precede dispatch.
Authored deterministic controls exercise software only; actual source material cannot
use them or a generic gateway to bypass qualified runtime admission. Partial unknown
fields defer and preserve prior state; CAP cancellation never proves all-clear.

The public host receives a reviewed runtime-only export and a publishable/anon key.
Private operational writes/publication require separate operator credentials and CAS;
no raw attempts/queue permits are exposed through the projection. The initial SQL
migration deliberately covers only that public read boundary; the hosted queue/vault
must be implemented and tested before live collectors. Local SQLite proves reference
behavior, not cross-host durability or actual semantic accuracy.

## Settled decisions

| Decision | Why selected; alternatives and limits |
| --- | --- |
| Use the original project title; keep package `saferev` | User requested proper original naming. Renaming imports/storage merely for display would risk compatibility and does not improve research. |
| Keep the live application focused on single-alert evidence inspection | A working source/analysis boundary gives inspectable provenance before automatic revisions. The old Zone A/Zone B demonstration is retained as controlled testing infrastructure, not repeated as evidence of substantial real-chain progress. |
| Require all four source families | Current user scope requires NWS, FEMA IPAWS, transit GTFS-Realtime and WZDx. CAP-only pilot evidence cannot satisfy final transit/road revision coverage. |
| Separate manual application fetch from future continuous monitoring | Existing bounded snapshots do not represent complete feeds. The scheduled coding automation develops the project; it is not the future alert worker. Local worker/computer availability remains a real constraint. |
| Retain immutable raw captures and content fingerprints | Raw bytes enable provenance/replay. Including filesystem paths in fingerprints falsely distinguished equivalent records; normalized content plus agency URL now binds analysis while excluding transient paths. Duplicate public content can still have distinct source provenance. |
| Resolve explicit source-scoped identities conservatively | Earlier tuple lookup could cross source families. Current reference indexing includes source and sender/ID/time where available, rejects ambiguity/order/cycles, and reports missing context. Similar text/timestamps are insufficient evidence of a link. |
| Accept header-only CAP Cancel, not arbitrary bodyless alerts | Ten valid cancellations were previously excluded (103/113 parsed). Retaining identity/references yields 113/113 parsed and lifecycle evidence; there is no text body for single-alert analysis. Cancellation never implies road reopening or all-clear. |
| Separate lifecycle, current claim judgment and historical retention | V1 agents disagreed on seven Cancel claim-state categories because an unspecified target made PRESERVE vs DEFER ambiguous. V2 uses lifecycle-only NOT_ASSESSED for those cases and preserves v1 outputs; it does not manufacture retrospective consensus. |
| Use agent-produced silver for the final reference benchmark | User selected agents over required human annotation. Model consistency and independent contexts do not establish human gold or independent accuracy; same-family models may share errors. Client approval of this departure from the original kickoff remains unconfirmed. |
| Walk ancestors, not only direct references | Five locally resolved NWS pairs still reference absent older history through their parents. Two more have missing additional direct predecessors. Direct gaps block a proposal; older gaps remain explicit for bounded local review. |
| Preserve broad review groups as leakage guards | NWS VTEC cues distinguish event tracks but do not prove independent physical events. Six conservative groups keep related content together. Finer automatic regrouping was rejected without evidence; broad groups can combine distinct events. |
| Call the saved split exploratory | All 15 pairs had been inspected before assignment; the small test-named subset is IPAWS-only and lacks incomplete-context examples. Splitting after inspection cannot create an untouched independent evaluation set. Later fresh groups must be reserved before tuning. |
| Compare saved decisions separately from execution | Silver change prose is not explicit executable old/new values. Decision replay describes action differences with honest denominators; it generates no fresh predictions and reports no semantic accuracy or final-state correctness. |
| Introduce an expected-state adapter on fixtures only | The older executor lacked full expected-old-state guards. The adapter matches all claim fields immediately before applying one supplied replacement to a copy, rejects stale/replayed edits and exposes context. Real extraction/semantic approval remains absent. |
| Distinguish NOOP from PRESERVE and NOT_ASSESSED | Doing nothing does not prove a named claim remains true. Lifecycle-only non-assessment does not score current claims. Cancel claim denominators are zero; unsupported-mutation rate with no mutations is undefined, never zero by convention. |
| Exclude saved answers from fresh proposer inputs | Prior replay code loads labels; the separate packet builder rebuilds source evidence and curated questions without loading answers. Coordinator history is label-bearing and must not be inherited by a proposer. Questions are metadata, not extracted source facts. |
| Bind prompt, packet, schema, checker code and runtime | JSON Schema misses Pydantic cross-field validators. The candidate freeze also pins 16 local modules, validation versions and an exact inline task. Hashes support drift detection, not source authentication or model determinism. |
| Preserve failures and restrict retry | The proposed pilot allows one fresh-context transient execution retry before usable output, retaining the original. Invalid/refused/unwanted/semantically disputed results are outcomes, not reasons to resample until success. No silent model substitution. |
| Delay final runtime-provider selection | Existing local Qwen single-alert analysis and bounded Astra annotation access do not choose the final application's provider. Hosted credentials/cost/availability versus local performance remain Step 4 work. |
| Keep canonical finals and necessary historical evidence | Authorized cleanup removed disposable slide builds/caches, retained final light presentation and distinct historical reports/runs. Similar-looking evidence is not redundant when hashes/history depend on it. Environment/Git folders remain in place; code review uses symlinks. |
| Verify Step 1 sequentially and stop at closure | User authorized only eight Step 1 gates, one numbered task per scheduled run. Future collection, execution, monitoring and evaluation are requirements, not permission to start them. Final requirements Word export waits until 1.8 to avoid draft duplicates. |

## Verified difficulties and corrections

- **CAP classification:** the original parser rejected header-only Cancel along with
  malformed bodyless messages. Cancellation-specific normalization fixed that without
  fabricating incident conditions. Tests cover both permitted and rejected forms.
- **False reference recovery:** missing identifiers appeared in saved JSON only inside
  reference strings. Matching each primary feature's own sender/identifier/sent, with
  UTC-normalized instants, found zero actual recovered predecessors. Text search alone
  must not add nodes. Historical direct NWS/FEMA archive probes also recovered none.
- **Graph count bug:** an early completeness summary counted messages in large
  components instead of components. It was corrected and a three-message fixture added;
  the real saved graph still has no such path.
- **State/UI invalidation:** fingerprints, defensive copies and export invalidation
  prevent stale analysis or edited drafts from appearing current. Failed SQLite/model
  operations are surfaced rather than replaced with successful-looking output.
- **Typing mismatch:** Python 3.14's installed NumPy stubs conflicted with Mypy's 3.11
  target. A scoped Streamlit import skip retains strict checking of project code;
  bypassing all type checks was unnecessary. UI behavior uses AppTest separately.
- **Known semantic counterexamples:** full headline-as-deadline, wrong-location quote
  and unsupported PRESERVE can satisfy source-presence checks. Tests deliberately expose
  this limit; tightening substring checks cannot establish semantic support by itself.
- **Pilot draft test false positive:** a blacklist matched the word “annotator” in a
  generic schema description. The corrected test checks answer absence in the source
  packet while exact frozen schema identity rejects injected examples/metadata.
- **Pilot draft JSON identity bug:** Python equality treats `False == 0` and `True == 1`.
  Candidate preflight comparisons now use canonical JSON digests, with numeric-type drift
  regressions. Duplicate manifest keys are rejected, not silently overwritten.
- **Pilot review interruption:** an independent reviewer returned provisional passing
  code/input checks, then reached a usage limit before final document sign-off. No
  completion status or fresh proposer output was fabricated. Sub-step 1.2 stays open.

These are historical or deliberately demonstrated limits, not currently failing
software tests. The October 10 suite passes 200 tests. A passing suite cannot prove
that every bug, source failure or semantic error has been eliminated.

## Unresolved decisions and later prerequisites

- Client acceptance of silver-reference substitution; exact final runtime, provider
  limits/configuration and deployment/hosting (runtime choice explicitly deferred).
- Additive scope/validity/provenance contract and operation policy in 1.5; source-specific
  identity/order/duplicates/removal rules in 1.6. Do not infer that an incident resolved
  because its record disappeared from a bounded snapshot.
- Frozen counting/reservation/reference/baseline/metric rules in 1.7; actual data
  collection and reserved coverage in Step 2. Real quotes or synthetic chains cannot
  satisfy genuine-data targets.
- Persistent worker, idempotent jobs, review gate, revision ledger and four-source
  interface integration in Step 3. Existing fixture execution is insufficient.
- Historical incomplete ancestry and seven v1 disagreements remain unresolved.
  Unavailable service is a resumable blocker; capacity should be checked only when
  needed, without bypassing limits or assuming old quota errors still apply.

Current next action is **finish the 1.2 procedure-review gate**, not another archive
search, repeated demo, provider choice or benchmark run. Detailed acceptance and
commands are in [STATE.md](STATE.md).

## Context workflow decision — October 11, 2026

Keep one shared project record across chats, using the existing canonical paths.
Global continuity guidance checkpoints milestones and observed context pressure;
the separate handoff-resume skill verifies the saved record before continuing an
authorized task. Context percentages are heuristics only when usage is actually
provided, not estimates of account quota. Otherwise use milestone and pre-phase
checkpoints. A fresh chat is recommended when needed; creation still requires the
user's explicit instruction. This workflow changes neither the Step 1 gate nor the
five-hour automation. It avoids duplicate records, repeated work and unsupported
claims that context limits or background execution have been removed.

## Delivery revision — October 11, 2026

After the user resumed in response to the concrete delivery proposal, preserve v1
unchanged and use a separately reviewed v2 bootstrap with one designated Node file
read, byte/string SHA-256 validation and bounded memory-only displays. This avoids
manual transcription and tool-output truncation while retaining exact task/source/
schema bytes, Astra medium, fresh context and v1 retry/output rules. The initial
uninvoked draft and earlier dispatch blocker remain preserved. V2 changes the tool/
delivery boundary and is not an unchanged inline v1 run or enforced sandbox.

One raw response and all five structural outcomes are preserved; encrypted local
arguments leave actual dispatch/isolation unverified. Quote presence and five APPLY
proposals do not establish semantics. The current next gate is separate 1.4 silver
semantic review, superseding the October 10 next-action statement above.

## Additive contract boundary — October 12, 2026

Keep the legacy Claim/executor/adapter and frozen code closure unchanged. Put the
new versioned scoped contracts in `claim_contract.py` with read-only validation/
diagnostics and generated artifacts. A legacy projection would discard geography,
sub-entity/time/source context and expected snapshots, so compatibility reports loss
rather than inventing scope or wiring execution. PRESERVE/NOT_ASSESSED cannot inherit
semantic meaning from executor NOOP.

Use explicit unknown bounds/scope reasons; missing predecessor keys need not invent
raw checksums/version identities. Independent review requires peer proposals and
replacements to enter collision diagnostics and direct-reference matching to be
one-to-one, rejecting ambiguity/unmatched records. Half-open structural interval
comparison is a declared diagnostic convention; source endpoint semantics, aliases
and true semantic duplicates remain 1.6 policy work. Context evidence establishes
contract behavior, not real-data semantic correctness or execution permission.

1.5 definition/validation is complete; current next gate is 1.6 source-specific
policies, superseding earlier next-action notes without rewriting their history.

## Source policy definition boundary — October 12, 2026

Step 1.6 specifies future version-aware relationships without changing existing
parsers/linkers. Preserve originating CAP identity separately from carriers; a
malformed CAP reference must not become an identifier-only edge in future handling.
Keep raw alternatives on tied clocks, disjoint transit windows and road/lane/direction
scope. Snapshot order describes observations, not verified semantic chronology.
WZDx 4.0 accuracy/relationship fields cannot inherit current 4.2 verified-boolean
semantics. GTFS communication/impact fields take precedence over active_period when
present; unsupported bindings cannot prove those fields absent. All disappearance,
expiry and lifecycle observations retain unknown incident-resolution meaning.

Definition gate 1.6 is verified with independent silver review and bound examples;
next is 1.7 evaluation protocol in a separate run. Integration/collection/execution
remain future work, and the 1.5 half-open diagnostic convention is not promoted to
a universal source endpoint rule.

## Later evaluation definition freeze — October 12, 2026

Preserve the v1 evaluation document and hash receipt; later amendments require a new
version with parent hash, reason and disclosure of already-seen results. Source pair
coverage differs from canonical update-task scoring; mirrored carriers and multiple
CAP reference edges cannot supply independent repeated task weight. All existing raw
evidence is exposed/development-only. Reserve screened connected groups with the
frozen salt/byte encoding/parity before semantic inspection/tuning; quarantine mirror
ambiguity and invalidate confirmatory claims on prohibited postfreeze leakage.

Two blinded fresh reference passes produce silver; unresolved targets remain excluded
with counts and failures, not forced consensus. Track INACTION baseline separately
from supported PRESERVE; CONFIRM support differs from semantic mutation. Closed
reference inventories imply ABSENT for extra ADD IDs; incomplete inventories retain
UNKNOWN. Intended and applied outcomes, rejection and failures have separate fixed
denominators; zero denominators stay undefined. Group means and delay percentiles
are fixed in v1. Runtime/provider/configuration and method implementation remain
future execution gates, so a verified definition does not mean a runnable study.
Next is 1.8 closure/export in a separate run; no later project stage is authorized.

## Step 1 closure boundary — October 12, 2026

Independent artifact reproduction and Word fidelity review, current software checks
and inspection of every rendered final page satisfy Step 1 closure evidence. Preserve
all limits: original proposer isolation UNVERIFIED, bounded silver judgments only,
missing older ancestry and unmet later coverage, no independent semantic accuracy or
real execution. Keep one maintained Markdown requirements source and one final Word
export. Delete the completed development automation after final acceptance is recorded;
do not start another stage or select a provider. Next project work requires a new
user instruction. The submitted Week 6 report and prior artifacts remain unchanged.

## SEQ3 organization boundary — October 13, 2026

The user selected preservation of frozen paths and globally installed skills, then
approved implementation of the local organization plan. Group only movable
maintenance guidance in docs/maintenance/ and use docs/FOLDER_MAP.md as the single
navigation index for physically retained evidence. Preserve original filenames,
archive contents, requirements/Word bytes, submitted reports, raw captures, database
history and frozen source modules. Historical path receipts remain unchanged; the
new organization manifest records their current maintenance-document locations.
Remove only the approved Finder metadata, Ruff cache and generated source egg-info;
installed distribution metadata remains in the existing virtual environment.
Organization does not authorize Step 2 collection, external transfer or deployment.

## Step 2.2 scheduling and capture boundary — October 13, 2026

User authorizes the Step 2 in-chat five-hour continuation, matching Step 1, and current
2.2 implementation. Keep one numbered gate per run, retained partial progress, quiet
unchanged blockers and deletion after actual closure; Steps 3–4 remain excluded.
The worker uses new cohort stores and never mutates legacy closures/history. Definition
card is disabled; live cards are additive, explicitly bounded and verified after later
prerequisites. The 15-minute polling default and seven-day/4-GB/5,000-request ceilings
are conservative collection limits, not deadlines, quota reductions or always-on claims.
Raw captures are stored independently of semantic processing; unresolved identity,
static feed, mirror and clock context cannot supply eligible reserved examples.
Capture job locks use Unix flock with process-death release; current macOS is verified,
Linux intended but not tested, Windows unsupported. Unknown traffic on interrupted or
transport-failed requests keeps conservative reserved-byte charges. Complete snapshot,
source-clock/schema and model/runtime judgments remain downstream gates. Reserved
reference production must honor the frozen method/input-transform prerequisite even
if it reveals a dependency beyond Step 2; no silent scope expansion is permitted.

## Step 2.3 CAP structural checkpoint boundary — October 13, 2026

Implement full CAP element context and strict references in a separate module;
leave the frozen single-language parser and ID-fallback inspector unchanged. Raw
byte input is the trust boundary: re-decode it rather than revalidate a potentially
edited normalized record. Retain all element associations, attributes/text/tails
and original raw hashes; source bytes preserve lexical details not present in the
parser view. Empty time elements remain invalid instead of triggering missing-field
defaults. Issuer identity differs from carrier identity; source/stream namespaces
prevent automatic cross-carrier joins. Exact duplicate versions keep every capture
and the union of metadata gaps, avoiding last-write provenance. Declared cycles are
explicit even when one edge violates time order; do not silently prune the bad edge
and advertise the other as clean lineage. Identity/time-order candidate status and
supplied metadata completeness do not mean full policy/XSD/profile or benchmark
eligibility. Keep 2.3 open for those boundaries plus transit/road implementations.

## Narrow offline reference prerequisite exception — October 16, 2026

The human explicitly answered "Approve the narrow offline prerequisite work" to
the saved decision in outputs/step2_closure_assessment_v1/. This permits offline
implementation/review only of the method/input-transform prerequisites needed
before reserved reference production. The exception does not permit opening
reserved material, invoking models, selecting final runtime/provider, executing
real-data claims or general Steps 3–4 work. Original frozen evaluation protocol
bytes and its dependency/coverage/reference gates remain intact. Authorization
receipt: outputs/scoped_packet_prerequisite_v1/authorization.json.

The first boundary is authored-fixture-only and explicitly does not prove raw-field
derivation, source authenticity or clean role isolation. It is not a completed
method freeze. Revalidate model instances directly under revalidate_instances=always
at this boundary: dumping first can silently discard unknown unchecked-copy extras.
Retain the draft finding/regressions; do not retroactively call the draft validated.


## October 16 — Integrated delivery authority

User approved software-first delivery with benchmark work alongside, bounded existing
local Ollama/qwen3:4b, guarded isolated research replay, finite campaign approvals,
hourly existing-chat continuation, and removal of account usage checks/percentage stops.
Research quotas/freezes/isolation remain; execution permission stays outside model
output. No downloads, hosted charges, deployment, GitLab or Week 6 report changes.
Software usability and research readiness are separate gates; overall project closure
ends the existing automation. This supersedes earlier stage and quota-stop policies.

## October 16, 2026 — Planned research server and GPU target (design draft only)

The user intends to request GPU/server access and cloud access if needed, and asked
that independent design DraftV2 incorporate this direction. Plan a private research
server/GPU environment, preferably co-locating app/worker/storage/inference, subject
to the actual institutional allocation or scheduler. Contact route: client first,
Dr.Mitra if suitable resources are unavailable. Hardware/VRAM/hours/accounts are not
yet granted; no provisioned server, deployment or purchased cloud is implied.

Preserve the local Streamlit/SQLite implementation as the baseline. PostgreSQL is
conditional on a demonstrated shared/multi-host need; model/runtime choice and
concurrency require a measured development pilot on allocated hardware before freeze.
Cloud use requires a concrete need, data/access plan and approved bounds. Additional
compute does not relax source coverage, protected data, independent references or
semantic gates. Artifact: output/pdf/Creative_Component_Design_Draft_V2.pdf; authoring
and exact original/new hashes: outputs/design_v2/BUILD_RECEIPT.json.

## October 17 — Preserve executed driver; lint active draft authoring

Retain the executed lossless_input_v4 driver bytes with one exact-file Ruff E501
exception rather than rewriting an already-run experiment. Other rules remain active.
Format the two active draft authoring builders with exact originals retained; preserve
nonimport AST and generated artifacts. No directory-wide lint exclusions or weakened
application tests. Presentation gets a UI owner with explicit old-path compatibility;
core/frozen modules remain unmoved pending dependency and source-pin mapping.

## October 17 — Close R1 with pinned-core retention and reproducible baseline

Choose physical UI grouping and complete feature ownership mapping, retaining existing
core paths. Evidence-bound sibling hashes, model lock root and schema resources make
a bulk migration unnecessary risk. Future moves require a feature benefit, exact
impact map and additive source-identity handling. Folder tidiness cannot justify
rewriting a frozen protocol or saved attempt.

Adopt inspected retained compact/native/reproduction code and draft artifacts into
the development checkpoint with failures and unfinished status intact. Qualify the
source baseline using an isolated staged-tree export and existing environment; do not
call this a fresh wheel install, semantic validation or campaign approval. R1 closure
unblocks R2 chain/change design, not reserved access or benchmark release.

## October 18, 2026 — Accepted week-one scope

The user selected a usable local release plus bounded study in seven days with a
24-active-hour planning budget. W1–W7 and full/partial gates are in the week-one PRD;
original full-project research targets remain open. Use LLM annotation and separate
LLM verification in new documents; neither model agreement nor tests prove semantic
accuracy. No human annotation dependency was introduced. Preserve historical terms
and frozen protocols. Existing five-hour heartbeat continues in this chat, with
manual resumes for random availability. Fixed timestamps and consumed budgets live
in shared state/worklog and cannot reset across wakes.

## October 18, 2026 — Approved bounded runtime recovery

User explicitly approved the linked WEEK_ONE_RUNTIME_RECOVERY_PROPOSAL_2026-10-18.md:
9 qualification /95 study /104 total, two new fixed cases, context4096/output256.
Preserve original contracts and five consumed attempts; append a revision. Both new
cases must complete two stages; stop on failure. Study12 authored+up to3 real; no
other acceptance waiver. This supersedes old8/96 instructions, not original evidence.

## October 19 — Approved180second timeout experiment

User approved WEEK_ONE_TIMEOUT_DECISION_2026-10-19.md after the90second recovery
stopped. Explicit same-packet experiment repeat, at most4calls,10/94/104cumulative
caps retaining six old reservations. New experiment identity permits only this
repeat, no automatic retries.365second job bound, stop on first failure. Study
phase3→5hours, contingency3.5→1.5,24total unchanged. Prior failures/gates retained.

### October 19 — Separate domain assessment admission, without execution

Use a versioned external DomainPermit and full-envelope-bound job artifact in the
existing ResearchStore. Preserve legacy real-packet denial and legacy job identities;
ordinary workers skip domain jobs. New domain entry is deterministic software-only
while actual model qualification is stopped. It never treats simulated judgments as
LLM evidence or converts observed order into declared direct ancestry. Apply remains
false; invalid APPLY mappings are retained failures, not rewritten to DEFER.
Current valid context-limited walkthroughs explicitly defer through both stages.


## October20 — Explicit operational/semantic separation and ask-and-continue

The user replaced quiet idling on consequential blockers with concrete decision
prompts followed by useful independent work. Do not repeat unanswered questions or
failed experiments. The user approved O1's assessment-only qualification criterion:
complete schema-valid supplied-ID-bound rejected annotations can receive separate
verification and count as operational judgments; unchanged execution guards still
reject unsupported operations. Four O1 calls completed, all12cumulative qualification
slots consumed;0study. Semantic/model agreement is not correctness.

The original frozen source protocol permits missing older ancestry for bounded
local pairs. Implemented current index/group/receipt/adjacency/source-policy proof;
one actual saved development pair passed without extra source exposure or collection.
This does not promote global benchmark counts or create execution permission.

A measured larger verification payload exceeds current character limits. The user approved
P1 offline lossless preparation only; further inference needs a concrete decision. No truncation, silent limit change, extra inference, installation
or budget reset is authorized by preparation; current execution status is canonical
worklog/state. No original research criterion or failed protocol was erased.


## October20 — P1 exact input sizing and approved Q2

Lossless JSON tables solve the20000character overflow, but measured real payloads
5009/5491tokens cannot fit4096. No inference was used to establish this. User approved
WEEK_ONE_CONTEXT_QUALIFICATION_PROPOSAL_2026-10-20.md: bounded new8192/512/180s
assessment-only experiment, real pair first then exposed unchanged control; max4calls,
prospective16qualification/88study/104total, stop first operational failure. Requires
exact full-input preflight/pinning and preserves all old failures and execution guards.
This is neither new runtime qualification by assertion nor study-dispatch permission.


## November 23 — Shared ledger and retained transfer, without Nova integration

Reuse one OperationalLedger implementation for isolated SQLite and private PostgreSQL
rather than maintaining divergent annotation/recovery/application policies. Add only
a small parameterized SQL adapter and optional operator driver. Keep the existing
public API/export and research paths separate. PostgreSQL server time owns its leases;
serialized write transactions and prior fields/scope checks guard finalization.

Intake transfer retains an immutable receipt and the original row, atomically with
observation/job persistence. TRANSFERRED is ownership bookkeeping, never model
admission. Repeating the same transfer after a lost commit acknowledgment reads the
retained receipt; it cannot start inference. Verify exact raw/source normalization
before transfer. Old interrupted WorkItems without a retained prior scope fail closed
and require review; do not invent missing context or resample successful stages.

Direct PostgreSQL is a trusted non-Nova operator boundary only. Future outbound HTTPS
worker transport is still open. Do not use this component to connect SSH, Slurm or
cluster jobs while the user's exclusion applies. No actual cloud migration or model
execution is implied by local PostgreSQL-WASM test success.


## November 23 — Source carriers precede operational intake

Add pure bounded batch preparation rather than fetching from the public webpage or
calling legacy source/capture network APIs. Preserve missing NWS CAP bodies as context
requirements and retain IPAWS carrier/derived-UTF-8 links explicitly. Source-order
prefix limits and malformed/omitted accounting are visible; no valid-looking record
is invented to fill a failed row. Use external manifest pins and source reparse for
private bundle recovery, without changing frozen research contracts/parsers.

Retain all private objects/provenance before enqueue and preserve partial transfer
in a new fsynced journal. This spans Storage and PostgreSQL without claiming a single
atomic transaction. Lost acknowledgments remain pending/failed evidence; no hidden
retry or cleanup. Ordinary `continue` does not supply exact live-campaign endpoints,
windows/aggregate approval or select cloud resources. Continue independent local
software, keeping actual collection/model/deployment unactivated and Nova excluded.


## November 23 — Finite CPU collection is separate from model/Nova scheduling

Preserve the existing four-root v2 guard. For intermediate15minute checks add a named
fast subset adapter using its pinned transport/decoder/worker with explicit IPAWS skip
and exact three-root allowlist; full cycles still use the original entry. This meets
selected root cadences without extra archive requests, forged responses or altered
frozen bytes. Child CAP and Storage requests remain outside the root-only manifest.

Reserve full worst-case campaign capacity before dispatch and do not refund uncertain
work. Skip missed windows, never replay terminal windows, and block on unresolved
expired ownership. Bind/re-derive exact cycle scope before charging. Final results
report actual stored EXPIRED status rather than an optimistic earlier return value.
Decoder-emitted bytes are taken from retained decoder receipts, independently of an
HTTPX client buffer that can discard a failed prefix. Preserve both byte layers.

Actual root operation requires a matching central PostgreSQL project and persistent
private capture filesystem with exact external approval pins/live opt-in. SQLite and
authored approval are offline-only. No permanent schedule is installed, no actor can
auto-create approval, and no model output authorizes collection/execution. An ephemeral
hosted collector still needs durable raw export integration; this increment does not
claim that target complete. Nova remains excluded by current user scope.
