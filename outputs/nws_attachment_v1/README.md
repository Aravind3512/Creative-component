# Step2.5 read-only NWS attachment assessment

`assess_nws_attachment` in src/saferev/nws_attachment.py binds a single retained body
and externally pinned complete registered metadata index. It logs structural access
before CAP/schema/metadata processing and returns a snapshot proposal only.

Advertisement attachments identify the original capture-derived feature stub by ID,
path, family and raw hash. Both direct id and reference/@id pointers are retained as
NON_VERSION_ADVERTISEMENT provenance, never a same-version or revision edge. The
body gets separate conservative metadata; no old record is replaced or excluded.
Existing copy/native/reference/series and possible-mirror rules still apply, including
to quarantined stubs. Mismatched body/URL identifiers preserve both mirror clues.

The reader retains source schema/field/clock/status and identity blockers, never marks
a node source-policy ready, and requires complete future cohort acceptance. An index
that omits current versions, a missing advertising stub, or an intervening writer
fails explicitly. Final registry hash pins the screened snapshot, not a future commit.
No registry versions/links/assignments, quota credit or semantic permission is emitted.
Future cohort intake must rebind all bodies and screen old plus all fresh nodes
together under CAS; separate per-body proposals cannot establish that cohort gate.

Ten authored fixture cases cover direct advertisement, reference-only advertisement,
malformed CAP, identifier mismatch, non-Actual/future-clock source, failed HTTP,
incomplete index, missing advertising stub and a concurrent writer. The initial
reference fixture changed parent bytes without changing its pin; failure logs were
retained, fixture construction corrected. Final focused/full/lint/type/pilot and
in-memory saved-reproduction results are in verification.json. No actual sealed
material was assessed and no production registry mutated during this checkpoint.

A parent review also replaced path-only stub lookup with the expected original ID
and hash checks. Final full suite rerun after that code change; preceding logs remain
historical. No new UI behavior; existing AppTests ran with the full suite. No browser
or new server/install/platform validation performed. This is a bounded offline
checkpoint within2.5, not completed intake or Step2 closure.
