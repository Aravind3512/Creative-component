# Three finite future capture cycles — disabled, awaiting approval

No capture or new service has started. These three separate hashed cards use the
existing five-hour heartbeat and expire after their specific windows. A single
approval may cover allthree, or the first only. It is never standing permission
for continued polling, retries, later windows or new endpoints.

| Cycle | America/Chicago window | UTC window |
| --- | --- | --- |
| 1 | October15,10:30–11:00p.m. | October16,03:30–04:00UTC |
| 2 | October16,3:30–4:00a.m. | October16,08:30–09:00UTC |
| 3 | October16,8:30–9:00a.m. | October16,13:30–14:00UTC |

Each permits exactlyone cycle, atmost4GETattempts and120seconds total,20seconds per
request,20MBresponse/80MBaggregate transport and decoded charge caps separately.
Entire batch maximum:12GETattempts,360seconds,240MBtransport and240MBdecoded charges
separately. No retries,redirects,credentials,CAP-body/documentation/ZIP followups,
model calls or claim changes. Preserve every partial/failure and never replay a store.

Allcycles use the same four public endpoints and fixed parameters:

- NWS:https://api.weather.gov/alerts/active (no query)
- FEMA:https://www.fema.gov/api/open/v1/IpawsArchivedAlerts (`$top=100`,`$orderby=sent desc`)
- MBTA:https://cdn.mbta.com/realtime/Alerts.pb (no query)
- Iowa:https://iowa-atms.cloud-q-free.com/api/rest/dataprism/wzdx/wzdxfeed (no query)

Each cycle has a distinct absent rawstore and disabled CaptureConfig; current
capture_guardv2/bounded_http hashes are pinned. Existing4family contract is retained.
BatchSHA256:e32b80df75572beced7fa2fd1a03d72709b0a4ba427974e4f4e1922a22d3cfcb.
Per-cycle card/config/manifest hashes are in batch_proposal.json/proposal_receipt.json.
Approval creates additive enabled children, preserving these proposalbytes forever.
If a window is missed/expired, skip it and retain evidence; do not roll it forward.

Purpose: new real changed observations or unexposed groups toward WZDx targets,
currently3eligiblepairs/2development/1reservedgroup/0qualifyingsequences. A cycle
may contribute zero. These feed roots cannot establish NWS/IPAWS dissemination or
related-message completeness, a missing GTFS explicitstaticversion or the reviewed
identityproof for37mirror-quarantined WZDx pairs. Legacy exposure/clockconflicts
remain. No source completeness/semantic/reference/eligibility promise.

Every cycle rechecks latest human instructions, actual300/10080minute usage,
code/material pins, current window, locks/concurrentwork and absent rawstore. Stop
at80%five-hour or65%weekly USED, wrap around75%/60%, defer when a meter isunavailable.
No reset/spending. Approval does not override any of these gates. Host/scheduler
availability can cause a missed window; this is not an always-on feed service.

Capture grants no membership or quota. Afterwindow closes, a separate intake card
must bind that cycle's receipts and the THEN-CURRENT complete index/dependencies.
The23,550record index in each manifest is only the proposalbaseline. Never reuse a
prior membershipcard or stale count literal. Preserve originalresult, exactregistry
snapshot and independent event/index/proof audit before re-evaluating wholecoverage.

Schema/hash/bounds/disabled/rawstoreabsence and unchangedfeed/codechecks pass for
allthree proposedcards. This is JSON/documentationonly; no productioncodechange,
worker invocation, network/model call or redundant fulltest run was performed.
Saved Step2policy/AGENTS.md requires explicit newwindow approval; prior approvals
are consumed. Schedule remains active and unchanged while this proposal is pending.
