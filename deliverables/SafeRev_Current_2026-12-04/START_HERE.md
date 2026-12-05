# Current project delivery

**Can Language Models Understand What an Update Actually Changes?**  
Team SC_CC_1 — Aravind Adari and Sai Ujwal  
Compiled December 4, 2026 (America/Chicago). Internal package: `saferev`.

This folder brings together the current application, necessary source data, research
evidence, requirements and final documents. It is a private research handoff. The
project remains **in progress**; the latest verified implementation milestone is
November 23. The public service is not deployed and actual capture inference is
disabled. Local authored demonstrations do not establish model accuracy.

## Folder map

```text
SafeRev_Current_2026-12-04/
  START_HERE.md
  PACKAGING_PROMPT.md
  project/
    app.py, public_app.py, pyproject.toml, README.md, AGENTS.md
    src/saferev/       current package, schemas and authored examples
    tests/            complete maintained regression suite
    scripts/          current operator/development entry points
    deploy/           current guides and prepared SQL migrations
    docs/             canonical requirements, PRDs, architecture, decisions and worklog
    data/             captures, context, fixtures, saved history and current registry archive
    outputs/          current index, supporting artifacts and retained failure evidence
  documents/
    kickoff/          original client kickoff
    biweekly/         submitted Week 6 and Week 8; unsubmitted Week 15 draft; blank template
    design/           current Version 3 design PDF and editable text
    presentation/     final Demo 1 PDF and Demo 2 PPTX/PDF/speaker notes
    progress/         final dated progress report
    research/         distinct research background/blueprint
  install/            latest verified wheel, dependency pins and historical receipt
  manifest/           exact inventory, exclusions, provenance and fresh verification
```

## Documents to read first

| Document | Role/status |
| --- | --- |
| [Public release PRD](project/docs/project/PUBLIC_RELEASE_PRD_2026-11-22.md) | Latest additive release contract; activation unfinished |
| [Week-one PRD](project/docs/project/WEEK_ONE_PRD_2026-10-18.md) | Accepted local release/study requirements; historical outcome partial |
| [Requirements](project/docs/PROJECT_REQUIREMENTS.md) | Original research requirements; read with later decisions and PRDs |
| [Current project state](project/docs/project/STATE.md) | Recovery summary; newest dated entries govern over older snapshots |
| [Worklog](project/docs/PROJECT_WORKLOG.md) | Single live historical tracker; does not restart research budgets |
| [Architecture](project/docs/project/ARCHITECTURE.md) | Entry points, contracts and verification commands |
| [Deployment/activation guide](project/deploy/README.md) | Implemented preparation versus unverified actual-host work |
| [Current design PDF](documents/design/Design_SC_CC_1_v2.pdf) | Content is Version 3; delivered `_v2` filename intentionally preserved |
| [Editable current design](documents/design/Requirements_Design_Draft_V3.md) | Current standalone design content |
| [Week 6 report](documents/biweekly/Biweekly_Project_Progress_Week6.pdf) | Submitted original, unchanged |
| [Week 8 report](documents/biweekly/SC_CC_1_biweekly_update_8.pdf) | Submitted original, unchanged |
| [Week 15 draft](documents/biweekly/Week_15_Progress_Update_DRAFT.md) | Draft from this chat; team attribution/date/review still pending |
| [Biweekly template](documents/biweekly/Biweekly_Project_Progress_Update_Template.docx) | Blank editable submission template |
| [Demo 1 presentation](documents/presentation/SC_CC_1_demo1_slides.pdf) | Distinct final historical presentation |
| [Demo 2 presentation](documents/presentation/SC_CC_1_demo2_slides.pptx) / [PDF](documents/presentation/SC_CC_1_demo2_slides.pdf) | Final delivered deck; dated research snapshot |
| [Demo 2 speaker notes](documents/presentation/SC_CC_1_demo2_speaker_notes.md) | Companion notes and explanations |
| [Dated progress report](documents/progress/SafeRev_Demo1_to_Current_Progress_2026-10-24.pdf) | Final October 24 snapshot, not today's completion status |
| [Client kickoff](documents/kickoff/LLMUPEQT3.pdf) | Original assignment context |

