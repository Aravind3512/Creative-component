# Public release contract — November 22, 2026

User approved implementation of the reviewed series plan in this chat. Target:
public read-only Streamlit site by November29, with free-host idle wake-up accepted,
durable Supabase storage, bounded collection and three Nova windows daily. This is
an additive release contract, not retrospective completion of the October25 contract.
Execution progress remains only in STATE.md and ../PROJECT_WORKLOG.md.

## Required behavior

- Ingest NWS, delayed IPAWS archive, MBTA GTFS-Realtime and Iowa WZDx through existing
  bounded parsers and source policies. Preserve exact source bytes and identity.
- Explicit core domains: CAP event/severity/urgency/certainty/effective/expiry plus
  source lifecycle; GTFS cause/effect/active periods with informed-entity scope;
  WZDx vehicle impact/event status/scheduled dates with geometry/direction scope.
- Independently retain source time, collection time and analysis time. Repeated
  content does not cause repeated model work. Empty feeds do not retract claims.
- Two model stages: LLM annotation and separate LLM verification. Preserve raw,
  failures, disagreement and unrun work. The host binds source values and checks
  full scope/context/expected prior state; model output grants no execution permit.
- Queue claiming, stage reservations, terminal outcomes and public publication
  survive restart without duplicate inference/application. Public views never expose
  private raw attempts, permits, storage paths or write controls.
- Public navigation: overview, alerts, change detail/history, methods/results and
  processing status. Keep internal app.py and all frozen evidence available.

## Selected deployment and bounded operating plan

Streamlit Community Cloud reads a sanitized projection; Supabase PostgreSQL/object
storage retain operational data independently. Small GitHub Actions collector uses
15minute due checks for NWS/GTFS/WZDx and6hour IPAWS checks. Nova receives a finite
seven-day schedule at06:00/14:00/22:00 America/Chicago, max21jobs, one approved GPU,
30minute allocation and2hour completion window. Max20versions/job/two calls/version,
proposed840operational calls/seven days. Resources, UTC windows, exact endpoints,
model/runtime pins and aggregate request/storage/transport limits require concrete
approval manifests before activation. No automatic renewal, charges or model pulls.

Existing14qualification/0study and16/88/104 research ceilings remain unchanged until
an explicitly approved allocation amendment. New software tests/demonstrations are
not live operation, reference annotation, benchmark coverage or model accuracy.

## Delivery and acceptance

1. Reconcile remote six/local two commits, retain both histories and unrelated work.
2. Build operational contracts/persistence, then four-source domain adapters/queue.
3. Qualify Nova and integrate annotation/verification/guarded history.
4. Deliver public UI, fixed five-method evaluation and failure/recovery checks.
5. Prepare minimal runtime deployment export; inspect exact permissions/data/assets,
   then activate the reviewed deployment and finite schedules.

Each usable increment receives focused/full tests, Ruff/Mypy/diff and applicable UI
checks, canonical checkpoint and private GitHub persistence when access permits.
No wholesale backend rewrite or frozen-data migration. GitHub connector authentication
works; terminal authentication/fetch and the exact-history merge now work. Source/API credentials, cloud
accounts and actual Nova allocation must be provided via their normal secure flows.
Unmet external gates are reported explicitly; they do not block independent software.
