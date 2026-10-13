# Explicit-value proposal adapter v1

Prepared October 7, 2026 (America/Chicago). Implementation:
[proposal_adapter.py](../src/saferev/proposal_adapter.py). Controlled regression
cases: [test_proposal_adapter.py](../tests/test_proposal_adapter.py).

This step provides an executable contract between a supplied proposal and the
existing claim-state executor. It operates on **controlled fixtures only**. It
does not extract claims from real CAP records, call a model, or convert saved
silver annotation prose into executable values.

## Contract and why it exists

Call `apply_fixture_proposal(state, proposal, context)` to validate the expected
state and execute immediately on a copy. Keeping these actions together avoids
checking an old value and then applying the edit later against a different state.
`adapter_version` must be `explicit-value-v1` and the source context must be
explicitly marked `controlled_fixture`.

| Decision | Required input | Executor behavior | Claim interpretation |
| --- | --- | --- | --- |
| APPLY | Update relation, complete expected active `Claim`, different new value, exact child quote | One REPLACE operation | A supplied bounded change; semantic support is not judged here |
| DEFER | Named active claim from the supplied parent and a nonblank reason | DEFER, with no operations | No claim edit; retain target and reason in the result |
| NOT_ASSESSED | No replacement or deferred target/reason | No executor proposal | Lifecycle-only, with no claim judgment |

The expected `Claim` includes ID, entity, predicate, old value, active flag,
source-message ID, and old evidence. Every field must match the current state
immediately before execution. The old source ID must match the supplied parent,
and old evidence must occur in the parent's text. The executor checks the new
evidence against the child's text. Changed or missing targets, stale values,
changed provenance, duplicate claim IDs, and replaying an already-applied edit
are rejected. Inputs are copied and revalidated, including nested models created
using unchecked `model_copy` updates.

The proposal also names the parent, child, and relation; those must match a
separately supplied fixture pair. The child must explicitly reference its parent.
Fixture references are message IDs, **not CAP sender/identifier/sent tuples**.
Self references, duplicate references, and a two-message cycle are rejected.
Only two source messages are supplied, so other child references are missing
direct predecessors and prohibit APPLY. Parent references are reported as missing
older context; they remain visible when a local replacement executes.

Lifecycle output stays separate from claim edits. Update yields
`SUPERSEDE_REFERENCED_ALERT`; Cancel yields `CANCEL_REFERENCED_ALERT`. These are
result metadata, not writes to a persistent lifecycle registry. Header-only Cancel
with NOT_ASSESSED leaves claim values and active flags unchanged; this does not
assert that those claims remain true. Cancel-to-reopen, Cancel-to-retract, additions,
confirmations, multi-edit batches, and implicit PRESERVE-to-NOOP mapping are outside
v1. The existing executor remains unchanged.

The executor's required `confidence` field is set to zero as an unscored
compatibility placeholder. It is not a measured probability.

## Verification and limits

Run the controlled checks from the project root:

```sh
.venv/bin/pytest -q tests/test_proposal_adapter.py
.venv/bin/pytest -q
.venv/bin/ruff check .
.venv/bin/mypy
.venv/bin/python -m compileall -q src app.py
```

Thirty adapter cases passed, including old-state guards, source-side evidence,
direct versus older missing context, Cancel separation, explicit deferral,
replayed edits, unchecked model tampering, and preservation of inputs/unrelated
claims. The complete suite passed **157 tests**, including existing Streamlit
AppTest smoke coverage. Ruff, strict Mypy (23 source files), compilation, and
`git diff --check` passed. Independent static review found no actionable defects.
The existing decision replay reproduced unchanged, and its 126 input hashes still
matched their saved sources and evidence. No UI, raw source, frozen rubric,
annotation run, split, or submitted report changed. No live model or network
request was needed.

**Known semantic gap:** an exact child quote saying “Zone B has reopened” can
still accompany a structurally valid replacement of Zone A's value. A regression
case demonstrates that this adapter accepts such input. Quotation presence and
matching an expected state are insufficient to prove semantic support. The
adapter therefore must not be described as a semantic verifier or connected to
real automatic revisions on the strength of these tests.

The current `Claim` type also lacks the geography and validity-time dimensions
present in the frozen silver rubric. Real CAP target construction and field-level
provenance need a separate contract before this fixture adapter can inform a
real-data executor comparison. These test counts are software verification, not
independent model accuracy or evidence of complete real alert chains.

**Next immediate step:** build a read-only, source-bound development input packet
for the five NWS headline end-time targets. Preserve domain, entity, predicate,
geography, validity-time scope, exact parent/child fields, and context gaps. Keep
silver decisions and proposed-change prose out of proposer inputs; leave claim
execution disabled until a real-data mapping has been validated.
