# Source monitoring operator guide

The scheduled collector is defined on main in .github/workflows/saferev-monitor.yml.
It runs at UTC minutes 7 and 37 and pins collector revision 45bcd986fb8b59bc247e6e4ba182fbaf103de560.
It publishes a bounded source-only projection to saferev-observations:monitor.json after tests succeed.
Streamlit uses branch codex/recovery-dec07-review and entrypoint streamlit_app.py.

## Activation and verification
1. Open Actions > SafeRev source monitoring > Run workflow, choose main.
2. Inspect both collect and publish jobs and per-family results.
3. Confirm monitor.json has a non-null generated_at, four health entries and actual records if usable source data was supplied.
4. Open Source monitoring on Streamlit; inspect active/in-window, previous observations, historical archive and changed identities.
5. Confirm repeated runs retain changed versions without inventing changes for identical content.

Schedules are best effort. A heartbeat older than 90 minutes is stale. Up to 1,000 current-feed records and 100 delayed IPAWS archive records are inspected per collection; upstream pagination and safety ceilings can limit coverage. The display retains up to 14 days, eight versions per identity and 1,500 per family; Git history may retain earlier snapshots. FEMA is a delayed archive. Absence is not proof of resolution. No GPU or LLM is needed. Research publication remains separate.

Do not publish raw evidence, private datasets, credentials or model ledgers. If the repository becomes private, raw GitHub access and Actions billing assumptions need to be revisited.

The frontend candidate adds historical O1 model-response inspection independently of
qualified publication. Saved responses on authored cases are not current-feed model
results. See the canonical STATE/worklog for tested branch and hosting status.
