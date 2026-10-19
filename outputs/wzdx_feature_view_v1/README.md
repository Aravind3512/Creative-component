# Authored WZDx feature-view projection

source_views/wzdx.py projects one selected feature plus publisher/version/feed-clock
and selected data-source identity/organization. It binds parent SHA, original
feature index/canonical hash/event/origin, transformation code and derived bytes.
Selected geometry, dates/accuracy, direction and unknown selected-feature fields
are preserved. Sibling features, other origins and unneeded header/origin fields
are excluded. Omitted context stays in retained parent; this is an explicit bounded
context policy, not a claim of complete meaning or source-policy correctness.

All input/output here is AUTHORED. The original mixed fixture contains protected
sentinel strings; output excludes them and recomputes exactly from saved bytes.
NOT_ADMITTED is part of the view contract. The projector does not read paths, grant
registry access, deliver to model/UI or authorize replay. Existing real v1 aggregate
denial is untouched. No real shared envelope was opened.

Thirteen focused tests pass0.13s. They cover sibling exclusion, original selected
feature/context preservation, legacy policy compatibility, parent/selection/origin
binding swaps, unchecked model-copy tampering, duplicate origins/JSON keys and
missing context. See pytest/Ruff/Mypy logs for full checks.

Next boundary: a distinct audited trusted-projector admission path must screen
selected development membership, bind parent receipt/index/feature/context and
transformation, log derivation without granting parent semantic delivery, and make
only validated derived bytes available. Preserve the original aggregate-denial
path and test stale/tampered receipts and protected-sibling delivery. Do not relabel
semantic delivery as STRUCTURAL to bypass GroupRegistry. Domain mapping and real
ancestry/target correspondence remain prerequisites before claim application.
