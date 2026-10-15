# Step2.5 closed NWS conservative cohort import

`ingest_nws_cohort` in src/saferev/nws_cohort.py checks an externally pinned exact
implementation card, a closed UTC capture window, idle shared capture lock and every
controller attempt in original order. It rebinds each attempt through the typed body
and attachment assessment, retains reports including failures, and screens the entire
old index plus all fresh body nodes together. This detects fresh/fresh copy/reference
links that individual body proposals cannot establish. No stub is dropped/replaced.

New body nodes remain source-policy-unready with unresolved membership. The function
refuses unrelated pending assignment proposals, keeps prior link resolutions, retains
the full screening artifact and appends only new/changed link facts. It pins before
final screening, advances that head through its audit CAS, rechecks proof hashes and
commits using the returned head. No new assignment key is allowed. The returned
registry digest/counters are the commit snapshot; its published complete metadata
index can become stale if another writer acts later.

This import preserves quarantine and inherited keys/exposure. It grants no eligible
pairs, sequence/quota groups, semantic access or source-policy success. Future
policy/context resolution needs explicit evidence; importing unready metadata is not
completion of2.5 or permission to bypass stubs/quarantine. No model/claim/live call.

Run folders are single-use and retain pending, per-attempt and screening receipts.
Failures retain their type. Commit and index publication are not crash-atomic; a
postcommit interruption requires inspection/recovery, not automatic reimport.

Eleven authored integration cases cover all-fresh links, failed-attempt preservation,
complete inventory, implementation pinning, open-window rejection, active lock,
writers before/after final audit, changed proof, duplicate job and avoiding duplicate
old LINK events. Final verification.json records659tests/11focused/Ruff/strictMypy/
frozen pilot and in-memory saved-report reproduction. Existing AppTests were included;
no UI change, browser/server/clean-install/platform or independent Astra review claim.

Actual captured cohort was imported once on October15 under additive cardv5, with
its external pin in actual_cohort_card_v5_pin.json. Cardsv1–v4 remain stale/unexecuted
historical preparation evidence. The original window closed before execution. No
source meaning was inspected and no new GET was performed. See
[actual execution and audit](../nws_cohort_execution_v1/README.md):64new unready nodes,
12,653new conservative links,0newkeys,0eligiblepairs;359proof files verified.

Current index is in the single-use run folder
outputs/nws_cohort_runs/seq3-nws-conservative-import-20261015-v1/. Do not rerun it.
Further source context, grouping/coverage and reference gates remain open. Runtime
ledger exact bytes are saved losslessly under the documented snapshot convention.
