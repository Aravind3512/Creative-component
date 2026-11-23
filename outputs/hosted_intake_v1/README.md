# Private hosted intake: offline preparation

The new service-only intake adapter/migration retain source observations linked to
private raw objects. This is not the hosted execution/catalog or model-stage ledger.
No actual cloud connection, upload, source/model call or research access occurred.

Enqueue requires matching observation/raw hash and length plus private Storage object
metadata. Identical intake retains its source view and tracks repeated presence.
Conflicting bound metadata is rejected. Claims are limited to twenty records and use
thirty-minute server-clock leases; stale owners cannot release a reclaimed lease.
Inspection/release are available, but no destructive acknowledgment exists before a
durable execution ledger is connected. IntakeLease.execution_authorized is always
false. Public app/export and the local authored worker are unchanged.

Sixteen new HTTP-contract tests pass; the combined focused suite has 83 passes in
5.25s. Full suite: 1,375 passes, one skip, 21 subtests in 47.67s. Strict Mypy passes
128 source files; changed Ruff passes. Whole Ruff retains 298 baseline findings in
five unchanged historical builders. Source hashes and verification logs retained.

check_intake_sql.mjs: 33 PGlite 0.5.17 checks on representative Storage metadata and
actual preparation SQL/RPCs: anonymous/authenticated denial, missing raw prerequisite,
size mismatch, four-family intake, duplicates/conflicts, bound checking, sequential
nonoverlap, wrong/released/expired leases and retained rows. Metadata fixtures are
explicitly AUTHORED and do not stand in for actual stored source-byte verification.
Actual Supabase REST, managed Storage, multi-session races and queue/execution
integration remain unrun. Do not treat these checks as deployment acceptance.

The current local runtime package is in outputs/local_release_v1/. Nova purpose and
optional readiness instructions are in deploy/NOVA_READINESS.md. The user asked for
continued local development/packaging while setup is unknown; no activation occurred.
