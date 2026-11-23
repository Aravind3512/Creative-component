# Shared execution ledger — November 23, 2026

Implemented private PostgreSQL preparation and one shared OperationalLedger policy
with the existing SQLite reference. Added exact raw/source revalidation, atomic
retained-intake transfer and immutable transfer receipts. No deployment, actual
Supabase connection, source collection, model call, registry mutation, SSH, Nova,
Slurm or schedule action occurred. Original research gates/budgets are unchanged.

New production files: operations/database.py, operations/postgres.py and
 deploy/supabase/004_private_execution.sql. Existing operations store/contracts/
domain/worker/demo/intake and optional package dependency changed. No frozen research
implementation was edited. PublicSnapshot v1 and public runtime boundaries remain.
Canonical architecture/runbook describe configuration and operator-only ownership.

## Verification

- focused_stage5.txt: 105 passed in7.63s. Covers local behavior, actual PostgreSQL-WASM
  integration, connection configuration, private intake and public export/UI boundaries.
- full_pytest.txt: 1,414 passed, one skipped,21subtests passed in57.10s. Run with
  SAFEREV_PGLITE_PREFIX=/private/tmp/saferev-public-sql-20261122,
  PYTHONDONTWRITEBYTECODE=1 and `.venv/bin/pytest -q -p no:cacheprovider`.
- mypy_final.txt: strict type checks pass for130source files.
- ruff_changed_final.json: empty; changed maintained Python passes.
- ruff_full.json:298existing findings, all in the same five unchanged output builders.
  No new global exclusions or unrelated cleanup.
- `git diff --check`: passed. Existing public/internal Streamlit AppTests run in the
  full suite; no public page or public format was changed by this increment.

PostgreSQL cases execute002/003/004 and shared Python business rules in disposable
PGlite0.5.17 through tests/operational_postgres_bridge.mjs (stdio, no network listener).
Covers all four authored families, binary raw bytes, separate stages, rollback,
server-clock leases, stale prior fields/scope, validated-stage recovery, uncertain
completion stop, public-role denial and service-role use. Transfer tests cover exact
source parsing, missing/stale leases, atomic rollback, lost commit acknowledgment,
idempotent retained receipt, unchanged-content bookkeeping and captured-material
inference denial. These tests do not prove simultaneous-session exclusion or actual
Psycopg wire/TLS, Supabase gateway/managed permission behavior, or model correctness.
The optional production driver was not installed in the existing .venv.

## Failures retained

Initial typing/protocol errors and test harness teardown timeout remain in initial
logs. Harness cleanup now closes its owned stdin pipe and process. The scope guard
regression in scope_guard_before.txt failed because finalization compared fields only;
now WorkItem retains prior_scope and finalization compares it too. Both backends
reject a concurrent scope change. Legacy interrupted items missing that context require
explicit review; no synthetic migration or silent model replay occurs. Initial lint
findings were corrected; whole-repository298baseline remains as described above.

## Next

Connect guarded collector/vault/intake orchestration using authored/offline tests,
then refresh the local package. Actual capture needs its own finite approved campaign;
actual inference needs qualified runtime/admission. Nova remains excluded.

Staged diff verification: maintained code/docs pass. Retained raw pytest failure logs
postgres_initial.txt and scope_guard_before.txt contain six original trailing-space
diagnostics; their bytes are preserved as failure evidence, as required by Git sync.
