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

## Authored scoped comparison and visible view

The next additive boundary, revision/comparison.py, compares a revalidated authored
ResearchPacket and supplied current ExtractedCatalog. Unique exact entity, predicate,
geography and affected-scope keys establish mechanical correspondence. Changed value,
active status and validity periods are reported independently. Provenance version
and citations are retained, not treated as content changes by themselves.

PRESERVED means the supplied scoped fields are unchanged; it is not an independent
semantic preservation judgment. Ambiguous keys, conflicting prior IDs, cross-provider
targets, missing current matches, incomplete inventories/extraction, unresolved scope
or time and ancestry gaps defer. Missing current claims never imply retraction.
Cancellation is deferred for claim comparison rather than interpreted as all-clear.
An unmatched unique supplied claim is NEW_CANDIDATE, never an authorized ADD.

This interface rejects real development material; exact quote validation is a structural
boundary and does not entail support for the claimed scope/value. No output grants
semantic accuracy, execution or real coverage credit. Complete inputs and reasons
remain available for inspection, including unmatched/ambiguous candidates.

revision/demo.py builds sixteen new, explicitly authored examples (four families by
four situations). It adds a signage assertion to fresh in-memory fixture objects and
binds their new field bytes/checksums; no historical source or failed attempt is
repaired or overwritten. Both prior and current signage remain POSTED while access
changes CLOSED to OPEN. Other cases show an unchanged update, unknown geography or
unverified older context. The synthetic root is declared as part of these examples,
never inferred for real sources.

The existing Revision research workspace now has a Scoped changes tab with prior and
current values, outcomes/reasons, chain diagnostics, full scoped evidence and a JSON
download. It reads only authored examples; fetched/uploaded/real data is not delivered
to this comparison view. No job/catalog/model action occurs there.

Real-source policy adapters, field derivation and semantic entailment remain the next
R2 gates. Use authored CAP/GTFS/WZDx payloads to establish adapter behavior first, then
admitted real development material after safe-view/target prerequisites pass. Existing
benchmark/reference/runtime gates remain unchanged.

Verification evidence: `outputs/revision_chain_inspection_v1/` for the first boundary;
`outputs/scoped_change_view_v1/` for comparison/UI. Execution status stays in the
canonical worklog/state. The original inspection increment remains unchanged.

## Authored CAP policy adapter — October 18

`revision/cap_adapter.py` revalidates supplied CapSource bytes and invokes the existing
inspect_cap policy before producing SourceContext/ChainInspection. Entry point:
inspect_authored_cap(sources), explicitly restricted to AUTHORED- stream identifiers.
The label is fixture intent, not evidence authentication or real-data admission.
No files/network/registry/model operations occur. All decoded source nodes, duplicate
capture counts, policy candidates, failures and ancestry diagnostics remain in the
returned policy report. The wrapper creates no source completeness guarantee.

Resolved declarations supply available parents; absent parent bytes remain missing
references with unknown checksums. Conflicting/malformed/self/nonpreceding declarations
remain explicit unadapted versions rather than guessed links. UTC instants normalize
consistently while original lexical time is retained. Header-only cancellation keeps
its lifecycle flag; no reopening is inferred. Older context stays UNKNOWN even for
resolved links. Existing stream/issuer namespaces and conflicting version bytes survive.

Saved six authored NWS/IPAWS reports cover update/cancellation, missing parent and
ambiguous parent cases, with exact input JSON and hashes at outputs/authored_cap_chain_v1/.
This is an API-to-inspector increment; GTFS/WZDx policy adapters and UI protocol-case
selection remain pending. Real admission, claim extraction and semantic assessment
remain separate requirements. The eight focused checks and full-suite results are
software evidence, not benchmark or semantic accuracy evidence.

## Authored snapshot-policy adapters — October 19

revision/snapshot_adapters.py projects eligible GTFS/WZDx policy observations into
read-only SourceContext chains. Policy namespaces, entity IDs, timestamps and whole
capture hashes bind each endpoint. Full policy reports retain repeats, conflicts,
missing context, disappearance and scope drift; any candidate issue withholds an
edge. Older ancestry stays UNKNOWN. No eligibility, semantic or quota claim follows
from the AUTHORED stream label. APIs require authored inputs; real safe admission is
a separate boundary. Input count/aggregate bytes are bounded before projection.
Six saved input/report pairs round-trip: outputs/authored_snapshot_chains_v1/.
