# Authored selector interface preflight — container evidence first

October 16, 2026. Structural preflight under the existing narrow offline approval;
no method implementation/freeze, real-source inspection or semantic judgment.
Canonical progress remains in docs/PROJECT_WORKLOG.md and docs/project/STATE.md.

## Reproduced dependency

Two synthetic inputs were processed by the existing externally pinned
`authored_json.py::derive_authored_json`. One payload contains
`selector.identifiers: []`; the other omits `identifiers`. Both have the same
UNKNOWN status, authored reason and normalized source text. Both derivations pass.
Their scalar path/type/value projections match because empty containers supply no
scalar leaf. Full receipts and source/packet/manifest/raw hashes differ; no byte
collision or unbound raw-source identity is claimed. Exact inputs, packets,
manifests, raw returns and pins are retained in the two case folders/preflight.json.

The v1 reader correctly fulfills its documented scalar-presence contract. This
preflight discovers an integration prerequisite rather than a v1 defect. A consumer
with only v1 scalar observations cannot prove that identifiers was an empty list,
a different empty container or absent. Knowing that raw hashes differ does not
supply the missing container type/member evidence. A consumer could separately
reparse exact pinned raw bytes, but that would be an additional transformation
requiring its own implementation pin and review; it cannot be hidden in comparison.

## Predeclared next interface

Before selector comparison, add a separate fixture-only container receipt using
the same raw blobs, packet, manifest and externally pinned v1 derivation. Keep the
v1 module, packet assertions and saved receipts unchanged. The additive receipt
must pin its own implementation, all dependencies and the exact v1 result hash.
It accepts supplied bounded bytes only, with no path/URL/registry/model interface.

For every object/array under each synthetic payload, record exact source identity,
raw hash, typed path segments and container kind. Objects retain the complete set
of exact child keys; arrays retain length and integer index domain. Empty object,
empty array, missing member and null scalar stay distinct. Scalar observations
remain in the bound v1 receipt; reconcile every parent/child/path and preserve
original raw bytes. Reject duplicate/ambiguous structures rather than picking a
shape. Preserve the existing source/node/depth/input bounds and cap incremental
combined output before building an oversized artifact. A tag or receipt does not
establish clean delivery, source authenticity or completeness of real source history.

Required checks: all four container/absence/null distinctions; nested object/array
paths and numeric-looking object keys versus integer indices; wrong v1/raw/packet/
dependency hashes; omitted or conflicting members; duplicate source/path; unchanged
v1 scalar result; node/depth/aggregate-input/output expansion limits. Run focused
checks, full pytest/count regressions, Ruff no-cache, strict Mypy and applicable
frozen reproduction/preservation before checkpointing that later code unit.

## Selector mapping after container evidence

A separately versioned authored mapping must name each selected current/direct
predecessor source and exact selector root. Require observed status, explicit
identifier container shape, every namespace/identifier/kind and the applicable
reason/description fields before constructing the existing Geography/AffectedScope
contracts. No implicit empty list, unknown-to-global conversion or alias mapping.
Missing roots/members and description-only geography without declared machine
identity remain explicit unmapped context. Preserve all direct predecessors and
separate missing-direct/older uncertainty; never choose one convenient parent.

Only lossless set ordering may normalize identifier tuples; preserve exact
namespaces, spelling, kinds and unknown/not-applicable reasons. No geometry overlap,
route/lane inference, natural-language entailment or operation intentions are
supplied by this interface. A typed selector difference remains an observation;
it cannot authorize ADD/REPLACE/RETRACT/CONFIRM or prove target equivalence. Broader
time/value mapping, target correspondence, method/reference freeze and independent
Step 2 closure remain separate gates. This note predeclares the prerequisite and
mapping constraints; it does not claim that comparison code exists.

Verification this unit: both authored derivations pass; saved scalar projections
match with explicit hash exclusions; all earlier tracked files remain unchanged
before continuity edits. No production/test/schema/protocol code changed, so the
782-test/static/frozen evidence remains historical and was not rerun. Coordinator
structural review only. Actual startup usage: 15% five-hour / 60% weekly; checkpoint
this bounded result at the wrap-up threshold before starting another code unit.
