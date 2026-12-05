# Authored identity/relationship metadata subset — offline prerequisite

`src/saferev/authored_metadata.py` compares exactly five typed source-identity
fields for **every** supplied direct predecessor against the current source. The
input subset and field allowlist are explicit in the output/code. Common packet
validation still checks full structural source/prior-state binding. Natural-language
field content, geography/lane/value extraction and time interpretation do not drive
this method. Missing references and partial/unknown inventories are retained.

Differences are metadata observations, not semantic operations. CANCEL records
NOT_ASSESSED for lifecycle-only metadata; other relations return DEFER because no
semantic mapping is supplied by this subset. No inferred all-clear, reopening,
addition or retraction. Intended mutation list is empty; prior/intended state hashes
match. Actual execution is NOT_EXECUTED, semantic support/isolation are unverified.

Only externally pinned AUTHORED_FIXTURE packet/transform/method bytes are accepted.
AUTHORED_METADATA_RESULT.json is synthetic evidence; no real/reserved data, labels,
models, source extraction, registry mutation, claim execution or runtime selection.
This completes a small identity/relationship interface, **not the full metadata-only
benchmark method**, broad typed scope/time/value mapping or full method/reference
freeze. Direct/structured/aggressive adapters and real extraction remain open.

123 focused method/packet/contract tests0.42s, full748includingcountregressions19.14s,
whole Ruffno-cache/strictMypy57sourcefiles PASS. Tests include all-parent retention,
missing-source DEFER, no invented new-alert predecessor, cancellation without claims,
ignored natural-language changes and all external pins. Initial format/import
diagnostics retained. Coordinator review only; original production/frozen files
unchanged and prior frozen pilot/reproduction evidence remains valid.
