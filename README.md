# SafeRev research project

Project: Can Language Models Understand What an Update Actually Changes?

Start with [current state](docs/project/STATE.md), [requirements](docs/PROJECT_REQUIREMENTS.md),
[worklog and step-by-step history](docs/PROJECT_WORKLOG.md),
[architecture](docs/project/ARCHITECTURE.md) and [decisions](docs/project/DECISIONS.md).
Step 1 is complete. This migration does not authorize Steps 2–4, new inference,
continuous monitoring, real-data claim execution or final runtime selection.

## Cloud installation and checks

Python 3.11+ can run the application. Historical pilot preflight requires exactly
Python 3.14.3 and the package versions recorded in its frozen protocol. Use 3.14.3
for reproduction; do not rewrite the freeze to conceal an environment mismatch.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-cloud.txt
.venv/bin/python -m pip install --no-deps -e .
.venv/bin/python scripts/restore_research_data.py
PYTHONDONTWRITEBYTECODE=1 .venv/bin/pytest -q -p no:cacheprovider
.venv/bin/ruff check --no-cache .
.venv/bin/mypy --cache-dir=/dev/null src scripts/restore_research_data.py
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m saferev.pilot_protocol
.venv/bin/streamlit run app.py
```

The captured source bundle is a lossless snapshot, not newly collected data.
Restoration verifies the archive, member paths, individual sizes and hashes, and
refuses conflicting existing captures. Running it again preserves identical files.
`data/raw/` stays ignored so new runtime captures are not automatically committed.
Research tests require restoration first; neither tests nor inspection need a model
service or live feed access. Some audit CLIs overwrite saved reports: inspect command
side effects and use in-memory builders when validating historical evidence.

## Portable evidence and privacy

[Migration manifest](docs/MIGRATION_MANIFEST.json) records original and cloud hashes.
Personal-path originals remain local; sanitized documents/bootstrap/report copies
are derivatives, not byte-identical frozen originals. Their original historical
PASS statements describe local artifacts. Requirements Word links target this private
repository. The original submitted report was not modified.

Scientific annotations and raw model responses are research evidence and are
included; personal agent configuration, credentials, local environment files and
chat connection settings are not. Agent labels remain silver, not human gold or
independent accuracy. Matching quotations establish source presence only.

## Optional private history database

The reviewed portable database backup is supplied outside Git. It contains 16 saved
analyses and one demo run, not a benchmark reference or project instructions.
Upload it privately to the cloud workspace when file access is available. After
restoring source captures, copy the backup to `data/saferev.db` only in a workspace
without an existing history database. Otherwise back up the current database and
choose an explicit merge/restore procedure; never silently overwrite it. Keep all
`.db` files excluded from Git. The original local database remains unchanged.

## Services and environment completion

Source inspection works without Ollama. Analysis requires Ollama reachable at
http://localhost:11434 from the application environment; the existing default model
is qwen3:4b. Cloud localhost is not the laptop. This transfer installs no model service,
selects no new provider and deploys no application.

The four configured feed hosts are api.weather.gov, www.fema.gov, cdn.mbta.com and
iowa-atms.cloud-q-free.com. Enable only the required destinations if live requests
are authorized; source refresh is manual and IPAWS is a delayed archive.

In the cloud setup chat, ask it to refresh this repository, read the documents above,
run the restoration/install/check commands, and report actual outcomes. Review the
setup report and publish/republish only after validation. Existing cloud chats may
retain their own older filesystem; verify the checked-out commit. Local tests are
not evidence that this cloud environment has been refreshed or validated.
