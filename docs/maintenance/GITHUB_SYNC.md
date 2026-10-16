# GitHub checkpoint saves

The user authorized GitHub checkpoint saves on October 14, 2026. This supersedes
older commit/push deferrals for this private repository only:
https://github.com/Aravind3512/Creative-component (origin, branch main).
The user additionally explicitly approved this destination and the full payload,
including retained raw captures, registries and database backups, for the initial
save and future checkpoints. That approval followed the initial automatic review
rejection; see GITHUB_SYNC_2026-10-14_RESULT.json.
GitLab, deployment, other publication and research stage restrictions remain.

After meaningful verification and each completed step/sub-step:

1. Save all authored code, tests, documents, required assets and retained evidence
   under the project root. Preserve frozen inputs, raw returns, partial attempts and
   failures. Temporary execution scratch can stay temporary; durable results must
   have repository artifacts. Never put credentials or secret values in artifacts.
2. Record actual commands, results, limitations and the next action in the canonical
   worklog/state. Failed or incomplete checks must remain clearly identified. Use
   proportionate tests; do not repeat unchanged checks just to make a checkpoint.
3. Inspect local status and fetch origin. Reconcile concurrent remote changes;
   never overwrite remote history, force-push or delete remote-only deliverables.
   Do not stage another person's active changes without understanding their scope.
4. Stage project files, inspect the staged inventory/diff and run diff checks.
   Frozen/vendor/raw evidence may contain original whitespace diagnostics; preserve
   its bytes and report those separately from maintained-code/doc checks.
   Include data/evidence required to reproduce results, without semantically opening
   sealed research material. Git transfer does not authorize reference/model access.
   Exclude .venv, .git internals, credentials, caches and disposable build products.
5. Commit a coherent checkpoint with its actual step/check status; push main only
   when the history is compatible with the fetched remote. Verify the remote SHA
   and repository tree against the committed checkpoint. Do not report a local
   commit as a successful GitHub save until the remote is verified.
6. If authentication, network, size or concurrent updates block sync, retain the
   local checkpoint and describe the precise unsynced state. Retry when actionable;
   do not rewrite history or silently omit evidence. Inspect oversized growing
   artifacts before staging; arrange an explicitly documented lossless storage
   mechanism if GitHub rejects their size.

The existing hourly integrated-delivery continuation automation follows this policy. This is
checkpointing during authorized work, not a separate file-watching/background job.
No new tests are needed for instructions-only checkpoints. Global skills remain
installed globally; project instructions link them rather than copying them here.

## October 14 initial reconciliation

The local checkout had one Demo-1 commit and no remote; GitHub had a separate,
older research history. Configure origin and preserve both histories as parents of
the first sync checkpoint. Preserve remote-only migration/source-bundle/cloud
restore files; obsolete docs/CLEANUP_PROMPT.md is superseded by its maintained
location docs/maintenance/CLEANUP_PROMPT.md. The remote outputs/.DS_Store is already
removed locally and is excluded from the resulting tree. No source/report content
is rewritten as part of the sync. Metadata-only file hashes/inventory document the
snapshot without source semantic inspection.

## Oversized active registry — October14

The complete active ledger grew beyond GitHub's100MiB limit during the later real
cohort. Its logical bytes remain local at data/collection_registry_v1/events.jsonl,
which is intentionally ignored in new trees. All bytes are stored losslessly in
data/collection_registry_v1/registry_snapshots/<raw-sha256>.jsonl.gz, with immutable
JSON sidecars and current REGISTRY_SNAPSHOT.json. Older plaintext Git history and
older compressed snapshots remain retained. This is the sole size-related storage
representation exception; do not silently omit new evidence or other project files.

After every registry write (including structural access logs), before staging/pushing,
run `.venv/bin/python -m saferev.registry_snapshot --snapshot
data/collection_registry_v1/events.jsonl`. Verify the active full SHA/size exactly
match the current marker, then stage the marker/all new archives/sidecars. Prefix
validation allows working appends but is not evidence they have been checkpointed;
Git status cannot show changes to the ignored active file, so always snapshot it.

Fresh checkouts must run `.venv/bin/python -m saferev.registry_snapshot --restore
data/collection_registry_v1/REGISTRY_SNAPSHOT.json` after environment setup and before
registry work. Restoration refuses to overwrite different/later local bytes. The
registry guard rejects missing/incompatible published prefixes instead of creating
an empty tracker. Source code and runtime path/schema remain intact. See
outputs/registry_snapshot_v1/ for exact actual bytes/hash and isolated restore proof.
