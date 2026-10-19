# Versioned WZDx domain packet preparation

`source_views/packet.py` adds a source-only draft and a prepared envelope binding
both admitted feature views, original capture hashes, mapping and producer hashes,
prior/current claims and explicit missing-field deferrals. Custody is verified before
preparation and again at `verify_prepared_packet`; checksums alone grant no admission.
Source-clock ordering is not promoted to direct ancestry: relation OTHER, no declared
or direct predecessors, older context UNKNOWN. Assertion applicability remains
UNKNOWN. Uncertain geometry/scope correspondence blocks preparation explicitly.

The inner ResearchPacket transport deliberately carries no legacy development proof
or admission receipt. Existing store admission still rejects it. Inventory/extraction
remain incomplete under that historical transport; the versioned envelope declares
the four-predicate domain separately. New worker admission/workflow integration is
not implemented by this increment. Pair eligibility is NOT_ESTABLISHED; no benchmark
quota, model-dispatch or execution authority is granted.

Annotation payload contains source/prior/current facts, not the mechanical comparison
outcome labels or reference answers. Lossless source-table encoding is reused. Full
evidence is retained in an oversized draft; `annotation_payload` refuses more than
20,000 compact characters without trimming. The authored four-field example is
20,130 characters and therefore deferred. A character bound does not establish token
fit in the 4,096-token context, latency, review-input fit or model accuracy.

Actual saved real pair: 18,319 compact annotation characters; three prior and three
current scoped claims, event_status absent/deferred in both. Final preparation
62.1478 seconds including both current custody/receipt checks. No original parent
reopen (explicitly forbidden by the driver), collection, registry write, inference,
worker enqueue or replay. First preparation/source version is retained under initial_*
and initial_implementation; final review added an explicit correspondence block.
This recheck was required by that source change, not new independent case coverage.

Six tests cover exact citations/unknowns, source-only payload, oversized retention,
ambiguous order, citation tampering, changed geometry, byte serialization, repeated
custody checks/revocation and existing store denial. Custody-wrapper wiring tests use
explicit synthetic responses and do not establish real admission; actual real
preparation uses the current verifier. Final focused 31 / 0.90s, full 1,049 / 33.47s,
Ruff no-cache and strict Mypy (94 source files) pass. Initial wrong exception
expectation and dictionary-invariance typing errors remain in retained logs; fixed.

Next: bounded domain-aware worker admission and deterministic two-stage workflow,
retaining existing legacy denial and replay guards. Live inference remains blocked
by the separately failed qualification protocol. Do not rerun it or spend unused slots.

Maintained diff check passes with focused_initial.txt excluded: its original pytest
traceback contains three trailing-space lines, retained byte-for-byte as failure
evidence. No maintained source/document whitespace exception is used.
