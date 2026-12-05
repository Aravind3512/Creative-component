# Proposed later four-root observation — disabled

**No capture has started.** This proposal needs explicit approval for its new
window under the saved collection policy. `live_enabled=false` is pinned in the
proposed config. Approval requires additive child files and refreshed hashes;
never edit this proposal or any historical card in place.

- Window: **October 15, 2026, 12:30–13:00 UTC / 7:30–8:00 a.m. America/Chicago**.
- One cycle, at most four GET attempts: the existing NWS active root, FEMA top-100
  sent-desc archive root, MBTA Alerts.pb root and Iowa WZDx root. Feed definitions,
  endpoint URLs, params, publishers and stream IDs exactly match the prior cohort.
- At most 120 seconds total wall time and 20 seconds per request; zero retries,
  redirects, credentials, model calls or claim changes.
- At most 20 MB transport and decoded bytes per response; 80 MB aggregate transport
  and decoded charge caps separately. Preserve partial bytes and every failure.
- Current `capture_guard` v2 and `bounded_http` hashes are pinned. Fresh raw store is
  separate and currently absent. No CAP-body followups or static ZIP request.

Purpose: obtain a later real observation that can be checked for genuine changes
and possible three-version coverage. Repeats, clock-only changes, tied clocks and
unresolved context may contribute nothing. This does not solve the NWS context
proof requirements or promise pair/group/sequence credit.

Existing CaptureConfig and GuardCard models validate the files; card/config/manifest
SHA256s are in `proposal_receipt.json`. No worker was invoked. If the window expires
before approval/execution, retain these bytes and prepare a fresh hashed amendment.
Before any approved execution, recheck both usage meters, code and material hashes,
window, store absence, locks and concurrent work. Subsequent closed-cohort intake
requires a separate current-index/code-bound membership card; none is created here.
