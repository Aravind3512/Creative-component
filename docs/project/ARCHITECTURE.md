# December 8 — Public historical-response presentation

Existing feature-oriented src layout is retained. ui/experiment_results.py owns
Pydantic validation and read-only rendering of specs/public_experiments_v1.json,
packaged by existing specs/*.json resource rules. It reads no research DB/capture
and imports no model provider or worker. The curated O1 authored-case presentation
contains actual retained model responses, exact result/envelope hashes and immutable
GitHub provenance. It is independent of PublicSnapshot qualification, with explicit
historical labels and unchanged-state validation; it grants no publication/admission.
ui/unified.py owns the modern shared shell, seven existing pages, historical-results
default and original demo/method views. Both streamlit_app.py and public_app.py import
it; legacy_public_app.py and the minimal export retain prior ownership. Explicit
local snapshot takes precedence in auto mode; explicit backend modes select one source.

Offline frontend CI: .github/workflows/saferev-ui.yml. Focused command is the seven
UI/monitor/source/publication/ablation test files listed there,83tests locally. Full
pytest and global strict/lint remain required and report existing main debt separately.
No framework migration, new service, inference activation or collector schedule change.

# December 4 — Verified current package and check baseline

outputs/local_release_v6 is current. It packages182runtime/guide files and168module/
resource entries, exact hashes in source_manifest.json and verification.json. Offline
regular install and installed pipeline/evaluation/public AppTest pass with actual
HTTPTransport construction forbidden. This supersedes earlier local v5 packaging,
without altering old releases. Final full1628pass/1platformskip/21subtests; strict
Mypy147source files and maintained Ruff pass. Actual inference coordinator/finite
Storage campaign admission, managed service and Linux target evidence remain open.
Full report: docs/project/LOCAL_CODE_FINALIZATION_2026-12-04.md.

# December 4 — Bounded child collection and local composition

operations/child_campaign.py and child_capture.py own additive finite NWS child
admission/reservations/transport/evidence. Pins bind current child/selection/root/
collection/decoder bytes; separate root and child approvals must have matching material
modes. Actual transport requires project-bound PostgreSQL, explicit destination/window
and live opt-in; no live CLI is added. Unknown reservations stop further child dispatch.
Migration006 is inert preparation, not an applied hosted change. Shared parent database
transactions/advisory locking and server clock serialize actual reservations.

root_context.bind_root_family_context is the generic exact terminal carrier binder;
bind_root_context remains NWS-specific. root_prepare binds retained parent material
approval and independently terminal child receipt before returning a PreparedBatch.
Family preparation remains independent. pipeline-demo is an offline MockTransport-only
controller→child→bundle→local queue→authored revision→projection command. It uses a
fixed capture clock and actual local queue lease clock. No hosted Storage is simulated
as deployment. Existing handoff/vault/intake APIs retain their explicit finite-caller
admission prerequisite. No frozen capture/research network API is modified.

model_io is pure request/response machinery; it neither selects a transport nor
qualifies/adopts a runtime. Real worker admission remains disabled. Strict response
parsing retains bounded envelope bytes before validation and exposes terminal vs unknown
completion to a future qualified coordinator. Verification omits annotator reasoning.
revision/evaluation_demo executes existing five methods only on four authored fixtures,
uses actual catalogs/offline states and existing structural scorecards; no benchmark
freeze/reference production/admission or model dispatch is added.

Commands from repo root, new destinations only:
- .venv/bin/python -m saferev.operations pipeline-demo --output /private/tmp/NEW_PIPELINE
- .venv/bin/python -m saferev.revision.evaluation_demo --output /private/tmp/NEW_EVALUATION
- SAFEREV_PGLITE_PREFIX=/private/tmp/ISOLATED_PREFIX .venv/bin/python -m pytest -q -p no:cacheprovider
- .venv/bin/ruff check --no-cache src tests
- .venv/bin/mypy --no-incremental --cache-dir=/dev/null src/saferev

New ownership stays within existing operations/revision feature boundaries; no layout
migration. All new actual activation needs separate finite approval and target evidence.

# Architecture and execution reference

## November 23 — Finite controller runtime package

outputs/local_release_v5 is current:170runtime/guide files,158package modules/resources
with exact wheel/source hashes. Source archive includes the thin operator script and
migration005; the public-only export remains separate/unchanged. Offline regular target
install and installed module origins pass. Corrected smoke forbids actual HTTPTransport
construction while permitting mock-backed controller clients; earlier all-client denial
and its failure logs remain. Eight bundle roundtrips, authored history and campaign
PENDING public AppTest pass. Existing .venv unchanged; current macOS dependencies reused.
Clean Linux/real services remain unverified. README/verification.json give commands,
actual outcomes/limits and exact source/wheel pins. Historical packages are preserved.

## November 23 — Finite root controller

operations/campaign.py owns immutable proposed scope, fixed four-root/query contracts,
UTC15minute slots/6hour archive cadence, absolute <=7day end, generated cycle hashes,
explicit aggregate bounds and controller/guard/worker/decoder pins. campaign_store.py
owns shared reservation/finalization rules with isolated SQLite authored ledger and
private PostgreSQL adapter using existing operator transactions/advisory serialization.
Migration005 prepares private schema/grants/RLS only; no actual migration occurred.
PostgreSQL server clock owns leases. Atomic worst-case reservation is never refunded;
observed request/transport/decoder counts are separate. Missed/budget-blocked/terminal
windows never replay. Expired unresolved work blocks dispatch for explicit inspection.
Stored cycle identity/scope/clock are re-derived from the retained plan before charge.

campaign_capture.py owns one-cycle execution. Authored mode requires exact MockTransport;
actual mode requires explicit live opt-in, external plan/approval hashes, project-bound
PostgreSQL and the reviewed persistent capture destination, using the system clock.
Admission metadata is copied byte-exact into the private run before dispatch. The file
entry checks pins/resources before connecting the database; no function creates live
approval. Four-root cycles use unchanged capture_guard v2. The named fast-subset path
reuses its pinned _Transport/_Decoded and CaptureWorker, seeding only non-due IPAWS skip
state plus an exact GET/unique-three-URL wrapper. Frozen source files are not altered.
This deliberate private API dependency is pinned/fails on drift; do not silently repin
old campaigns. Capture wall alarms and partial/raw receipts are preserved.

campaign_demo.py owns review-file output and a no-network fixed authored controller-to-
queue walkthrough. CLI: propose-campaign (review files only), campaign-demo (seven mock
root requests, three unique PENDING versions, missing NWS body context, no model stage).
scripts/run_collection_campaign.py is a thin explicit operator one-window entry, not a
trigger/service installer. It is excluded from the public runtime. Helpers do not
perform CAP-body fetch, semantic source admission, Storage transfer, enqueue or publish.
The authored demo separately binds its owned receipts and prepares the local queue.

Live execution supports a reviewed persistent CPU capture filesystem + private database.
Ephemeral hosted-worker raw export is not implemented; root-only scope explicitly has
zero Storage requests. NWS child-body campaigns and actual transfer/publication need
separate exact admission. No Nova, SSH, Slurm or model work. Tests cover local/actual
PostgreSQL-WASM state transitions, v2 full/fast mock capture, decode failures/interrupts,
RLS, server clock, rollback and unknown commit. Real target TLS/gateways/concurrency and
Linux installation remain unverified. Evidence: outputs/finite_controller_v1/.

## November 23 — Corrected collector runtime package

outputs/local_release_v4 is the current local operator/runtime export:164runtime/guide
inputs,154package resources with exact wheel hashes. Offline regular target install
and installed-module origins pass. Its smoke round-trips eight private collection
bundles against external manifest hashes and renders collection preview/history with
actual HTTP construction forbidden. Optional PostgreSQL driver is not installed;
current macOS dependencies are reused, existing .venv unchanged. Clean Linux/target
services remain unverified. local_release_v3 is retained as the pre-snapshot-fix build
candidate, not the current package. Public_runtime_v2 is unchanged. README/verification
in local_release_v4 contain exact source/wheel hashes and reproduction instructions.

## November 23 — Bounded collector preparation and provenance handoff

Feature ownership stays in operations/. collection.py is pure source preparation:
canonical four-root endpoint metadata, admitted bytes and aware collection clock;
strict duplicate-key/nonfinite JSON; at most20selected records. It imports only the
pure URL validator from the retained nws_body module, never its network worker.
NWS requires selected current source-advertised CAP bodies with URL/identifier and
available sender/time agreement; missing bodies remain explicit context requests.
IPAWS records retain their original JSON carrier and explicitly derived UTF-8 body;
conflicting encoding declarations reject without repair. GTFS/WZDx observations bind
complete bounded snapshots; selectors preserve original protobuf entity positions.
Duplicate IDs outside the prefix still reject. GTFS differential/malformed snapshots
fail as a whole through the existing parser; WZDx/IPAWS row failures remain isolated.

BatchManifest retains supplied-body hashes/clocks, raw BlobRefs, selected-row outcomes,
selectors/transforms and omitted counts. No format/source binding grants authenticity,
benchmark eligibility, model or execution permission. Caps:20MBroot,1000NWS/IPAWS
carrier rows,10000GTFS/WZDx records,5MB/body and20MBaggregate supplied NWS bodies,
5MBmanifest. write_bundle creates a new private directory, fsyncs object/manifest
files and retains a partial directory on failure. read_bundle requires an external
manifest SHA, reparses original bytes and rejects altered/extra/missing/symlink objects.

validate_batch returns its independently rebuilt private snapshot; writer/handoff
use it so caller-owned mutation during I/O cannot alter validated input.
handoff.retain_prepared_batch verifies all objects and immutable provenance manifest
before enqueuing PREPARED rows. Exclusive fsynced JSONL journals retain each pending/
acknowledged step and failure type, without provider exception prose/credentials.
No retries, replay, deletion, batch claiming or cross-service atomicity is implied.
At most21source objects +1manifest,66Storage requests +20enqueue RPCs; later transfer
and publication are separate campaign charges. The manifest/journal provides private
provenance-to-intake receipts, not a new public source/provenance endpoint.

collection_demo.py owns authored envelopes and the new `python -m saferev.operations
collection-demo --output <new-directory>` entry. It produces eight private bundles,
isolated local SQLite catalog/control stages and public.json with zero actual
collection/model calls. Internal/public UI/source/research paths remain intact.
Tests: test_operational_collection.py, test_collection_handoff.py and the expanded
PostgreSQL integration. Evidence: outputs/operational_collection_v1/. Live acquisition
must still use admitted capture_guard v2 four-root cards; scheduling/controller,
source-policy/research gates and actual cloud/Nova activation are separate and open.

## November 23 — Current minimal public export

outputs/public_runtime_v2 contains16allowlisted runtime/config files and its exact
EXPORT_MANIFEST.json. It is distinct from the full private project and operator wheel.
The exported app boots empty using only its exported modules; hashes match, actual
HTTP construction is forbidden during smoke, and store/PostgreSQL/worker/vault/intake/
handoff/publisher are absent from imported modules. No data/credentials or deployment.
Reproduction script and result: outputs/public_runtime_v2_verification/.

## November 23 — Refreshed local runtime package v2

outputs/local_release_v2 adds the shared database/PostgreSQL backend, handoff and
migration004 to the earlier runtime packaging.162runtime/guide files and152package
modules/resources match exact wheel bytes. The optional psycopg extra is declared;
no driver is imported/installed merely to use the authored/local/public workflow.
Regular offline target install, installed-module origins, eight authored versions and
public empty/preview/history AppTests pass with actual HTTP construction forbidden.
Source_manifest pins the exact source alongside the base696131a checkpoint; this
package is a runtime export, not a research/context transfer. Existing .venv is unchanged;
clean Linux/dependency and actual PostgreSQL connections remain unverified. Older
artifacts retain their bytes. Commands/hashes/limits: outputs/local_release_v2/README.md.

## November 23 — Private source handoff orchestration

operations/handoff.py composes existing boundaries for one admitted source/lease at a
time. retain_source reparses exact selected bytes before any I/O, calls put_raw for
create-only upload/exact readback, then HostedIntake.enqueue. It returns the retained
vault/intake receipts and never deletes an orphan after an enqueue failure. transfer_source
revalidates a lease, uses read_raw for hash/length-verified bytes and invokes the
PostgresStore atomic transfer. Neither function claims a batch, retries a call, grants
model/source authority, publishes a result or schedules work. Credentials stay private.

Source acquisition/context policy and aggregate campaign bounds remain caller gates.
NWS requires an actual retained CAP body, not its root JSON stub; IPAWS CAP input does
not replace separately retained carrier provenance. GTFS/WZDx use complete bounded
snapshot bytes and a unique selected native identity. No new fetch path bypasses
capture_guard v2; polling/activation integration remains open. Actual capture inference
continues to be denied. No Nova/SSH/Slurm work is performed.

Tests/test_operational_handoff.py covers validation before requests, bad object denial
and lost enqueue acknowledgment without automatic retry/deletion. The PostgreSQL test
now composes two authored versions in each family through mocked Storage/REST transport
and actual SQL, duplicate detection, atomic transfer, shared authored worker, final
catalog and sanitized JSON readback. Production network/managed services remain unrun.
Evidence: outputs/private_handoff_v1/.



## November 23 — Shared private execution ledger

`operations/store.py` now owns OperationalLedger business rules and the existing
OperationalStore SQLite backend. `operations/database.py` defines the small typed SQL
boundary; `operations/postgres.py` adapts those same statements to parameterized
Psycopg PostgreSQL. No frozen research module or persisted research schema changed.

Reviewed preparation migration `deploy/supabase/004_private_execution.sql` follows
002/003 and creates the private observation/identity/catalog/job/stage/receipt tables.
RLS and revoked public grants keep these outside the public API. Existing service-role
access is retained; no role, credential, migration or actual cloud connection is created.
The optional `saferev[postgres]` extra is operator-only. Environment inputs are
SAFEREV_OPERATIONS_DATABASE_URL and SAFEREV_OPERATIONS_CA_FILE; the latter must name a
trusted existing CA file. Verified TLS, ten-second connection/statement timeouts,
five-second lock timeout and explicit transactions are enforced. Constructor validates
existing schema/engine markers, never provisions storage. No automatic retry occurs.

Write transactions share a PostgreSQL advisory lock; reads use a repeatable-read
snapshot. PostgreSQL owns execution lease expiry and analysis time. Raw stage responses
remain binary, capped at128000bytes and retained before validation. Completed stages
can resume; uncertain completion blocks dispatch. Final catalog/result writes are
atomic and compare both prior field digest and prior scope. WorkItem.prior_scope is
private retained input; legacy interrupted items without it require explicit review,
without migration, repair or resampling. PublicSnapshot v1 is unchanged.

PostgresStore.ingest_intake revalidates IntakeLease and reparses selected CAP/GTFS/WZDx
identity from exact raw bytes through operations/domain.verify_raw_observation. One
transaction retains the observation, optional deduplicated job and transfer receipt,
then advances the existing intake row to TRANSFERRED. No row/raw deletion occurs.
Lost commit acknowledgment is resolved by reading the same immutable receipt with the
same source binding; no inference is performed. Direct captured-source ingest is denied.
The intake lease/receipt still grants no model authority, and process_item continues
to reject OPERATIONAL_CAPTURE inference. AuthoredControl remains a software fixture.

This is a trusted operator database backend, independent of Nova. The agreed future
outbound HTTPS worker transport is not implemented or changed by this increment.
SSH, Slurm, cluster scheduling and GPU qualification remain excluded by the user.
Public UI/export never imports this backend or its credentials.

Verification: tests/test_postgres_operations.py executes actual migrations/shared
Python behavior through tests/operational_postgres_bridge.mjs in disposable PGlite.
Set SAFEREV_PGLITE_PREFIX to a directory containing @electric-sql/pglite0.5.17 and run
`.venv/bin/pytest -q -p no:cacheprovider tests/test_postgres_operations.py
 tests/test_postgres_boundary.py`. Without that explicit optional test runtime the
PostgreSQL integration cases skip. The bridge uses stdio and no listener. Actual
Psycopg wire/TLS, Supabase gateways, managed permissions and simultaneous sessions
remain unverified. Evidence: outputs/hosted_ledger_v1/. No source/model/registry calls.


## November 22 — Refreshed local runtime package

outputs/local_release_v1 contains source archive, wheel, exact source manifest and
regular-install smoke evidence for current operations/UI/intake code.149package code/
resource files match exported wheel bytes.158runtime/guide files are allowlisted in
the source archive; data, registries, saved answers, credentials and Git state are
excluded. This is a runtime artifact, not a full project/handoff transfer. The full
private repository retains canonical context and evidence at their original paths.

Build uses retained setuptools84.2.1 offline in a disposable target, without changing
.venv. Installed package paths, eight authored versions and public empty/preview/history
AppTest pass with HTTP-client construction forbidden. Dependencies reuse current macOS
versions; fresh Linux/dependency checks are unrun. Commands, pins and source/wheel
hashes are in its README/verification logs. Minimal public-only export remains separate.


## November 22 — Private hosted intake preparation

operations/intake.py and deploy/supabase/003_private_intake.sql own retained observation
transport, separate from the execution ledger. Source binding hashes include the
validated observation excluding collection time and the strict raw BlobRef. Enqueue
requires existing private Storage metadata, rejects conflicting retained source views,
and counts repeated presence. Raw byte readback and finite source/transfer admission
remain caller prerequisites; metadata alone is not byte proof or research authority.

The private schema has no anonymous/authenticated access. Service-only RPCs enqueue,
claim up to20records, inspect and release. PostgreSQL timestamptz identity preserves
microsecond source time. Row locks/SKIP LOCKED and server-clock30minute leases support
exclusive intake handling and expired-lease recovery. This is not model-stage recovery:
IntakeLease has execution_authorized=false and cannot replace WorkItem/host permits.
There is no destructive acknowledgment; migration004 now adds atomic retained
transfer into the shared execution/catalog ledger described above. No public UI/import/export changes. Construction makes
no network call; requests have explicit byte bounds, no redirect and no blind retry.

Tests: tests/test_operational_intake.py; representative PGlite Storage/RPC checks in
outputs/hosted_intake_v1/. Actual Supabase REST, Storage bytes and concurrent sessions
are unverified. deploy/NOVA_READINESS.md records the user's local-continuation choice
and explains SSH readiness separately from finite qualification/job dispatch.

## November 22 — Private raw-vault boundary

operations/vault.py owns operator-only content-addressed raw-byte I/O to the fixed
Supabase saferev-raw-v1 bucket. BlobRef binds a strict SHA256 and length (0–20 MB);
VaultReceipt distinguishes existing, created/read-verified and conflicting/read-verified
objects. Existing/corrupt bytes are never overwritten. One new object uses at most
one POST and two GETs; redirects and write retries are disabled. The current bounded
HTTP decoder caps readback to the declared object size, including compressed content.
operations/operator.py centralizes canonical-host/service credential validation for
vault and publisher. Neither module is imported by public UI or its runtime export.

Migration deploy/supabase/002_private_raw_vault.sql checks the existing managed Storage
RLS boundary and exact private bucket settings, then installs a restrictive denial for
anonymous/authenticated roles on this bucket. It preserves access behavior for other
buckets and existing service-role bypass. No migration/transfer was run against a
real project. Tests use mocked HTTP and representative Storage SQL tables in PGlite;
actual gateway/object storage, provider permissions and cross-client races remain open.

The client is not a collector or research admission mechanism. The next hosted queue
must validate the receipt/source binding and finite campaign limits before ingest.
No source, reservation, model or registry action is implied by saving bytes. Existing
local authored workflow, public export and frozen research contracts remain unchanged.

## November 22 — Operational/public platform foundation

Profile remains feature-oriented ownership inside existing PyPA src layout. New
operations/ owns the additive contracts/domain/store/worker/publication/schedule/export
boundaries; ui/public.py owns presentation and root public_app.py launches it. No
existing pinned modules or internal app.py were moved/modified. Old research stores,
reserved inputs, source protocols and study freezes retain their paths/authority.

Current data flow is explicit authored raw fixtures → existing parsers → core-field
Observation → isolated SQLite OperationalStore → annotation/control + separate
verification/control → host expected-state check → sanitized PublicSnapshot → public
UI. Actual operational capture inference is refused, not silently mapped to controls.
Domain fields/scopes and CAP predecessor/lifecycle blockers are in operations/domain.py.
Source-clock ordering uses normalized UTC microseconds, not last arrival or SQLite
julianday (which loses sub-millisecond precision). Clock-only duplicate content avoids
new work; failures/uncertain backend completion
survive restart. Single-worker leases, stage request/config binding, raw-before-parse,
saved successful stages and atomic final CAS are local reference behavior. Guarded collector/vault orchestration and actual hosted activation remain unfinished;
the private intake and execution preparation are described above.

Public UI depends on contracts/publication and existing read-only helpers, never the
OperationalStore/worker/publisher. Publication supports bounded local JSON or one fixed
Supabase GET. Operator publisher has a separate import path and explicit expected
revision; SQL migration deploy/supabase/001_public_projection.sql creates only the public
relation/RPC, not an operational database. RLS denies anonymous writes/RPC calls.
Hosted credentials/resources, REST integration and real multi-client races are unverified.

Commands: `.venv/bin/python -m saferev.operations --help`; `authored-demo --database
<new.sqlite> --output <new.json>`; `publish --database <existing.sqlite> --output
<new.json>` is LOCAL export only; `export-public --output <new-directory>` builds an
allowlisted runtime; `plan-slurm --start YYYY-MM-DD --days 7 --account <name>
--partition <name>` prints finite UTC windows and submits nothing. Public preview:
`SAFEREV_PUBLIC_MODE=preview SAFEREV_PUBLIC_SNAPSHOT=<json> .venv/bin/streamlit run
public_app.py`. Default live mode has no generated sample. See deploy/README.md for
workflow, secure host configuration, limits and exact next integration order.

Public export includes 11 package modules plus app.py, requirements/pyproject/theme/
README and a content manifest; it excludes databases/raw/reference/project context and
store/worker/publisher. A retained research_model.py supplies strict JSON parsing only;
no inference client is instantiated by the UI. Three direct runtime dependencies are
pinned to tested macOS versions; target Linux installation/boot remains NOT_RUN.

Tests: tests/test_operations.py and tests/test_public_platform.py. Checks use existing
no-cache commands below. SQL checks use disposable PGlite0.5.17 (not a new project
runtime dependency), with retained script/initial harness metadata failure/final result
in outputs/public_platform_v1/. Temporary preview server was stopped after inspection.
Full verification/results and next task stay in STATE.md/worklog, not this component map.


## November 22 — Regular wheel and fresh macOS reproduction

The existing PyPA src layout and setuptools backend are unchanged. W7 evidence in
outputs/wheel_reproduction_v1 binds clean committed source a1139d4 to a regular
saferev0.2.0wheel.134source/resource files, including21JSON/XSDresources, match export
bytes. No editable .pth. Declared build dependency setuptools84.2.1was isolated to
a disposable build environment; existing .venv remains unchanged.

Fresh macOS26.7.3arm64/Python3.14.3 installation of the wheel and exact six direct
dependency pins passes16authored scorecard profiles, four saved WZDx comparisons,
app boot/scorecard AppTest and pip check. Full dependency freeze/install-report and
portable lock are retained. All saferev imports originate in installed wheel paths.
Initial20second cold-start timeout retained; diagnostic15second stack sampled pandas
native-module loading,60second rerun passed without product changes. This does not
establish a latency SLO, fresh full-suite result or target Linux/model readiness.

Wheel/source archive contain runtime code, resources and app launcher; they exclude
private data, registries, reference answers and shared project records. They are not
a full project handoff. Original repository data/context paths remain authoritative.
Use the existing local inspection guide's clean-install section for reproducible
commands; capture/ledger transfer still requires its existing authorized protocol.

## November 22 — Additive C2 rejection inspection

model_runtime/cloud_rejection.py owns historical HTTP401evidence inspection under
model integration; ui/qualification_history.py renders it on demand in Pipeline.
The model-runtime module depends only on standard-library I/O/SQLite/dataclasses and
existing canonical-digest/strict-JSON helpers. It does not instantiate stores, model
gateways or dispatch ledgers. No runtime provider/permit/budget contract is changed.

Input: existing research.sqlite plus five fixed-hash C2 files (manifest, terminal
result, attempt snapshot, request, raw response). Bounded reads and one mode=ro,
query_only SQLite transaction bind the single stopped annotation, exact result and
request, contiguous raw chunks, immutable external pins and cumulative ceilings.
Output: CloudRejectionReceipt sanitized metadata or explicit failure. Original flag0
and all historical rows/bytes persist; no source/label fields or arbitrary error text
are returned. It proves retained HTTP rejection only, not upstream backend completion
or new dispatch authority. Frozen C2/Q2/budget modules are unchanged.

Entry: `.venv/bin/python -m saferev.model_runtime.cloud_rejection --database <sqlite>
--artifacts <C2-folder>` prints JSON only. Existing UI adds a receipt download and
withholds failed reloads. Tests: tests/test_cloud_rejection.py plus existing Q2/cloud/
Pipeline checks. Reproduction guide documents actual paths; retained verification
and known whole-repository lint failures: outputs/c2_rejection_inspection_v1/.

Project: **Can Language Models Understand What an Update Actually Changes?**
Inspected October 12, 2026. Current status is in [STATE.md](STATE.md); intended future
architecture and acceptance gates are in [the requirements](../PROJECT_REQUIREMENTS.md).
The Python package remains `saferev` (version 0.2.0).

## Current data flow

```mermaid
flowchart TD
  A[Manual four-source fetch] --> B[Bounded network read]
  B --> C[Immutable raw capture]
  C --> D[NormalizedMessage]
  D --> E[Streamlit alert inspection]
  E --> F[Optional single-alert Ollama analysis]
  F --> G[Validated AlertAnalysis + source fingerprint]
  G --> H[SQLite analysis history]
  D --> I[Explicit-reference research inspector]
  I --> J[Annotation draft export]
  K[Saved CAP XML] --> L[Corpus / ancestry / review groups]
  L --> M[Exploratory split]
  N[Original silver runs] --> O[Saved decision replay]
  M --> O
  M --> P[Source-only development packet]
  P --> Q[Structural proposal checker]
  P --> R[Pilot input preflight and task renderer]
  S[Controlled fixtures and supplied proposals] --> T[Expected-state adapter / executor]
  T --> U[Copied fixture state + scorecard]
```

The diagram describes existing paths, not a continuous worker. The pilot renderer
does not invoke inference; the source packet/checker are disconnected from real state
execution. The initial Demo-1 revision generator and deterministic example helper
remain in code/tests but are not the live alert-workspace path.

## Application modules and interfaces

All listed Python modules are under `src/saferev/` unless another path is given.

| Component | Entry points and responsibility |
| --- | --- |
| `app.py`, `research_ui.py` | Streamlit session coordination: manual fetch, selected-alert inspection/analysis, connections/history, explicit-reference inspector, annotation download, controlled replay and scorecard. `render_research(messages)` renders the research workspace. |
| `sources.py` | `SourceSpec`, `SourceBatch`, `fetch_source(...)`, `validate_feed_url(...)`, `save_payload(...)`. Fetch NWS, FEMA archive, GTFS-Realtime and WZDx; preserve raw envelopes and normalize source metadata. |
| `cap.py` | `parse_cap_xml(xml_bytes, raw_path, source=...)`, `save_raw_cap(...)`, legacy `fetch_live_cap(...)`. Namespace-aware CAP 1.2 identity, references, English info selection, areas and header-only Cancel support. Ordinary bodyless Alert/Update remains invalid. |
| `transit.py` | `parse_transit(...)`: protobuf service alerts, informed entities and separate active periods; rejects unsupported differential feeds rather than inventing a complete snapshot. |
| `bounded_http.py` (current); `http.py` (frozen historical) | Current `read_response(...)` caps decompressor output and checks encoding completion; frozen helper is not a new live API. Feed requests are synchronous with 20-second timeout, 20 MB feed cap and 5 MB individual CAP cap; no automatic redirect/credential flow. |
| `ollama_client.py` | `analyze_alert(...)`, `source_context(...)`, `evidence_options(...)`, `available_models()`. Single-alert structured findings with exact quotation validation. `generate_revision(...)` is retained legacy controlled-revision infrastructure. |
| `storage.py` | `message_fingerprint(...)`, `save_analysis(...)`, `recent_analyses(...)`: source binding and closed SQLite transactions. `initialize_database(...)`, `save_demo_run(...)` retain Demo-1 history support. |
| `schemas.py`, `state.py` | Typed normalized messages, analyses, claims and revision operations; `apply_revision(...)` validates and changes a copy atomically. `deterministic_fallback(...)` is an exact controlled-example helper, not a general recovery model. |
| `chains.py`, `annotations.py` | `inspect_references(messages)` resolves source-scoped explicit identities and reports ambiguity/gaps/order/cycles. `create_annotation(...)` creates provenance-bound, copied annotation drafts with quotation checks. |
| `benchmark.py` | `controlled_cases()`, `replay_case(...)`, `score_baseline(...)`: six authored cases and preserve-all denominators. These are fixtures, not collected research examples. |
| `proposal_adapter.py` | `apply_fixture_proposal(state, proposal, context)` checks complete expected old state and paired source identity before one supplied fixture replacement; DEFER and NOT_ASSESSED remain separate. No persistence or model extraction. |

Manual snapshots are bounded to 1–20 selected records. Failure preserves the last
successful batch with an error. Fingerprints include normalized content and agency
URL, excluding transient raw paths. Selection/content changes invalidate old UI
analysis and draft exports. Successful analysis is persisted before being published
in session state; failed model/storage operations do not produce fallback findings.

## Additive claim definition — October 12

`claim_contract.py` defines `ScopedClaim`, `ClaimAssessment`, source identity/
missing-reference keys, geography/sub-entity scope, independent validity periods,
indexed citations, lifecycle and read-only diagnostics. Public `inspect_candidate`,
`inspect_assessment`, `inspect_legacy_claim` and `reference_matches` revalidate their
inputs. They neither extract real claims nor invoke the old executor. Operation
shapes and expected snapshots are structural constraints; semantic support remains
unverified and execution unauthorized.

`outputs/claim_contract_v1/` holds generated JSON Schemas, authored examples, typed
compatibility matrix, review/check/preservation receipts and README. Unknown time/
scope and ambiguous/conflicting catalog/peer records require explicit review; no
merge or projection into the unscoped legacy models occurs. Missing predecessors
retain known declared keys without invented version/raw checksums. Provider-specific
ordering and removal policies are specified in outputs/source_policies_v1/; runtime mapping/aliases remain later integration work. The legacy `schemas.py`, executor,
fixture adapter, UI/storage and original pilot dependency closure remain unchanged.

## Contracts at trust boundaries

| Contract | Actual shape and limits |
| --- | --- |
| `StrictModel` | Pydantic base with undeclared fields forbidden. It does not make all scalar fields strict. Relevant consumers revalidate unchecked `model_copy` instances. |
| `NormalizedMessage` | Source/message identity, aware timestamps, explicit references, optional body/areas/severity, raw path, source URL, `structured_fields` and archived flag. Source-specific scopes remain in structured/raw evidence. |
| `AlertAnalysis` / `AnalysisRecord` | Summary/findings/uncertainty; each finding has issue, explanation, exact evidence span. Stored record binds unique ID, UTC analysis time, model, source fingerprint, source JSON and result. Substring presence is the validation boundary, not semantic entailment. |
| `Claim` / `RevisionProposal` | Current claim: ID/entity/predicate/value/active/source/evidence. Proposal: APPLY/NOOP/DEFER, operations and confidence/summary. Operations ADD/REPLACE/RETRACT/CONFIRM enforce their required field shapes. No explicit geography, affected sub-entity or validity-period contract yet. |
| Fixture adapter v1 | `adapter_version="explicit-value-v1"`, `controlled_fixture` source pair, expected full active Claim and explicit new value. APPLY supports one REPLACE, matching current state/provenance/quotes; missing direct predecessors block it. Cancel metadata cannot infer all-clear. Confidence zero is an unscored compatibility placeholder. |
| Silver rubric v2 | Lifecycle, named current-claim target/decision and historical retention are different axes. Claim decisions APPLY/PRESERVE/DEFER/NOT_ASSESSED do not map blindly onto executor NOOP. |
| `ProposalBatch` | `protocol_version="headline-proposal-dry-run-v1"`, canonical packet SHA-256, nonblank producer and exactly five `HeadlineProposal` records. Each fixed claim question/index must match; APPLY/PRESERVE need explicit values and indexed parent/child headline evidence, DEFER omits them. |
| Structural report | `VALID_FOR_REVIEW`, `semantic_status="NOT_EVALUATED"`; execution/state mutations/model calls false. Quotes and values must appear in the correct indexed fields; geography/time meaning and justified preservation require later review. |

The pilot uses headline fields `alert/info[n]/headline[1]`. Values are parser-decoded
source text. Raw-source SHA-256 binds original bytes. Canonical JSON hashes use sorted
keys, compact separators and `ensure_ascii=False`; do not substitute raw file hashes.

## Offline research pipeline

| Module | Main callable and saved artifacts |
| --- | --- |
| `corpus_audit.py` | `audit_saved_cap(raw_dir)` returns audit/messages in memory. Saved `outputs/CAP_cancellation_audit.json` and `CAP_snapshots_with_cancellations.json`. |
| `source_manifest.py` | `build_source_manifest(messages)` yields direct/ancestral gaps and conservative review groups. `CAP_source_completeness_groups.json`. |
| `recovery_audit.py` | `build_recovery_audit(...)` distinguishes primary-record identity from reference mentions and records VTEC cues. `CAP_saved_envelope_recovery_audit.json`. |
| `eval_split.py` | `build_eval_split(manifest, policy)` checks whole-group assignments and coverage. `CAP_event_split_policy.json`, `CAP_event_level_dev_test_split.json`. |
| `agent_annotation_audit.py`, `agent_annotation_v2*.py` | Typed runs/targets, source-field coverage/binding, lifecycle and fixed-target Update audits. Original inputs/results in `outputs/agent_annotations/`; frozen `RUBRIC_v2.md`. |
| `decision_replay.py` | `build_saved_report()` rebuilds sources/split/audits, compares preserve-all with saved v2 categories; `CAP_decision_replay.json` binds 126 inputs. No fresh prediction or state execution. |
| `development_packet.py` | `build_saved_packet()` rebuilds source evidence and selects five development NWS targets without loading saved answers. `source_fields(path)` retains indexed XML leaves; `outputs/development_packet.json` binds 118 inputs. |
| `proposal_dry_run.py` | `ProposalBatch`, `packet_digest(...)`, `check_saved_proposals(batch)`; schema/proposal checking on stdout only. |
| `pilot_protocol.py` | `prepare_protocol()` returns manifest/task without writing; `check_protocol()` validates the saved freeze against inputs/code/config; CLI emits report or exact inline task. Its 1.2 procedure gate passed October 11 independent review. |

**Side-effect warning:** many research modules' `main()` commands write fixed saved
reports. In-memory builders are read-only; their writing CLIs must not be used casually
for inspection. Pilot/checker stdout CLIs are read-only. Frozen annotation and data
files are never scratch outputs. Prefer regression tests or in-memory comparisons to
saved JSON. Source-audit source classification follows local filename conventions,
not issuer authentication.

## Storage and final artifacts

- `data/raw/`: original XML, JSON, protobuf and envelope captures. Content hashes
  provide immutable naming; keep all originals, including duplicate provenance.
- `data/saferev.db`: SQLite `alert_analysis` and retained `demo_run` history. Ignored
  by Git; preserve separately from version history. There is no retention cleanup worker.
- `data/fixtures/`: controlled inputs, separate from genuine source data.
- `outputs/agent_annotations/`: original runs, target manifest, rubric, disagreements
  and audits; later agreement cannot erase earlier unresolved labels.
- `outputs/proposal_pilot_v1/`: retained original procedure and pre-invocation blocker; no v1 attempts.
- `outputs/proposal_pilot_delivery_v2/`: preserved Astra medium attempt with original structural NOT_EVALUATED results; isolation unverified.
- `outputs/proposal_semantic_review_v1/`: separate October 12 GPT-6.1 medium silver review, source/citation bindings, three authored failure patterns and preservation evidence. Five narrow local changes supported; real execution unauthorized.
- `outputs/SafeRev_W6_Biweekly_Project_Progress_Update.docx`: submitted historical
  report; preserve. Final requirements export is maintained at docs/PROJECT_REQUIREMENTS.docx; its source remains docs/PROJECT_REQUIREMENTS.md.
- `outputs/presentations/Language_Models_Understanding_Updates.pptx`, speaker guide,
  slide plan and `presentation_authoring_sources.zip`: canonical presentation set.
  Superseded historical links may point to drafts removed during authorized cleanup.
- `docs/FOLDER_MAP.md`, `CLEANUP_MANIFEST.json`: retention map and hash-backed cleanup
  record; these distinguish necessary evidence from disposable copies.
- `docs/maintenance/`: grouped cleanup and historical GitLab guidance, plus the
  October 13 organization manifest. Current links use the new paths; historical
  receipts retain old paths. Frozen research/runtime paths remain unchanged.
- `CODE_REVIEW/`: symlinks to current working files, not copied code. `.venv/` and
  `.git/` stay in place. No branch checkout or environment relocation is needed.

## Environment and model configurations

`pyproject.toml` requires Python >=3.11, HTTPX >=0.27,<1, Pydantic >=2.10,<3,
Streamlit >=1.50,<2 and GTFS-Realtime bindings >=1,<3. Dev tools are Mypy, pytest and
Ruff. Editable package installation means source edits affect the active environment.
The existing validation runtime is Python **3.14.3**, Pydantic **2.13.5**, core
**2.46.5**, HTTPX **0.28.1**; pilot preflight binds those exact versions. Package
ranges are not a general exact environment lock; do not upgrade to resolve a freeze
mismatch without preserving and explicitly revising the procedure.

Ruff targets Python 3.11 and 100-character lines. Mypy uses strict project checking
for Python 3.11, skips Streamlit import traversal because newer NumPy stub syntax
conflicts with that target, and tolerates missing transit protobuf stubs. AppTest covers
UI behavior separately. These exceptions do not imply full third-party type verification.

Local single-alert analysis uses `qwen3:4b` through
`http://localhost:11434/api/chat`, 180-second timeout, nonstreaming schema-constrained
JSON, `think=false`, temperature 0, `num_predict=768`, `num_ctx=8192`. Alert context
is capped at 32,000 characters. Exact quotes, nontruncated completion and schema are
checked; no service availability or semantic quality was measured at this checkpoint.
Legacy revision generation has different output settings (`num_predict=256`).

Saved silver annotators used `gpt-6-astra` medium effort. The planned Step 1 proposer
used Astra medium in a fresh-context v2 file-delivery attempt on October 11. All five
proposals passed structure; the saved structural report retains NOT_EVALUATED. A separate 1.4 silver review supports only the narrow local changes; actual proposer isolation remains unverified. Agent temperature/seed/snapshot/token limit are uncontrolled; these settings
must not be copied from the unrelated Ollama configuration. Final local-vs-hosted
application runtime is an unresolved Step 4 decision.

## Commands

Use the repository root:

```sh
cd /Users/aravindadari/Documents/Codex/2026-09-20/i-a
.venv/bin/streamlit run app.py
```

The default application port is 8501; 8502 appeared in earlier chat context but no
current server/port was checked. Do not assume a browser tab proves a server is healthy.
For an entirely new environment, follow README's venv/editable-install procedure.
Keep the current environment for the frozen pilot.

```sh
PYTHONDONTWRITEBYTECODE=1 .venv/bin/pytest -q -p no:cacheprovider
.venv/bin/ruff check --no-cache .
.venv/bin/mypy --cache-dir=/dev/null
git diff --check
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m saferev.pilot_protocol
```

The October 12 installed check suite passes 271 tests; strict Mypy covers 27 source files. To render the proposer task, add `--task`
to the last command; rendering is not inference. `python -m saferev.proposal_dry_run
--schema` prints the current contract; `--proposals PATH` checks supplied JSON. Use
the frozen procedure for a later actual attempt instead of writing dummy predictions.

Optional local setup commands, only when live single-alert analysis is needed:

```sh
ollama serve
ollama pull qwen3:4b
```

These start a service/download a model; they were not run during this handoff. Source
fetches, model calls and browser walkthroughs require separate deliberate checks.

## Four-source relationship definition — October 12

`outputs/source_policies_v1/README.md` defines conservative source-specific identity,
chronology, relationship, scope/time, duplicate and removal rules. CAP examples and
six raw-decoded transit/road snapshot bindings retain paths/hashes and complete selected
period/selector/feature fields. Review, verification and preservation receipts accompany
the specification. WZDx 4.0 is distinguished from current 4.2 documentation; GTFS
new-period precedence and binding/documentation mismatch are explicit. Existing
parser information loss, limits and malformed-reference fallback remain documented
integration gaps; no adapter/linker/claim execution code changed.

## Frozen later evaluation definition — October 12

`outputs/evaluation_protocol_v1/protocol.md` specifies source-specific pair/group/
sequence units, deterministic whole-component reservation, exposure/leakage gates,
blinded silver-reference eligibility, five methods, exact metric denominators and
failure/retry accounting. `freeze.json` binds immutable protocol bytes and unchanged
source policy/claim schemas. Eleven authored worked examples and independent review
verify definitions/arithmetic, not real evaluation outcomes. Legacy benchmark/split/
replay code remains unchanged and does not implement the final scoped study. Collection,
method adapters, reference capacity/isolation and final runtime/run cards remain
explicit later-stage blockers. No evaluation scorer or job was installed here.

## Step 1 closure — October 12

`outputs/step1_closure_v1/` records independent gate reproduction, current software
checks, Word content/layout reviews and preservation. One final ten-page Word export
at `docs/PROJECT_REQUIREMENTS.docx` is derived from the maintained Markdown source;
no alternate requirements source or final draft/render bundle is maintained. All
Step 1 definitions/experiment gates are complete; later runtime/collection/integration
remain incomplete and unauthorized. Automation cleanup is recorded after its app
tool result, not inferred from closure status. No production code/UI changed.

## Step 2.1 additive audit — October 13

outputs/existing_capture_audit_v1/audit.py is a standalone repository-root, stdout-only
inspection tool. It hashes all existing raw content, reproduces the legacy CAP audit
and source manifest in memory, decodes transit/road snapshots and compares adjacent
observed record hashes while retaining unknown source identities and clock conflicts.
It does not supply a policy linker, collector, quota-eligible graph or fresh split.
The artifact folder contains its report, first draft, README, nine boundary tests and
verification/preservation receipts. These artifact tests are explicitly run with
`pytest tests outputs/existing_capture_audit_v1/test_audit.py`; strict type checking
adds the audit script to `src`. Existing package/UI/storage paths remain unchanged.

## Step 2.2 capture boundary — October 13

`src/saferev/capture_worker.py` adds typed FeedConfig/CaptureConfig and CaptureWorker
plus a finite `python -m saferev.capture_worker` CLI. It is separate from legacy
sources/http/pilot closures and app/storage. Cohort stores hold pinned config,
SHA-256 content objects, SQLite attempts/scheduling and Unix flock. Limits apply to
UTC windows, decoded bytes, charged reservations, request count and cycles. Capture
results retain headers/status/truncation and UNKNOWN completeness/NOT_DECODED state;
unknown identities/static context and eligible revision processing remain future work.
SQLite connections and HTTP streams close explicitly. CLI requires a live-enabled
additive card and --live; current outputs/capture_worker_v1/config.json is disabled.
Definition schemas/cards, bound manifests and validation/preservation/schedule receipts
are in outputs/capture_worker_v1/. No live store/service was created. New package tests
are in tests/test_capture_worker.py; full checks also include the standalone 2.1 tests.

Active development heartbeat continue-step-2-update-understanding runs in the current
chat every five hours using docs/STEP2_WORK_PROMPT.md. This is not the polling worker.
Normal local host/app availability and permissions apply; unchanged blockers stay quiet.
It progresses through worklog 2.2–2.7 gates and deletes itself only after actual closure.

## Step 2.3 CAP structural checkpoint — October 13

`cap_policy.py` is an additive read-only CAP 1.2 byte decoder and strict reference
inspector, not a replacement for frozen cap/chains or a full source validator.
`decode_cap(bytes, CapCaptureContext)` returns structured success/failure with raw
hashes and element provenance. `inspect_cap(CapSource[])` revalidates and re-decodes
bytes, preserves duplicate captures and resolves only scoped explicit issuer triples.
Record views retain every language/info/area association and independent time origins.
Strict candidate/ancestry diagnostics never enable execution or benchmark eligibility.
CAP XSD/profile validation, capture/carrier binding and GTFS/WZDx remain incomplete.
`python -m saferev.cap_policy` prints a deterministic summary of existing exposed
`data/raw/*.xml` only; it does not write reports or inspect fresh capture stores.
Artifacts/API schemas/check receipts: outputs/source_decoding_v1/. Tests:
tests/test_cap_policy.py. Existing app/UI, storage and frozen code are unchanged.


## Step 2 source policy and offline schemas (October 13)

New modules are separate from legacy/frozen capture/application interfaces:
`capture_binding` → receipt/card/raw integrity; `cap_carrier` → envelope/derived CAP;
`cap_policy`/`cap_validation`/`ipaws_context` → retained CAP fields/references/conditionals;
`gtfs_policy`/`wzdx_policy` → source-specific snapshots and conservative order;
`source_schema` → pinned offline XSD/JSON Schema; `policy_inventory` → inspectable
local-pair gate, never real quotas or claims. Real intake must use verified receipts;
low-level provenance models are assertions, not signatures. Unknown contexts remain
explicit. Full schema assets ship under `saferev/specs` with integrity manifest;
external schema resolution is disabled. pyproject declares xmlschema/JSON Schema
format dependencies and development type stubs. No application API/provider changes.

One approved static-context acquisition completed; original ZIP/partial crash spool
and card/pending/result/access log at data/static_context_v1/mbta-static-context-approved-v1/.
Finite runner has exited and must not be repeated. Context metadata/linkage is known;
fresh realtime version compatibility awaits 2.4–2.5. Reference semantic access remains
blocked by reservation and future method/input-transform freeze. Full no-cache tests
include AppTest; existing server permission limitation needs no unchanged retry.


## Step 2.4 partial registry boundary (October 13, 2026)

`group_registry.py` implements exact frozen split encoding and append-only locked
exposure/group/access/context events. `mechanical_groups.py` generates conservative
metadata links for exposed raw material. `outputs/group_registry_v1/README.md` maps
bootstrap/index/checkpoint evidence. `bootstrap.py` refuses existing artifacts; use
read-only builders for inspection. Fresh receipt-bound intake/index integration is
still pending; no production fresh assignment entry point is claimed.

`metadata_index.py` provides externally pinned, logged, bounded complete-index
validation and old/fresh structural screening without granting assignment.
Receipt-bound fresh source-version production remains the next unfinished boundary.


## Receipt-bound fresh metadata bridge (October 13, 2026)

`fresh_intake.py::inspect_fresh_capture` logs structural access, calls capture_binding
and CAP/GTFS/WZDx decoders, and produces typed metadata/receipt/hash/issue reports
without assignment. Capture data is read-only. Every version retains policy/context
and membership gates. `outputs/fresh_intake_v1/` contains schema/checkpoint evidence.
NWS body receipts, evidence-backed context acceptance and the final pinned collection
manifest remain prerequisites before live Step 2.5. No runtime/claim API changed.


## Explicit GTFS static context acceptance (October 13, 2026)

`static_acceptance.py::assess_static_context` rebinds externally pinned acquisition
proofs, rechecks ZIP metadata with existing bounds, and accepts only explicit fresh
realtime version matches inside a pinned UTC/date-safe window. Returns context
status/scope without assignment, source-pair eligibility or network calls.
`outputs/static_acceptance_v1/` maps schemas, inactive card example and verification.
Source-policy/context-to-membership acceptance remains pending before Step 2.5.


## Closed-cohort membership transaction (October 14, 2026)

source_acceptance.py recomputes receipt-bound source checks; membership.py takes an
externally pinned complete cohort card, holds the capture lock, screens the complete
exposure index and commits with an optional registry-head guard. It emits retained
policy/screening receipts and a new complete metadata index. GroupRegistry assignment
bytes/salt are unchanged. See outputs/membership_v1/ for schemas and verification.
Only synthetic stores have exercised the transaction; live partial retention/card
remain required. No runtime, UI, claim execution or model delivery API changed.


## Guarded actual capture (October 14, 2026)

capture_guard.py adds a finite CLI around the frozen worker, teeing durable
pre-decoding transport bodies by attempt ID and enforcing request/byte/wall bounds.
Guarded card/collection manifests are separately pinned. data/collection_registry_v1
is the active append-only runtime continuation of the unchanged legacy bootstrap.
Source text remains sealed from semantic/model delivery; captured success is not
quota or reservation eligibility. outputs/guarded_capture_v1/ maps actual receipts.


## Actual Step 2.4 closure and semantic parent guard (October 14, 2026)

The first actual closed cohort committed 40 v1 assignments; 24 WZDx candidate
components are reserved with no quota credit yet. Current complete metadata index
and pin are in outputs/membership_runs/seq3-intake-20261014T051154Z/ and its metadata
audit. Shared aggregate parent paths/fragments and byte-identical copies are denied
for semantic delivery when any contained record is protected. The actual denial
passed without delivery. No source-only task/delivery freeze or role isolation is
claimed. See outputs/step2_4_closure_v1/ and outputs/semantic_access_v1/.


## NWS advertised CAP-body capture proposal (October 14, 2026)

nws_body.py prepares deterministic source-advertised URI cards and executes only
additive APPROVED cards with a pinned store/config/implementation/collection manifest.
It retains partials, bounded transport/decoded bytes and conservative failure charges.
No live body execution or membership admission has occurred. Proposal/schema/checks
are under outputs/nws_body_capture_v1/. Approval covers only the proposed window and
resource bounds; later body binding/current exposure screening remain separate.


## Registry screening consistency correction — October14

Membership pins the registry digest before screening. record_access accepts an
optional expected_registry_sha256 and returns the post-append digest under its lock.
ingest_with_receipt returns RegistryCommit(components, registry_sha256, assignment_count)
inside the same commit lock; legacy ingest still returns list[Component]. Membership
uses those snapshot values for its result/index. Intervening writes abort explicitly;
post-commit writers make that snapshot stale and the exact-coverage index loader
rejects it. The source capture lock still protects the separate cohort store. No
filesystem crash-atomic publication claim; interrupted artifacts remain for recovery.
Verification/amendment: outputs/registry_race_fix_v1/. Old cards/pins are not rewritten.


## Guardv2 and bounded content decoding — October14

Current sources/ollama/static HTTP paths use bounded_http raw iteration and capped
zlib decoding; identity/gzip/zlib-deflate only, eof mandatory, extra streams fail.
GuardCard v2 adds decoder_sha256. Guard retains original transport receipt/bytes,
wraps a bounded decoded stream, strips encoding/length headers before the frozen
worker and retains decode_result.json. Encoding failures become ReadError so worker
reserves full output charge even when HTTPX discards a buffered decoded prefix.
No source parse/semantic inference occurs at the transport layer. New membership
cards pin the decoder; old cards/worker/pilot bytes remain untouched. See
outputs/bounded_decode_fix_v1/ and replacement NWS card outputs/nws_body_capture_v2/.


## Read-only NWS body binding — October14

bind_nws_body checks stored approved card/controller/pending receipts and complete
attempt inventory/accounting, then parent URI plan and exact body/transport hashes,
paths and encoding. It holds the existing body lock shared/nonblocking and logs
structural access in GroupRegistry. BodyBinding excludes body bytes from JSON and
leaves source policy/attachment/grouping/benchmark status unassessed. No intake
mutation, model delivery or live request. See outputs/nws_body_binding_v1/.

## Read-only NWS attachment assessment — October14

nws_attachment.assess_nws_attachment rebinds one body, logs structural CAP/schema
access and screens an externally pinned complete registered metadata index. Original
advertising stub ID/path/hash must match; direct and reference advertisements retain
NON_VERSION_ADVERTISEMENT relations, without replacing stub records or manufacturing
version/revision identity. Body metadata stays source-policy-unready. Current mirror
rules still include old quarantined stubs. A final registry digest check rejects
concurrent changes. Returns snapshot proposal only; complete old+all-fresh cohort
acceptance/transaction, quota counts and semantic delivery are separate unimplemented
gates. Tests use authored temporary captures; actual sealed bodies were not assessed.
See outputs/nws_attachment_v1/README.md and verification.json.

## Closed NWS conservative cohort import — October14

nws_cohort.ingest_nws_cohort uses an exact externally pinned card for the complete
controller inventory and dependencies; closed UTC window and idle capture lock are
required. Every attempt is rebound via nws_attachment, then the entire old+fresh
cohort is screened together. New nodes remain unready; prior resolutions survive,
only new/changed LINK facts append. Audit CAS, proof recheck and guarded commit pin
the same registry state. Complete next index and commit-snapshot digest are retained.
Zero new assignments/eligibility/semantic permission; conservative quarantine and
frozen assignment encoding unchanged. Run folders retain failures and are single-use;
postcommit index-publication failures require explicit recovery. Current actual card
is outputs/nws_cohort_v1/actual_cohort_card_v2.json, not executed before00:00UTC Oct15.
See outputs/nws_cohort_v1/README.md for limitations and verified authored tests.

## Conservative NWS post-import verification — October14

nws_cohort_audit.audit_nws_import verifies external card/result pins against the exact
retained registry commit prefix, precommit proof map, current proof hashes, full
published index, attempt/imported versions and actual event counts. Only structural
ACCESS tails are allowed; final audit CAS rejects concurrent writers. Repeated
structural audits supported. Missing publication or later membership changes fail;
no automatic recovery/reimport, semantic read or eligibility grant. Source files
are streamed for hashing only. See outputs/nws_cohort_audit_v1/README.md.

October14 general membership correction: full old+new screening remains retained;
only new/changed LINK facts append after prior/new resolution rules. Assignment/CAS
logic unchanged. Result includes new_link_events. Original source/patch/checks:
outputs/membership_delta_links_v1/. Existing captured manifests remain historical;
subsequent intake uses an explicit amendment and separately pinned current card.

## Lossless oversized registry checkpoint — October14

registry_snapshot.py streams the existing locked events.jsonl into a content-addressed
gzip/immutable sidecar and atomically updates REGISTRY_SNAPSHOT.json. Active path/
bytes unchanged; Git stores that lossless representation after100MiB exceeded.
GroupRegistry validates the published prefix at startup/read/append, allowing later
appends but rejecting missing/truncated/incompatible active data. Fresh checkout must
restore first with python -m saferev.registry_snapshot --restore <marker>; restore
verifies compressed/decoded size/hash and publishes only a missing file. No overwrite
of different/later work. Re-snapshot after every write before checkpoint, including
ACCESS logs. No background job/index hiding flags or assignment-schema changes.
Current exact snapshot/actual isolated restore evidence: outputs/registry_snapshot_v1/.


### Structural sequence selection and NWS pending context

sequence_paths.select_structural_sequences selects one longest immediate-successor
path per source/component, using lexical version keys only to break length ties.
It rejects cycles/cross-component identities, revalidates inputs and bounds graph
size. Output grants zero real sequence quota credit without receipt/policy/group
binding. Current one-edge WZDx graph yields no three-version path.
NWS attachment assessments separate typed context_gaps from protected hard issues;
pending context prefixes do not authorize readiness or erase unsupported failures.
Current conservative import card is additivev5; historicalv1–v4 remain unexecuted.


Actual October15 NWSv5 conservative import is complete and audited. Authoritative
published index is outputs/nws_cohort_runs/seq3-nws-conservative-import-20261015-v1/metadata_index.jsonl
(SHAf521990ad49a672fd52f8a20c0d6450c7c798161a6ebe7759fd0df3a04b85bff),19,768records.
Earlier current-card/index statements above are historical checkpoints. See
outputs/nws_cohort_execution_v1/ for result pins,359proof audit and explicit blockers.
No automatic source readiness/quota or semantic access is granted by import.

## Authored scoped input boundary — October 16, 2026

`scoped_packet.py` provides AuthoredScopedPacket, freeze_authored_packet and
read_authored_packet for the narrowly authorized offline freeze prerequisite. It
reuses claim_contract models, checks exact source-document/context/prior-provenance
coverage and prior citation bindings, retains inventory/scope/time uncertainty,
and returns immutable canonical bytes plus external packet/prior-state hashes.
Unknown unchecked-copy extras fail recursive instance validation; current-version
prior-state leakage and native identity conflicts fail explicitly. Input encoding
is bounded to one MB while streaming JSON fragments. Only AUTHORED_FIXTURE and
execution_authorized=false are accepted. No real source loader, extraction, model
delivery/inference, registry write, application replay or runtime selection exists
on this path. Source transform file pin is not a complete dependency/runtime freeze.
Authored schema/example and actual tests/limits: outputs/scoped_packet_prerequisite_v1/.

`authored_preserve_all.py::preserve_all_authored` accepts only externally pinned
authored packet bytes and transform/method code pins. It returns immutable hashed
INACTION intention bytes, full prior claims/inventory and unchanged intended-state
hash; no semantic PRESERVE judgment, mutation, inference or applied-state result.
It is a narrow fixture prerequisite, not the five-method benchmark implementation.
Evidence: outputs/authored_preserve_all_v1/.

`authored_metadata.py::compare_authored_metadata` implements only a declared
fixture typed-identity/relationship subset. It compares five SourceIdentity fields
for every available direct predecessor, preserves missing/unknown context and
returns DEFER or lifecycle-only NOT_ASSESSED without mutations or NLP. External
packet/transform/method pins and immutable bounded output are checked. It is not
full scope/time/value mapping, raw derivation or the complete metadata-only method.
Evidence: outputs/authored_metadata_v1/.


`authored_json.py::derive_authored_json` is an additive fixture-only presence
boundary. Externally pinned manifest/packet/transform/implementation hashes bind
caller-supplied raw bytes to exact SourceIdentity hashes, typed scalar JSON paths
and every normalized SourceField. Duplicate keys/sources/paths/bindings, coercion,
missing fields, nonfinite numbers, excessive nodes/depth/bytes and expanded output
fail explicitly. It accepts no source path/URL or real/reserved loader. Immutable
output reports presence/provenance only, with authenticity/semantics/isolation
unverified and execution disabled. The earlier packet/method files are unchanged.
Saved raw fixtures, packet, manifest/schema/result, review limits and check logs:
outputs/authored_json_v1/. This does not implement the broader comparator, target
correspondence, model methods, real-source extraction or complete freeze.


`authored_structure.py::derive_authored_structure` binds additive container evidence
to the exact externally pinned unchanged v1 scalar result and supplied immutable
raw bytes. Full object key sets and array lengths/index domains preserve typed paths
and empty/absent/null distinctions; a fresh walk reconciles scalar paths. Rows are
charged before retention with a 1 MB combined receipt cap; source/node/depth/input
checks are retained. No selector semantics, target mapping or real/reserved loader.
Evidence: outputs/authored_structure_v1/; existing frozen modules stay unchanged.


`authored_geography.py::compare_authored_geography` rederives externally pinned
scalar/container evidence and validates every current/direct-parent geography root
from an externally pinned fixture mapping. Exact machine namespace/identifier/kind
sets compare with lossless ordering; missing/invalid/unknown/description-only roots
remain unassessed. Context/inventory and prior/intended hash are retained, with no
mutations, semantics, source authentication or real execution. Existing modules are
unchanged. Evidence/schema/examples/checks: outputs/authored_geography_v1/.


## Integrated research workflow — October 16 amendment

Current software now includes the persistent scoped research pipeline and a fifth
Streamlit Pipeline tab. See ../INTEGRATED_WORKFLOW.md for current commands, contracts,
resource/failure limits and development/benchmark boundaries. ResearchStore atomically
commits catalog CAS, job status and immutable before/after ledger; raw model chunks
are committed before parsing. A project-wide process lock limits research model calls
to one. Worker CLI requires explicit job/runtime bounds and never installs a service.
ResearchPermit is external to model output. Guarded replay uses ScopedClaim directly;
legacy state.py behavior and old freezes remain.

Registered WZDx development delivery rechecks the complete index and protected raw
envelopes, returning inspection-only packets until real ancestry/target mappings pass.
Actual shared-envelope admission was denied before source opening. Membership v2
uses a separately pinned terminal-batch seal; v1 retains its end-window check.
CheckpointRegistry snapshots membership/access writes outside inherited locks.
Model pipeline verification is authored/deterministic so far; the actual qwen3:4b
pilot timed out during cold loading, with its failure preserved.

## R1 presentation package — October 16, 2026

Profile: existing PyPA src layout, evolving active code by feature inside one package.
Pipeline presentation now lives in `src/saferev/ui/pipeline.py`; `pipeline_ui.py` remains
an explicit compatibility export for ROOT, launch_worker, render_pipeline and
research_directory. `app.py` and existing CLI invocations remain valid. This UI package
imports existing contracts, research workflow/store and model boundary; those modules
must not import UI. No new background service or inference mode is introduced.

The extra package level changes ROOT resolution to parents[3], retaining checkout-root
worker cwd and data/research_pipeline defaults; SAFEREV_RESEARCH_DIR still overrides it.
No environment/model/frozen sibling module was moved. Exact impact, invariants, remaining
sequence and rollback: docs/maintenance/RESTRUCTURE_R1_MAP.md. Remaining source layout
is intentionally unchanged pending per-group dependency checks. Tests live in the
existing tests directory; test_ui_layout.py checks compatibility/root/override behavior,
while existing Pipeline AppTest exercises queue, bounded worker and applied history.
Verification evidence and known whole-Ruff baseline failures: outputs/restructure_r1_v1/.

## R1 offline research presentation — October 17, 2026

Both presentation implementations are now under src/saferev/ui/: pipeline.py and
research.py. Old pipeline_ui.py/research_ui.py modules provide explicit compatibility
exports; app.py remains the composition/launch entry. Offline research implementation
moved byte-for-byte, with its helpers/constants preserved at the legacy import path.
Domain modules annotations, benchmark, chains and schemas remain at pinned/established
paths and do not depend on UI. Environment/data paths and commands are unchanged.

Whole-repository Ruff retains one exact-path E501 archival exception for the executed
outputs/compact_native_v2/lossless_input_v4/run_case.py; every other rule remains active.
Draft campaign/design builder formatting preserves executable AST except removal of
unused TA_LEFT import; original/formatted bytes are retained in outputs/restructure_r1_ui_v2/.
No builder execution or generated-output change occurred. This is an incremental
presentation milestone; other feature groups await their own dependency/path mapping.

## R1 retained-core boundary profile — October 17, 2026

The release layout is UI grouping plus feature-oriented ownership inside the existing
PyPA src package. docs/maintenance/MODULE_OWNERSHIP.tsv enumerates all75package files;
BOUNDARY_BASELINE_R1.md records responsibilities, direct import observations, pin/asset
constraints and retained-path exceptions. This is the selected bounded R1 disposition,
not a mandate to refactor all historical code into new packages. New R2 code should
get a feature owner without moving frozen method bytes or adding cosmetic facades.

Current compact interface preserves raw native output and host-bound scoped provenance;
its literal-field extraction supports authored fixtures only. Frozen reproduction
replays original declared inputs separately from a growing runtime corpus. Campaign
choice/cards remain draft/unqualified and unapproved; code retention grants no execution.
The development model config is not a final provider/runtime selection. Tests and
failed attempts are retained with this baseline. No hosted or always-on service added.

Baseline proof: exported staged source, explicit candidate PYTHONPATH/import checks,
full907tests, Ruff, strict Mypy75files and worker CLI/resources. Existing venv reused;
no wheel-install claim. Exact tree and byte-equivalence receipt are in
outputs/restructure_r1_baseline_v3/. Source-free future chain assessment must preserve
structural versus semantic distinctions; existing storage/fingerprint and fixture-CLI
couplings are documented rather than erased by directory changes.

## R2 supplied-context inspection — October 17, 2026

New feature owner: saferev.revision. The pure inspect_chain(ChainInput) boundary in
revision/chains.py revalidates SourceContext input and returns retained contexts,
SUPPLIED_CANDIDATE links, diagnostic issues and a cycle flag. It imports only standard
library, Pydantic and the existing claim contract; no UI, network, database or file
access. Input bounds are500contexts/10,000declared predecessor entries; invalid and
duplicate full context assertions fail rather than being merged.

The candidate label describes supplied context metadata, not universal source-wire
predecessor declarations. Chronology, source-specific policy acceptance, source-byte
binding, scoped change semantics and real coverage remain downstream gates. No model
or execution interface changed; explicit NOT_EVALUATED/zero-credit/false-authorization
flags remain. Design: docs/REVISION_CHAIN_DESIGN.md. Focused cases include all four
families, cycles/branches/merges, missing and unknown ancestry, conflicting version
bytes, namespace mismatch, cancellation and unchecked-copy validation. No UI yet.

## R2 authored scoped comparison UI — October 17, 2026

revision/comparison.py owns read-only compare_authored_claims(packet, extraction);
revision/demo.py owns the new authored two-claim scenarios and explicit synthetic
chain root. ui/change_inspection.py presents them through the existing Revision
research workspace's Scoped changes tab. The UI calls revision behavior; the core
imports no Streamlit/database/network. No worker/model/execution integration changed.

Matching uses unique entity/predicate/geography/affected-scope keys and diagnoses
namespace/ID conflicts. It compares supplied value/active/validity fields, defers
uncertainty, never retracts missing claims and marks unmatched ones as candidates
only. All outputs retain inputs/citations and explicit NOT_EVALUATED/false execution/
zero-credit flags. Real material is refused; source-policy adapters/real admission
remain pending. Original research implementation pins/schema paths remain unchanged.
Sixteen authored examples and actual checks: outputs/scoped_change_view_v1/.

## Week-one runtime controls — October 18

`model_runtime/budget.py` wraps the existing gateway; its SQLite tables live in the
same research database as jobs and raw attempt chunks. Freeze case/configuration
manifests once. Reservations are transactional and unique by phase/case/method/stage;
qualification allows eight and study96,104 total. A crash or response without literal
`done: true` keeps dispatch blocked across restarts. Failed calls with a complete
server envelope still consume their reservation. No automatic reset/reconciliation
or retry is provided. This controls the week-one runner, not unrelated legacy CLIs.

The verification transform supplies original packet and candidate operations,
scoped snapshots, lifecycle targets and citations while withholding annotation
reason/support statements. The complete original annotation remains in the store.
Existing contracts/gateway/worker and historical pins retain their paths and bytes.
`model_runtime/qualification.py` builds four NEW authored single-predicate cases,
with recomputed source hashes and citations. These qualify runtime only, not source
protocol semantics, real admission, unaffected-claim performance or original quotas.
The study's admission/qualification gates still precede any study dispatch.


Authored CAP wire inspection now enters through revision/cap_adapter.py, reusing
unchanged cap_policy.inspect_cap and revision.chains.inspect_chain. It returns the
full policy report alongside representable contexts and explicit unadapted versions.
No real admission or UI input route is enabled. See REVISION_CHAIN_DESIGN.md and
outputs/authored_cap_chain_v1/ for retained source-only examples and limitations.

## October 19 additive runtime and policy boundaries

Authored GTFS/WZDx policies -> revision/snapshot_adapters -> revision/chains; no
network, model or catalog mutation. Snapshot reports retain original policy detail.
ModelConfig compact-lowmem-v3 permits only4096/256; old interfaces still require
>=8192 context. The existing worker selects compact extraction for either compact
interface. New prompt explicitly explains zero-based source indices. Historical
executed implementation bytes retained in outputs/week_one_runtime_recovery_v1/
original_implementation plus Git25d751e; new permits require the new implementation
pin. AttemptBudget.approve_recovery appends one immutable two-case amendment after
exactly five old reservations, preserving old contract/manifests/counts. Unresolved
server work still blocks dispatch. No model result establishes execution authority.

Protocol UI: ui/protocol_inspection -> revision/protocol_examples -> source-policy
adapters -> chain inspection. Twelve allowlisted input resources under
revision/examples are byte-identical copies of retained authored evidence, with
hash manifest and package-data declaration. No arbitrary file input, networking,
model or database access. Existing scoped change comparison remains separate.

## WZDx selected-feature projection — October19

source_views/wzdx.py is a pure bounded transformation, separate from registry
admission, model and UI. Parent bytes+WzdxViewBinding -> WzdxFeatureView with
NOT_ADMITTED status. Bind parent hash, original feature index/hash/event ID, origin
and publisher; selected feature remains complete. Derived context includes only
publisher/version/feed clock and selected origin ID/organization. Original parent
retains omitted context; this policy does not assert complete source meaning.
Pin projector/parser/canonical implementation bytes and derived bytes. Verification
recomputes exact projection after revalidating unchecked model copies. No new real
access authority: the existing aggregate-denial behavior remains unchanged.

## Audited selected-feature admission — October19

source_views/admission: pinned complete index+registry -> current development
component/readiness -> PROJECTION/AUTHORIZED -> receipt metadata check -> locked
capture binding -> pure projector -> PROJECTION/DELIVERED or FAILED -> derived-only
AdmittedView. Pins include exact capture receipt and admission implementation.
Verification checks current component and exact audit/view hashes without reopening
parent. ResearchPacket v1 remains unchanged; this API cannot grant replay.
GroupRegistry adds versioned PROJECTION events and conservative selected-only exposure;
record_access and legacy aggregate denial are unchanged. Terminal events must bind
an earlier unused authorization. Historical registry/source snapshots remain the
reproduction boundary for old frozen code that does not recognize the new event kind.

## WZDx four-predicate mapping — October19

Saved AdmittedView -> current admission verification -> pinned capture receipt
metadata -> DomainInput -> existing WZDx policy + exact scoped field mapping ->
DomainComparison. No parent raw reopen, rederivation, model or replay. Claim sources
use derived-byte SHA; original parent SHA retained separately. Assertion applicability
is UNKNOWN; dates/accuracy are fact values. Policy sees selected derivations bound
through audited custody, not new full-feed captures. Ancestry/intermediate coverage
unknown; candidates earn no quota. Existing authored comparison remains unchanged.
UI Development fields is lazy/on demand. Verified session results fingerprint saved
inputs, ledger, receipt DBs, source files and schema; changes invalidate display.
Errors do not echo untrusted source text. Default app load performs no real delivery.

## Offline short native response adapter — October19

BudgetedGateway -> BoundedResponseGateway -> existing provider. Narrow only the
response schema, preserve all decision/verdict options, keep source payload unchanged.
Raw retention remains provider/store responsibility before parsing; adapter rejects
contract violations after parse and performs no repair/retry. Response-contract/code
hash is explicit configuration. Core parser/worker bytes and admitted custody pins
remain unchanged. The explicitly approved four-call experiment stopped after one valid-JSON annotation
proposed REPLACE for unchanged content. No verification/case 2 or study dispatch
followed; mock transport/worker tests remain software evidence only.

Approved short-response qualification appends week_response_contract to the existing
attempt ledger; original budget/recovery/timeout contracts and attempt rows remain.
Only the response-contract wrapper and guard hash may change. Reservations enforce
the four fixed case/stage slots, cumulative 11/93/104 and stop after failed calls.
The frozen runner additionally checks validated first-case artifacts before case 2.
This is a bounded operator protocol, not a new worker service or study qualification
claim; original parser/native/worker and real-view custody bytes remain unchanged.

## Versioned WZDx packet preparation — October 19

source_views/packet.py composes verified saved feature admissions and pure domain
mapping into a source-only draft plus versioned custody-bound envelope. No original
parent reopen, model call or store enqueue. Payload excludes mechanical outcome
labels/references; unknown ancestry/applicability and missing fields remain explicit.
Changed scope/geometry correspondence blocks preparation. Oversized drafts retain
evidence; annotation_payload rejects beyond 20,000 compact characters without trimming.
Character fit is separate from unmeasured token/context fit and review-payload fit.

PreparedDomainPacket is PREPARED_NOT_WORKER_ADMITTED. Its inner historical transport
contains no legacy admission proof/receipt and cannot pass existing store admission.
New domain worker admission remains an explicit next boundary. No pair eligibility,
inference/execution authority or quota follows from preparation. verify_prepared_packet
recomputes custody and payload instead of trusting a self-supplied digest.

## Domain assessment admission and software worker — October 19

source_views.workflow verifies PreparedDomainPacket custody and an external
DomainPermit binding the full envelope, gateway configuration and workflow/core code.
Permits require an isolated LOCAL_RESEARCH catalog and allow_apply=False. This
version accepts DETERMINISTIC_TEST_ONLY/simulation gateways only; actual inference
needs a later qualified, explicitly approved protocol and is not enabled here.

ResearchStore.enqueue retains legacy admission. Its shared internal persistence
primitive now commits the workflow-admission artifact and job atomically; the full
admission hash enters the new job identity. Legacy identities are unchanged. Catalog
state/permit checks occur in the same write transaction. Generic claim_next skips
workflow jobs; the domain worker claims one explicit bound job under the existing
worker lock. No new schema table, service or project tracker.

The domain worker verifies current custody/config/state, uses the scoped field
extraction, retains annotation and separate verification simulation raw bytes before
parsing, and withholds annotation explanations from verification. Unknown direct
context is retained; an APPLY attempt fails the existing mapping guard. Valid two-stage
deferrals finish atomically with unchanged catalogs. Completed stages resume from
artifacts; interrupted raw calls remain interrupted and are never resampled.

Entry: .venv/bin/python -m saferev.source_views.workflow --database <sqlite>
--job <bound-job-id> --max-seconds 180. This CLI is explicitly deterministic.
The source-store change updates implementation_pin, so previous queued permits
fail closed; exact prior store bytes are retained in outputs/wzdx_domain_workflow_v1/
original_implementation. Parser/native/worker/packet producer bytes are unchanged,
so saved feature custody pins remain valid.


## Read-only domain history presentation — October 20 UTC

ui.domain_history is called by the existing on-demand Development fields viewer,
only after current source verification/fingerprint checks. It opens the saved
assessment database with SQLite mode=ro and an explicit read transaction; no store
constructor, migration, queueing or worker call. It binds the saved admission/permit,
job identity, current implementation, source documents/claims and simulation config
to the caller's verified views. State history must preserve prior claims and hashes.
Unbound history is withheld; raw responses and untrusted failure text are not rendered.

The panel labels both stages as simulations, shows statuses/raw byte counts/failure
indicators and unchanged before/after facts. History reads afresh on rerender;
source provenance changes invalidate the enclosing display. No execution controls
or actual LLM authority are added. Existing workflow/producer/custody pins stay at
their established paths. Reproduction: ../maintenance/LOCAL_INSPECTION_REPRODUCTION.md.


## O1 nonexecutable operational probe — October20

model_runtime.operational_probe adds an externally pinned immutable manifest, fixed
four-slot cumulative12/92/104 ledger amendment and assessment-only case/raw records
alongside week_attempt. No new research_job/catalog or apply permit is created.
The old worker/host binder/replay stay unchanged. Existing budget.reserve fails
closed after the O1 table exists; its original exact source is retained. O1 compares
configuration/source pins, owns the shared worker lock, retains raw before parsing,
rejects unknown IDs/schema, and cannot resample interrupted/failed slots. Separate
verification sees source facts and the untrusted native candidate without annotation
reason or host rejection text. Host binding rejection stays nonexecutable even when
verification says SUPPORTED. Operational success is separate from semantic accuracy.


## Bounded development-pair source certificate — October20

source_views.pair verifies the existing prepared view envelope and current custody,
then exact index/current registry/group, closed-cohort receipt/config pins, complete
matched-entity observed ordering, repeat collapse and original source policy/schema.
It uses only admitted selected bytes and structural metadata/SQLite receipts; no
protected parent body, reserved semantic material or registry write. An externally
inspectable certificate binds every witness, original protocol and dependency hashes.
Eligibility is limited to a bounded development assessment pair; ancestry UNKNOWN,
no authenticated lineage, model/execute authority false and global quota credit0.
Existing packet/worker/replay interfaces are unchanged. A certificate must be renewed
against current inputs before any later admission profile uses it.

## Offline lossless study input — October20 P1

model_runtime.study_input is an additive pure codec, not a gateway. It applies the
unchanged source table, then exact repeated claim/scope/time/citation tables only
when the full envelope shrinks. Stable canonical traversal, bounded inverse,
original canonical SHA and exact round-trip retain every field and opaque source
string. Unknown/cyclic/out-of-range references, reserved keys and excessive
nesting/nodes/bytes/entries reject. No worker, model, permit or replay caller uses it.
Offline configuration pins codec, original source-table implementation and canonical
contract plus decoding instructions. Full chat/schema/output token fit remains a
separate qualification gate. Evidence outputs/study_input_p1/revision_2; initial
preparation remains retained. Runtime substitution and study dispatch need a separate
concrete approved protocol, not merely compact characters below20000.

## Approved Q2 assessment-only context qualification — October20

model_runtime.context_input builds an explicit Qwen3 nonthinking system/user/assistant
frame, with P1 lossless JSON and the full bounded schema in the counted system text.
It uses Ollama /api/generate raw:true rather than relying on hidden server templating;
format grammar is also supplied. Exact installed GGUF/tokenizer proof binds full
prompt SHA/token-array SHA and requires tokens+512≤8192 before reservation/dispatch.
Raw response is retained before parsing; observed prompt token count must match the
preflight, and incomplete/capped/malformed results fail. Context8192/output512/temp0/
timeout≤180/keep_alive0 are pinned; unloading avoids holding two resident model copies
while the separate token-only tool operates. No automatic retry/download/substitution.

context_probe appends independent Q2 amendment/case/raw tables alongside existing
week_attempt rows. It requires12resolved old reservations, completed O1, exact real-first
prepared/certificate/extraction binding, current structural pins and external nonapply
LOCAL_RESEARCH permits. New caps16/88/104, four fixed slots, failure/interruption stop,
immutable amendment and external manifest SHA prevent reset/resampling. Initial exact
annotation preflight is before the365second case timer; candidate-dependent verification
preflight is within it. Terminal cached delivery repeats no model stage. Native facts
may reach separate verification after host rejection, with reasoning/rejection withheld;
no verification verdict can grant execution. Legacy worker/application remains unchanged.

outputs/week_one_context_q2/{prepare.py,run_case.py,native_tokenizer.py} are bounded
operator drivers. Preparation renews current real admission once with no protected parent
read, HTTP or registry append, then freezes exact case/configuration/approval pins and
backs up old ledger bytes before amendment. Tokenizer uses existing local binary/GGUF,
warmup/generation disabled, closes its temporary owned loopback process, and retains
exact counts. This software is not actual Q2 qualification until the approved calls pass.

## Read-only actual Q2 failure inspection — October21

Pipeline presentation calls ui.qualification_history on demand, before the ordinary
job-ledger early return. model_runtime.failure_inspection owns bound historical
metadata processing: pinned external Q2 manifest/result/abort receipts plus SQLite
mode=ro, query_only, single consistent transaction. It checks stage/experiment
ownership, exact saved prompt/proof and empty raw metadata; it does not construct a
ContextLedger/ResearchStore, renew source pins, call HTTP or create a job. Output is
a small metadata dataclass, with no source fields/prompt/model reasoning. Stale or
altered evidence fails closed; UI clears output and suppresses arbitrary error text.
The frozen server_complete flag is interpreted through its external abort receipt,
not as annotation success. No queue/retry/apply control is added. Frozen Q2 caps are
historical, not authority to dispatch; source/model/study readiness stays separate.
Checks and actual app/hash-preservation evidence: outputs/q2_failure_inspection_v1/.
Reproduction: docs/maintenance/LOCAL_INSPECTION_REPRODUCTION.md. New experiment
formats require their own inspector; existing public imports and workers are intact.

## Readable source comparison export

source_views.report owns pure, bounded Markdown generation from a DomainComparison;
it performs no I/O, admission, inference or application. It revalidates typed inputs,
claim/source/quote correspondence, row inventory and changed/preserved/deferred
consistency. It exports four supported fields, reasons, exact cited evidence and
source/version/hash bindings; complete envelopes and unrelated fields are omitted.
Escaping keeps source Markdown/HTML literal; output over200000UTF-8bytes rejects.
Existing ui.domain_inspection invokes it only inside the current source-verification
path, before displaying either download. Failed validation or changed provenance
withholds downloads and clears the verified session result. Existing JSON export,
read-only simulation history and Q2 failure inspection remain separate. No pinned
source/domain/worker/protocol module was changed. Tests: test_change_report.py plus
current domain-inspection and history AppTests. Evidence: readable_change_report_v1.


## October22 — Offline cloud preparation boundary (C1)

`model_runtime/cloud_preparation.py` is additive and mock-only. Its typed config fixes
localhost Ollama relay/gemma4:31b-cloud, uses standard chat/P1 lossless source encoding
and schema instructions rather than Qwen frames or cloud format grammar. It reuses
source-bound reviewer facts without annotator reasoning, validates strict bounded JSON
locally and retains raw bytes before parse/status failures. Its public configuration
pins implementation/dependencies/schemas/libraries and declares token fit/options/
immutable weights unqualified. OfflineCloudPreparation accepts only exact MockTransport;
it is not registered as an actual provider and is rejected by existing domain workflow.
No local config, worker admission, frozen experiments or replay guards are altered.
Ownership: model integration; tests/test_cloud_preparation.py. Full required commands
remain those above. C2 is a proposed separate actual dispatcher/permit/ledger/recovery
increment, not present or authorized by C1. Evidence: outputs/ollama_cloud_c1_preparation_v1/.


## October22 — C2 authored-only actual diagnostic

model_runtime/cloud_probe.py owns the separate immutable CloudManifest/CloudLedger and
actual relay dispatcher, with exact authored-input pin and external nonapply permit.
C2 appends week_cloud_c2/case/raw tables to the existing budget database and at most2
qualification rows, retaining thirteen prior rows/caps16/88/104. Shared worker lock,
raw-before-parse, fixed365second case deadline,180second call bound, zero retries,
terminal caching/completed-stage recovery and interrupted-call rejection apply.
It cannot admit a real packet or apply a change. scripts/run_cloud_c2.py is thin
orchestration requiring the existing database and external manifest hash; --help has
no side effects. Tests/test_cloud_probe.py uses synthetic ledgers and mock HTTP only.
Actual model readiness depends on separately retained run evidence. Cloud preparation
C1 stays mock-only; historical gateway/worker/Q2/replay paths are unchanged.


## Isolated ISU runtime preparation — October22

`model_runtime/isu_bundle/` owns standalone user-local Linux runtime preparation;
stdlib-only export supports Python3.9 even though the main SafeRev package needs3.11+.
It does not import existing research workers/gateways/ledger or grant model authority.
`server.py` owns layout, download/extraction, bwrap, owned lifecycle and GET metadata;
`selftest.py` owns portable unittest checks/fake subprocesses. Project test adapter:
`tests/test_isu_bundle.py`. Thin `scripts/build_isu_bundle.py` exports code/docs only,
with stable ZIP metadata, file manifest and content-addressed archive/SHA sidecar.
No source modules moved; frozen pins and imports unchanged. Exported copies are
build artifacts; maintained source stays in src/docs, not edited in outputs.

Target run/check contract is in docs/maintenance/ISU_ISOLATED_INFERENCE_README.md.
Runtime and model volume are not committed, copied back or used as project trackers.
Endpoint ISUloopback11435/Mac tunnel11436. Python3.9 grammar checks do not replace
target self-tests or bwrap proof; per-process limits are not aggregate allocation.


## Offline scoped outcome accounting — independent development feature

Feature owner revision/scorecard.py validates authored expected cases and recorded
outcomes, compares stable-ID catalogs through claim_contract.claim_content and
research_contract.validate_catalog, and emits intended/recorded structural scorecards.
It imports shared contracts only; it never invokes model gateways, ResearchStore,
source/registry admission or guarded_replay. Existing pinned modules remain untouched.
revision/scorecard_demo.py supplies explicitly authored development profiles and a
`python -m saferev.revision.scorecard_demo` CLI; --output creates only a new file.
ui/scoped_scorecard.py owns lazy presentation/download/state invalidation, composed by
ui/research.py under the existing baseline tab. Definitions/tests are distinct from
legacy unscoped benchmark.py and future frozen study/reference procedures.

Measure expected change achieved/missed, wrong/unexpected mutations, unaffected
preservation, terminal accounting, exact structural state and joint decision/state
agreement. All ratios retain denominators and undefined values; unavailable after
snapshots remain unmeasured. Metadata-only provenance differences are excluded by the
existing content helper. IDs are declared fixture correspondence; no text-based join.
Input bound2MB,500cases/outcomes,100claims per catalog. Scope/time/active fields stay
in content comparison. UI accepts only packaged authored profiles, no real-data upload.
Focused tests: tests/test_scoped_scorecard.py and test_scoped_scorecard_ui.py.
