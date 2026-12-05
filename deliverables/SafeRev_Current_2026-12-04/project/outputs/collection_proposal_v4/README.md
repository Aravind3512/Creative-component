# Next bounded observation — disabled proposal v4

**No capture has started. Explicit approval is required.** This is a new window;
all previous capture/import approvals are consumed. Keep these files unchanged.
An approval must create additive enabled child cards with refreshed hashes, never
edit this proposal or replay an old raw store.

Proposed window: **October 15, 2026, 17:30–18:00 UTC / 12:30–1:00 p.m. Chicago**,
covering the next nominal five-hour heartbeat. One cycle only, at most four GETs:

| Family | Exact public endpoint | Query |
| --- | --- | --- |
| NWS | https://api.weather.gov/alerts/active | none |
| IPAWS | https://www.fema.gov/api/open/v1/IpawsArchivedAlerts | `$top=100`, `$orderby=sent desc` |
| GTFS-RT | https://cdn.mbta.com/realtime/Alerts.pb | none |
| WZDx | https://iowa-atms.cloud-q-free.com/api/rest/dataprism/wzdx/wzdxfeed | none |

Maximum 120 seconds total, 20 seconds per request, 20 MB per response and 80 MB
aggregate **for transport and decoded charges separately**. Zero retries,
redirects, credentials, CAP-body followups, documentation/ZIP downloads, model calls
or claim changes. Preserve all raw/transport/receipt bytes and every partial/failure.
Current capture_guard v2 and bounded_http hashes are pinned. Proposed config is
`live_enabled=false`; fresh raw store is absent. Guard card SHA256:
`758aa73ea8d6e773bc38da3f9a4bb8e8bde9fbe0a3cd5a3d83c11b0314dd7d97`.

Purpose: obtain one later observation, primarily to test real changed WZDx pairs
and potential sequences. Current WZDx coverage is 2 eligible pairs, one development
group, one reserved group and zero qualifying sequences. The existing validated
CaptureConfig/guard v2 contract requires all four roots; this proposal includes no
worker/schema change. Repeats, clock conflicts and unchanged/invalid observations
may add zero coverage. These roots alone cannot prove NWS/IPAWS dissemination or
related-message completeness, or a missing GTFS explicit static version. The other
root receipts therefore carry no readiness/completeness promise. Required external
context evidence remains specified in
`outputs/nws_context_provenance_v1/REQUIRED_CONTEXT_PROOFS.md`.

Before any approved execution: recheck actual five-hour and weekly usage, current
human instructions, all material/code hashes, window, store absence and concurrent
work. Stop at the approved 80%/65% account-wide used ceilings, wrapping earlier.
If the window expires, retain this proposal and request a new window; approval is
never an open-ended renewal. An absent/unavailable usage meter defers execution.

After capture: verify raw/transport/receipt binding, preserve exact registry snapshot
following structural access, then prepare a separate current-index/dependency-bound
closed-cohort membership card. No membership or reference card is approved by this
capture proposal. Wait until the source window closes before any actual intake;
preserve/re-audit its original result before computing coverage. No Step 2 quota,
reference freeze, Step 2 closure or later-stage work follows from capture alone.

Schema, code/material hashes, unchanged feed definitions, disabled status, one-cycle
bounds and fresh-store absence checked; no worker/network/model was invoked. This
JSON/documentation-only proposal does not change production code, so the unchanged
692-test suite was not rerun for it. Prior audit checks remain recorded separately.
