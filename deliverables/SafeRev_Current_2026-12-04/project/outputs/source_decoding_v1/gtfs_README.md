# GTFS source-policy checkpoint — October 13, 2026

Added gtfs_policy.py and 19 offline boundary tests. All entities, selectors and
translations remain source-associated. Period presence distinguishes explicit zero
from missing/unbounded endpoints. New communication/impact periods supersede
active display periods; ignored active-period problems remain separate diagnostics.
Impact intervals must fit communication intervals without widening. Static dataset/
version/ZIP/receipt/endpoint/window context is explicit, never inferred from IDs.
Unsupported protobuf fields, differential feeds, duplicate IDs, wrong source clocks,
resource bounds and bad selectors remain retained failures. Unknown static context
blocks ordering/reservation. Static selector-to-real-world interpretation remains
semantic work; no direction meaning is invented.

Reference: [official GTFS specification](https://gtfs.org/documentation/realtime/reference/)
and [period migration](https://gtfs.org/documentation/realtime/examples/migration-active-period/).
The installed bindings expose all three period fields (verified descriptor inventory).
Full snapshots refer only to their bound publisher feed, not global incident coverage.
Adjacent distinct entity contents count candidate changes; capture repeats remain.
Selector/period array reordering alone does not create a changed version. Clock ties,
regressions, failed/ambiguous snapshots, changed namespaces and disappearance prevent
unsupported bridges. Missing feed presence never means restored service or authentic
lineage. No benchmark eligibility or semantic mutation is inferred.

All 13 legacy protobuf captures inspected with unknown receipt/static context,
zero eligible/reserved pairs. Report/schema/preservation are additive. Focused 19 tests
pass; full 444 tests in 11.88s; Ruff no-cache and strict Mypy (36 files) pass. AppTest
included; no UI change/server probe. Step 2.3 remains open for road/CAP integration.
