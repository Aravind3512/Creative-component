# WZDx 4.0 policy checkpoint — October 13, 2026

Version-specific decoder retains full header/source list/features/geometry/lanes,
relationships and source/feed/event/creation/schedule/retrieval clocks. Unsupported
versions stay deferred, without importing 4.2 defaults into 4.0. Official versioned
USDOT field/enum documents and source hashes are retained in wzdx_v4_0_spec_receipts/;
browser cache failures were followed by one permitted bounded documentation retrieval,
not feed polling. Actual 4.0 enums govern direction, date/spatial accuracy, location,
vehicle impact and lanes. Upstream coordinate/lane order is preserved; physical
accuracy/full lane coverage is not independently established. Field checks are not
full JSON Schema certification. Additional optional domains remain integration work.

Continuity uses publisher/stream/source organization/source ID/event ID and strictly
increasing event-update clocks; feed-generation times never repair ties. Global batch
screening prevents an earlier candidate remaining eligible after a later tied-content
conflict is found. Raw duplicate/repeat/clock-only/stale/scope-drift observations stay
separate. Invalid rows preserve raw content and do not erase later records. Disappearance
never supplies restoration; reappearance discloses its observation gap. Relationships
or new IDs do not create revision lineage. All semantic/benchmark outcomes unassessed.

22 focused checks pass; full no-cache suite 466 in 8.79s; Ruff and strict Mypy (37 files)
pass; AppTest included. Frozen pilot, evaluation/worker inputs and saved packet/replay
match. Source/data/evidence baseline hashes remain unchanged. Legacy report retains
13 exposed snapshots, metadata gaps and clock conflicts; zero eligible/reserved pairs.
Step 2.3 remains IN PROGRESS for full source/receipt/schema/profile integration.
