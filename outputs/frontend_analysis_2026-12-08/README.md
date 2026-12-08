# Frontend analysis visibility — December 8, 2026

Base: GitHub main514ba44e2b6d9be919af0d4511359b45cb871d69. Candidate branch:
codex/frontend-analysis-dec08. Source entrypoints: streamlit_app.py and public_app.py.

Historical LLM results now open by default. The two O1 cases/four actual qwen3:4b
responses used authored inputs on October20,2026. One replacement was rejected
by host validation despite SUPPORTED verification; the other was assessment-only.
No operation was applied and semantic accuracy was not measured. The package includes
only a reviewed summary with exact immutable-source/result/envelope provenance;
it reads no research DB or private source archive at runtime. Existing demo,
comparison, scorecards, seven pages and qualification/publication checks remain.

## Actual verification
- pytest.txt: full1681pass/1platformskip/21subtests71.12s with existing disposable
  PostgreSQL-WASM. It precedes the last presentation-only expander adjustment.
- focused_final.txt: final83pass7.50s including both entrypoints, missing publication,
  no HTTP construction, historical provenance, original views, sources and exports.
- Changed-file Ruff passes; new experiment_results module strict Mypy passes.
- main_review.json and retained diagnostics compare unchanged main to the candidate:
  Ruff211→143; strict Mypy139→139, exact normalized diagnostics unchanged. Remaining
  errors are pre-existing monitoring/ablation typing/lint debt, not waived checks.
- package_check.json and installed_smoke.txt: wheel installed into a new temporary
  target, exact module origin, packaged JSON and historical-view AppTest pass with
  existing macOS dependencies. Clean Linux installation is not claimed.
- wheel_build.txt retains failed no-build-isolation attempt (shared environment lacks
  setuptools); wheel_build_isolated.txt records successful temporary build isolation.
- llm_results_preview.jpg: browser-inspected desktop results page. Narrow layout
  inspected separately. This is local preview, not hosted deployment verification.

Initial new-test fixture failure (missing generated_at) was corrected;47other tests
passed in that first focused run. Initial comparison-script failure was a macOS
/var alias; resolving paths corrected the diagnostic harness. Neither alters a
research outcome. No model calls, collection, private migration, runtime selection,
source admission, reserved access or qualification was performed.

New saferev-ui workflow runs offline regression on Python3.11. GitHub result and
checkpoint receipt are recorded in the canonical state/worklog when verified.
No new collection schedule or service is installed. Main and deployed recovery
branch adoption remain outside this checkpoint. Next: review draft PR; address
existing main typing/lint and ablation retention/bounded transport separately.
