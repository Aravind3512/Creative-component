# Local runtime release — November 23, 2026

This package includes the current local authored workflow, public interface and
private source-batch/context, vault/intake/shared execution/handoff preparation. It is not a live service or full research transfer.
No datasets, raw captures, registry, saved reference answers, credentials, Git state
or models are included. The complete private repository retains project/evidence
records separately. Original README links may refer to that full repository.

Files: runtime-source.tar.gz, saferev-0.2.0-py3-none-any.whl, source_manifest.json,
runtime-pins.txt and retained build/install/smoke logs. Verification.json has exact
hashes, sizes and platform limits. The archive includes 170 runtime/guide files;
all 158 package modules/resources match wheel bytes. The wheel is 427,044 bytes,
SHA256 0f7e37d4a3ec1c6597fd05527eee1fb5c50802ba4721701d180ae8ae96d0b985.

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
public empty/preview/entity-history AppTest pass with actual HTTP transport construction
forbidden (mock-backed clients are required for the controller demo). Build/install and corrected smoke results are recorded separately; no combined elapsed time is claimed.
Current macOS dependencies were reused; no fresh dependency or Linux claim is made.

The source manifest includes verified finite controller changes based on 6dad12d, saved alongside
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

## Collector walkthrough

From the extracted source directory using the installed corrected wheel:

```sh
.venv/bin/python -m saferev.operations collection-demo --output /private/tmp/saferev-collection-new
SAFEREV_PUBLIC_MODE=preview \
SAFEREV_PUBLIC_SNAPSHOT=/private/tmp/saferev-collection-new/public.json \
  .venv/bin/streamlit run public_app.py --browser.gatherUsageStats false
```

This creates eight authored carrier/provenance bundles, local control stages/catalog
and public JSON. It fetches no source and calls no LLM. Installed smoke verifies all
eight saved bundles against external hashes and the collection preview/history UI.
Private batch transfer uses its independently rebuilt snapshot across I/O, preventing
caller mutation from changing validated input. local_release_v3 is retained as the
superseded build before that review fix. The minimal public-only export remains
separate; never host the full private project or this operator package as public assets.

## Finite controller demo

```sh
.venv/bin/python -m saferev.operations campaign-demo --output /private/tmp/saferev-campaign-new
```

Seven mock root requests across full/fast windows produce three unique pending
versions and two missing NWS body contexts. No LLM runs. Preview its public.json using
the same read-only app instructions above. The package smoke includes this PENDING
public view, installed origins and the earlier authored bundle/history checks.

`propose-campaign --help` prepares review files only; it does not approve or schedule.
The source archive includes scripts/run_collection_campaign.py as a thin explicit
operator entry. Actual execution requires selected persistent CPU capture storage and
project-bound PostgreSQL plus exact reviewed external pins/live opt-in; see the included
deploy guide. No trigger/service is installed, and no Nova work is performed. Ephemeral
hosted raw export, NWS child-body capture and target activation remain unfinished.

Initial smoke failure was the harness rejecting mock-backed HTTPX client construction;
its original script/logs are retained. Corrected smoke forbids actual HTTPTransport
construction and permits the explicitly mocked guard client. The unchanged wheel
passes installed_smoke_retry; verification.json records both attempts. No source/model
or cloud call occurred. Older release artifacts retain their original bytes.
