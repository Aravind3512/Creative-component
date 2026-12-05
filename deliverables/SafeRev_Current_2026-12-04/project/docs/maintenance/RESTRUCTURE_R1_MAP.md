# R1 staged restructuring map

October 16, 2026 (America/Chicago). Governing direction:
[forward requirements](../project/FORWARD_REQUIREMENTS_AND_DELIVERY_PLAN_2026-10-16.md).
This is an impact/move map, not a second progress tracker. Status and results belong
in the canonical worklog/state.

## First bounded move: Pipeline presentation

Goal: give Pipeline rendering a presentation owner without changing research behavior,
execution authority, saved inputs or the local environment. Current R1 workflow owns
only this move, its compatibility boundary, verification and checkpoint documents.
Existing compact-model, campaign, frozen-reproduction and design changes are preserved
and excluded from this code edit; their presence is not evidence they are release-ready.

| Before | After | Compatibility and required adjustment |
| --- | --- | --- |
| `src/saferev/pipeline_ui.py` implementation | `src/saferev/ui/pipeline.py` | Old module re-exports ROOT, research_directory, launch_worker and render_pipeline; file-relative ROOT changes from parents[2] to parents[3] to retain the same checkout root |
| No UI package | `src/saferev/ui/__init__.py` | Namespace only; importing the package starts no worker or database |

`app.py` retains `from saferev.pipeline_ui import render_pipeline`; its external launch
command remains `.venv/bin/streamlit run app.py`. Worker launch retains the same
`sys.executable -m saferev.research_worker` command, database/configuration flags,
bounded wall time and repository-root cwd. `SAFEREV_RESEARCH_DIR` and default
`data/research_pipeline` remain unchanged. No new environment configuration is needed.

## Dependency evidence and boundaries

Codebase Memory was refreshed on the authorized src scope in fast mode without a
persisted graph artifact. Pre-move generation: `2026-10-17T04:52:08Z`; source/coverage
checks covered pipeline_ui, research_contract, research_model and research_worker.
The pipeline's three defined functions and 18 direct callees were inspected. The
graph covers src only: direct source search supplied app.py and test callers.

Pipeline rendering imports scoped contracts, authored demonstration helpers, model
configuration and ResearchStore. Those modules do not acquire a dependency on UI.
The presentation layer may compose these existing boundaries; this move introduces
no service framework, database migration or model-call behavior.

Research contract implementation_pin hashes named sibling research modules, not
pipeline_ui; those pinned files remain at their existing paths and bytes. Historical
implementation manifests retain their original paths/hashes; do not rewrite them to
describe the new tree. Before/after source hashes and actual checks are retained in
`outputs/restructure_r1_v1/`.

## Checks and rollback

Before moving: full baseline tests, whole-repository Ruff and strict Mypy. Retain any
baseline failure, especially pre-existing output-script lint errors. After moving:
compatibility import identity, default and overridden research directory, real bounded
authored subprocess through the existing Pipeline AppTest, full tests, whole Ruff,
strict Mypy and maintained-diff checks. Verify unchanged hashes for all pre-existing
source/test files except the explicitly moved module; compare moved AST with the
original after normalizing only the required ROOT expression.

Check setuptools discovery configuration and installed imports from outside the
checkout. The current venv has no setuptools runtime module: direct discovery failed
explicitly, then static src discovery configuration/package initialization and actual
installed imports were checked. No dependency installation was performed. This is
local editable-install evidence, not an isolated wheel-install claim.

Rollback this increment by restoring the retained pre-move pipeline implementation
to pipeline_ui.py and removing only the newly introduced UI package/files and its
layout test. Preserve concurrent changes; never reset or clean the checkout.

## Remaining organization sequence

October 17 disposition: the source/model/workflow assessment is now recorded in
BOUNDARY_BASELINE_R1.md and MODULE_OWNERSHIP.tsv. Every current module has an owner
and explicit retain/move disposition. Remaining core modules stay at established
paths because of source hashes, sibling assets, public imports and historical
evidence; do not treat earlier future-move suggestions below as a required bulk
migration. R1 baseline closure additionally requires a reproducible staged-source
export check and persistence of the retained development work/failures.

### Second bounded move: offline research presentation

Map established October 17 before mutation: `src/saferev/research_ui.py` implementation
to `src/saferev/ui/research.py`, preserving implementation bytes exactly. The old module
explicitly exports its four constants, render_research and every locally defined helper,
including _parse_uploaded_messages used by existing tests. app.py keeps its import.
The source contains no file-relative runtime paths, subprocess or model calls.
Graph render_research trace has nine direct callees; coverage metadata matches source.
Direct app/test source supplies callers outside the src-only graph. Domain modules
annotations, benchmark, chains and schemas stay in place; they must not import UI.
Existing research AppTest covers empty input, explicit references, bounded typed upload,
replay, preservation and annotation invalidation. Verify compatibility identity for all
exports, byte-identical moved implementation and full UI/full-suite behavior.

Lint treatment: retain exact originals of the three affected output scripts in
outputs/restructure_r1_ui_v2/original_scripts/ before touching draft authoring code.
Format only the campaign draft builder and document builder; preserve their AST except
removing the unused TA_LEFT import. Do not run either builder or overwrite generated
campaign/PDF evidence. The already-executed lossless_input_v4/run_case.py remains
byte-identical with one exact-file E501 archival exception. All other lint rules still
apply to that file and every rule continues to apply to maintained source/test code.
Record the historical diagnostic separately rather than claiming its bytes were fixed.

Rollback the second UI move by restoring research_ui.py from the byte-identical moved
implementation and removing ui/research.py. Restore only the two formatted draft
builders from retained originals and remove the exact archival lint exception if
reverting that policy; preserve later concurrent edits and all generated evidence.

R1 is not complete after one move. Next inspect the existing research workspace's
public/private callers and pinned dependencies before proposing its exact move.
Then assess active source ingestion, revision assessment, workflow and model boundaries
one group at a time. No bulk directory migration is authorized by this map. Keep
.venv, .git, databases, raw sources, fixtures and frozen/path-bound research modules
in place. Use feature-owned test groups only when their exact path assumptions are
mapped; cosmetic renaming is not a reason to alter behavior.
