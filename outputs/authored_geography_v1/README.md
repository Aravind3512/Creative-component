# Authored machine-geography subset — offline prerequisite

`authored_geography.py::compare_authored_geography` accepts a separately externally
pinned mapping, the authored packet/manifest/raw bytes and exact scalar/structure
implementation/result pins. It rederives the pinned evidence and reconstructs only
declared geography roots from validated scalar/container paths. Every current and
available direct-predecessor identity needs exactly one root; duplicates, missing
parents, changed pins and duplicate mapping keys fail. Existing modules stay intact.

Existing Geography validation rejects malformed shapes, duplicate identifiers or
wrong identifier kinds. Missing, null/invalid, UNKNOWN and description-only geography
remain explicitly unassessed/unmapped. Known machine identifiers compare only exact
namespace/identifier/kind tuples with lossless set ordering. Description changes
do not drive the observation; no aliases, spatial equivalence, NLP, guessed scope
or target matching. Every parent and missing-direct/older context is retained.
CANCEL emits lifecycle-only NOT_ASSESSED; other relations emit DEFER. Metadata
observations do not become semantic decisions, operations or applied state.

Saved two complete authored examples (equal identifiers and different namespaces),
raw blobs, packet/manifests/mappings/results, schema and exact pins. The initial
third-parent test fixture shared an identity dictionary; recursive hash propagation
visited it twice and failed. A detached fixture copy fixes it; the original failure
and formatting diagnostics remain. No real or production result used that fixture.

21 new cases / 196 focused tests pass in 1.10s; full821includingcountregressions
passes19.28s. Whole Ruff no-cache, strict Mypy60sourcefiles, frozen pilot and three
exact in-memory reproductions pass. No UI change. Existing tracked code/evidence
and real corpus/registry remained unchanged before continuity edits. Coordinator
software review only, not semantic/independent closure review.

This completes a synthetic geography-identifier observation subset, not affected
lane/route/direction scope, geometry interpretation, time/value mapping, the complete
metadata method, source-aware claim extraction, target correspondence, model methods,
actual role isolation or full method/reference/runtime freeze. No real/reserved
loader, source collection, model/reference call or actual claim execution. All
existing source context/mirror/identity/exposure and quota shortfalls remain.
