# Retained C2 HTTP rejection inspection — November 22, 2026

This increment advances PRD W4/W5/W7 failure inspection; it does not complete actual
real LLM annotation, separate LLM verification, the study or the final release.
Canonical execution status remains docs/project/STATE.md and docs/PROJECT_WORKLOG.md.

Implemented bounded read-only inspector/CLI in model_runtime/cloud_rejection.py,
Pipeline panel/export in ui/qualification_history.py and tests/test_cloud_rejection.py.
Five frozen artifact pins bind manifest, request, raw25-byte HTTP401response, full
attempt snapshot and terminal result to the single failed annotation reservation.
No model dispatch, source admission, state update or ledger construction. Receipt
records HTTP rejection only; generation/backend completion remain unestablished,
original completion flag stays0, C2 FAILED_STOPPED and cannot retry. A future approved
protocol must explicitly account for outstanding backend uncertainty. This work
does not authenticate the relay, qualify ISU/Nova or authorize new inference.

## Checks and evidence

- focused.txt:61passed/6.80seconds, including new full-app C2 panel and existing
  Q2/cloud/Pipeline tests. focused_initial.txt retains the earlier56-test pass.
- pytest.txt: initial1291passed/1failed/1skipped/21subtests41.89seconds; existing ISU
  busy-port test lacked loopback bind permission. No code/expectation changed.
- pytest_loopback.txt: approved unchanged rerun1292passed/1Linux-only skipped/
  21subtests40.44seconds. Actual Linux setup remains unverified.
- mypy.txt: strict pass113source files; ruff_changed.txt: changed-file pass.
- ruff.txt/ruff_findings.json: whole-repository Ruff FAILS298findings.
  ruff_baseline.json proves all finding paths match HEAD bytes and unchanged config:
  five older presentation/report scripts. No cleanup, exception or artifact rewrite.
- actual_receipt.json and cli_receipt.json: sanitized equivalent actual metadata.
  actual_preservation.json:0.0022851249668747187second read-only inspection,
  identical live ledger bytes and all five input artifacts; frozen budget/cloud/Q2
  dispatcher bytes match recovered HEAD. HTTP client/ledger construction forbidden.
- verify_actual.py.txt and actual_verification.txt: retained offline proof driver/
  output; existing files are refused on repeat. Inspection is not terminal C2 resume
  or a repeated experiment, and reads no captured source/annotation reference data.
- registry_snapshot.json: exact unchanged189450082byte registry/e1a6178d and existing
  archive. No registry write occurred apart from unchanged snapshot maintenance.

14qualification/0study, ceilings16/88/104 remain. No frozen bytes, account, automation,
source collection, model download, installation or inference changed. The overdue
week-one outcome was recorded PARTIAL without resetting its deadline/budgets.

## Persistence

GitHub fetch reached approved origin but failed authentication; remote head is not
freshly verified. Preserve a coherent owned local checkpoint; no push is claimed.
Unrelated modified data/saferev.db, raw captures and October24 readiness artifacts
remain outside this increment. Do not change credentials or retry unchanged auth.

Next: actual chosen-server setup/resource/model/endpoint evidence, then a concrete
separately approved finite qualification decision; never restart stopped C2/Q2.
