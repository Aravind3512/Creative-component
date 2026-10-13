# Frozen conservative development/test split for saved CAP candidates

Prepared October 5, 2026 (America/Chicago). Run
`.venv/bin/python -m saferev.eval_split` to reproduce
[CAP_event_level_dev_test_split.json](CAP_event_level_dev_test_split.json). The
[policy](CAP_event_split_policy.json) fixes each of the six **heuristic leakage-review
groups** to one side and is bound by SHA-256 to the current
[source manifest](CAP_source_completeness_groups.json). The command rejects a stale
manifest, missing/overlapping group membership, duplicate candidate indices, or a
saved message fingerprint on both sides.

| Split | Review groups | Candidate pairs | Update children | Cancel children | Missing direct predecessor | Missing older ancestor | Declared ancestry present in saved snapshot |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Development | 3 | 9 | 7 | 2 | 2 | 5 | 2 |
| Test | 3 | 6 | 1 | 5 | 0 | 0 | 6 |

The seven NWS flood-warning pairs (candidate indices 1, 2, 5, 9, 10, 12, 14)
remain together in development. All have incomplete declared ancestry; two of
their children cite an additional missing direct predecessor. Two singleton IPAWS
Cancel pairs (8 and 13) also go to development. Candidate 13 has a test-like
headline although its saved CAP status is `Actual`, so it is excluded from the
held-out set by this policy.

The subset named `test` holds the four Georgia DOT Cancel pairs (0, 4, 6, 7)
together, the Texas crash Cancel pair (3), and the single IPAWS Update pair (11).
No pair or saved endpoint fingerprint crosses sides. The policy was selected
using source, context, and grouping metadata. All 15 pairs had nevertheless been
inspected and annotated before this split was frozen. This is a fixed exploratory
evaluation subset for future comparisons, not an untouched or unseen test set.

**Interpretation limit.** These are *review groups*, not independently verified
real-world event identities. The broad NWS group intentionally combines seven
distinct VTEC tracks to guard against leakage. The held-out set is all IPAWS,
contains only one Update, and has no incomplete-context pair. Therefore a future
comparison on this split cannot estimate general NWS performance, incomplete-
context performance, or overall semantic accuracy. The eight pair records whose
declared ancestry is present in the snapshot are not authenticated complete chains.
Agent annotations remain silver and the seven Cancel claim-state disagreements
remain unresolved. Report group and pair denominators, and separate claim-decision
and lifecycle denominators.

**Prior exposure.** The v1/v2 annotations and rubric development preceded the
October 5 split. Keeping groups disjoint does not undo that prior inspection.
A genuinely unseen test needs newly collected events reserved before their
content or labels guide development. Replaying an annotation's own proposed
change against that same annotation measures consistency, not independent
prediction performance.

**Next immediate step.** Build a narrow, structured comparison of the preserve-all
baseline and independently produced bounded revision proposals using this fixed
split and the existing silver pilot as a comparison reference. Keep the one
evaluation Update claim target separate from five evaluation Cancel lifecycle
cases; do not score unassessed Cancel claim state as correctness. If existing
annotation proposals are replayed, label the result as replay/consistency.
Report the seven development NWS missing-context cases as diagnostics only.
