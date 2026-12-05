# Step 2.2 — Capture-only worker definition and offline verification

October 13, 2026 (America/Chicago). Implements a separate capture boundary without
changing the frozen legacy modules, application database or previously exposed data.
No live source/model request or persistent worker launch occurred in this gate.

## Contract and storage

`config.json` is a **live-disabled definition card**, bounded to October 13–20 UTC;
`collection_manifest.json` binds it, the frozen v1 evaluation/source policies and the
exposed inventory. Resource defaults: 15-minute poll interval, one HTTP attempt per
eligible stream/poll, 20-second request timeout, 20 MB decoded body cap, 4 GB charged
cohort cap, 5,000 requests and at most seven days. Backoff doubles on consecutive
failures to a one-hour ceiling; scheduling and budget survive restart. No bound is
extended automatically. Subsequent live cards require additive parent identities,
new explicit windows and disclosure of changed configuration; do not edit this card.

Fresh data uses a separate cohort store, e.g. `data/collection_v1/<cohort-id>`:
immutable SHA-256-named decoded response bodies, `config.json`, `captures.sqlite`,
and a Unix process lock. Requests are journaled PENDING before dispatch, including
start time, stream/family/endpoint/filters and canonical stored-config hash. Results
retain finish time, HTTP status, selected response headers, observed bytes, conservative
charged bytes, raw path/hash, truncation and errors. Completeness stays UNKNOWN;
format decoding stays NOT_DECODED. Hash-identical bodies share content, but every
capture has its own receipt. HTTPX decompressed content bytes are retained; original
Content-Encoding is recorded, and no wire-level equivalence is claimed.

Interrupted requests are preserved as INTERRUPTED with their full reserved-byte
charge. Transport failures likewise keep conservative reservation charges; observed
zero bytes is not a claim that no unobserved traffic occurred. Disk failure leaves
the durable PENDING request for recovery. Atomic no-overwrite hard-link publication
and content verification protect raw objects. Crashed unpublished `.partial-*`
objects remain evidence; no cleanup silently removes them. Unix flock releases on
process death and rejects overlapping cycles. This implementation is verified on
macOS; Unix locking is also intended for Linux, not tested on Windows.

## Source and split boundary

The four configured public endpoint defaults are inherited from current SourceSpec.
IPAWS uses a bounded top-100 archive query; NWS is the active index; transit/road
capture full response bytes within resource bounds. This does not fetch every CAP
body, paginate archives or prove a complete feed. The emitter neither links versions
nor interprets absence as resolution. Endpoint availability/schema were not checked.

Originating issuer, actual declared source version, GTFS static-feed context and
complete provenance beyond capture must be decoded/validated in 2.3. New material is
raw structural intake, not semantically inspected or assigned a split. Manifest
pins the original v1 assignment salt/rule by protocol hash; grouping/mirror screening
and the exact byte implementation remain 2.4. Unknown required identity/static version
or unresolved mirrors must quarantine intake rather than count reserved coverage.

## Operation

Inspect the CLI without network or store writes:

```sh
.venv/bin/python -m saferev.capture_worker --help
```

A later authorized live run needs both `--live` and a separately pinned live-enabled
card. The current definition card intentionally refuses dispatch. CLI cycles default
to one and cap at 100; no unlimited daemon, login service or deployment was installed.
After a later live card is verified, an example bounded invocation is:

```sh
.venv/bin/python -m saferev.capture_worker --config PATH_TO_LIVE_CARD --store data/collection_v1/COHORT_ID --live --cycles 1
```

No current working app path or database changes. Existing saved data remains exposed
and cannot be relabeled fresh. Runtime-provider choice remains Step 4.

## Scheduled development

`docs/STEP2_WORK_PROMPT.md` contains the exact active five-hour in-chat automation
prompt. The worklog is the only live tracker. Each run resumes one unverified
numbered gate, checkpoints evidence and stays quiet on unchanged blockers. It stops
and deletes itself only after actual Step 2 closure. This schedule develops the
collector; it is separate from continuous capture availability. Local scheduled work
needs the computer on, desktop app running and its normal permissions.

## Verification and next gate

Boundary tests use mock transports and temporary databases/stores, never real feeds.
They cover duplicates, retained receipts, byte/request windows, oversized bodies,
HTTP/outage/backoff, transport reservation charges, process interruption, restart,
configuration drift, symlink boundaries, concurrency, mid-cycle window expiry,
disk failure, credentials, redirects and unchecked model copies. Final software,
freeze, preservation and schedule parity receipts accompany this directory.

Step 2.2 closes the contract/offline-worker gate. It does not establish live capture,
provider/schema availability, policy-eligible pairs, grouping, fresh reservation or
complete RUN-01 continuous-operation evidence. Next is 2.3: source-aware decoding and
policy-eligible candidate linking, with raw provenance and explicit unknown context.
