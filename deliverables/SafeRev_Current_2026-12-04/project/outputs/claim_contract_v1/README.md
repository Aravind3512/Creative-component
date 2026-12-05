# Additive scoped-claim contract v1

Step 1 · Sub-step 1.5 of **Can Language Models Understand What an Update Actually Changes?**
This delivery defines structural contracts and read-only inspection. It neither
extracts real-source claims nor migrates state/history, runs a model, invokes the
executor, selects a runtime, or implements the Step 1.6 source policies.

## Files and boundary

- `src/saferev/claim_contract.py` defines `ScopedClaim`, `ClaimAssessment`, source
  identities/references, explicit scope/time, indexed quotations and inspection results.
- `claim_schema.json` and `assessment_schema.json` are generated directly with
  Pydantic `model_json_schema()`. Cross-field validators, temporal comparisons and
  catalog/source binding require Python validation; JSON Schema alone is insufficient.
- `examples.json` is generated from validated, **authored synthetic** models and
  read-only catalog diagnostics. Its rejected examples retain their unmodified
  input and expected rejection description. These are not collected source records,
  extracted facts, silver labels, semantic acceptance results or execution permission.
- `compatibility.json` is the typed compatibility matrix, not an executable adapter.
- `tests/test_claim_contract.py` covers validation, artifacts and read-only boundaries.

The legacy `Claim`, `RevisionProposal`, `state.py` executor and fixture adapter remain
unchanged. Existing artifacts still use their original contracts. New contracts are
required to carry an exact supported version and reject undeclared fields. Blank
strings, coerced booleans/integers, numeric datetime epochs (including numeric strings),
naive times, invalid checksums and unsupported versions fail explicitly. No failing
input is silently repaired. Identifiers and text are retained, without trimming,
case folding, alias normalization or speculative scope expansion.

## Scope, provenance and incomplete context

Geography has known identifiers/description or an explicit unknown reason. Affected
sub-entity scope has namespaced road/lane/direction/route/trip/stop/vehicle/other IDs,
or an explicit unknown/not-applicable reason. Generic identifiers deliberately avoid
claiming provider-specific identity rules. Known geography descriptions can still be
semantically ambiguous; a description is not authenticated polygon membership.

Validity periods are separate intervals. Each bound is an aware ISO datetime or an
explicit `UNKNOWN`/`UNBOUNDED` state with a reason. Unknown never means global or
all-time. Explicitly unbounded bounds are authored assertions, not inferred defaults.
Ordering requires start before end. The read-only overlap diagnostic uses half-open
intervals: touching endpoints alone do not establish overlap. Source endpoint
semantics and identifier aliases remain Step 1.6 policy work; the diagnostic is not
an operational state rule.

Available claims/quotations bind family, provider, message, version and raw SHA-256.
Unavailable predecessors instead use `SourceReference`, allowing absent version or
raw checksum with an explicit identity reason. It is possible to retain the actual
known declared key without fabricating missing raw bytes or version identities.
Available and missing direct references partition the declared keys; older gaps or
unknown ancestry carry an explicit reason. Missing direct context blocks APPLY and
PRESERVE, while older gaps can accompany a bounded local structural proposal.
References remain source-declared candidates, not authenticated complete chains.

Quotations use a source identity, field path, zero-based field index and half-open
character range. A claim's citations bind its source; new proposal/support citations
bind the current source. `inspect_assessment` compares full expected snapshots and
indexed exact excerpts against supplied `SourceDocument` records. This binding is
against **supplied fields and checksums**. It does not prove fields were decoded from
immutable raw bytes, recompute raw hashes, authenticate the issuer or prove entailment.
A deliberately wrong-value regression passes quote presence while retaining
`semantic_support=NOT_VERIFIED` and `execution_authorized=false`.

## Decisions, operations and lifecycle

- APPLY requires ADD/REPLACE/RETRACT/CONFIRM operations. It is a recommendation, and
  remains explicitly unauthorized for execution.
- ADD requires an active full new scoped claim and no expected predecessor snapshot.
  A new alert cannot invent a predecessor.
