# SafeRev: single repository consolidation

Canonical repository: Creative-component (private). Baseline: 87e807cc69fac1b6dd42d92981a61fc2a1842ed9. Public UI incorporated from SafeRev-Public e769a4cfe1ac41d227c55aec3b6bfe1764dd9191. Do not make the research repository public; the old public repository remains a rollback reference only until the new site is verified. Do not deploy app.py (developer workspace). Deploy streamlit_app.py, which never imports the private operator UI, runs LLMs, or changes research state. The original public_app.py remains a legacy export/test entrypoint during migration.

## Implementation specification
- Retain the four existing endpoints and reuse original CAP and GTFS parsers and WZDx normalization. Add fixed URL and bounded response checks, exclude nonpublic or non-Actual CAP, reject arbitrary child URLs. Keep agency coverage clear; no additional feeds.
- Source browser uses state selector, four checkboxes, explicit retrieval, per-source status/count/time, original evidence and bounded sample. No raw archives retained by public browsing; separate from approved research capture.
- Retain published research pages and qualification safeguards. Source records can be browsed when LLM is unavailable. Never overwrite public snapshots from visitor queries.
- Hosted/file projection selection explicit; refresh clears publication cache. Source retrieval cache is bounded and five minutes, not a continuous collector.
- Keep operator tools, LLM provider selection, source history, research datasets and credentials private. Do not copy real private data to a public repository. No new live model calls, Supabase mutations or Nova jobs.
- Run mocked source tests and Streamlit AppTest, existing publication tests and full regression. Test real endpoints on allowed host independently; report any errors rather than fabricate data.

## Run
python -m pip install -e '.[dev]'
python -m pytest tests/test_unified_sources.py tests/test_unified_ui.py tests/test_public_platform.py -q
streamlit run streamlit_app.py

For Community Cloud grant repository access, create an app from the reviewed branch with main file streamlit_app.py, and verify public visibility. Keep existing app until all four integrations are checked; old URL can be moved only after replacement works. No qualification is implied by successful source retrieval. Existing research evidence remains unchanged. Use separate environment settings for the published snapshot or read-only hosted backend. Source browser works without either.

## Remaining scope
This is a review candidate, not an approved deployment. No continuous collection, new source pair publication, model qualification or final benchmark is claimed. Tests in this commit are not proof of upstream availability.
