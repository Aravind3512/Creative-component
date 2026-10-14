# Independent Astra Medium code review — October 14, 2026

Review snapshot: `f2e09553ed1b1cd3e65ffde872e5d992bac1338f` (`main`). Requested model/settings: GPT-6 Astra, medium reasoning. This is a review-only deliverable. No implementation, frozen contract or source evidence was edited. The initial review was interrupted by a usage limit and subsequently resumed on the parent's instruction; `ASTRA_RAW_RETURNS.json` preserves that interruption and the original partial findings unchanged.

Three demonstrated defects warrant correction. This report does not establish that the rest of the code is defect-free, or that source interpretation, lineage, reservation or runtime safety is universally correct.

## Findings

### 1. P1 — Pin the registry state used for screening, not a later state

**Location:** `src/saferev/membership.py:312–325`; screening occurs at line 264, and the emitted index at lines 327–330 contains only the earlier `old + incoming` metadata.

**Trigger:** Another valid registry writer adds a version after `screen_registered_intake` has checked the old index, but before this transaction obtains `head`. The capture lock protects this cohort's capture store, not the shared group registry. `record_access` takes and releases its own registry lock; the registry is not locked across screening and digest capture.

**Defect:** The digest at line 312 includes the concurrent writer's change. The guarded `registry.ingest` consequently accepts it as the expected state even though that new version was never included in the mechanical screening. This defeats the advertised stale-screening guard.

**Observed impact:** A synthetic fresh WZDx version received a reserved assignment while a concurrently inserted exposed copy remained in a separate development component. The transaction returned `MEMBERSHIP_COMMITTED_NO_SEMANTIC_ACCESS`, with one new assignment. Its newly emitted metadata index then failed `load_registered_index` with `Metadata index does not exactly cover current registry versions`. Thus this is both an exposure/grouping correctness defect and a broken continuation artifact, not just a possible race in a counter.

**Reproduction:** `reproduce_membership_race.py` runs the real closed-cohort path with the authored `test_fresh_intake.wzdx()` payload, mock HTTP and temporary stores. It interposes a second registry writer immediately after actual screening returns, deterministically exercising a legal interleaving rather than relying on thread timing. The injected record retains identical version content but has an exposed origin and a different record ID. No real source file is loaded. Parent independently reproduced the result in `parent_membership_race.log`.

**Correction direction:** Bind the verified metadata/registry version state before screening and ensure exactly that state is still present under the commit lock. Account explicitly for the transaction's own access-log appends, or hold an appropriate registry transaction across the state-dependent work. Generate and validate the next complete index against the committed state. Preserve existing assignment/exposure history when fixing; do not silently repair an already affected registry.

### 2. P1 — Bound decompression before HTTPX allocates expanded chunks

**Location:** `src/saferev/capture_worker.py:264–269`. The same pattern appears in `src/saferev/http.py:29–32` and `src/saferev/static_context.py:294–305`. `capture_guard.py` spools and bounds transport bytes but passes the response into the worker's automatic HTTPX decoder.

**Trigger:** An HTTP response uses a supported compression encoding, such as gzip, and has a high expansion ratio. The worker neither requests identity encoding nor rejects encoded responses; HTTPX normally advertises supported encodings.

**Defect:** `iter_bytes(chunk_size=65536)` controls chunks yielded after decoding. It does not constrain the output allocation of the underlying gzip decoder. The code checks the decoded budget only after that allocation has already occurred. The guard's transport-byte cap does not remedy this because a small compressed input can expand substantially.

**Observed impact:** With `max_response_bytes=100`, 1,972 compressed bytes produced a single 2,000,000-byte decoder return before the worker rejected the response as oversized. Retained output remained bounded, but transient decoding memory did not obey that boundary. Larger compressed responses can exhaust memory and kill a bounded collection process before normal receipts finish. No actual out-of-memory attempt was made.

**Reproduction:** `reproduce_compressed_capture.py` supplies an authored two-megabyte repeated-byte payload through `httpx.MockTransport`. A tracking wrapper around the installed HTTPX gzip decoder records its returned length without altering decoding. Output: configured limit 100, largest decoder return 2,000,000, final capture status FAILED. Parent independently reproduced it in `parent_compressed_capture.log`.

**Correction direction:** Consume raw transport chunks and use a decoder with a remaining-output cap, rejecting unsupported encodings explicitly, or require and enforce identity encoding. A bounded retained-byte count alone should not be described as bounding decompression memory. `nws_body.decode_transport` already demonstrates an output-capped zlib approach, although a frozen worker change needs the project's additive/versioned process.

### 3. P2 — Reject incomplete compressed streams before marking a receipt usable

**Location:** `src/saferev/capture_worker.py:264–270`, where completion of HTTPX's decoded iteration is treated as successful capture; downstream `src/saferev/capture_binding.py:147–155` checks status/truncation/error but cannot detect the missing compression trailer from the retained decoded body.

**Trigger:** A gzip HTTP body has complete HTTP framing but omits the gzip trailer (for example, the publisher sends the shortened representation with its actual shortened Content-Length). Its compressed data can still emit all JSON bytes before the missing trailer.