- REPLACE requires an active expected snapshot and a changed active proposed claim
  with the same claim ID. Provenance-only support belongs to CONFIRM.
- RETRACT and CONFIRM require an active expected snapshot and explicit current-source
  support, with no proposed claim payload. RETRACT expresses an authored withdrawal
  assertion; structural validation cannot prove that withdrawal is justified.
- PRESERVE requires a named expected snapshot and explicit no-change support.
  Support is an authored assertion marked NOT_EVALUATED or REVIEWER_ASSERTED; neither
  marker proves it. NOOP is a legacy executor inaction and cannot substitute for PRESERVE.
- DEFER carries a reason for insufficient evidence/context. NOT_ASSESSED carries a
  reason for making no current-claim judgment. Both have zero operations/no-change claims.

Lifecycle assessments separately retain source-declared supersession/cancellation.
A header-only Cancel can declare `CANCEL_REFERENCED_ALERT` while the claim decision
is NOT_ASSESSED or DEFER. It cannot automatically retract claims, reopen a road or
assert all-clear. Historical records and old support remain outside this contract's
execution boundary and are never overwritten by these inspectors.

Expected snapshot provenance must match available direct context. The inspector
reports stale/full-snapshot mismatches without changing input. Duplicate target IDs,
repeated ADD IDs and ADD/target intersections fail validation. Public inspectors
revalidate nested unchecked `model_copy` inputs before comparison.

## Catalog dispositions and compatibility

Read-only catalog diagnostics distinguish a new structural candidate, an exact
record already present, an occupied claim ID, a same-content duplicate candidate,
active different values with identical explicit scope and known temporal overlap,
and semantic duplicate ambiguity. Unknown scope/time still requires review when
there is no existing catalog match. Differently labeled/geocoded scopes may overlap
or alias; unresolved cases require review, without merging or guessing. New candidates
still have unassessed semantic aliases and remain unauthorized.

Every ADD/REPLACE is compared against the existing catalog and other proposed claims.
A replacement excludes its own expected target from catalog conflict comparison.
Catalog and peer duplicates/conflicts produce explicit issues/dispositions and leave
all original/proposed records intact. Diagnostics flag structural overlap; they do
not establish that values are semantically contradictory or that one should win.

`inspect_legacy_claim` validates a legacy claim and reports missing dimensions;
it does not upgrade it with guessed geography/time/provenance. Scoped claims cannot
be losslessly projected into the legacy shape. Operation names and DEFER overlap,
but the legacy shape cannot retain source/context/support/scope/expected snapshots.
PRESERVE -> NOOP and NOT_ASSESSED -> NOOP are not semantic equivalences. The matrix
has no conversion or executor entry point.

## Validation evidence and limits

The independently reviewed focused suite passed **71 tests** on October 12, 2026. Ruff and strict
Mypy are run with the repository's existing environment; final coordinator records
contain full-suite/preservation outcomes. No dependency was installed, network queried,
real claim executed, frozen protocol overwritten or existing source module edited.

The reviewed acceptance gate must consider Python cross-field behavior as well as
schema files. Passing tests demonstrates tested structural behavior only. Provider
ordering, disappearance/removal rules, aliases, true semantic duplicates, semantic
support and runtime integration remain deferred. Inputs and rejected examples retain
provenance and disagreement; no benchmark accuracy is reported.

Reproduce from the repository root with the existing environment:

```sh
PYTHONDONTWRITEBYTECODE=1 .venv/bin/pytest -q -p no:cacheprovider tests/test_claim_contract.py
PYTHONDONTWRITEBYTECODE=1 .venv/bin/pytest -q -p no:cacheprovider
.venv/bin/ruff check --no-cache .
.venv/bin/mypy --cache-dir=/dev/null
git diff --check
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m saferev.pilot_protocol
```

October 12 installed verification: **271 tests passed in 12.13 s**, Ruff passed,
strict Mypy passed **27 source files**, and original pilot preflight passed unchanged.
See the project worklog and verification/preservation receipts for scope and limits.
