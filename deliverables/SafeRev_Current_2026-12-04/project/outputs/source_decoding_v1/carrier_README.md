# Step 2.3 CAP carrier checkpoint — October 13, 2026

`src/saferev/cap_carrier.py` rebinds one capture via the verified read-only receipt
reader, rather than accepting a caller-supplied binding or unchecked model copy.
Only controlled temporary mock cohorts were inspected. No fresh intake, requests,
model calls, labels, claims, group assignment or benchmark eligibility occurred.

For IPAWS, the original JSON envelope bytes/hash stay in the binding/store; all
parsed unknown fields and invalid rows stay in the retained envelope. Each embedded
`originalMessage` string gets an indexed JSON pointer, separate derived UTF-8 bytes/
hash and parent envelope hash. Its issuer is read from CAP, never archive row IDs.
JSON unescaping and UTF-8 encoding are explicit transforms, not claims of original
wire XML bytes. Unicode/newlines are retained in the derivative. A non-UTF-8 XML
encoding declaration blocks parsing; the derivative is retained without declaration
repair. Malformed XML retains its decoder failure and does not erase subsequent rows.
Oversize/surrogate/nonstring rows retain the parent string/value and indexed reason.
Duplicate archive rows preserve separate indexed provenance, even with matching hashes.

NWS FeatureCollection rows remain index metadata. IDs and properties do not supply
captured CAP body bytes: CAP_BODY_RECEIPTS_REQUIRED stays explicit. Unknown shapes,
duplicate JSON keys, invalid UTF-8/non-JSON constants, oversize arrays, wrong families,
failed/truncated envelopes produce retained diagnostics. Neither carrier coverage nor
signature/profile authentication is established. Receipt context completeness means
local provenance consistency only; semantic and benchmark eligibility are unassessed.

Call `inspect_cap_carrier(store, attempt_id, expected_config_sha256=...)` only within
the exposure/reservation protocol. It checks the receipt again and honors the worker
lock. The API itself does not assign groups or log/authorize fresh semantic access.
The frozen offline card/worker remain unchanged. NWS body acquisition will require an
appropriate additive capture contract before live use; the current index card cannot
silently be expanded to fetch arbitrary body endpoints. Legacy exposed artifacts lack
these receipts and were not adopted or given fabricated context.

Checks: 30 focused tests passed in 1.15s; final combined full no-cache pytest passed
386 in 9.07s, including existing Streamlit AppTest coverage. Ruff no-cache and strict
Mypy (32 files) pass. Pilot FROZEN_INPUTS_VALID; saved packet/replay/CAP report reproduce
through in-memory builders; evaluation and capture-worker freezes match. All 384
protected baseline files unchanged. Initial lint found an unused fixture import and
long fixture literal; both corrected before final checks. No UI source change/server
probe; existing localhost permission limitation was not retried.

Evidence: carrier_inspection_schema.json, carrier_verification.json and
carrier_preservation.json. Step 2.3 remains IN PROGRESS. Next: CAP body/area/date/
distribution and declared IPAWS profile checks, followed by GTFS/WZDx decoding and
policy eligibility. Do not advance to 2.4 before the entire four-source gate passes.
