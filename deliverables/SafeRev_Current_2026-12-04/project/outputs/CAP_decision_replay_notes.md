# Saved silver decision replay

Prepared October 6, 2026 (America/Chicago). Reproduce
[CAP_decision_replay.json](CAP_decision_replay.json) from the project root with:

```sh
.venv/bin/python -m saferev.decision_replay
```

This is the first bounded structured **decision comparison**, using the frozen
exploratory split. It compares a preserve-all policy with the categories in each
saved v2 annotation run. It generates no new predictions, calls no model, and
does not execute claim-state mutations. Annotation change descriptions are prose;
they are not executable `RevisionProposal` objects or independently established
old/new claim values.

## What the comparison says

| Subset | Review groups / pairs | Assessed Update targets | Saved decisions, each run | Cancel lifecycle cases | Scored Cancel claims |
| --- | --- | ---: | --- | ---: | ---: |
| Development | 3 / 9 | 7 | 5 APPLY, 2 DEFER | 2 | 0 |
| Exploratory evaluation (file label `test`) | 3 / 6 | 1 | 1 APPLY | 5 | 0 |

The two saved runs have the same decision categories. Their semantic-change text
is not compared for correctness or treated as equivalent merely because the
category matches. Both runs remain individually visible, and any future category
disagreement would be listed without selecting a winner.

The comparison's preserve-all policy performs `NO_LIFECYCLE_TRANSITION` and
`NO_CLAIM_CHANGE`, makes no missing-context assessment, and retains history. This
separate policy vocabulary is necessary: doing nothing does not establish the
rubric's affirmative `PRESERVE` judgment or its reasoned `DEFER` judgment. The
report tabulates no-change behavior against each run's labels; it does not count
that behavior as semantic correctness. On these labels, the policy leaves
unchanged six targets labeled APPLY and does not assess the two labeled DEFER.
It also makes no lifecycle transition for the eight Update and seven Cancel
relationships. These are descriptive action differences, not an accuracy score.

The development diagnostics retain two distinct limitations:

- Candidates 2 and 12 lack a direct predecessor; both saved runs label them DEFER.
- Candidates 1, 5, 9, 10, and 14 lack older ancestry; both saved runs propose a
  bounded APPLY. They remain incomplete-context cases, not complete chains.

The single evaluation Update is candidate 11. All five evaluation Cancels have
`NOT_ASSESSED` current claims. Their lifecycle labels cannot prove reopening,
incident resolution, or preservation of an unchanged physical state. All seven
original v1 claim disagreements remain listed as unresolved.

## Reproduction and input protection

The command re-audits the saved XML, regenerates the source manifest, validates
the frozen group policy, and reconstructs the split before accepting it. It then
rechecks both Update runs against fixed targets and exact raw-source fields and
both Cancel runs against their declared CAP tuples. Saved evidence-audit hashes
bind the original v2 runs and rubric. The output records 126 SHA-256 values:
113 raw XML sources and 13 manifests, policies, rubric, annotation, or audit files.
It rejects stale inputs and missing, duplicate, or mismatched candidate identities.
Output cannot overwrite a hashed input, any file inside `data/raw`, or any file
inside `outputs/agent_annotations`; output must be JSON.

The report reproduced exactly across two builds, and all recorded hashes matched
their inputs. Fourteen new regression cases cover claim-denominator exclusions,
direct/older gaps, reorder invariance, malformed coverage and target alignment,
retained disagreements, stale manifest binding, output preservation, and explicit
replay metadata. The complete suite passed 127 tests, including Streamlit AppTest
smoke coverage; Ruff, strict Mypy (22 source files), compilation, and
`git diff --check` passed. The UI was unchanged; there was no live browser,
network retrieval, or Ollama inference in this verification.

## Limits and next step

All 15 pairs were inspected before split assignment. The evaluation subset is
exploratory, all IPAWS, has one Update, and has no missing-context case. Agent
labels remain model-produced silver. Exact quotations establish source presence,
not semantic entailment. Final-state correctness, semantic accuracy, and
unsupported-mutation rate are explicitly unmeasured (`null`); this report does
not establish the safety or correctness of an automatic revision system.

**Next immediate step:** add a versioned proposal adapter on controlled fixtures
that separates lifecycle transitions from claim edits and requires an identified
target with explicit old/new values before invoking the existing revision executor.
This will make the next executor comparison meaningful. Later source-only
proposals must be produced separately from reference labels; replaying these
saved annotations will remain consistency work.
