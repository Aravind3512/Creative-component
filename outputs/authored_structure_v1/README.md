# Authored container structure — offline prerequisite

`authored_structure.py::derive_authored_structure` supplies the additive evidence
required by selector_interface_preflight_v1. It first reruns the unchanged pinned
v1 scalar reader and requires its exact externally supplied result hash. It accepts
immutable supplied bytes only, with external manifest, packet, transform, scalar
implementation, scalar-result and structure implementation pins. No raw paths,
URLs, registry, real/reserved loader, models or claim execution.

Every payload object records all exact child keys; every array records its length
and half-open integer index domain. Typed paths distinguish string object keys
from integer array positions. Empty objects/arrays, missing members and null scalar
leaves remain distinct. A complete fresh leaf walk reconciles with each source's
v1 observations. Raw/source bindings and v1 schema/duplicate/type checks precede
reparsing; no unvalidated alternate decoder bypass is exposed.

Source/node/depth/input bounds remain enforced. Each row is charged before retention
and final incremental encoding caps the combined scalar-plus-structure receipts at
1 MB. Valid but oversized evidence fails explicitly. Output is immutable hashed
bytes with semantics/authenticity/isolation unverified and execution disabled.
This is structural presence evidence, not scoped selector meaning, target mapping,
a full dependency/runtime freeze or Step 2 closure.

18 new cases / 175 combined focused tests pass (1.22s); full 800 tests including
count-gate regressions pass (20.39s), whole Ruff no-cache and strict Mypy 59 source
files pass. Frozen pilot and three exact in-memory reproductions pass; no UI change.
Tests retain exact prior v1 results and cover all empty/missing/null distinctions,
nested typed paths, six external pins, raw/source failures, mutable inputs, inherited
node/depth/input limits and expansion from under 20 KB raw input. Initial Ruff loop
closure warnings were resolved with a per-source bounded iterator; diagnostics remain.
Coordinator review only. Existing production/frozen modules, tracked evidence, real
index and ledger remain unchanged. Two structure results reference the retained
preflight fixture raw/packet/manifests; no duplicated real source evidence.

Next: an authored selector/geography comparator over these pinned observations,
with exact namespaces/status/reasons and explicit unmapped context; no semantic
operations or target equivalence. Broader time/value/correspondence and reference
roles remain separate unresolved prerequisites.
