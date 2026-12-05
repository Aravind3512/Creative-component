# Read-only NWS body receipt binding — October14

Adds nws_body_binding.bind_nws_body(store, attempt_id, expected_card_sha256, registry,
actor, session), separate from capture and from policy/group/reference production.
No current capture code/dependency pin or approved card was changed by this module.

The reader takes a shared nonblocking existing capture lock, validates the stored
approved card against its external digest, checks the collection manifest pin,
controller pending/result, complete unique ordered attempt inventory, typed pending/
result consistency and transport/decoded charge accounting. It replays only the
pinned parent URI metadata, logs structural access, binds exact in-store paths,
hashes and lengths, and re-decodes transport with the original output-capped decoder.
Unsupported/corrupt/incomplete content remains unusable; ordinary failed captures
retain their typed receipts and diagnostics. A controller with no final summary
or invalid metadata fails explicitly; partial/interrupted files are not repaired.

BodyBinding.body is excluded from JSON/model serialization. capture_usable means
local request/byte consistency only, never CAP schema/policy validity, authenticated
lineage, source meaning, whole-feed completeness or benchmark eligibility. There is
no API for automatic delivery, no assignment/claim change, and grouping explicitly
remains ATTACHMENT_SCREENING_REQUIRED. The reader itself is not OS role isolation.
Future callers must continue source-policy checks and complete metadata/attachment
screening before any allowed semantic packet or quota credit. No fresh actual body
was read or displayed while implementing this reader.

Verification:13 focused tests in2.21s; full647 tests in17.17s including existing
AppTests, Ruff no-cache, strict Mypy53 files, frozen pilot and saved reproduction.
Tests cover gzip/identity success, body/transport/checksum/path corruption, summary/
pending/duplicate-key/extra-attempt tampering, failed HTTP, active lock, full two-
attempt accounting and traversal IDs. All captures use authored data/mock HTTP in
temporary stores; source bytes stay out of serialized bindings. Source store bytes
are unchanged by binding. Initial12-test result and final13-test result retained.
No independent Astra review or live request/model/claim/reference call in this step.

Next: execute the approved replacement NWS body run only in its explicit window,
retain results sealed, then bind receipts structurally. Metadata index stubs still
need an explicit non-version attachment design; do not convert them into eligible
versions, discard them, or override quarantine to manufacture quota progress.
Step2.5 is incomplete and source quotas/reference-freeze dependencies remain.
