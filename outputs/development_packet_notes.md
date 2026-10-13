# Source-only development packet

October 7, 2026. Generate from the project root with:

```sh
.venv/bin/python -m saferev.development_packet
```

The read-only input builder produces `outputs/development_packet.json` for the
five NWS headline end-time targets (candidate indices 1, 5, 9, 10, 14). It includes
ten parent/child records, indexed XML leaf fields, raw-file SHA-256 fingerprints,
curated domain/entity/predicate/geography/valid-time questions, explicit CAP
relationships, review-group identities, and context diagnostics. All five have
missing older ancestry; none has a missing direct predecessor in the saved graph.
No old/new executable values are inferred. Claim execution remains disabled.

The builder regenerates the saved CAP audit and source manifest, checks their
bindings, reconstructs the frozen split, and rejects stale or inconsistent inputs.
The fixed target manifest must cover every Update exactly once and match its audit.
Only development NWS headline end-time targets are exported. The file records 118
input hashes, including the corpus used to validate context. Evaluation source
contents are not exported, although their paths and hashes participate in corpus
provenance. This remains a previously inspected exploratory pilot, not a blind test.

Annotation runs, saved decisions, semantic-change prose, and evidence judgments
are never loaded. The existing curated target questions are metadata, not facts
extracted automatically from XML. Source values are parser-decoded text; the hashes
bind the original bytes. Indexed paths distinguish repeated info blocks and fields.
The entire source field context is retained instead of choosing only a short quote.

## Checks and limits

- Six focused tests pass: real-data deterministic regeneration without reading
  annotation answers, exact source hashes and target selection, indexed multiple-info
  fields, wrong namespace, missing/blank headlines, and stale target-audit binding.
- Full suite: 163 tests pass, including existing Streamlit AppTest smoke coverage.
- `ruff check --no-cache src tests app.py` passes; strict Mypy passes 24 source files.
- In-memory compilation of source files and app.py, CLI generation, and
  `git diff --check` pass.
- `ruff check --no-cache .` reports 20 pre-existing formatting findings in
  `.presentation-build/remake_content.py`. That private slide authoring file was
  preserved; repository-wide lint is not claimed to pass.

No new model call, live-source lookup, application UI change, semantic judgment,
claim execution, or independent accuracy result occurred. Exact fields establish
source presence only. The fixed five-target requirement is intentionally pilot
specific: changing the target selection requires a deliberate protocol revision.
The existing fixture-only adapter remains disconnected from real source inputs.

Next: define a separate proposal-output contract and dry-run workflow for these
packets, including field-indexed evidence, explicit values, and scope validation.
Do not reuse saved silver answers as new proposals or enable real-data execution.
