# SafeRev public release: implementation and activation

The local authored workflow and read-only interface work. The public service is
**not deployed**. The private vault, intake and shared execution-ledger preparation
are locally tested; guarded collector orchestration and actual hosted activation
remain open. Nova work is excluded under the current user instruction. Canonical status and progress remain in
[STATE](../docs/project/STATE.md) and the [worklog](../docs/PROJECT_WORKLOG.md).

## One pipeline, two clocks

Feed collection runs frequently without a GPU. Analysis runs only during a finite
approved Nova window. The webpage reads the last published result independently of
both, so lack of GPU access leaves work waiting rather than taking the website down.

```mermaid
flowchart TD
    N[NWS weather] --> C[Bounded source collection]
    I[IPAWS delayed archive] --> C
    T[MBTA transit] --> C
    W[Iowa road work] --> C
    CC[Collection clock: proposed 15 minutes\nIPAWS: 6 hours] -.-> C
    C --> R[Retain exact raw bytes and source provenance]
    R --> Q[Validate scope, order and identity\nDeduplicate and queue changed versions]
    S[Nova clock: proposed 06:00 / 14:00 / 22:00 Chicago] -.-> G{GPU allocated within window?}
    Q --> G
    G -->|No| WAIT[Keep queued work\nExpire this allocation window]
    G -->|Yes and qualified| A[LLM annotation\nRetain raw output before parsing]
    A --> V[Separate LLM verification\nRetain disagreement and failures]
    V --> H{Host checks and execution permit pass?}
    H -->|Yes| D[Atomically record supported core-field changes]
    H -->|No| F[Preserve previous state\nPublish deferred / rejected / failed status]
    D --> P[Sanitized public projection]
    F --> P
    P --> U[Read-only Streamlit webpage\nOverview · alerts · changes · methods · status]
```

This is the target flow. Current local controls exercise Q → A → V → H → P → U
with explicitly AUTHORED examples. They do not call an LLM. Hosted Q/D is now prepared and tested locally, including atomic retained-intake
transfer. C/R orchestration and actual hosted activation are not connected. NWS operational records
need the bound CAP body, not only a JSON alert stub. Missing context defers changes;
CAP cancellation is a lifecycle signal and never an inferred all-clear.

## Review the working local increment

Run from the repository root, choosing **new** artifact paths:

```sh
.venv/bin/python -m saferev.operations authored-demo \
  --database /private/tmp/saferev-preview-new.sqlite \
  --output /private/tmp/saferev-preview-new.json
SAFEREV_PUBLIC_MODE=preview \
SAFEREV_PUBLIC_SNAPSHOT=/private/tmp/saferev-preview-new.json \
  .venv/bin/streamlit run public_app.py --browser.gatherUsageStats false
```

Eight authored versions cover two versions in each family; the second changes one
field and preserves the other supplied fields. The warning remains explicit. The
internal `app.py` entry point remains available separately. The ledger refuses to
initialize research/foreign databases; no default database is opened by the public UI.

The current worker refuses actual capture material and non-simulation gateways.
No successful inference, semantic accuracy, benchmark coverage, hosted uptime or
production readiness follows from the authored control results.

## Build the reviewable public runtime

```sh
.venv/bin/python -m saferev.operations export-public \
  --output /private/tmp/saferev-public-export-new
```

The explicit allowlist exports 16 runtime/configuration files plus a SHA256 manifest.
It excludes worker/store/publisher, raw captures, queue databases, registry,
reference answers, project history and credentials. Existing contract/JSON helpers
retain their original paths/bytes. `research_model.py` is included only because the
reader reuses its strict JSON parser; public code never instantiates that client.
Dependencies are pinned directly to the versions used in the macOS environment;
Linux dependency installation/startup still needs verification.

Use a separately reviewed runtime repository for the hosted app. **Do not connect
the complete research repository to the host**: Community Cloud copies the repository.
See [Streamlit file organization](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/file-organization).
Select `app.py`, Python 3.11+ compatible with the pinned dependencies, and the
exported `requirements.txt`. The generated `.streamlit/config.toml` provides the
light theme and disables usage telemetry. The default page has no bundled data.

Set root-level values through Community Cloud's secure settings, never in Git:

```toml
SAFEREV_PUBLIC_SUPABASE_URL = "https://YOUR_PROJECT.supabase.co"
SAFEREV_PUBLIC_SUPABASE_KEY = "YOUR_PUBLISHABLE_KEY"
SAFEREV_PUBLIC_MODE = "live"
```

