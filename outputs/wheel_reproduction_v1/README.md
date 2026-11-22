# W7 regular wheel and fresh macOS reproduction — November 22, 2026

Source: local committed a1139d4fbf423e2b53387de7ef1d63d1d03b6a20.
Canonical project state/worklog remain the authoritative status; this folder is
bounded verification evidence, not another tracker or full project handoff.

## Verified artifact and checks

- saferev-0.2.0-py3-none-any.whl:368939bytes, SHA256
  596ac8fdb73a538673f8165a8fd06f89fe10b389c64164475c46c8c9e2bb5927.
- code-only-a1139d4fbf42.tar.gz: SHA256
  9cd62b6430767ff08d2be64d041101ab6447d4918357261a077c4fa89fbb0bee.
  src/app.py/pyproject.toml/README only; no Git, env, capture, registry, reference
  answer or canonical project records. Runtime/source reproduction only.
- 134source/resource files, including21JSON/XSDresources, match the clean export
  inside the wheel. Regular noneditable installation has no editable .pth; every
  saferev import and distribution metadata resolve to installed wheel paths.
- verification.json: offline build/install with existing dependency environment
  reused for first smoke;16authored family/profile combinations/four saved WZDx
  scorecards match. Build/installation logs and exact driver retained.
- fresh_verification.json: separate fresh venv with no system site packages;
  regular wheel plus six existing-version direct dependencies resolved from public
  PyPI.16authored profiles/four saved results match, app boot/scorecard UI pass,
  pip check reports no broken requirements. Unit52.53444041701732seconds includes
  installation/checks; this is not measured app startup/model latency.
- fresh_install_report.json/full fresh_freeze.stdout.txt retain exact resolved
  dependency metadata. requirements-lock.txt derives the runtime pins from that
  actual installation, excluding installer pip and the machine-local wheel URL.
  Install the explicit supplied wheel together with that lock; do not fetch an
  unrelated project of the same name from PyPI.

Host: macOS26.7.3arm64/Python3.14.3. Full pytest in fresh dependencies NOT_RUN;
target Linux/ISU/Nova and real model/workflow/study NOT_RUN. Existing project env
unchanged; setuptools84.2.1build dependency installed only in disposable build env.
Retained876263byte build wheel enables that build step without re-downloading.
The wheel hash pins the tested artifact; a bit-identical rebuild was not tested.

## Retained failure and diagnostic resolution

fresh_attempt_1 retains exact initial harness and outputs. Dependency installation
and authored checks passed, but app AppTest timed out at20seconds. This was not
erased or counted as a pass. One diagnostic rerun added a15second thread-stack
sample and a60second bounded cold-start check. The sample shows pandas native-module
loading while rendering an authored protocol table; app and scorecard then passed
without changing production code. This supports a cold-import explanation but does
not prove the first timeout's unique cause or establish a latency SLO. Diagnostic
stack and Streamlit bare-mode warning remain in fresh_app_smoke.stderr.txt.

Network was used only for approved public build/runtime dependency installation.
Authored smoke forbids network/database seams; app smoke forbids source/model clients
and creates no research database. No source admission, inference, registry write,
account change, service or automation change. Temporary environments were cleaned up.

No application source change after the preceding1292pass/1skip/21subtests, strict
Mypy113files and changed-file Ruff checks; those are separate existing-env evidence.
Whole-repository298pre-existing lint findings remain open. No unchanged suite rerun
for these artifact/docs-only checks. Follow docs/maintenance/LOCAL_INSPECTION_REPRODUCTION.md
for clean-install commands and the canonical state for remaining real-model gates.

GitHub authentication still blocks remote sync; retain this checkpoint locally.
