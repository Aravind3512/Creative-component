# Cleanup prompt and retention policy

Audit and simplify this project without losing research evidence or breaking local use.

1. Read AGENTS.md, PROJECT_WORKLOG.md, and PROJECT_WORK_PROMPT.md. Measure actual
   directory sizes, inspect references, and hash protected files before deletion.
2. Keep application code, tests, configuration, installed runtime, Git history,
   raw captures, database, fixtures, all original annotation runs, frozen rubric,
   source audits, split policies, evaluation evidence, and submitted reports.
3. Keep only the latest presentation and its speaker guide and slide plan. Preserve
   the final authoring inputs in one compressed source archive. Remove superseded
   decks, old guides, temporary chart packages, rendered previews, and caches.
4. Detect byte-identical project files with SHA-256, excluding installed libraries,
   Git internals, and generated caches. Do not deduplicate source data merely because
   bytes match: paths may identify historical captures or be bound into audit hashes.
5. Record exact removals, hashes, sizes, and preserved duplicate groups in the cleanup
   manifest. Do not rename paths required by code or frozen evidence for aesthetics.
6. Verify protected hashes, final archive integrity, saved replay/packet reproducibility,
   database integrity, full tests including UI smoke coverage, Ruff, Mypy, and diff
   whitespace. Record any failures; passing tests do not imply absence of all bugs.
7. Maintain a concise folder map and append actual results to PROJECT_WORKLOG.md.
   Keep a single canonical final deliverable per purpose. Never delete the working
   virtual environment or Git history to make the size number smaller.
