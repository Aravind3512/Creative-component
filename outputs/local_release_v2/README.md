# Local runtime release — November 23, 2026

This package includes the current local authored workflow, public interface and
private vault/intake/shared execution/handoff preparation. It is not a live service or full research transfer.
No datasets, raw captures, registry, saved reference answers, credentials, Git state
or models are included. The complete private repository retains project/evidence
records separately. Original README links may refer to that full repository.

Files: runtime-source.tar.gz, saferev-0.2.0-py3-none-any.whl, source_manifest.json,
runtime-pins.txt and retained build/install/smoke logs. Verification.json has exact
hashes, sizes and platform limits. The archive includes 162 runtime/guide files;
all 152 package modules/resources match wheel bytes. The wheel is 404,700 bytes,
SHA256 b024e7ab900229944c3cafbf0adbacef26cb697951adde21622bd57a7ca34237.

## Install and preview

Extract the source archive into a new directory. From that directory, create a new
Python environment, install the pinned dependencies, then install the supplied wheel
using its actual absolute path. Python 3.11+ is declared; the check here used Python
3.14.3 on macOS with existing dependencies. Clean Linux/dependency installation has
not been verified for this release.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r runtime-pins.txt
.venv/bin/python -m pip install /ABSOLUTE/PATH/saferev-0.2.0-py3-none-any.whl
.venv/bin/python -m saferev.operations authored-demo \
  --database /private/tmp/saferev-release-preview-new.sqlite \
  --output /private/tmp/saferev-release-preview-new.json
SAFEREV_PUBLIC_MODE=preview \
SAFEREV_PUBLIC_SNAPSHOT=/private/tmp/saferev-release-preview-new.json \
  .venv/bin/streamlit run public_app.py --browser.gatherUsageStats false
```

Choose new database/output paths: retained artifacts are never silently replaced.
The preview contains eight AUTHORED versions, two per source family, and deterministic
controls. It does not collect feeds, call an LLM or connect to Nova/Supabase. The
public app defaults to empty live mode without configured published data.

## What was verified

Built offline with retained setuptools 84.2.1 in a disposable target; existing .venv
unchanged. Regular noneditable offline target install succeeds. Every imported
saferev module originates in the installed package. Eight authored versions and
public empty/preview/entity-history AppTest pass with real HTTP client construction
forbidden. Build/install/smoke took 5.02 seconds as one unit, not model/app latency.
Current macOS dependencies were reused; no fresh dependency or Linux claim is made.

The source manifest includes verified handoff changes based on 696131a, saved alongside
this artifact in the same checkpoint. Harnesses are retained as .py.txt; run the builder
from the full repository using .venv/bin/python after reviewing its temporary paths.
The optional PostgreSQL driver is declared in wheel metadata but is not installed
in this smoke environment; private modules import safely without it. Real database
connection requires operator configuration and verified TLS. Older release artifacts
remain unchanged. No model, source, cloud or registry activity.

## Remaining work

The shared execution/catalog/stage ledger and exact-source handoff are locally
verified. Guarded collector/source-context orchestration and actual cloud activation
remain unfinished. Actual model qualification, finite operating
approval, target-host checks and reviewed public activation remain open. See the
included deploy/README.md and deploy/NOVA_READINESS.md. Public-only hosting should
use the separately reviewed minimal export, not the full research repository.
