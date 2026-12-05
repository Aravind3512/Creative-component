# Operational qualification proposal O1 — assess rejected judgments without executing

Version: `week-one-operational-qualification-o1`. Prepared October20,2026.
**APPROVED** by the direct user reply: “Approve O1 assessment-only experiment
(recommended)”. Approval covers the exact bounded O1 protocol below; execution
status and consumed counters remain exclusively in canonical state/worklog. Pending decisions and execution status belong only in the
canonical worklog/state. All earlier protocols remain terminal and unchanged.

## Evidence and the specific problem

| Retained evidence | Classification | Consequence |
| --- | --- | --- |
| Original qualification cases1,2,4 and90second recovery case1: ReadTimeout | Transport/runtime completion failure; no usable complete answer for those calls | Cannot count as a completed judgment; preserve failed reservations and backend-resolution evidence |
| Original case3: annotation and separate verification both VALIDATED | Operational responses existed; verification returned UNSUPPORTED; original timing gate failed | Neither agreement nor semantic accuracy is established; original protocol remains failed |
|180second recovery: done_reason=length,256generated tokens, incomplete JSON | Output-budget/incomplete-output failure, not an additional network wait problem | Longer waiting cannot repair the retained response |
| Short-response case1: complete96token JSON; APPLY/REPLACE, identical structural content | Schema-valid but incorrect proposed change, then host-contract rejection | Host rightly rejected; ordinary worker aborted before separate verification |

Sources: outputs/week_one_qualification_v1/summary.json and case results;
outputs/week_one_runtime_recovery_v1/summary.json;
outputs/week_one_timeout_v1/summary.json;
outputs/week_one_response_contract_v1/summary.json and case_1_raw_response.json.
Current read-only ledger:8qualification reservations,0study, all backend completion
flags resolved. Current authorized allocations11qualification/93study/104total.

The ordinary worker calls bind_assessment before verification. ClaimOperation rejects
REPLACE with unchanged structural content in claim_contract.py. Its protective
behavior is correct. The qualification runner additionally demands two validated
stages and a nonfailed job. This conflates an invalid proposed semantic operation
with inability to produce inspectable annotation/verification judgments. Simply
rerunning it or increasing the timeout does not address that coupling.

## Smallest proposed change

Add a separately versioned, assessment-only operational probe; leave the existing
worker, bind_assessment, ClaimOperation, guarded replay and old runners unchanged.
Do not change the source/model/native files pinned by existing real-view custody.
The probe uses the existing raw-retaining local gateway and bounded response schema.

For each fixed case:

1. Reserve a new attempt under this experiment identity before dispatch. Save raw
   bytes before JSON/schema validation; no cleanup, repair, retries or substitutions.
2. Require complete NativeAssessment JSON under the short-response schema and supplied
   ID bounds. Independently attempt existing host binding; retain success or the exact
   rejection, without changing the annotation. Unknown IDs/malformed schema fail the
   operational case. A typed but semantically invalid operation remains a rejected
   candidate, never an executable assessment.
3. Supply separate verification with the original packet/prior/current facts plus
   annotation decision/operation/preservation/lifecycle fields and the exact supplied
   claim snapshots referenced by IDs. Mark the payload as an untrusted candidate;
   omit annotation reason, host rejection explanation, expected answers and references.
   Use the same NativeReview SUPPORTED/UNSUPPORTED/UNCERTAIN schema. An ordinary valid
   assessment and a rejected native candidate use this same documented probe payload.
   Resolve supplied IDs only; do not invent or change a snapshot to make it valid.
4. Save verification raw output/verdict/reason/limitations separately. A verifier
   saying SUPPORTED cannot override a host rejection. Persist a nonexecutable probe
   disposition and unchanged prior catalog hashes. No apply permit is created.

Use a new additive model_runtime probe module and isolated LOCAL_RESEARCH evidence
with external assessment-only authority. Store attempts/evidence alongside the existing
week-one ledger, with an immutable O1 amendment and distinct identity; preserve all
older rows. Do not resume an old job or use its unused experimental capacity.
Offline guard tests and exact new implementation/config/schema/input hashes must be
saved before any approved call. If implementation cannot meet these boundaries,
stop preparation and report the concrete defect before dispatch.

## Fixed cases and exposure

Use these two exact packets in this order from
outputs/week_one_response_contract_v1/manifest.json, without editing their contents:

| Order | Case | Packet SHA256 | Declared authored field transition |
| --- | --- | --- | --- |
|1|recovery-1, NWS|acd66b5005429b1f705fa4c8f56f4bac3fc8490621ba90566f3edfb0d5e2d389|MONITOR → MONITOR|
|2|recovery-2, IPAWS|6bd63369db5e1e3ae6301eb91c8645985f62e2a446da0cb24ca32ec3b464db61|PREPARE → EVACUATE|

