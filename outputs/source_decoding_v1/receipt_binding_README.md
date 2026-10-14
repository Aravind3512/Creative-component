# Step 2.3 receipt binding checkpoint — October 13, 2026

`src/saferev/capture_binding.py` adds a read-only boundary beside the frozen worker.
`bind_capture(store, attempt_id, expected_config_sha256=...)` requires the externally
pinned digest of the worker's canonical stored configuration bytes, rather than the
presentation card bytes (which may have a trailing newline). It takes a nonblocking
shared lock on the existing worker lock, so an active capture cycle causes deferral.
It does not create a store, modify receipts, run network requests or decode a carrier.

The reader checks configuration canonicalization, receipt/config/request agreement,
aware collection-start and finish clocks, bounded byte/hash/path/charge consistency,
response metadata and status. Each row's original fields survive rejected binding.
Failed/interrupted/pending, truncated, unsuccessful HTTP or retained-error captures
cannot be usable. A correctly hashed partial body can remain available for audit.
Store-level failures raise explicitly; no alternate source or receipt is substituted.
Unknown completeness and unassessed benchmark eligibility remain explicit.

Only controlled temporary mock-transport cohorts were read in this checkpoint.
No fresh research intake was accessed. Before using this API on fresh material, the
caller must satisfy and log the exposure/reservation protocol; this reader alone
neither assigns groups nor authorizes semantic access. Local consistency is not
source authentication. There is no carrier extraction or CAP profile validation yet.
IPAWS embedded CAP will require separate envelope and derived-body hashes/field paths;
NWS index rows alone cannot become CAP body receipts. Do not fabricate missing legacy
capture context. Those boundaries are the next checkpoint within Step 2.3.

Checks: 27 focused receipt tests; full combined suite 356 passed in 7.65 seconds;
Ruff no-cache and strict Mypy on 31 source files pass. Full suite includes existing
Streamlit AppTest coverage; no app/UI code changed and no new server probe was run.
Pilot preflight is FROZEN_INPUTS_VALID. Saved packet/replay/CAP report match in-memory
builders; evaluation and worker freezes match. All 379 protected baseline files match.
One Ruff SIM117 formatting failure was corrected and the final full suite rerun.

Evidence: receipt_binding_preservation.json and receipt_binding_verification.json.
Step 2.3 is IN PROGRESS; this checkpoint does not close the four-source gate.
