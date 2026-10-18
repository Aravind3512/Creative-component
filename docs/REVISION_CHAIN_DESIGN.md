# R2 source-chain inspection — first boundary

October 17, 2026. Goal: inspect supplied revision relationships and uncertainty before
assessing what changes between previous and next scoped state. This is an additive
read-only feature, not a replacement for frozen source policy or sequence selection.

Implementation: `saferev.revision.chains.inspect_chain(ChainInput)` returns a typed
`ChainInspection`. Inputs are 1–500 revalidated SourceContext records, with at most
10,000 total predecessor declarations. Duplicate full context identities and invalid
unchecked copies fail explicitly; no identity assertions are merged or silently repaired.

The output retains full supplied contexts and candidate links, plus diagnostics for
missing direct context, older gaps/unknown context, missing predecessor contexts,
conflicting bytes for a logical version, namespace mismatch, branches and merges.
Cycles are reported without dropping inconvenient links. Output ordering is stable
serialization order, not inferred chronological order. A supplied available predecessor
identity is not proof its bytes or policy acceptance have been independently verified.
Cross-family/provider candidates are diagnosed rather than joined automatically.

`SUPPLIED_CANDIDATE` refers to the input context, not a claim that every source protocol
declares predecessor references on the wire. CAP adapters must preserve explicit
references; GTFS/WZDx adapters must establish source-specific identity, snapshot order,
adjacency and context under their existing policies before supplying relationships.
This first boundary does not build those adapters or grant real-source eligibility.

No model, network, file, database or execution operation occurs in the inspector.
`semantic_status=NOT_EVALUATED`, `real_sequence_quota_credit=0` and
`execution_authorized=False` remain explicit even for a gap-free authored chain.
Header cancellation remains source lifecycle metadata; it cannot imply reopening or
all-clear. Existing claims, frozen parsers, implementation pins and prior attempts stay intact.

Next R2 increment: policy-bound source adapters and a scoped previous/current claim
assessment view that distinguishes changed, preserved and deferred claims. Start with
authored source-only examples, then admitted real development material after the
safe-view/target prerequisites pass. Retain all benchmark/reference/runtime gates.

Verification evidence: `outputs/revision_chain_inspection_v1/`; execution status stays
in the canonical worklog/state. The first increment has no UI integration yet.
