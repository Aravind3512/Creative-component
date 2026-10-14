# Bounded HTTP decoding amendment — October14, 2026

Current runtime boundaries correct Astra findings2/3 without changing frozen worker,
pilot/http/CAP source files or any prior receipts. Frozen v1 direct network APIs
remain historical reproduction paths and must not be used for new live operation.
Current feeds use sources.fetch_source; current model calls use ollama_client;
both now import bounded_http. Neither provider/model settings nor retry rules changed.

bounded_http consumes raw transport bytes and uses zlib with an output cap of at
most min(65536, remaining+1) per call. The extra byte detects overflow; it is never
retained as successful output. Supported encodings: identity, gzip, zlib-wrapped
deflate. Missing trailers, invalid checksums, extra/concatenated streams and unknown
or chained encodings fail explicitly. This bounds decoder output allocations, not
already allocated transport chunks or total process memory. Predecoded encoded
responses are rejected because their earlier allocations cannot be undone.

Capture guard v2 pins its own source and the decoder hash. It preserves original
transport bytes/headers by attempt ID, then supplies bounded decoded bytes to the
unchanged worker after removing encoding/length headers to prevent HTTPX automatic
double decoding. Separate decode_result receipts retain success/failure and counts.
Because HTTPX can buffer then discard decoded prefixes on exception, the adapter
maps encoding/output failures to ReadError: the frozen worker retains the full
pending byte reservation instead of returning unobserved output to its budget.
Current static-context acquisition also uses the bounded reader and preserves a
truncated indicator on output exhaustion. No static GET was repeated.

Membership dependency pins include the new decoder. Old cards/manifests/freezes
remain unchanged and cannot be silently renewed or re-pinned. guard_v2_schema.json
is the new contract; v1 guard cards are not accepted by the current guard.

Verification:55 focused tests,634 full tests in15.63s including existing AppTests,
Ruff no-cache, strict Mypy52 files, frozen pilot and in-memory packet/replay/legacy
CAP reproduction. New regressions cover output allocation caps, chunked encoding
eof/trailing bytes, unsupported encodings, raw gzip capture/partial retention,
failed-capture binding, decoder pin failure, buffered-output budget reuse and
static acquisition success/failure. Tests use authored data and mock transports.
Initial static partial-flag regression failure and intermediate logs are retained.
No source/model/live request or production ledger mutation occurred.

Astra's follow-up identified the buffered-output budget issue, now fixed/tested,
but its turn subsequently ended with a service content flag. Raw return/termination
is retained in ASTRA_PARTIAL_REVIEW.json. No retry or independent review pass is
claimed; final corrections were locally inspected and tested. General portability,
live service behavior and absence of all defects remain unproven.

Step2 continuation: replacement NWS proposal and explicit approval are recorded in
outputs/nws_body_capture_v2/. One run October14 20:00–October15 00:00 UTC (Chicago
3–7pm), same64 URL plan and original byte/time limits; no request before the window.
No quota or reference credit is granted by these fixes or capture-only operation.
