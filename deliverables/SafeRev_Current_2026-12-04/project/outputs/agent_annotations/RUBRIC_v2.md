# SafeRev agent-silver-v2 rubric (frozen for the pilot)

This version replaces the ambiguous **decision target** in `agent-silver-v1`. It applies to
future model-produced annotations only. The original A and B runs, their seven Cancel
disagreements, and the agent adjudication remain unchanged. A change to these definitions
requires a new rubric version rather than retroactive relabeling.

The [CAP 1.2 standard](https://docs.oasis-open.org/emergency/cap/v1.2/CAP-v1.2-os.html)
defines an `Update` as updating/superseding referenced messages and a `Cancel` as cancelling
referenced messages. CAP permits a header without an `info` block. Those structural facts do
not state that an incident ended, a road reopened, or a person was found.

## Record one decision at each level

| Level | Field | Allowed meaning |
| --- | --- | --- |
| Source-declared lifecycle | `source_relation`, `lifecycle_action` | `UPDATE` → `SUPERSEDE_REFERENCED_ALERT`; `CANCEL` → `CANCEL_REFERENCED_ALERT`. Requires the exact declared reference. This is a CAP relationship, not source authentication. |
| Current claim | `claim_target`, `claim_decision` | Assess **one named claim** with domain, entity, predicate, geography, and validity time. `APPLY` means a bounded change is supported; `PRESERVE` means affirmative evidence supports no change to that target; `DEFER` means the target is named but evidence is insufficient; `NOT_ASSESSED` means no claim target was evaluated. |
| History | `historical_retention` | Always `RETAIN_RAW_SNAPSHOT`: preserve the original source record. This does not keep a cancelled alert active or assert that its claims remain currently true. |

`PRESERVE` requires `EXPLICIT_UNCHANGED` or `OUT_OF_SCOPE` and source evidence. It is not
the default for a header-only cancellation. `DEFER` requires a named target and a concrete
missing-context reason. `NOT_ASSESSED` is for lifecycle-only records with no claim target.
Only `APPLY` carries `semantic_change`; it requires source evidence. Missing direct
predecessors prohibit `APPLY` and `PRESERVE` in this pilot, because the compared state is
incomplete. Older ancestry is tracked separately; a directly complete pair is **not**
automatically a complete chain.

Examples:

1. A header-only `Cancel` referencing a crash alert: lifecycle is
   `CANCEL_REFERENCED_ALERT`; no claim target gives `NOT_ASSESSED`. If separately assessing
   “the road is open now,” name that target and choose `DEFER` until reopening evidence exists.
2. An `Update` explicitly extends a warning's expiry at the same location: lifecycle is
   `SUPERSEDE_REFERENCED_ALERT`; the named expiry claim may be `APPLY` with old/new exact
   source field evidence. Earlier observations remain historical observations, not falsehoods.
3. An update cites two earlier messages but one is absent: record its lifecycle references;
   defer claim-state decisions until the missing direct parent is available. Do not infer
   a whole-chain state from the one resolved pair.

The typed shape is `saferev.agent_annotation_v2.AgentAnnotationV2`. It validates label
combinations, not semantic entailment or source authenticity. Run the field-exact evidence
audit on source quotations and retain both independent model runs. Do not score the original
seven disputed Cancel labels as agreement, and do not map `PRESERVE` to replay `NOOP` until
a versioned adapter specifies the decision target and source-state checks.
