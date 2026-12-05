# SafeRev Week 6 implementation evidence

Prepared October 2, 2026. This milestone extends the existing local workspace. No remote
repository push, publication, gold-label creation, or model-performance claim is implied.

## Delivered features

1. Source-scoped explicit-reference inspection (`chains.py`), with missing/ambiguous/reference
   chronology diagnostics and bounded normalized JSON upload in the research interface.
2. Provenance-bound annotation drafts (`annotations.py`) with copied snapshots, exact evidence
   validation, constrained labels and JSON export. Drafts require later independent review.
3. Controlled offline replay (`benchmark.py`) using the existing deterministic executor,
   copied state, example/preserve-all/custom proposals, and explicit rejection display.
4. A preserve-all baseline scorecard on six developer-authored cases, with explicit denominators.

The main interface integrates these under Revision research. Existing alert selection,
source adapters, Ollama analysis and persisted history continue through their prior code paths.

## Verification

- `python -m pytest -q`: 75 tests passed, including 29 additions over the earlier 46-test suite.
- `ruff check .`: passed.
- `mypy src`: passed for 13 source files. External Streamlit imports are skipped as described below.
- `python -m compileall -q src app.py`: passed.
- Built-in browser at `http://127.0.0.1:8502`: inspected the resolved controlled reference and
  missing-reference warning; saved and downloaded annotation JSON; independently loaded that
  download through `AnnotationDraft`; changed its scope and confirmed the export disappeared.
- Browser replay: the partial-reopening proposal opened Zone A while keeping Zone B closed.
  A custom proposal quoting text absent from the source was rejected with both claims unchanged.
- Browser scorecard: six cases, one correct decision, two correct final states, nine preserved
  unaffected claims out of nine. The no-mutation rate is shown as undefined. Screenshot:
  `W6_browser_scorecard.jpg`.
- Week 6 DOCX rendered to three pages with bundled LibreOffice and visually reviewed.

These checks exercise controlled examples and existing regression tests. Live source fetches
and new local-model inference were not repeated for this milestone.

## Source feasibility evidence

`W6_source_audit.json` records a read-only audit of the existing `data/raw/*.xml` files. Source
family follows the application's saved naming convention: `ipaws-` files are IPAWS; the
remaining XML files are treated as NWS. This is not independent authenticity verification.

- 113 XML files inspected; 103 parsed into normalized snapshots: 55 IPAWS and 48 NWS.
- Eight explicit reference links resolved within those snapshots; 34 reference issues reported.
- Ten files excluded because the existing CAP parser requires an `info` block.
- `W6_saved_CAP_snapshots.json` is the parsed record export for the upload feature.
- `W6_controlled_baseline.json` contains the baseline counts and per-case outcomes.

Eight resolved edges do not establish eight complete, semantically verified update chains.
Missing references and unsupported source forms remain collection/normalization work.

## Challenges found and handled

- **CAP tuple source boundary:** initial tuple indexing omitted the source family. A reference
  could resolve across sources. The index now includes source and regression coverage rejects
  a cross-source tuple match.
- **Snapshot identity:** initial research fingerprints included the raw file path. Identical
  content stored under different paths appeared conflicting. Research now uses the existing
  content fingerprint from storage; duplicate-path coverage verifies deduplication.
- **Mutable annotation inputs:** drafts now copy the two source records, so later edits to
  caller-owned models cannot silently change a saved draft's provenance.
- **Stale UI artifacts:** annotation edits invalidate exports; replay results are bound to
  the selected case, proposal mode and proposal text, and the original proposal remains visible.
- **Source-authenticity wording:** review flagged the phrase "Verified explicit link" for
  uploaded records. The UI now says "Resolved reference link" and explains that resolving
  supplied references does not verify authenticity or meaning.
- **Type-checking environment:** importing Streamlit inside the checked package exposed NumPy
  stubs that require Python 3.12 syntax while Mypy targets 3.11. A scoped Streamlit import-skip
  override avoids traversing those external stubs; strict checking of project code remains.
  Mypy then caught and we fixed a list/sequence assignment mismatch in the UI.
- **Local browser server:** the first bind was blocked by the sandbox. Network permission was
  requested and granted, after which the localhost server started. No public deployment was made.
- **Saved CAP completeness:** ten XML records without an info block remain unsupported by the
  existing parser. They were counted and excluded, rather than silently treated as valid chains.

## Scope and preservation

Existing changes were present before this request. A pre-task tracked diff and copies of the
app, README and existing UI test were retained in `/private/tmp/saferev-w6-baseline/` for review.
Week 6 edits to existing files are the app's research-tab wiring, README documentation, the
Streamlit Mypy override, and the existing UI test's expected tab list. New modules and tests
implement the four features. No reset, deletion of source data, or commit rewrite was performed.

## Next two weeks

Verify five complete real chains; double-label ten update decisions; agree the annotation
rubric and whole-chain split; then connect structured LLM revision proposals for evaluation.
The LLM evidence-checking agent, real gold benchmark, agreement study and long-chain model
evaluation remain future work. The next meeting date in the DOCX needs completion.

## Coordination

Research extracted template facts; Design implemented the UI; Implementation built reference
inspection and annotations; the main agent built replay/scoring, integrated and tested the
work, and authored the DOCX; Review inspected technical issues; Evaluation independently
assessed scope and evidence. Specialist role separation is not proof of semantic correctness.
The user's resource instruction superseded the skill's default advisory quota reserve; exact
per-agent token totals were unavailable. No model escalation or extra recursive agents were used.

## Final independent evaluation

The read-only Evaluation Agent concluded that the bounded milestone meets the goal with no
acceptance-blocking finding. It inspected source, test definitions, the baseline JSON and
screenshot, report text/renders, and baseline preservation diffs. It relied on the main agent's
execution logs for tests and browser actions rather than rerunning them. The next meeting date and
both members' review remain explicitly pending before document submission.
