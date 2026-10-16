# Actual approved v6 capture — verified; intake not run

The one-time human-approved capture completed October 16, 2026 at
**06:55:33–06:55:35 UTC / 01:55:33–01:55:35 Chicago**, inside the approved
06:55–07:25 UTC window. Four GETs, four HTTP 200 responses, no retries/followups/
redirects/ZIP/model/claim calls. Retained 526,218 transport bytes and 5,452,595
decoded bytes. The separate byte audit verifies receipts, pinned bounded redecoding,
EOF, hashes, time/resource caps, all 24 capture files and the full ledger prefix.
This approval/store is consumed; **never rerun the capture or byte auditor**.

One STRUCTURAL ACCESS was appended; no membership/context/readiness/coverage changes.
Registry: 166,119,822 bytes, SHA e83bf4448d9e9824db4751c362e2f0cd1a1bcc4c58efefa2a99862fbf70353e2.
The 28,905,784-byte archive is retained and exactly decompresses to those full bytes.
All 1,710 preexisting tracked files were unchanged during capture and audit.

## Precise next action

After **07:25 UTC / 02:25 Chicago** only, reread current human instructions/state,
actual usage, Git/concurrency state and validate membership_pin.json plus every
capture/dependency/index hash. The prepared card assumes the still-current complete
23,550-record index. If another membership transaction supersedes it, retain the
card and create a separately pinned additive amendment; do not use stale bindings.

1. Save a fresh intake preservation baseline and actual in-window-closed preflight.
2. Run run_intake.py once. Preserve its exact result, start/partial/failure evidence
   and registry snapshot. Never rerun a consumed/intentionally interrupted run.
3. Pin the actual result.json SHA externally; run post_intake_audit_v2/audit_intake.py
   once with --result-sha256. It derives prior cardinality from the exact pinned
   prior JSONL; all original proof/event/current-index/component gates remain.
4. Snapshot after every registry write, verify full archive bytes, update shared
   state/worklog and save a coherent GitHub checkpoint.
5. Only after verified intake, perform a separately bound source-policy/group coverage
   audit. Raw bytes, HTTP 200 and index growth are not eligible pair/reference credit.

The original retained static ZIP can bind only on an explicit realtime feed-version
match; no new ZIP or versionless fallback is authorized. Source context, mirrors,
protected clock conflicts, exposure, all-source quotas and reference prerequisites
remain. The intentional early-window gate smoke is preserved as expected refusal
before any intake attempt; no actual intake run/start/result exists.

Checks: 15 membership/count tests 2.52s; full 696 tests 17.52s; Ruff no-cache; strict
Mypy 57 files; frozen pilot and exact saved packet/replay/CAP reproduction passed.
Original proposal/approved cards, diagnostic attempts and all frozen evidence remain.
