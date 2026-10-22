# Isolated ISU bundle: local release evidence

Deliverable: **saferev-isu-1b9473e7630fc2c8.zip**,27308bytes, SHA256
`1b9473e7630fc2c888f706fa4cb51fe6ea5fead00b6fdff70ed61f77d5542952`.
This is the current code-only archive; older7809d1ff/8a09a1c7 archives are superseded
and retained as development/failure history. Do not deploy those older copies.
RELEASE.json is an artifact receipt, not another project tracker. Canonical execution
status remains docs/project/STATE.md and docs/PROJECT_WORKLOG.md.

Source/plan/runbook/prompt are maintained in src/saferev/model_runtime/isu_bundle/,
docs/project/ISU_ISOLATED_INFERENCE_PLAN_2026-10-22.md and
 docs/maintenance/ISU_ISOLATED_INFERENCE_{README,PROMPT}.md. Export with
`.venv/bin/python scripts/build_isu_bundle.py`; ZIP metadata is stable and code/docs
have per-file hashes. No runtime/models/keys/captures/registry/data are included.

## Actual local checks, October22

- focused_release.txt:50passed/1Linux-only skipped/21subtests,10.56seconds. Includes
  exact runbook extraction, wrong/missing SHA, duplicate member and destination
  preservation; bundle safety/lifecycle/metadata plus corrected historical Q2 test.
- pytest_release.txt:1225passed/1skipped/21subtests,46.35seconds, full no-cache suite.
- ruff_release.txt: pass; mypy_release.txt: strict pass109source files, no cache.
- release_export/: actual final ZIP extraction from the exact runbook Python code,
  file hashes, Python3.9 grammar, exported init/selftest and expected Darwin doctor
  refusal. Standalone29tests:28pass/1Linux-only skip; no site-packages dependency.
  Driver retained as export_verification_driver.txt; run from repository root.
- Final maintained diff and checkpoint receipts recorded separately at save.

These are macOS/Python3.14.3 results. Actual AlmaLinux/Python3.9/bwrap namespace,
Ollama archive extraction and temporary server/tunnel have NOT run. Linux resource
limit test was skipped; target selftest/doctor are required. Zero actual runtime/model
downloads, ISU connections or inference calls in this implementation. Mock transports
and fake children establish software checks only, not speed or semantic accuracy.
No UI code changed; existing Streamlit smoke tests ran within the full suite.

## Retained failures and fixes

Initial sandboxed focused run could not bind a local socket (EPERM); the same offline
checks passed after normal approval for loopback/fake processes. Early strict-Mypy
issues and lint diagnostics are retained in initial logs. A redirect-bound self-test
initially expected the wrong error wording; fixed expectation, final check passed.
The old ZIP export selftest consequently failed and was rebuilt after that fix.

pytest_full_final.txt retains1failed/1219passed/1skip: old Q2 metadata test assumed
13cumulative attempts, but later C2 correctly raised it to14. The test now independently
queries phase counts from the copied SQLite ledger read-only, retains minimum Q2
ancestry and no-dispatch/byte-preservation assertions, and passes. No historical
ledger/counter/result or product guard was changed. Corrected full rerun was initially
not executed because automatic approval review could not complete due to a usage
limit; this was an approval-service failure, not network loss or an unsafe verdict.
It was subsequently approved and completed as pytest_release.txt above.

Review fixes include /proc mount recognition, forward tar-link resolution/cycle
rejection, negative archive sizes, process-exit cleanup races, clean environment/private
home and /run, nested deadline preservation, and explicit process-observation limits.
Final approved runbook fix removes interactive input from a heredoc: expected ZIP SHA
is an explicit argument, validated before any destination write. Exact command tested.

## Next target action and limits

User uses their existing interactive SSH to transfer/verify ZIP, then init → selftest
→ actual doctor. Stop on failure, return result/error only, never volume/identity.
Only after pass: explicit pinned runtime install → empty foreground server900seconds
at ISU127.0.0.1:11435 → GET metadata → MacSSH11436 tunnel → owned shutdown evidence.
No sudo/permanent service/public endpoint. Shared localhost/kernel/network and
per-process address-space bounds are disclosed; no guaranteed server safety or speed.
Further model staging requires permitted resources and exact manifest/finite protocol.
14qualification/0study,caps16/88/104 unchanged; C2 accounting and future88versus90
study-budget mismatch remain. Setup is not model/study/full-project completion.

Existing automation prompt synchronized and exact-match verified in
 automation_verification.json. Existing PAUSED status, five-hour cadence, thread and
notification policy preserved; this increment did not silently restart it.
