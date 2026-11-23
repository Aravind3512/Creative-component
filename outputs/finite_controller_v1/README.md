# Finite root controller — November 23, 2026

Implemented exact finite UTC root plans, durable pre-dispatch budget reservations,
one-window execution and an authored controller-to-pending-queue demo. No actual
source request, model, registry write, cloud migration/deployment, Nova/SSH/Slurm or
permanent trigger occurred. Original research budgets/gates are unchanged.

New source: operations/campaign.py, campaign_store.py, campaign_capture.py,
campaign_demo.py; thin operator scripts/run_collection_campaign.py; migration005.
Four-root cycles use unchanged capture_guard v2. Fast cycles reuse its pinned
transport/decoder/worker with IPAWS skip state and a unique three-root URL allowlist.
The private API dependency is deliberately pinned; implementation drift fails closed.

## What to run locally

    .venv/bin/python -m saferev.operations campaign-demo --output /private/tmp/saferev-campaign-new

Choose a new directory. The retained authored_demo/ is one actual run: seven mock
root GETs over two windows, five prepared observations, three unique PENDING versions
and two missing NWS body contexts. No model attempts are created. Capture metadata
explicitly says AUTHORED_OFFLINE; raw bytes are authored fixtures, not public capture
or benchmark evidence. Root capture, receipt binding and batch preparation are exercised.
proposal_example/ is an authored review-file example; it is not approved or scheduled.

## Verified

- focused_final.txt:134passed6.18s across controller, PostgreSQL, source bundles and
 private handoff; full_pytest.txt:1524passed/1skipped/21subtests49.51s.
- Full environment: SAFEREV_PGLITE_PREFIX=/private/tmp/saferev-public-sql-20261122,
 PYTHONDONTWRITEBYTECODE=1; `.venv/bin/pytest -q -p no:cacheprovider`.
- mypy_final.txt: strict137source files pass. ruff_final.txt: changed Python passes.
 ruff_full.json: same298pre-existing findings in five unchanged output builders.
- Actual SQL uses disposable PGlite0.5.17, synthetic roles and mock HTTP. Covers
 rollback, server-clock leases, no reset/replay, lost reservation commit acknowledgment,
 service-role use and public-role denial. No actual project was provisioned/migrated.
- Full/fast capture checks cover exact cadence, missed windows, no live fallback,
 bound approval drift, byte accounting, compression failure, interruption, scope
 tampering and ownership expiry. Full reservations are never refunded.
- Corrected installed smoke: ../local_release_v5/.170runtime/guide inputs and158package
 resources match exact wheel bytes. Offline regular installation, installed origins,
 authored bundle roundtrips and empty/collection/history/campaign-pending AppTests pass.
 Existing macOS dependencies reused, optional driver absent and .venv unchanged.

## Failures retained

Initial expected failures exposed changed due-cycle scope not being re-derived and
expired finish not returning its stored outcome. Both are corrected. Decoder prefix
regression initially reported0instead of300emitted bytes after HTTPX discarded failed
buffers; controller now uses bounded retained decode_result accounting. The earlier
harness migration-load failure and typing/lint findings remain in their original logs.
No frozen guard, worker, decoder or historical evidence was rewritten.

The first installed smoke harness denied all HTTPX client construction, including the
required mock-backed v2 client. Preserve the initial harness/logs. The corrected
harness instead forbids actual HTTPTransport construction; the same unchanged wheel
passes the retry. No source/network operation occurred in either smoke attempt.

## Open boundaries

This root-only campaign has zero child-CAP, Storage, enqueue, publication or model
requests. Those need separate aggregate admission/integration. NWS index stubs are not
CAP bodies. Actual root execution needs explicit live opt-in, project-bound central
PostgreSQL, reviewed persistent private capture filesystem, exact external plan/
approval pins and target checks. No permanent scheduler is installed or renewed.
An ephemeral hosted runner with automatic durable raw export is not implemented.
Actual TLS/gateways/concurrent sessions and clean Linux installation remain unverified.
Next: child-body/durable export integration, preserving these exact finite boundaries.
