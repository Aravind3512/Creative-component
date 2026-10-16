# Typed metadata derivation and target correspondence — bounded offline plan

Status: DESIGN ONLY, October 16, 2026. Implements no method, extraction, model call,
replay, real/reserved loader or release freeze. The explicit narrow offline
prerequisite approval is retained in
`outputs/scoped_packet_prerequisite_v1/authorization.json`. The existing canonical
worklog remains the sole task tracker. This note supplies the scoped plan requested
at the last saved stopping point; it does not change the frozen protocol.

## Contract and existing boundary

`scoped_packet.py` accepts supplied authored fields with the literal
`SUPPLIED_AUTHORED_FIELDS_NOT_RAW_VALIDATED`. `authored_metadata.py` observes five
source-identity fields and declared relationships only. Neither establishes raw
field derivation, semantic target correspondence or the complete metadata method.
The next extension must be additive: retain those pinned modules and synthetic
results unchanged. Use a separately versioned fixture manifest and reader rather
than attaching extra keys to `AuthoredScopedPacket` or relabeling its assertions.

Frozen protocol sections 5–8 require a predeclared input subset, explicit typed
metadata/provenance, stable target mapping and lossless comparison. Unknown scope
is not global; missing state is not inactive state; source identity equality is not
claim equivalence. These remain distinct checks.

## Proposed fixture-only derivation boundary

Accept only caller-supplied bounded bytes and external hashes; accept no filesystem
source path, URL, registry lookup, label file or optional real-data mode. A new
manifest must state AUTHORED_FIXTURE, execution_authorized=false, the input packet,
transform and derivation implementation hashes, and exactly which synthetic source
identities/field indices each observation uses. Recursive strict validation must
reject unchecked-copy extras before serialization, as required by the retained
packet review finding.

First support one explicitly named synthetic JSON schema. Require unique object
keys, finite numbers, explicit scalar types and exact externally pinned raw bytes.
Index every decoded field by an unambiguous object-key/array-index path; duplicate
or ambiguous paths fail. Bind normalized SourceField text by exact equality to the
specified decoded string. Do not describe decoded-character quotations as raw-byte
offsets. A separate provenance locator binds that decoded string to the raw hash
and JSON path. Parsing proves presence under the authored schema, not authenticity,
source meaning or a validated real-source adapter. Preserve supplied raw bytes,
locators and failures; never repair them or broaden the parser after results.

A later real-source derivation would need independently reviewed family/version
schemas, retained source bytes and context proofs, reservations/exposure checks and
source-specific transformation receipts. This fixture design supplies none of
those gates and keeps all current NWS/IPAWS/GTFS/WZDx research material sealed.

## Field comparison rules to implement after derivation

| Dimension | Proposed typed observation | Conservative comparison and limit |
| --- | --- | --- |
| Identity/relationship | Existing five-field identity tuple, declared relation, every direct parent and separate missing-direct/older lists | Reuse the existing observation boundary; native IDs do not establish event/claim equivalence. |
| Geography/selectors | Contract Geography and AffectedScope; exact namespace, identifier and kind | Losslessly sort identifier sets, reject duplicates, preserve UNKNOWN/NOT_APPLICABLE and reasons. Description-only geography has no inferred geometry or alias mapping. |
| Geometry/lane values | Explicit fixture schema/version, typed coordinates or namespace-qualified lane/direction identifiers | Exact declared representation only; no reprojection, spatial overlap, unit conversion, direction inference or text matching. Unsupported representation stays UNMAPPED. |
| Time | Contract TimeBound and separate ValidityPeriod entries | Compare aware instants in UTC while retaining original spelling; retain UNKNOWN/UNBOUNDED status and reasons, interval boundaries and disjoint periods. No numeric epoch coercion, default endpoint or expiry-to-retraction rule. Reject duplicate interval entries. |
| Typed value | Explicit field/type/unit/schema and exact scalar | No coercion between string/number/bool, unit guessing, case folding, trimming or paraphrase. Existing ScopedClaim.value is text: no automatic cast into a typed source value. |

Every field difference must retain both source identities and exact locators or an
explicit missing/unmapped reason. An observed difference remains an observation.
No metadata-only conversion to ADD/REPLACE/RETRACT/CONFIRM is implemented or frozen
by this note. Until a reviewed mapping exists, preserve DEFER for unmapped
meaning/context and lifecycle-only NOT_ASSESSED; no cancel/absence/expiry all-clear.

## Target correspondence before operation intentions

A separate fixture correspondence manifest must enumerate supplied target IDs and
full prior snapshots, entity/predicate identities, geography/sub-entity namespaces,
separate periods and explicit candidate bindings. Bind its bytes to the same packet
and prior-state hash for every comparison method. It contains no expected decisions,
reference labels or reference-after values; actual delivery isolation still requires
independent evidence. Authored declarations are not independent semantic evidence.

Match only through explicit versioned correspondence entries with their provenance
and review status. Do not use claim value, similar text, array position, source ID,
geometry resemblance or opaque hashed keys as proof of correspondence. Multiple or
missing candidates produce AMBIGUOUS/UNMAPPED rows; they never select a convenient
match or invent a prior claim. Preserve inactive history and PARTIAL/UNKNOWN prior
inventories. Represent prospective ADD targets without treating an unenumerated
inventory as empty. Cross-carrier matching remains blocked without confirmed mirror
and namespace mappings; hashing a canonical key cannot resolve that uncertainty.

Keep full expected-snapshot/provenance checks distinct from semantic equality. The
frozen comparison protocol may ignore provenance for semantic-state equality only;
operation validation still needs exact source-bound snapshots and support. This
mapping design creates no executor or semantic scoring denominator.

## Next verifiable implementation unit and exit gates

The next bounded implementation is **only** the synthetic JSON locator/typed
observation manifest reader. Keep the current packet and methods unchanged. Review
its source/packet/manifest pins, exact field binding and strict revalidation before
adding a comparator or target matcher. Required adversarial cases: changed raw or
packet hash, duplicate JSON keys, nonfinite values, bool versus integer, wrong array
index, duplicate source/path, absent field, wrong decoded text, ambiguous source,
unchecked nested extra and oversized bytes. Retain failed attempts; test authentic
boundary rejection rather than mirroring implementation.

For that code unit run focused cases, full pytest including retained count-gate
regressions, Ruff no-cache, strict Mypy, diff checks and applicable frozen
reproduction/preservation checks. UI smoke only if UI changes. Save exact synthetic
inputs/outputs/schema/code hashes and limitations before checkpoint. Subsequent
scope/time/value comparison and correspondence must be separately bounded and
verified; they are not completed by this plan. Full five-method/input freeze,
reference-role availability/isolation and Step 2.6/2.7 remain open alongside all
unmet real-source coverage/context requirements.
