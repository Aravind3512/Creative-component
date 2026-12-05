# Decision P1: real-study input feasibility before further model calls

Version `week-one-study-input-preparation-p1`. APPROVED by the direct user reply
“Prepare lossless study inputs (recommended)”; no inference authority.
O1 is complete under its approved operational criterion. The selected real WZDx
pair is now certified for bounded development assessment; original quotas stay open.
Execution status/pending decisions remain in canonical worklog/state.

## Measured new blocker

The current native source-table encoding has a20000character cap and4096context.
An OFFLINE shape check using the actual prepared real pair and a candidate containing
two schedule REPLACE operations plus a vehicle-impact CONFIRM measured:

| Payload | Characters |
| --- | ---: |
| Real annotation source/prior/current input |18319|
| O1-shaped verification with full candidate snapshots |28842|
| Verification even after omitting duplicate current extraction |22935|

Source: outputs/wzdx_pair_certificate_v1/study_payload_preflight.json. The candidate
is an authored shape for feasibility testing, NOT model output or a new reference.
The real source bytes were not changed and no inference was dispatched. This proves
that this legitimate candidate shape cannot enter the current verification contract.
It does not prove that every possible DEFER/smaller candidate is oversized. Character
fit also does not establish token/context fit; the4096token fit is UNMEASURED. No
local tokenizers/transformers/tiktoken/llama_cpp/sentencepiece package was found in
the project environment. Do not silently truncate, enlarge bounds or install assets.

O1's two small exposed authored packets passed operation; that result does not
qualify a new input encoding or guarantee the larger real workflow fits. Repeating
O1 or waiting longer cannot fix this measured input-size rejection.

## Recommended bounded preparation — zero model calls

Authorize one offline input-contract preparation increment, estimated45–75active
minutes including checks, using only the already admitted/certified views and the
existing authored packets. Preserve the old parser, model gateway, producer/custody
pins, frozen O1 contracts/raw outputs and all counters.

Implement a separately versioned lossless JSON object-table codec alongside
model_runtime (never edit frozen source-identity-table-v1):

1. Apply the existing lossless source table, then intern exact repeated scoped-claim
   snapshots. If needed, intern repeated scope/time/citation objects only where the
   complete encoded representation shrinks. Tables remain readable JSON with explicit
   reference kinds/indices; raw source text is opaque data and is never rewritten.
2. Provide an inverse decoder; require canonical decoded bytes EXACTLY equal to the
   full original request, including source fields, every claim, scope, time, citation,
   missing-context marker and candidate operation. No summarization, field dropping,
   repair of a candidate or reference-answer delivery. Reject unknown/cyclic/out-of-
   range references, reserved-key collisions and excessive table/nesting sizes.
3. Pin the codec/decoding instructions/configuration separately. Retain full original
   request and compact request/hash, round-trip verification and exact character/byte
   sizes for the two O1 packets and this real annotation/verification shape.
4. Run focused negative/round-trip tests, full pytest, Ruff, strict Mypy and maintained
   diff checks. No UI change or model server required. Keep raw failures.
5. Stop preparation if it cannot fit20000characters without information loss or if
   token/context fit cannot be established using available tooling. Report the exact
   remaining issue; do not install a tokenizer/model, silently raise limits or call
   the model to test it. A small bound-preserving local codec is not guaranteed to
   solve token fit or model comprehension.

Approval of P1 would authorize this offline contract implementation and evidence
only: **ZERO model calls, ZERO attempt-allocation changes, ZERO new collection or
protected-parent/reserved exposure, ZERO downloads/installations or hosted charges**.
It does not automatically freeze the final study method/input/runtime or transfer
O1 success to the new encoding. Before any subsequent inference, present the actual
pinned payloads, operational-qualification/study proposal and precise allocation
for approval. Current12qualification slots are consumed;92study slots remain under
104total, not retry authority. Planned12authored plus1currently certified real pair
would require at most78study calls at6calls/case, leaving14numerical study slots;
extra qualification would require an explicit reallocation and new protocol.

Historical cumulative active time remains UNKNOWN. No24hour-plan increase or fixed
October25 deadline extension is authorized. If the bounded increment cannot fit an
available execution window, checkpoint it; do not invent a completion promise.

## Alternatives

- Prepare a larger-runtime/resource proposal instead. Specify exact input/context/
  output needs from measurements and available hardware/access; no provisioning,
  inference, installation, charges or external request is authorized. More compute
  alone does not correct the unchanged-content negative finding.
- Keep existing inputs and limits and pursue a partial week-one delivery/report.
  Retain oversized/unrun cases and unmet gates explicitly. Do not claim full release
  or weaken the original study requirements/benchmark quotas to make it pass.
