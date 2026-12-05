# Step 2.4 — Evidence-backed GTFS static context acceptance

Verified partial checkpoint; Step 2.4 remains in progress. No live realtime capture,
real compatibility acceptance, reservation, quota or reference was produced.

`static_acceptance.py::assess_static_context` checks an externally pinned context
card, the original approved acquisition card/result, static ZIP bytes and fresh
capture receipt. It logs structural access before reading each proof set, recomputes
ZIP member hashes/CRC and identity/linkage metadata under the existing bounds, and
rejects mismatched paths, hashes, metadata, acquisition windows and byte counts.
No acquisition request is made; the approved one-GET budget remains consumed.

The context window is explicit UTC, at most seven days, starts after acquisition,
and stays inside declared static-feed dates with a full civil-day margin at both
boundaries. It does not infer an agency timezone or historical compatibility from
dates. Fresh capture start and finish must both lie in the context window.

A realtime feed must explicitly declare the exact static feed_version. A public
endpoint link, config string, missing version or mismatched version is insufficient
for this acceptance path. Existing GTFS decoding checks the header, spec and context;
only compatible headers receive a REALTIME_VERSION_MATCH scope. Entity/pair policy,
complete grouping, exposure/reservation and semantic truth remain separate gates.
A compatible context report never grants automatic assignment or quota eligibility.

`context_card_example.json` illustrates the retained real acquisition proof chain
with a bounded proposed UTC context window. It is not a selected/activated live
collection manifest, does not authorize requests and has not been applied to live
realtime data. Its original bytes remain evidence if the example window expires;
a future selected cohort needs an additive pinned card, never an invisible extension.

18 focused tests use only mock HTTP acquisitions and temporary capture stores.
Matching versions, versionless/mismatched feeds, failed captures, incorrect source,
window/date boundaries, altered/rehashed metadata, byte/path/symlink failures and
read-only proof preservation are covered. Full suite: 580 passed in 15.04s including
existing Streamlit AppTests; Ruff no-cache, strict Mypy (46 files), diff and frozen
pilot checks pass. All 491 protected baseline files unchanged; original saved packet,
replay/CAP reports and worker/evaluation freezes reproduce. See verification.json.

Next: connect evidence-backed source-policy/context acceptance to fresh registry
membership, cover the remaining source paths, and pin the complete grouping and
collection manifest before Step 2.5. NWS CAP body receipts need a separate bounded
contract; no endpoint expansion occurred. The user-selected future method/input-
transform freeze dependency continues to gate reserved silver references.