No Week 10/12/13 reports were found in the inspected local project/Biweekly collection.
They have not been invented. Older source documents may refer to an earlier title,
GitLab, paths on the original machine or now-excluded historical artifacts. The
current records and explicit exclusion manifest explain this curated handoff; old
documents have not been rewritten to make historical statements look current.

## Set up and run

Run from the `project/` directory. Python 3.11+ is declared; the recorded developer
environment was macOS/Python 3.14.3. No virtual environment, model or credential is
bundled. A new setup needs access to the declared dependencies.

```sh
cd project
python3 -m venv .venv
.venv/bin/python -m pip install -e '.[dev]'
.venv/bin/streamlit run public_app.py --browser.gatherUsageStats false
```

The public app starts empty by default and performs no source/model dispatch. For
the internal research interface use `.venv/bin/streamlit run app.py`. Fetch/worker
controls are actual operator actions: packaging is not renewed authority to use
expired approvals or invoke stopped experiments.

The current wheel is also available under `../install/`. Its exact source-byte match
and installed smoke checks were recorded November 23; see its receipt. Its dependency
pin file describes that environment, not a cross-platform lockfile. The optional
PostgreSQL driver/actual managed services and clean Linux installation remain
unverified unless the fresh verification report explicitly states otherwise.

## Data and reproducibility

Original data paths are retained under `project/data/` so existing imports, source
references and frozen inputs keep their identities. The current saved analysis
database is included as a byte-verified snapshot, along with raw source captures,
context and the latest complete metadata index at:

`project/outputs/membership_runs/seq3-intake-v7-sealed-v2/metadata_index.jsonl`.

The complete registry is stored once, losslessly compressed, using its original
`REGISTRY_SNAPSHOT.json` and content-addressed archive/sidecar. Before registry work:

```sh
cd project   # omit this line if already in project/
.venv/bin/python -m saferev.registry_snapshot \
  --restore data/collection_registry_v1/REGISTRY_SNAPSHOT.json
```

Restore recreates the original `events.jsonl` path and refuses conflicting bytes.
Do not create a new empty registry. The package includes reserved/sealed research
objects as opaque retained evidence. Copying them grants no permission to inspect
their semantics, deliver them to a model or use them for evaluation. Any absolute
paths inside historical approvals remain historical, not valid portable authority.

Five-method implementations and authored controls are present. The full real-data
benchmark, separate model reference judgments, qualified model workflow, and study
remain unfinished. Failed Q2/C2 attempts and their original restrictions are retained.

## What was deliberately left out

Environments/Git internals, caches, transient locks, secret files, obsolete installers,
superseded design/deck candidates, intermediate page renders, repeated source-workspace
copies, old derived indexes and earlier registry snapshots are omitted. The current
complete registry and latest index replace redundant snapshots in this copy only.
All originals remain in the working research repository/adjacent source collection.

The completed static-context `partial.body` is also omitted: its SHA256 equals the
retained final raw context object. This removes a redundant 24.6 MB copy while
preserving the original bytes in their final source-bound location.

This is not the full forensic research archive and cannot replay every historical
large derived report. Retained documentation can reference excluded history; look up
its original path and reason in [exclusions](manifest/exclusions.json). Current source
modules are retained even where they support historical reproduction: deleting them
on age alone would break current dependencies and frozen contracts.

## Verify this delivery

[Fresh verification](manifest/verification.json) records the actual packaging checks,
test environment and limits. [File inventory](manifest/files.json) maps each copied
file to its source, size and SHA256. [Provenance](manifest/provenance.json) records the
source revision and pre-existing dirty state. Top-level generated verification files
are covered by `manifest/checksums.sha256` except that checksum file itself.

To recheck file copies, package resources and the start-page links from this folder:

```sh
python3 manifest/verify_delivery.py .
```

Fresh isolated regression confirmation: **1,484 passed, 41 skipped and 21 subtests
passed**. Forty skips are optional PostgreSQL-WASM tests whose local dependency was
not available; the other skip is platform-specific. A sandbox-blocked temporary
localhost test passed after permission, and the complete confirmation run then passed.
The source environment's historical 1,524-test result remains separate evidence.

No capture, inference, cloud migration, service installation, schedule activation or
deployment is performed by this handoff. A future public host must receive only the
separately reviewed runtime export, never this private research delivery.
