# SafeRev · Alert workspace

Project title: **Can Language Models Understand What an Update Actually Changes?**

See the [folder map and final deliverables](docs/FOLDER_MAP.md) for the cleaned project structure.
For a new conversation, start with the [current state and handoff](docs/project/STATE.md),
then the [architecture](docs/project/ARCHITECTURE.md) and
[decision record](docs/project/DECISIONS.md). The worklog remains the single live tracker;
older milestone notes below do not supersede its current authorization or evidence.
Step 1 is complete. Step 2.1–2.4 have their recorded gate evidence; SEQ3 is working on
Step 2.5 collection and coverage. The [actual NWS import and audit](outputs/nws_cohort_execution_v1/README.md)
are complete, but required source context, coverage quotas and later reference gates remain open.
[Scheduled Step 2 work](docs/STEP2_WORK_PROMPT.md)
continues every five hours; live collection needs a bounded, verified live card.
Maintenance guidance and the movement/removal manifest are grouped in the folder map.

Requirements and step-by-step planning documents are included in this repository:

- [Project requirements and completion roadmap](docs/PROJECT_REQUIREMENTS.md) · [Word export](docs/PROJECT_REQUIREMENTS.docx)
- [Step-by-step progress tracker, acceptance gates and worklog](docs/PROJECT_WORKLOG.md#step-2-live-tracker)
- [Active Step 2 work instructions](docs/STEP2_WORK_PROMPT.md)

The requirements/export preserve the frozen specification. Current authorization,
progress, blockers and next actions are maintained in the state and worklog.

A local research application for exploring public-safety messages and generating
evidence-backed LLM findings. The former four-zone revision scenario has been removed
from the UI. Select a real alert, inspect its source, then request a structured analysis.

For the current project status, reasons behind each milestone, verification, limits,
and next immediate step, see the [project worklog](docs/PROJECT_WORKLOG.md). Future
project tasks append to that worklog. The [Step 1 work prompt](docs/PROJECT_WORK_PROMPT.md)
is preserved historical guidance for the completed, deleted automation.

## Run locally

The frozen [v1 capture worker](outputs/capture_worker_v1/README.md) is retained for
historical reproduction. New live collection must use the pinned capture guard v2
and bounded decoder described in [the decoding amendment](outputs/bounded_decode_fix_v1/README.md).
Its card/window must be explicitly authorized. Current application feeds/model HTTP
use the bounded reader; frozen direct worker/HTTP/CAP network APIs are not approved
live paths. Collection makes no model call or claim change.

```bash
cd path/to/saferev
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
streamlit run app.py
```

Open <http://localhost:8501>. If Streamlit is already running, refresh its browser tab;
restart it after installing updated dependencies. Keep the Terminal running. Stop with Ctrl+C.

Python 3.11+ is required; runtime verification uses Python 3.14.3, with Ruff and strict mypy
targeting Python 3.11.

Start Ollama if it is not already serving, in a separate Terminal:

```bash
ollama serve
```

Install/check the default model:

```bash
ollama pull qwen3:4b
curl -sS http://localhost:11434/api/tags
```

Use **Check Ollama** in the sidebar to see installed models. Analysis is local and may
take several minutes depending on the alert and hardware. Timeouts, incomplete JSON,
and invalid evidence are shown as errors; there is no fabricated fallback output.

## Four source families

| Source | Default endpoint | Interpretation |
| --- | --- | --- |
| NWS | `https://api.weather.gov/alerts/active` | US weather alerts; optional two-letter state filter; fetch individual CAP XML |
| FEMA IPAWS | `https://www.fema.gov/api/open/v1/IpawsArchivedAlerts` | Delayed archive, **not live emergency dispatch**; latest records can repeat NWS weather alerts |
| GTFS-Realtime | `https://cdn.mbta.com/realtime/Alerts.pb` | Public MBTA service alerts, Boston; protobuf format |
| WZDx | `https://iowa-atms.cloud-q-free.com/api/rest/dataprism/wzdx/wzdxfeed` | Iowa DOT work zones, version 4 GeoJSON; may contain future or expired work |

Change transit and road URLs in **Agency feed configuration** to use another public HTTPS
agency feed. No credentials, API keys, redirects, registration, or subscriptions are supplied
automatically. The selected agency determines geographic coverage. The state filter applies
only to NWS, not FEMA/transit/roads.

The adapters use synchronous httpx requests with a 20-second network timeout and a streamed
20 MB response cap (5 MB for individual CAP XML). Fetches inspect bounded snapshots of 1–20
records, not every active alert. No background polling occurs. A failed refresh retains the
previous successful snapshot with a visible warning.

Source references:

- [NWS alerts service](https://www.weather.gov/documentation/services-web-alerts)
- [FEMA API example and archive fields](https://github.com/FEMA/openfema-samples/blob/master/dataset-samples/ipaws_archived_alerts.md)
- [MBTA GTFS documentation](https://github.com/mbta/gtfs-documentation)
- [USDOT WZDx specification](https://github.com/usdot-jpo-ode/wzdx)
- [USDOT public feed registry](https://datahub.transportation.gov/resource/69qe-yiui.json)

## Using the UI

1. Choose a source and **Fetch selected source**, or **Fetch all four sources**.
2. In **Alert workspace**, choose a fetched source and select an issue.
3. Review location, source severity, timestamps, full message and official instructions.
4. Click **Analyze selected alert**. The model returns a summary, findings and uncertainty.
5. Each finding shows an exact source quotation. Expand provenance to inspect structured
   metadata, references and the immutable raw file. Download the normalized record or analysis.
6. **API connections** shows the last manual fetch and errors for each source.
7. **Analysis history** retains successful results and their original source snapshots across
   restarts. Source selection does not automatically generate or apply anything.

Connection success and freshness are different. Dates come from the source. GTFS uses the
feed timestamp, not an invented alert-publication timestamp. Multiple GTFS active periods
remain separate; they are not flattened into an uninterrupted interval. WZDx direction,
lane status, road names and time estimates remain in structured metadata. CAP chooses the
English info block when available, preserves all of its areas, and rejects excessive references
instead of silently dropping them. Other language blocks remain available in raw XML.

## Analysis and evidence

The LLM receives only the selected normalized record. Structured source fields are retained
directly. Quotations are constrained to source excerpts and checked for exact substring matches
after Pydantic validation. The UI identifies the model and analysis time.

**An exact quotation does not prove the explanation is correct.** These are research outputs
for human review, not verified operational advice or benchmark gold labels. A single alert is
not evidence of a change to another alert. The single-alert analysis does not infer update
chains, merge sources, issue warnings, or mutate public-safety claims. The separate Revision
research tab inspects explicit references and replays only controlled, copied examples.

Results are bound to a SHA-256 fingerprint of the normalized record and agency URL. Switching
alerts or refreshing changed content cannot display a stale result as the analysis for that
new snapshot. Only successful persisted analyses are published into the session UI.

## Storage and code organization

- `app.py`: Streamlit UI, source selection and session coordination.
- `schemas.py`: typed claims, normalized messages and analysis records.
- `http.py`: bounded streamed network reads.
- `cap.py`: namespace-aware CAP parsing and exact XML preservation.
- `sources.py`, `transit.py`: four source adapters and GTFS protobuf normalization.
- `ollama_client.py`: schema-constrained local model calls and evidence validation.
- `storage.py`: sqlite3 transactions and explicitly closed connections.
- `state.py`: retained deterministic research executor, tested offline; not exposed in the UI.

Runtime files are ignored by Git:

- `data/raw/`: exact NWS XML, FEMA JSON response plus extracted CAP XML, GTFS protobuf,
  and WZDx JSON, named using content hashes. FEMA extracted XML represents the originalMessage
  string encoded as UTF-8; the JSON envelope preserves the exact downloaded bytes.
- `data/saferev.db`: append-only `alert_analysis` rows containing a unique ID, UTC timestamp,
  model, source fingerprint, source JSON and validated result. Existing `demo_run` data is kept.

Raw source snapshots may contain duplicate public alerts across feeds. The app retains their
distinct provenance. It does not assume that similar text or adjacent timestamps establishes
an update chain. There is no retention cleanup job; raw files and the database grow with use.

The retained executor now revalidates models at entry and carries current source/evidence on
REPLACE and RETRACT; prior values remain in saved before/after records. Excerpt presence alone
does not establish semantic authorization for a revision.

## Checks

```bash
python -m compileall -q src app.py
ruff check .
mypy src
pytest -q
```

Offline tests cover state preservation, operation atomicity, model boundaries, evidence mismatch,
truncated output, all four source formats, source HTTP failures, bounded reads, CAP areas and
references, malformed/differential GTFS feeds, disjoint service windows, SQLite failures, and
Streamlit selection/failure behavior. Live source and model checks are separate from those tests.

## Three-minute walkthrough

1. Fetch all four sources and show the counts and source-specific freshness labels.
2. Select a weather or transit issue; inspect its actual location and source instructions.
3. Analyze it, then compare a finding's quotation to the source. Allow extra time for inference.
4. Switch to another issue: its analysis is separate. Point out configurable agency feeds.
5. Open API connections and saved analysis history to show fetch status and reproducible evidence.

## Week 6 revision research tools

Open **Revision research** for four bounded additions that work without Ollama or live fetching:

1. **Reference inspector** resolves explicit bare message IDs or CAP sender/identifier/time
   references within a source. Conflicting snapshots, missing references, self-references, and
   non-chronological links are reported. A resolved reference is not an authenticated or
   semantically verified update chain.
2. **Annotation draft** captures reviewer, relationship, APPLY/PRESERVE/DEFER decision, affected
   scope, exact source evidence and notes. Downloaded JSON includes copied source snapshots and
   content fingerprints. Editing fields invalidates the old export. Drafts are session-local
   until downloaded, and are not adjudicated gold labels.
3. **Offline replay** exercises six developer-authored cases: partial reopening, unrelated
   update, uncertain scope, time extension, retraction and addition. Select an example proposal,
   preserve-all, or custom JSON. Changes apply only to a copied fixture state. Structural
   acceptance and agreement with the fixture's expected state are displayed separately.
4. **Baseline scorecard** runs preserve-all on those cases. It reports 1/6 correct decisions,
   2/6 correct states, and 9/9 preserved unaffected claims. There are no mutations, so the
   unsupported-mutation rate is undefined, not zero. These are baseline fixture results, not
   LLM accuracy or evidence of real-world safety.

Use **Controlled examples** to demonstrate immediately. Use **Fetched alerts** to inspect the
current source snapshot and optionally upload one normalized JSON record or a list, capped at
2 MB and 500 combined records. Uploaded provenance is supplied by the file and is not
authenticated. `outputs/W6_saved_CAP_snapshots.json` contains normalized records from the
existing local XML corpus for an offline demonstration; it is not a gold dataset.

The source audit, controlled baseline output, implementation challenges and Week 6 DOCX are
under `outputs/`. The research tools do not change stored alert analyses or public alerts.
The next milestone remains complete real chains, independent annotation and model evaluation.

## Saved CAP cancellation audit

CAP 1.2 permits a `Cancel` message with no `info` block. SafeRev now retains its header identity
and explicit references as a normalized record. The UI marks that the message has no alert body
and disables single-alert LLM analysis for it. A reviewer can draft a `CANCELS` relationship
using an exact declared reference as evidence; the draft still needs human review.

Run `python -m saferev.corpus_audit` from the project root to inspect saved `data/raw/*.xml`
without fetching or changing source files. It writes `outputs/CAP_cancellation_audit.json` and
`outputs/CAP_snapshots_with_cancellations.json`; the latter can be uploaded in **Fetched alerts**
under **Revision research**. In the current saved corpus, 113 of 113 files parse, including ten
header-only cancellations. Seven cancellations have a resolved local reference, while three do
not; the audit reports 15 candidate links overall. These are source-declared link candidates,
not verified complete or semantically correct chains. IPAWS classification in the offline audit
follows the local `ipaws-` filename convention.

Mypy remains strict for project source. Its Streamlit import traversal is skipped because
the Python 3.14 environment's NumPy stubs use syntax newer than the Python 3.11 target;
Streamlit behavior is covered separately by AppTest and browser checks.

## Agent annotation pilot

`outputs/agent_annotations/` contains two independent `gpt-6-astra` medium-effort
annotations of the 15 saved CAP reference candidates, an agent disagreement review, and
a reproducible field-evidence audit. The two runs agree on eight Update decisions and
disagree on seven header-only cancellations because the current rubric conflates alert
lifecycle with claim-state handling. Those seven remain unresolved. Two Update candidates
also have a missing direct predecessor. These are model-produced research labels, not
human-reviewed gold data or evidence of revision-model accuracy. See the
[pilot notes](outputs/agent_annotations/README.md) before using them for evaluation.
The frozen v2 rubric now has two independently produced, source-checked lifecycle-only
passes over the seven header-only Cancel pairs. Neither pass assesses current incident
conditions; the original claim-state disagreements remain open.
Two additional independent v2 passes assess one fixed claim target for each of the eight
resolved Update pairs. Both return six bounded APPLY proposals and two DEFER decisions
for missing direct predecessors. The saved field-evidence audit validates provenance and
coverage, not semantic correctness or benchmark accuracy.

Run `.venv/bin/python -m saferev.source_manifest` to regenerate the saved-CAP
[source-completeness and review-group manifest](outputs/CAP_source_completeness_groups.json).
Its [notes](outputs/CAP_source_completeness_notes.md) explain direct versus older
missing references and six conservative leakage-review groups. The groups are not
verified event identities and should be reviewed before any development/test split.
Run `.venv/bin/python -m saferev.recovery_audit` to check whether the seven missing
NWS predecessor tuples appear as primary records in saved feed envelopes. The
[recovery notes](outputs/CAP_saved_envelope_recovery_notes.md) explain why reference
mentions do not recover the absent message content and record the VTEC review cues.
Run `.venv/bin/python -m saferev.eval_split` to reproduce the
[frozen conservative development/test split](outputs/CAP_event_level_dev_test_split.json).
Its [notes](outputs/CAP_event_split_notes.md) give group, pair, and missing-context
denominators and explain why this small silver-label split is exploratory.
Run `.venv/bin/python -m saferev.decision_replay` to reproduce the
[saved silver decision comparison](outputs/CAP_decision_replay.json). Its
[notes](outputs/CAP_decision_replay_notes.md) explain preserve-all behavior,
separate Update/Cancel denominators, and direct versus older context gaps.
This replays saved decision categories; it generates no new predictions, executes
no claim changes, and reports no model accuracy or final-state correctness.

The [explicit-value adapter](outputs/explicit_value_adapter_notes.md) now supports
controlled fixture execution with a complete expected claim snapshot, an explicit
new value, and separate lifecycle metadata. It rejects stale state and missing
direct predecessors. Run `.venv/bin/pytest -q tests/test_proposal_adapter.py` for
its controlled cases. It does not extract real CAP claim values or verify semantic
support; real-data execution remains future work.

The [proposal dry-run contract](outputs/proposal_dry_run_notes.md) checks supplied
headline proposals against the five-target development packet without calling a
model or executing edits. Structural validity leaves semantic correctness unevaluated.
