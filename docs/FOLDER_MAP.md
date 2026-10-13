# Project folder map

Project: **Can Language Models Understand What an Update Actually Changes?**

| Location | Purpose | Retention |
| --- | --- | --- |
| `app.py`, `src/saferev/` | Working application and research tools | Keep |
| `tests/`, `pyproject.toml` | Regression checks and dependencies | Keep |
| `data/raw/` | Original source captures, bound into evidence manifests | Keep every capture |
| `data/saferev.db`, `data/fixtures/` | Analysis history and controlled inputs | Keep |
| `outputs/presentations/` | One final deck, speaker guide, slide plan, compact authoring archive | Canonical presentation |
| `outputs/*.docx` | Distinct original and Week 6 progress reports | Keep both historical reports |
| `outputs/agent_annotations/` | Original model runs, rubric, target questions and audits | Preserve unchanged |
| Other `outputs/` files | Source audits, snapshots, fixed split, replay, packet and evidence notes | Required evidence, not disposable drafts |
| `docs/PROJECT_REQUIREMENTS.md` | Maintained requirements, Step 1 acceptance gates and later completion roadmap | Canonical source; final Word export is due at Sub-step 1.8 |
| `docs/PROJECT_WORKLOG.md` | Historical decisions, results and immediate next step | Append history |
| `docs/PROJECT_WORK_PROMPT.md` | Future-work instructions and original naming convention | Keep current |
| `docs/project/STATE.md` | Current checkpoint and precise next-session handoff; worklog retains the live tracker | Keep aligned |
| `docs/project/ARCHITECTURE.md`, `DECISIONS.md` | Actual interfaces/setup and significant reasons/known pitfalls | References, not duplicate requirements |
| `docs/project/SESSION_LOG.md` | Compact dated transfer receipt | Latest checkpoint |
| `docs/CLEANUP_PROMPT.md`, `CLEANUP_MANIFEST.json` | Cleanup policy and exact preservation/removal record | Keep |
| `.venv/` | Installed working Python environment | Keep for local execution |
| `.git/` | Version history | Preserve |

## Current authorized work

Only **Step 1** is authorized. Read the
[requirements and eight subtask gates](PROJECT_REQUIREMENTS.md), then the live
tracker in [PROJECT_WORKLOG.md](PROJECT_WORKLOG.md). The
[scheduled execution prompt](PROJECT_WORK_PROMPT.md) resumes one subtask per run.
Later collection, continuous monitoring, real-data execution and runtime-provider
selection are future implementation work.

## Code review

Open [CODE_REVIEW/START_HERE.md](../CODE_REVIEW/START_HERE.md) for a code-only view
of the current main working files, including uncommitted changes. These are links,
not duplicate copies. Editing them edits the originals. Run the app from the project
root. The Python environment and Git history remain in their original hidden folders.

## Final presentation

- [Presentation](../outputs/presentations/Language_Models_Understanding_Updates.pptx)
- [Speaker guide](../outputs/presentations/Language_Models_Updates_Speaker_Guide.md)
- [Slide plan](../outputs/presentations/Language_Models_Updates_Slide_Plan.md)
- [Authoring source archive](../outputs/presentations/presentation_authoring_sources.zip)

The source archive contains only final authoring inputs, assets, and validation receipt.
It contains no additional exported decks. Superseded slide links in historical worklog
entries intentionally refer to removed drafts; use the canonical links above.

## Why some evidence files look similar

The Week 6 audit and later cancellation audit represent different milestones. Likewise,
v1 and v2 model annotations and the two biweekly reports are different records. Their
paths are used by code, saved hashes, and historical notes. They remain in place to avoid
breaking reproducibility. The cleanup checks exact contents rather than filenames.

Runtime libraries account for most remaining disk use. The virtual environment is not
project data, but deleting it would require reinstalling dependencies before running.
Temporary presentation builds, chart packages, and caches can be regenerated. Prefer
no-cache validation options when checking the cleaned folder.
