# Approved single four-root capture — waiting for its window

Human approval in this chat: **Approve this single bounded capture**. Window is
October 15, 2026 **12:30–13:00 UTC / 7:30–8:00 a.m. America/Chicago**. Four GETs
maximum, one cycle, 120 seconds total wall time, 20 seconds per request, zero retries,
redirects, credentials, model or claim calls. Per-response transport/decoded caps
20 MB; aggregate transport and decoded charge caps 80 MB separately. Same four
existing root URLs/params only; no CAP-body followups or static ZIP acquisition.

Approved config/manifest/card are additive children of the unchanged disabled
proposal. `approval_receipt.json` pins both versions and the actual human answer.
Capture has **not run**. The real guard entry point was exercised at the current
early time and correctly rejected before creating a store, worker or network client.
No waiting process, extra automation or new background service was started.

At the next existing scheduled wake **inside this window**, recheck usage ceilings,
current source/card/decoder/material hashes, store absence, locks and concurrent work.
Then run once, from repository root:

```sh
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m saferev.capture_guard \
  --card outputs/collection_approved_v3/guard_card_approved.json \
  --sha256 cb2af83a4d268106724783e379f8a3c290520d28206bd8b8b93137b0ae4afce0 \
  --store data/collection_v2/seq3-intake-proposed-20261015T123000Z \
  --live
```

The retained `proposed` word in the cohort/store name preserves the exact approved
proposal identity; the approved child and receipt establish authorization. Do not
rename source artifacts or reuse this store. Preserve every attempted response,
partial/error and transport/decode receipt. Capture alone grants no pair/sequence,
readiness or semantic credit. No real claim execution is authorized.

If the app does not wake inside the window, usage is at its ceiling, pins change or
a conflicting writer exists, retain the explicit blocker. Do not extend the window,
retry invisibly or overwrite a failed/partial store. An expired window needs an
additive amendment; closed-cohort membership needs its own current-index/code-bound
card. NWS context and all Step 2 coverage/reference gates remain unchanged.
