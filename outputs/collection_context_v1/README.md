# Proposed MBTA static-context acquisition — October 13, 2026

User requested a proposal, not acquisition. The card is disabled; it adds a separately
bounded public static ZIP endpoint without editing the frozen four-source worker/card.
MBTA's official GTFS documentation identifies the endpoint and includes feed_version,
feed_id and experimental linked_datasets.txt service-alert linkage. See
[MBTA documentation](https://github.com/mbta/gtfs-documentation/blob/master/reference/gtfs.md).

Proposed UTC window: October 14, 01:00–03:00 (October 13, 8–10 pm America/Chicago).
One GET; no retries/redirects/credentials; 128 MB response cap; 180 seconds elapsed;
archive checks are bounded with no disk extraction. Preserve the original ZIP, raw
metadata, hashes and all partial/error receipts. No source/model/claim collection starts.

This resolves context only if declared publisher metadata and exact Alerts.pb linkage
pass. If a realtime feed_version is supplied it must match; absent version retains
an explicit contemporaneous-context limitation. A latest ZIP cannot retroactively
bind old captures or prove authenticity. Unknown context remains quarantined.

Review static_context_acquisition_card_proposed.json; proposal_receipt.json binds its
bytes. No download was performed. Activation needs explicit approval and an additive
approved card preserving this proposal. An expired window needs a new hashed amendment.

## Approved finite attempt

User explicitly approved the proposed bounded request. The proposal stays unchanged;
static_context_acquisition_card_approved.json is an additive child, hash
8c6249557f131fbcde3c720dd51b2fc60a60a6a542b02368d6439ce0d0c1663c. The finite
runner acquire_approved_once.py is waiting for the approved window; waiting_receipt.json
records this actual dispatch state. No request has been made at this checkpoint.
Do not launch a duplicate. The approved card itself stays fixed after execution;
actual outcomes will be in data/static_context_v1/mbta-static-context-approved-v1/.
The 15 offline checks and combined 425 tests passed before runner start. Acquisition
uses a separate module; no frozen capture-card/worker bytes were changed.

## Actual outcome (supersedes waiting checkpoint)

The single approved runner completed inside its window: one GET, 24,596,791 bytes,
2.6871 seconds, no error/retry. Original ZIP/hash, partial crash spool, card, PENDING,
result and metadata access logs are retained in the static cohort folder. The spool
is deliberate crash evidence, not a second acquisition. acquisition_outcome.json
binds actual hashes/counts/times. Do not repeat the consumed request. Static metadata
and declared Alerts.pb linkage are available; realtime cohort/version compatibility
remains pending, and no historical/benchmark eligibility was inferred.