Both are previously exposed authored development packets, not new independent cases
or study cases. Packet1 was actually dispatched under earlier recoveries; packet2
was scheduled but not dispatched by those stopped protocols. Exposure of its retained
packet is not a fresh blind test. No real or reserved source evidence enters O1.
No expected transition label above is supplied to the model as an answer.

## Pinned runtime and limits

- Existing local qwen3:4b, digest
 359d7dd4bcdab3d86b87d73ac27966f4dbb9f5efdfcc75d34a8764a09474fae7.
 Verify actual installation/digest before any call; mismatch stops, no substitution.
- Context4096, output256tokens, temperature0, timeout180seconds per call,
 job365seconds per two-stage case, maximum input20000characters, retries0.
- Existing native-short-explanations-v1 schema: reason/limitations80characters,
 supplied ID/count bounds unchanged. Separately pin the new verification payload
 contract and probe code/configuration; do not imply old experiment comparability.
- One call at a time, no concurrent software checks, hidden warm-ups or model downloads.
 Source encoding remains lossless. Check both stage payload bounds; token fit is
 unmeasured. Oversize/context/truncation errors stop; do not silently shorten evidence.
- At most FOUR newly dispatched calls: annotation then verification for case1,
 followed by annotation then verification for case2 only after case1 operational pass.
- Requested cumulative allocation: **12qualification /92study /104total**. Preserve
 all8prior reservations. The proposal reallocates one study slot from the current
 ceiling; it authorizes four new O1 slots only after approval. Early stopping does
 not authorize reuse of the remainder, and no counter resets at a wake.

## Changed acceptance: explicit approval requested

O1 operational success requires BOTH cases to produce complete, schema-valid,
source/ID-bound annotation and separate verification records within the declared
call/job limits, with retained raw output, unchanged catalog and resolved backend.
Each case must satisfy both UTC elapsed and monotonic job limits; suspension or
unresolved backend completion cannot qualify operation. Record timing discrepancies.

A host-rejected semantic operation, or valid verifier disagreement/uncertainty, can
count as a completed operational judgment **only under this new protocol**. Record
it as a semantic/host-rejection result, never as a correct update. This is the specific
qualification-criterion amendment being requested. Original failed gates stay failed.
It does not establish semantic accuracy, human gold, successful execution or full
release acceptance. Do not redefine a guard failure as a supported operation.

Stop on the first operational failure: transport/timeout, malformed/incomplete output,
output/context limit, invalid/unknown ID/schema, job interruption/overrun, unresolved
backend, changed manifest/configuration, or lost raw evidence. No remaining stages
or case2 after such failure; no retry, extra call, extension or model substitution.
A typed rejected annotation alone is not an operational failure; run its separately
approved verification and retain the rejected disposition. On client timeout, prove
backend completion before any further inference; otherwise stop model work.

## Capacity, timing and resource feasibility

8old +4new qualification calls =12. The planned study remains12authored + up to3
eligible real cases, at most6calls each =90study calls. 12+90=102, leaving2study slots
inside12/92/104. These slots are not retry permission. Zero eligible real pairs still
leaves real admission incomplete; O1 cannot repair eligibility or freeze study inputs.
Study dispatch remains gated on qualification plus method/input/runtime freezes and
an appropriate study implementation; O1 approval alone does not dispatch the study.

New qualification generation ceiling is4×256=1024tokens;90study calls would add at
most23040generated tokens under the same cap. Input use is recorded when observable;
no Codex development-token total or historical failed-call usage is invented.
Four180second requests imply12minutes maximum nominal client waiting; two365second
case bounds imply12minutes10seconds of foreground case time. Backend time is not
promised by a client timeout. Plan15–25available minutes for the actual run including
setup/measurement, and approximately45–90minutes for probe implementation/guard tests.
A90call study has up to4.5hours nominal call waiting before setup/checks, already
estimated at5active hours; it may need another availability window. No guarantee
that all work fits the remaining24hour plan: historical active total remains UNKNOWN.

Measured host baseline is Apple M1/8GiB RAM and existing local model; no extra hardware
is requested by O1. Verify current free disk/memory before the run and retain observed
resources; approximately60GiB free was a historical planning observation, not current
capacity. If raw retention/runtime cannot be sustained, stop and request a specific
resource/time decision. Do not provision, spend, install or send external requests.
The start2026-10-18T05:30:32Z and deadline2026-10-25T05:30:32Z remain fixed; no additional
active-hour or calendar extension is authorized by approval of this experiment.

## Decision options

Recommended: approve O1's assessment-only criterion, implementation and at most4new
qualification calls under12/92/104. This addresses observed gate coupling without
weakening execution, but runtime/output failure or negative semantic results remain
possible. It does not authorize study dispatch, real evidence exposure or new collection.

Alternative: no more inference; deliver the useful local software plus retained
negative qualification evidence as a partial week-one outcome, with unmet gates explicit.

Alternative: prepare a resource/runtime change specification for review, with no
inference, downloads, costs or external request until separately approved. Changing
hardware alone will not correct a semantically wrong replacement.