**Defect:** In the installed HTTPX version, the gzip decoder's flush does not require zlib `eof`. Ending decoded iteration therefore does not prove successful completion of the compressed representation. Neither the worker nor the guard separately validates that encoding boundary.

**Observed impact:** Removing the final eight bytes of a synthetic gzip representation resulted in worker status `CAPTURED`; `bind_capture` returned `capture_usable=True`, with empty binding and capture issue lists. This admits an incomplete compressed representation as a usable body even though failed/partial captures are intended to stay excluded. This finding does not claim that the synthetic JSON was semantically wrong or that any existing capture was affected.

**Reproduction:** The second case in `reproduce_compressed_capture.py`, independently repeated in `parent_compressed_capture.log`. It uses mock HTTP, a temporary store and the body `{"synthetic":true}` only.

**Correction direction:** Require successful end-of-stream validation for each supported content encoding before setting CAPTURED. Retain the raw representation and a failed/truncated receipt when that validation fails. The NWS body decoder already checks `decoder.eof` and rejects unsupported trailing data; HTTP framing success is a separate condition.

## Scope and checks actually performed

The review prioritized the current Step 2 capture/receipt/source-policy/grouping path. Detailed code inspection covered `capture_worker`, `capture_guard`, `capture_binding`, `nws_body`, `group_registry`, `membership`, `metadata_index`, `mechanical_groups`, `fresh_intake`, `source_acceptance`, `static_context`, `static_acceptance`, `gtfs_policy`, `wzdx_policy`, `cap_policy`, `cap_carrier`, `cap_validation`, `ipaws_context`, `source_schema`, and `policy_inventory`. Source-model and receipt provenance assertions were considered separately from authenticated evidence.

Broader reading covered the maintained legacy source adapters (`cap`, `sources`, `transit`, `http`), model/storage boundaries (`ollama_client`, `storage`, `schemas`), deterministic state and fixture adapter (`state`, `proposal_adapter`, `benchmark`), claim contracts/diagnostics, reference and audit builders (`chains`, `corpus_audit`, `source_manifest`, `eval_split`, `recovery_audit`), annotation model/audit modules, `decision_replay`, `development_packet`, `proposal_dry_run`, `pilot_protocol`, `scripts/restore_research_data.py`, and `pyproject.toml`. `app.py` was read for fetch, persistence, analysis and rendering flow; `research_ui.py` received entry-point/exception-flow inspection, not exhaustive widget review. Some large source reads were truncated by the tool; consequential paths were reread, but this was not an exhaustive line-by-line review of every source file.

Applicable AGENTS instructions, the review request, code-review-testing skill, shared state/architecture, Step 2 prompt, requirements, and relevant source/evaluation policy sections informed the review. Historical Step 1 authorization wording was not treated as current scope. Tests inspected as supporting evidence included capture worker, fresh intake, source acceptance, membership, NWS body and WZDx policy fixtures. The two reproduction programs were executed by this reviewer successfully using `.venv/bin/python` with `PYTHONDONTWRITEBYTECODE=1`. They use only authored fixture payloads, mock transports and temporary directories. A separate in-memory check confirmed the authored WZDx fixture passes the bundled schema before using it for the race reproduction.

The parent reports independent reruns of both reproductions, Ruff cleanup/check of the reproduction programs, and the unchanged baseline: **618 tests passed in 18.99 seconds**, Ruff passed, strict Mypy passed for 51 files, dependency check passed, frozen pilot check passed, and saved packet/replay/legacy CAP checks passed. These are parent-run checks, not a second baseline execution by this reviewer. Their logs/receipts are retained in this directory. Passing that baseline does not invalidate the reproduced defects.

## Boundaries and non-findings

- No live requests, actual collection run, model invocation, claim execution, fresh raw capture inspection, fresh policy/membership report inspection, or semantic reference/annotation production occurred. Mock worker calls were limited to synthetic temporary reproductions.
- The IPAWS acceptance path is conservatively blocked: `check_ipaws_context` retains unresolved incident/release semantics even with a populated use context, and source acceptance propagates unresolved context. The shared state acknowledges IPAWS context blockers. This was treated as an incomplete acceptance dependency, not a proven accidental defect or authorization to bypass the gate.
- Missing NWS body admission, later source-only delivery/reference freezes, Steps 3–4 integration, and final runtime choice are documented unfinished work; they are not reported as bugs merely for being unfinished.
- Shared-parent/path/hash semantic denial, append-only evidence, input revalidation and NWS bounded decoding were inspected, but no universal isolation/security guarantee is asserted. Access logging is not an OS-enforced semantic-delivery sandbox.
- No live browser walkthrough, new installation, cross-platform run, process-kill/disk-full simulation, memory-exhaustion test, or broad fuzzing was performed. Signal/flock code was inspected on the existing macOS/Python environment only.
- No implementation fix is included. The parent owns shared worklog/state updates and checkpoint handling. The next immediate action is to decide and implement a versioned correction plan for the demonstrated race and compression boundaries without altering frozen evidence or silently reclassifying existing captures.
