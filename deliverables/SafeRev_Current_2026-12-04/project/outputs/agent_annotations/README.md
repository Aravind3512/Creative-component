# SafeRev agent annotation pilot

Two independent `gpt-6-astra` runs at **medium reasoning effort** annotated all 15 saved
CAP reference candidates from `../CAP_cancellation_audit.json`. A third run reviewed
disagreements. These are **model-produced silver labels**, not human annotations, ground truth,
or a measured model-accuracy result. The raw CAP files and original run outputs remain intact.

| Result | Count |
| --- | ---: |
| Candidate references with field-exact evidence that passed the local audit | 15/15 in both runs |
| Matching semantic decisions between the two runs | 8/15 |
| Agreed Update decisions | 6 APPLY, 2 DEFER |
| Disputed header-only Cancel decisions | 7 |
| Candidate links with an additional missing direct predecessor | 2 |

The seven Cancel disagreements are a **rubric defect**, not evidence that one model is
correct. Both runs identify the referenced alert as cancelled and avoid inferring a physical
all-clear. Annotator A chose `PRESERVE` for prior factual claims; annotator B chose `DEFER`
because the claim-state decision target is unspecified. The adjudicator retained all seven
as `UNRESOLVED/DEFER`. `adjudication.json` recommends distinct fields for alert lifecycle,
current claim decision, and historical claim retention. Do not silently turn these seven
into a single consensus class.

The field-evidence audit checks candidate coverage, message identity, message type, source
file restriction, and whether every quoted snippet appears in its claimed XML field. It also
reports missing **direct** references. Passing these checks does not establish source
authenticity, semantic entailment, complete ancestry, or independent accuracy.

Regenerate `audit.json` after changing either run:

```bash
.venv/bin/python -m saferev.agent_annotation_audit \
  --audit outputs/CAP_cancellation_audit.json \
  --run outputs/agent_annotations/annotator_a.json \
  --run outputs/agent_annotations/annotator_b.json \
  --output outputs/agent_annotations/audit.json
```

The decision targets are now defined in [RUBRIC_v2.md](RUBRIC_v2.md), with a typed shape in
`src/saferev/agent_annotation_v2.py`. This freezes the rule for a **new** agent pass; it does
not reinterpret or overwrite the v1 annotations. The seven original disagreements remain
unresolved as claim-state judgments.

## V2 cancellation pass

Two fresh, independent `gpt-6-astra` medium-effort runs inspected the seven resolved
header-only Cancel pairs under the frozen v2 rubric. Both produced seven lifecycle-only
records: `CANCEL_REFERENCED_ALERT`, `claim_target=null`, `claim_decision=NOT_ASSESSED`, and
`RETAIN_RAW_SNAPSHOT`. The [v2 cancellation audit](v2_cancels_audit.json) checked each
record against the raw parent identity, exact CAP tuple, child `Cancel`, absent `info`
block, and full candidate coverage. This is agreement on a deliberately narrow structural
task, **not** agreement about current incident conditions or a resolution of the seven
v1 semantic disagreements. Original v1 files remain untouched.

Regenerate the v2 audit:

```bash
.venv/bin/python -m saferev.agent_annotation_v2_audit \
  --audit outputs/CAP_cancellation_audit.json \
  --run outputs/agent_annotations/v2_cancels_a.json \
  --run outputs/agent_annotations/v2_cancels_b.json \
  --rubric outputs/agent_annotations/RUBRIC_v2.md \
  --output outputs/agent_annotations/v2_cancels_audit.json
```

## V2 targeted Update pass

One fixed claim target per Update pair is recorded in
[v2_update_targets.json](v2_update_targets.json), pinned to the saved CAP audit hash. Two
independent `gpt-6-astra` medium-effort runs inspected the raw pairs under that same
target manifest. Each produced six bounded `APPLY` proposals (indices 1, 5, 9, 10, 11,
14) and two `DEFER` decisions (indices 2, 12, each with another missing direct
predecessor). The two runs have **8/8 identical decision categories** for these fixed
questions. This is model consistency on a small, correlated set, not independent
semantic accuracy or eight complete event histories.

The [v2 Update audit](v2_updates_audit.json) checks full candidate coverage, fixed target
identity, exact CAP tuples, missing direct references, and field-exact quotations in both
source records for proposed changes. The IPAWS name-suffix proposal cites CMAM parameter
text because its normalized headline does not carry the change. Neither field-exact quotes
nor model agreement establish that a proposed mutation is safe for an operational system.

Regenerate the Update audit:

```bash
.venv/bin/python -m saferev.agent_annotation_v2_update_audit \
  --audit outputs/CAP_cancellation_audit.json \
  --targets outputs/agent_annotations/v2_update_targets.json \
  --run outputs/agent_annotations/v2_updates_a.json \
  --run outputs/agent_annotations/v2_updates_b.json \
  --rubric outputs/agent_annotations/RUBRIC_v2.md \
  --output outputs/agent_annotations/v2_updates_audit.json
```

Next: group records by event/episode before any development/test split, keeping related
flood warnings and duplicate road-closure announcements together. Preserve the two
incomplete-context Updates as a separate diagnostic slice. The seven v1 Cancel
claim-state disagreements remain unresolved.