Only a publishable/anon key belongs in the web host. Root-level Streamlit secrets
become environment variables; see [secrets management](https://docs.streamlit.io/develop/concepts/connections/secrets-management).
The app refuses service-role/secret keys and unqualified analyzed operational data.
A public key relies on database permissions; it is not a substitute for RLS.

## Prepare Supabase, without pretending the queue is finished

`supabase/001_public_projection.sql` creates only the sanitized public relation and
an operator-only compare-and-swap publication RPC. It does **not** create the private
operational queue or raw object vault. Anonymous/authenticated roles get SELECT;
publication requires service-role access. The advisory lock serializes initial
publication and an expected prior SHA prevents stale publication overwrites.

The operator API is `saferev.operations.publisher.publish_supabase`. It accepts an
explicit expected revision (None only for first publish), validates the projection,
performs one bounded request and requires the exact digest acknowledgment. A lost
acknowledgment is not retried blindly: inspect the retained public revision first.
Authored preview publication needs explicit opt-in; live analyzed records need a
QUALIFIED projection. The service credential stays outside the public export.
See [Supabase API keys](https://supabase.com/docs/guides/getting-started/api-keys).

Before live use, apply the migration in the selected development project, verify
public SELECT/operator publication against its real REST API, and confirm anonymous
write/RPC denial. Local PostgreSQL-WASM testing is not a hosted permission audit.
The private raw vault now has a separate operator-only adapter in operations/vault.py
and migration `supabase/002_private_raw_vault.sql`. Objects use SHA256 paths in the
fixed private bucket, an explicit 20 MB ceiling, create-only upload and exact readback.
An existing object must hash-match; conflicts are read-verified, never overwritten.
A lost acknowledgment propagates without a second upload. New-object accounting is
at most one POST plus two GETs; include these in the finite campaign's aggregate limits.
No bucket is created by the client. The migration refuses incompatible existing
bucket settings and requires Storage RLS. Its restrictive policy denies raw access
to anonymous/authenticated users even alongside broader permissive policies.
Operator keys bypass RLS and remain outside the public app.

These are callable APIs, not an activated transfer campaign. Actual Storage gateway,
cloud permissions and quota behavior are unverified. Hosted queue integration must
bind the receipt's exact hash/length to the selected source before enqueuing; neither
a hash nor an uploaded object grants source admission or research access.
See [standard uploads](https://supabase.com/docs/guides/storage/uploads/standard-uploads)
and [Storage access control](https://supabase.com/docs/guides/storage/security/access-control).
The private queue/ledger preparations below are now implemented; next connect
guarded collector orchestration without activating source capture.

## Prepare Nova and the finite operating campaign

```sh
.venv/bin/python -m saferev.operations plan-slurm --start 2026-11-29 \
  --days 7 --account APPROVED_ACCOUNT --partition APPROVED_GPU
```

This emits **a plan only**, with placeholder resource names; it submits nothing.
Replace these only after confirming the Nova SSH host, scheduler account/partition,
approved GPU/model resources and outbound storage access. Inspect the current
standalone setup tooling under `src/saferev/model_runtime/isu_bundle/`; setup success
is not model-runtime qualification. Never pull a model automatically.

The proposed limits are 21 jobs, one GPU/job, 30-minute allocation, two-hour start/
completion window, 20 versions/job and two model calls/version: at most 840 proposed
operational calls. Submit with UTC scheduler timestamps/TZ=UTC and account for the
cluster scheduler's configured timezone. Singleton/no-requeue prevent overlapping
same-user same-name work and automatic replay; durable leases and model reservations
remain necessary. Verify those scheduler semantics on Nova before submission.

Exact endpoints, source/context selection, UTC windows, total GET/decoded/storage
budgets, model/runtime/token pins and operational/research budget separation need a
finite hashed manifest and its one explicit approval. Then freeze the qualification
procedure, perform the approved bounded qualification, implement/admit the actual
backend and submit the finite campaign. No renewal or permanent scheduler is created.
If GPU allocation does not start before its deadline, retain the queued versions and
record the missed window; do not resample uncertain calls or auto-increase limits.

## Remaining delivery order

1. Connect the locally tested vault/intake/execution boundaries through guarded
   collector orchestration; keep source activation behind finite campaign approval.
2. Obtain Nova resource facts, prepare the exact qualification and operating manifests.
3. Qualify the backend; integrate real annotation, separate verification and host checks.
4. Run recovery/permission checks on the actual hosts; conduct the frozen five-method
   study only after its original input/reference/reservation gates pass.
5. Review the exact runtime repository, projection and permissions; activate the public
   deployment and finite schedule, then verify the returned URL and real status.

Original research evidence, stopped C2/Q2 attempts and ceilings remain unchanged.
The November29 target is a new release target, not a reset of the October25 outcome.

## Prepared private intake queue

`supabase/003_private_intake.sql` and `operations/intake.py` prepare a private service-
only intake boundary. Enqueue requires matching source/blob hashes, byte length and
existing private object metadata. Duplicate intake retains its original source view
and records presence count/latest collection time; conflicting bound metadata fails.
Claims are limited to 20 versions with 30-minute server-clock leases and use row
locking/SKIP LOCKED. Stale leases cannot release another worker's claim. Anonymous and
authenticated roles cannot access the table or call its RPCs.

This queue stores retained observations for later admission. It is separate from the
execution ledger: no intake lease permits an LLM call, and there is no destructive
acknowledgment/delete API. Migration004 and PostgresStore now connect retained intake atomically to private
observation/job/receipt persistence. Catalog and model-stage rules are shared with
the local reference ledger; both can exercise authored controls. Original intake rows
remain retained as TRANSFERRED; there is no archive/delete operation. Gateway behavior, real
multi-session races and actual project permissions still need target integration tests.

For the user's Nova explanation and optional read-only readiness steps, see
[Nova readiness](NOVA_READINESS.md). Continue local development and packaging while
login/project details are unknown; no new setup question or activation is implied.


## Private execution preparation, without activation

Apply `004_private_execution.sql` only after reviewed002/003 in an explicitly selected
project. It prepares private catalog/job/stage/transfer tables and TRANSFERRED intake
status; the client never applies migrations. No project is currently activated.
`PostgresStore.from_environment()` is the trusted operator API. It requires an
operator-installed optional `saferev[postgres]` extra, an explicit Supabase database URL
in SAFEREV_OPERATIONS_DATABASE_URL, and the provider's trusted CA file path in
SAFEREV_OPERATIONS_CA_FILE. Keep both in operator secure settings; no database URL,
password or service credential belongs in the public Streamlit host/export.

The API verifies the existing schema and enforces TLS hostname/certificate validation.
`ingest_intake(lease, raw)` checks exact source bytes and selected normalized identity,
then commits observation, optional job, receipt and TRANSFERRED status together.
A failed transfer rolls back together. If the commit acknowledgment is lost, inspect
or repeat the same bound transfer to read its immutable receipt; no model call occurs.
A clock-only unchanged version is retained without another model job. Do not delete
or re-enqueue retained stages to resolve uncertain inference.

The shared ledger retains raw model stages, supports validated-stage recovery, blocks
uncertain completion, and atomically compares prior field values and scope before
finalizing. Actual capture inference is still disabled; tests use authored controls.
This database API is independent of the future Nova HTTPS worker transport. Current
work leaves SSH, Slurm, scheduling and GPU qualification untouched. Local PGlite tests
exercise actual SQL semantics; real managed database/TLS/REST/Storage permissions and
concurrent sessions still require target checks before use. See
`outputs/hosted_ledger_v1/` and the canonical architecture for exact verification.

## Exact-source handoff APIs

`operations.handoff.retain_source(observation, raw, url, service_key)` reparses the
selected normalized observation before any storage request, retains/read-verifies its
private object, then enqueues the exact binding. NWS input must include its CAP XML;
an active-alert JSON stub cannot substitute. IPAWS input is the selected delayed CAP
body; retain its original carrier separately under the admitted collector policy.
GTFS/WZDx inputs retain their complete bounded snapshot with selected native identity.
A failed enqueue leaves the immutable private object retained; no automatic retry or
cleanup hides the attempt. Save returned vault/intake receipts as campaign evidence.

After an explicitly bounded `HostedIntake.claim(limit=...)`, pass each lease to
`operations.handoff.transfer_source(lease, store, url, service_key)`. It read-verifies
the private bytes and calls the atomic PostgreSQL intake transfer. It does not
release/reclaim failed work, call an LLM, publish a result or create a schedule.
The caller's finite campaign must account for storage GET/POST, intake RPC and transfer
GET requests. Existing policy/source-context checks and finite approval remain required.

The all-four-family integration test exercises two versions each through mocked
Storage HTTP plus actual disposable PostgreSQL SQL, duplicate enqueue, leased transfer,
authored annotation/separate verification, guarded catalog and sanitized JSON readback.
This is offline integration evidence; it does not activate a collector or qualify an LLM.

## Four-source collector preparation and local walkthrough

`operations.collection.prepare_batch` accepts already admitted four-root response
bytes; it makes no request and does not open a research registry. NWS input is a
FeatureCollection plus separately supplied current advertised CAP bodies. It validates
body URL/identifier and any advertised sender/source time; an absent body remains
CONTEXT_REQUIRED. References are not silently fetched or promoted to established ancestry.
IPAWS retains its JSON carrier and exact JSON-string-to-UTF-8 derivative separately;
incompatible XML encoding declarations reject without rewriting bytes. GTFS/WZDx bind
the selected native identity to the complete retained snapshot. Duplicate identities,
including outside the selected prefix, cannot silently win. Differential GTFS fails;
malformed transit snapshots fail as a whole under the existing parser. Empty feeds
produce no cancellation. Feed/row failures and omitted-prefix counts remain explicit.

Bounds:20MB/carrier;1000NWS/IPAWS carrier rows;10000GTFS/WZDx records; at most20selected
versions;5MB/NWS CAP body and20MB total supplied NWS bodies. A bundle retains carrier,
derivatives, supplied bodies, failed rows, selectors and transformations. `write_bundle`
requires a new directory; `read_bundle` requires its externally retained manifest SHA,
reparses exact bytes and rejects missing, changed, symlinked or extra objects. These
are private source artifacts, excluded from the public runtime.

`handoff.retain_prepared_batch(..., journal=<new-file>)` independently rebuilds the whole bundle,
uses its private snapshot to prevent caller mutation during I/O,
read-verifies every private object, retains its immutable provenance manifest, then
enqueues only PREPARED observations. Its exclusive fsynced journal records pending
and acknowledged operations, including partial failure, without exception prose or
credentials. It never resumes/retries automatically. Up to21source objects plus one
manifest mean at most22objects/66Storage requests, plus20enqueue RPCs per batch when
all are new. Budget downstream claim/readback/transfer/publication separately. Include
all bytes/requests in the exact finite approved campaign before invoking real services.
The retained manifest/journal joins provenance to intake receipts; this is not a new
public provenance RPC or a cross-service atomic transaction. A partial transfer keeps
its private objects/journal; inspect before any separately authorized continuation.

Review the complete authored carrier-to-catalog path with a new output directory:

```sh
.venv/bin/python -m saferev.operations collection-demo --output /private/tmp/saferev-collection-new
SAFEREV_PUBLIC_MODE=preview \
SAFEREV_PUBLIC_SNAPSHOT=/private/tmp/saferev-collection-new/public.json \
  .venv/bin/streamlit run public_app.py --browser.gatherUsageStats false
```

Eight bundles cover two versions of each family, existing local two-stage controls,
guarded catalog and public JSON. This collects nothing and calls no LLM. Actual
four-root collection still uses capture_guard v2 and its separately approved exact
card/window/aggregate bounds. Collector/controller scheduling and real Storage/REST/
PostgreSQL/Streamlit activation remain separate unfinished steps. Nova work is excluded.

## Finite root-capture controller preparation

`operations.campaign` compiles explicit UTC windows, up to seven days: NWS/GTFS/WZDx
are due every15minutes, with IPAWS added every6hours. Plans bind exact root endpoints,
query parameters, request/transport/decoded totals and implementation hashes. No child
CAP URL or Storage transfer is covered. Source completeness/eligibility and actual
model execution are separate gates. `PROPOSED` never becomes approval by itself.

Prepare review files in a new directory with explicit bounds:

```sh
.venv/bin/python -m saferev.operations propose-campaign \
  --id REVIEWED_CAMPAIGN_ID --start YYYY-MM-DDT00:00:00+00:00 --hours 24 \
  --response-bytes REVIEWED_PER_RESPONSE_BYTES \
  --transport-total REVIEWED_TRANSPORT_TOTAL --decoded-total REVIEWED_DECODED_TOTAL \
  --output /ABSOLUTE/NEW_PROPOSAL_DIRECTORY
```

This produces plan.json, exact windows.json and summary.json with hashes/counts. It
creates no approval or scheduler. For actual operation include the selected canonical
`--project-url` and absolute `--capture-root` on the approved persistent CPU host.
The deadline is absolute; no automatic renewal or late catch-up is generated. Aggregate
byte bounds may stop the campaign before every proposed window runs; inspect the
calendar's worst-case totals against those caps. NWS area selection is explicit via
`--area`; the archive query is fixed to20records ordered by sent time.

Migration005 prepares private PostgreSQL campaign/cycle tables. Existing service role
can reserve/finish; anonymous/authenticated roles cannot read or write. Apply it only
in the separately selected reviewed project. The client never runs migrations or
creates roles/credentials. Actual capture requires direct verified-TLS operator
PostgreSQL and matching project destination; SQLite is restricted to authored controls.

A claim atomically reserves the whole cycle's worst-case requests and both byte layers
before dispatch. Completion records observed counts separately and never refunds the
reservation, including unknown/failed work. MISSED windows never dispatch later;
BUDGET_BLOCKED work never silently gets a new allocation. Unresolved expired RUNNING
leases stop further dispatch for operator inspection; there is no automatic reclaim.
The retained private controller.json contains the exact lease for that inspection.
Database server time controls PostgreSQL leases, and finalization reports EXPIRED if
its ownership deadline passed. Failed/terminal windows cannot be rerun by reopening.

Four-root cycles call the unchanged capture_guard v2 entry. The separately identified
fast subset adapter uses the same pinned v2 pre-decoding transport/decoder and worker,
explicit non-due IPAWS skip state and a three-root allowlist. It cannot issue duplicate
or additional URLs. Raw transport, bounded decoded output, failures and receipts remain
local/private. Decoder-emitted byte counts come from retained v2 decode_result records;
a failed HTTPX buffer may retain fewer bytes. Main-thread/process-alarm limitations
apply; this Unix implementation is tested on the current macOS environment.

The operator-only entry `scripts/run_collection_campaign.py --help` describes one due
window invocation. It requires explicit --live plus externally pinned plan/approval,
checks current implementation/resource binding, and never creates an approval. The
approval file must correspond to the user's already-approved exact finite campaign;
a generated flag or model output grants no authorization. Do not supply secret values
in arguments; use operator secure environment settings for the database URL and CA.
Root scope excludes child CAP URLs, uploads, enqueue and publication; those requests
need their own explicit aggregate admission. No permanent trigger is installed.

The capture destination must be a reviewed persistent private filesystem. An ephemeral
hosted runner with automatic Storage export is not implemented by this root-only
controller; durable export/child-body integration remains open before that deployment.
Neither Nova nor GPU access is required for CPU collection preparation.

Offline review, with no source/model calls:

```sh
.venv/bin/python -m saferev.operations campaign-demo --output /private/tmp/saferev-campaign-new
```

Its fixed authored clock drives one four-root cycle and one three-root cycle through
v2 capture, receipt binding, batch preparation and an isolated pending queue. NWS body
context stays missing; it issues no additional URL. The three unique queued versions
remain PENDING and op_attempt stays empty. Preview its public.json with the existing
public app. This demonstrates collection/analysis independence, not an activated feed.


### Independently verify the staged public export

From a trusted source checkout, before copying the export into an isolated
runtime repository (and before any Git metadata or build artifacts are added):

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src .venv/bin/python \
  -m saferev.operations.public_release /ABSOLUTE/NEW_PUBLIC_EXPORT
```

This fails on any extra or missing path, symlink, byte mismatch, or forged
manifest, using a fresh deterministic allowlisted build as the reference.
Use a quiescent private staging directory. A pass verifies the export only,
not the source checkout's trust, host installation, database permissions or
deployment readiness. Never point the host at this full research repository.
For current provider documentation consult
[Community Cloud deployment](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy),
[dependencies](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/app-dependencies),
[secrets](https://docs.streamlit.io/deploy/concepts/secrets), and
[Supabase API security](https://supabase.com/docs/guides/api/securing-your-api).


### First release: empty read-only dashboard (model runtime undecided)

User selected Streamlit Community Cloud and a new dedicated Supabase project.
Do not initialize the private vault/intake/worker/campaign migrations merely to
make the dashboard available. Provision the dedicated project, confirm identity
and free-plan availability, apply only `supabase/001_public_projection.sql`, then
run `supabase/check_public_projection.sql`. All permission booleans must be true
and the initial row must be absent. This metadata check is not a REST/Storage audit.

Generate a fresh initial projection SQL file from the trusted checkout:

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src .venv/bin/python \
  -m saferev.operations.bootstrap /PRIVATE/NEW_initial_empty_projection.sql
```

Inspect and run once in the selected project's SQL editor, after the permission
audit passes. This is an empty NOT_QUALIFIED/NOT_RUN projection, with a generated
timestamp and exact canonical SHA; it contains no source observations. The
publication RPC requires an absent prior revision and rejects overwriting any
existing projection. If acknowledgment is uncertain, inspect revision and
status before taking another action; do not rerun blindly. Re-run the read-only
audit to compare the revision/count. Check actual anonymous GET and denied write
and publish RPC access, including authenticated role where applicable. Use only
the verified public archive in the isolated host repository. Use publishable/anon
credentials only; no service keys or private SQL in that repository. Verify
all dashboard pages and actual URL with the initial empty projection; keep the
app private during validation if supported. Roll back by disabling/unsharing
the app and removing its connection; preserve database evidence. No analysis,
benchmark or collection claims follow from empty dashboard availability.
