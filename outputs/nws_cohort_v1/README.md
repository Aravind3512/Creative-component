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

Actual captured cohort has NOT been imported or semantically inspected by this code.
The current local import card is actual_cohort_card_v2.json; its external SHA/run-folder
pin is actual_cohort_card_v2_pin.json. Earliest execution: October15 00:00UTC, October14
7pm Chicago. Original actual_cohort_card.json remains unexecuted and superseded because
its code pin predates the delta-link correction. Never use that stale first card.
Preparing these cards appended two logged structural ACCESS events only; original
ledger bytes and source files are preserved. No new public GET is authorized.

Next: after the window closes, recheck current dependencies and the v2 card pin, then
execute once using the pinned single-use run folder. Retain failures, quarantine,
zero eligibility and real source shortfalls; check ledger growth before GitHub save.
