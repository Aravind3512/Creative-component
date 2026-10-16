# Integrated local research workflow

The October 16 delivery amendment allows software development alongside the unfinished
Step 2 benchmark. This is an isolated research application, with separately reported
software functionality and research readiness. No account usage polling or percentage
stops remain. The existing chat automation is hourly and ends at overall project closure.

## Run the working walkthrough

From the repository root:

```sh
.venv/bin/streamlit run app.py --server.address 127.0.0.1
```

Open **Pipeline**, choose **Authored walkthrough**, a source family and method, then
**Queue source update** and **Run next job**. **Refresh pipeline** shows the terminal
result, exact source fields, scoped before/after state, proposal, separate review,
validation outcome and downloadable raw attempts. **Stop after current job** prevents
the worker claiming another job; the active job retains its deadline.

The deterministic walkthrough supports NWS, IPAWS, GTFS_RT and WZDX, using visibly
authored fields. It is not real collection, benchmark coverage, independent labeling
or measured accuracy. The explicit geography and affected-scope fields are retained
in the source fixture; unknown scope/time is not silently replaced with defaults.

A reproducible standalone walkthrough creates a new output folder without overwriting
previous evidence:

```sh
.venv/bin/python -m saferev.research_demo --output outputs/my_new_walkthrough
```

## Bounded local inference

Choose **Local Ollama** to queue the same authored development example against the
pinned configuration at `data/research_pipeline/model_config.json`. The configured
model is `qwen3:4b`, digest
`359d7dd4bcdab3d86b87d73ac27966f4dbb9f5efdfcc75d34a8764a09474fae7`.
The current development settings are 16,384 context / 4,096 output, temperature zero,
90 seconds per call and zero retries. Each model call verifies the installed digest.
A project-wide process lock permits only one research model request at a time.
No model is downloaded, silently substituted, or called through a hosted endpoint.

The first actual authored local-model pilot timed out at extraction. Its original
request/configuration and terminal failure are retained under
`outputs/integrated_delivery_v1/local_model_pilot/`; no response body was received
before timeout and no model output was repaired or resampled. Concurrent local checks
were running, so this is not an isolated runtime performance benchmark or a final
runtime selection. An empty-request preload then succeeded in20.09s. A new explicit-scope authored case
also timed out during extraction with the same model/settings; both failures remain.
Model-backed semantic behavior remains unverified. Next work is a compact native-output
interface with host-bound provenance/capacity checks, before another workflow attempt.

The foreground worker also runs directly:

```sh
.venv/bin/python -m saferev.research_worker \
  --database data/research_pipeline/ollama.sqlite \
  --config data/research_pipeline/model_config.json \
  --until-idle --max-jobs 5 --max-seconds 300 --resume
```

It exits when idle, stopped, or bounded by the job/time limit. It is not an installed
service. The UI launches a bounded child process with its own log and SQLite state;
refreshing the page neither restarts nor replays completed work. Use
`--fixture-gateway` instead of `--config` only for the authored deterministic queue.
The implementation uses Unix flock/process alarms; Windows is not verified.

## Persistence and execution boundaries

`research_contract` binds source documents/context, full scoped prior state, model
configuration and implementation hashes. `research_store` persists jobs, stage
artifacts, original raw response chunks, attempts and atomic state/history commits.
`research_worker` recovers completed stages without repeating inference. Interrupted
calls lacking validated artifacts become terminal interrupted jobs, retaining raw
prefixes; they are never automatically sampled again. Malformed/refused/timeout
outputs are failures, distinct from semantic deferral or gate rejection.

The common extraction stage returns scoped claims, completeness and a reason. Direct
and structured methods each use that same extraction plus proposal and separate
review, at most three calls. Review receives original sources/prior state and the
candidate, without extraction reasoning or reference answers. Same-model review is
fallible correlated silver. It does not prove correctness. Model output keeps
`execution_authorized=false`; the external LOCAL_RESEARCH permit grants only bounded
execution into the named isolated catalog.

Replay rejects missing ancestry, incomplete prior inventory, unknown machine geography,
affected scope or time, unsupported review, changed context, stale state, conflicting
IDs and unestablished target/scope changes. The state CAS, immutable before/after
transition and terminal job outcome commit in one SQLite transaction. Unrelated and
historical claims remain. Cancellation lifecycle is recorded separately from current
claim truth; no all-clear is inferred. The legacy unscoped executor remains separate.

Preserve-all emits INACTION. Metadata-only compares identity/relationships and a
pinned exact-string field subset, explicitly deferring semantic mapping. Direct and
structured intentions share the guarded executor. Replace-all constructs an aggressive
state in a separate offline result, deactivating absent IDs without modifying the
shared catalog. These are runnable development implementations, not a completed
production method/input/reference freeze.

## Real data and terminal-batch intake

The registered development loader verifies the complete pinned index, source-policy
readiness, registry split/access, retained raw hashes and exact JSON feature bindings.
It logs/snapshots access before source delivery and rechecks at job admission/start.
Version 1 supports WZDx inspection only until real ancestry/target mapping is established.
It does not accept arbitrary uploaded real packets. The actual selected development
pair was denied before source opening because its raw envelope is shared with protected
records. A source-bound safe view protocol remains necessary; the denial is preserved.

Membership v1 still waits for the configured window end. Additive membership v2
requires a separately pinned complete terminal-batch seal: consumed guard authority,
terminal result/failure, every attempted receipt, original approved configuration,
canonical worker config bytes, database and complete raw/transport inventory. It
holds the cohort lock and rechecks the seal before the registry commit. The wider
window remains an authorization horizon; it adds no second capture. Earlier cards
are never upgraded or replayed. Snapshotting registry boundaries preserve exact bytes
after each public write, including denied accesses.

All four-source benchmark targets remain 50 eligible pairs, 10 development groups,
10 reserved groups and 3 qualifying sequences per source. Two isolated source-only
silver reference passes require the method/input/runtime freezes. No fixture or
successful software test satisfies those research gates. Live campaigns still need
one explicit approval of their exact hashed endpoints/windows/aggregate bounds.
