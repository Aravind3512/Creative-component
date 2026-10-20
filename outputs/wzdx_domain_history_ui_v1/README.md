# Read-only simulated workflow history

The existing Development fields inspector now offers on-demand inspection of the
bound domain simulation. Current source verification precedes history delivery.
The history reader uses SQLite read-only mode and one consistent read transaction;
it never creates a writable store, queues a job, runs a worker or grants execution.
It checks admission/permit/job identity, current implementation pins, source
correspondence, simulated configuration and identical state history/hashes.

Both stages are explicitly labeled simulations, with statuses, retained byte counts,
failure indicators and unchanged catalog facts. Raw responses/failure text are not
rendered. History is re-read after rerenders and hidden when source provenance changes.

Actual app check (`real_ui.json`): source gate60.1867s, history0.4251s; two VALIDATED
simulation stages (223/199raw bytes), DEFER/UNCERTAIN, terminal DEFERRED,3unchanged
facts. Database/registry hashes match before and after. No parent rebinding, model
calls, queueing or domain-worker execution was allowed by the inspection driver.
No eligible real pair, semantic accuracy or benchmark quota is established.

Nine new behavioral regressions cover read-only access, tampered bindings/config/
source/history, unsafe application status, lazy loading, hidden error text, actual
simulated stage failure and source invalidation after history display. Synthetic
custody callbacks are labeled; these tests are not real-source gate evidence.

Focused26tests/5.34s, full1068/33.31s, whole Ruff no-cache and strict Mypy96files
passed. Initial Ruff long-line diagnostics remain retained. The exact original
workflow/producer/core source hashes, actual qualification counter8/study0 and
resolved backend flags are in preservation.json. Registry snapshot is unchanged.

A separate-process fast saved-evidence consistency command passed; it does not renew
current custody. Checked reproduction guide:
`docs/maintenance/LOCAL_INSPECTION_REPRODUCTION.md`. Another-machine reproduction
and the full research/model/study release remain open. Execution status and precise
next action remain exclusively in the canonical worklog/state.
