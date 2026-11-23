# Public-platform foundation — November22,2026

Verified local authored increment, not a live release. See verification.json and
source_manifest.json. Accepted scope is docs/project/PUBLIC_RELEASE_PRD_2026-11-22.md;
current tracker remains docs/PROJECT_WORKLOG.md. deploy/README.md explains the actual
pipeline and what remains, with the target workflow diagram.

## What was exercised

All four source parsers/projectors, explicit core fields and scope, two versions per
family, one-field changes/preservation, missing fields, unresolved CAP predecessor,
changed geography/scope, duplicate content and real reversion; separate stage records,
raw binary retention, no repeat of successful annotation, uncertain-completion stop,
lease recovery/expiry, stale catalog CAS, host permit denial and verifier disagreement.

Five public pages are AppTest-covered, including default empty state, clear authored
preview, no ledger imports/writes, no fabricated live data, filters and entity history.
Projection transport has bounded bytes/strict JSON, GET-only public access, privileged
key rejection, operator-only publication and exact acknowledgment without blind retry.
Finite Slurm planning checks UTC/DST, singleton/no-requeue, bounds and no submission.

48 focused pass11.51s; full1340pass/1skip/21subtests57.09s; strictMypy125sourcefiles;
changed Ruff PASS. Whole Ruff retains298findings in five byte-unchanged builders:
ruff_baseline_release.json. Full tests required temporary loopback-test permission.
No source requests, model calls, reserved access or research-registry mutation.

SQL check: PGlite0.5.17 in disposable /private/tmp runtime;10checks pass for migration,
public read, anonymous write/RPC denial, initial publication, stale expected revision,
unchanged stored revision on failure and valid next publication. Not a hosted Supabase
integration/concurrent-session proof. Script check_projection_sql.mjs is retained;
install `@electric-sql/pglite@0.5.17` into its documented disposable prefix to reproduce.
API usage follows https://pglite.dev/docs/. No PostgreSQL service was installed.

## Artifacts and retained failures

- authored_final.sqlite/public_snapshot_final.json: eight explicitly AUTHORED versions,
  16 deterministic stage outputs, no LLM annotation or LLM verification. Raw control
  outputs live in the isolated database. Raw source fixtures are reproducible from
  operations/demo.py; the private raw-source vault is not implemented.
- authored.sqlite/public_snapshot.json: initial draft schema evidence, retained as-is.
  They predate entity/lifecycle/verification projection fields; do not open them as the
  final contract. No migration or replacement of those initial artifacts was performed.
- focused_ui_initial.txt retains one test-harness QueryParams comparison failure;
  corrected to compare actual parameter values. Earlier focused results are historical.
- sql_check_initial.txt retains the metadata package-export lookup failure after SQL
  checks ran; fixed only the harness version lookup, final10checks pass.
- export_smoke.txt/stderr.txt retain an initial incorrect harness working-directory
  invocation; final script/import/AppTest run passes in export_smoke_final*.
- public_runtime/ and public-runtime.tar.gz: allowlisted16file runtime plus manifest,
  no observations/data/credentials/queue/raw/reference answers. Hash in verification.json.
  Export smoke uses a fresh Python process/current macOS dependencies, imports the
  exported package and confirms store/worker/publisher/research_store are absent.
  Empty app boot and explicitly supplied external authored fixture/detail history pass.
  No clean Linux install or Community Cloud deployment is claimed.
- overview.jpg and change_details_full.jpg: observed local preview screenshots at the
  app browser's narrow width. change_details.jpg captured before banner repaint;
  final full screenshot shows the authored notice. UI screenshot proof is not a
  desktop/mobile compatibility matrix. Temporary18512server was stopped.
- slurm_plan_NOT_APPROVED.json: seven-day/21window illustrative plan only, placeholders,
  not a submitted or approved campaign; at most840proposed operational calls.
- premerge.json: local/remote heads and unrelated database hash before conflict merge.
  Both document histories and remote18slideoutline retained; unrelated DB unchanged.
- registry_snapshot.json: exact189450082byte registry, unchanged SHAe1a6178d; immutable
  existing archive retained, no research state advance.

Hosted private queue/object vault, collector campaigns, actual Nova qualification/
admission, study prerequisites, target-host permission/recovery checks and reviewed
public activation remain unfinished. Original14qualification/0study and16/88/104
ceilings are unchanged. This increment does not establish semantic accuracy.
