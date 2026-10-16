# Proposed single capture — disabled, explicit approval pending

One capture total of the same four public roots (NWS active alerts, FEMA latest
100 archived records, MBTA Alerts.pb and Iowa WZDx), within **October 16, 2026,
10:20 a.m. to October 17, 2026, 10:20 a.m. Chicago time** (15:20 UTC to 15:20 UTC).
A 24-hour finite window permits an eligible wake without a narrow timing promise;
it does not authorize repeated polling or extend the four-request budget.

At most four GETs, 120 seconds wall, 20-second request timeout, 20 MB per response
and 80 MB aggregate for transport and decoded layers separately. Zero retries,
redirects, followups, CAP-body/static ZIP downloads, model calls or claim changes.
Existing usage reserves and exact v2 guard/decoder pins apply. Fresh usage/pins/
window/locks/store/concurrency preflight is required if approved. Capture may add
observations; it cannot alone close source context/mirror/quota/reference gates.

Guard card SHA256: 82023c093772109fc8aeea2313436cfd4fe2ea17259c47c947b111c4a750e431.
See proposal_receipt.json for exact config/manifest/card pins and schema checks.
The current 25,384-record index is a proposal baseline only; subsequent intake
needs its own then-current complete-index/dependency card after the window closes.
No preflight/capture/intake/network/model call, service or schedule change ran.

AGENTS.md and the approved Step 2 policy require explicit approval of new hashed
cards/windows. All v5 windows remain expired, and v6 remains consumed. This proposal
is additive and disabled; approval must produce separately hashed enabled children.
If it expires, do not edit or renew it silently. Existing five-hour continuation
remains active without a guarantee of exact window alignment.
