# Proposed schema-bound runtime qualification

Status: **PROPOSED — explicit approval required before a new experiment**.
The prior approved protocols are terminal FAILED_STOPPED. Execution status remains
in the canonical worklog/state. This document does not reset or grant attempt budget.

## Measured problem and tested preparation

The 180-second run received its response after 90.35 seconds but stopped at 256 generated
tokens inside a long explanation. Waiting longer cannot complete that response.
The existing schema allowed 2,000-character explanations despite a short-reason prompt.
Raw output/failure remains in outputs/week_one_timeout_v1/.

An additive response-contract adapter is now implemented and tested OFFLINE. It
keeps original decisions/verdicts, restricts reasons and verifier limitations to
80 characters each, and bounds operation/preservation lists by supplied claims (at most four per side).
Disjoint additions and removals remain expressible: the operation bound is the sum
of both input inventories, at most eight; this may still exceed the token budget.
IDs are constrained to supplied prior/candidate IDs (at most 160 characters each), not
reference answers. It passes a narrower schema to the provider and rejects violations
after raw retention. It never trims, repairs, retries or changes source evidence.

The shared parser/model/native/worker bytes remain unchanged. This avoids invalidating
admitted-view custody pins and historical interfaces. Configuration explicitly adds
the new response-contract version/code hash. Mock transport and deterministic-worker
tests pass; these do not establish live decoder support, speed or semantic accuracy.
The new schema might still fail under 256 tokens. No success guarantee is made.

## Exact proposed experiment

- Reuse the exact two packets, same order, from the previous recovery. This is an
  explicit repeat under a NEW response contract, not new independent coverage.
- Same installed qwen3:4b digest, temperature 0, context 4,096, generation cap 256,
  timeout 180 seconds, job limit 365 seconds, input cap 20,000 characters and zero retries.
  Verify actual installation before dispatch. No warm-up or concurrent code checks.
- At most four new calls: LLM annotation and separate LLM verification for each packet.
  Preserve raw outputs, decisions/disagreements, failures and timings. Reviewer
  still receives original evidence and candidate facts without annotation reasoning.
- Cumulative **11qualification /93study /104total**, preserving all seven old reservations.
  This reallocates one currently unused study reservation. At most 90 planned study
  calls for 12 authored plus up to three real cases still fit; no study starts before qualification
  and method/input/runtime freezes. Original research quotas remain unchanged.
- Both cases must complete valid stages within declared job limits. A valid disagreement
  or rejection can qualify operation; it cannot establish correctness. Malformed,
  output-limited, timed-out, interrupted or incomplete-stage cases do not qualify.
- Stop immediately on the first failed case; never dispatch case 2 after case 1 fails.
  No further retries, substitutions or extensions. Establish backend completion before
  another request. Model output never grants execution; only external permits into
  isolated LOCAL_RESEARCH catalogs may enable guarded replay.
- Before any live call, implement/test an additive immutable ledger amendment with
  a distinct experiment identity; preserve old contracts/manifests/attempts. Freeze
  final configuration after this code check. The proposal's configuration is a
  review reference, not an execution manifest. Adapter/source packets are concrete:
  outputs/native_response_contract_v1/protocol_proposal.json.

Four 180-second calls imply at most 12 minutes nominal client waiting, not guaranteed
server time. No automatic model downloads, hosted charges, provisioning or extra
resource commitments. The 24-active-hour plan, 20-hour feature cutoff, fixed deadline,
five-hour study estimate and 1.5-hour contingency remain; actual historical active total
is unknown. All W1–W7 acceptance gates remain.

If not approved, continue packet/worker integration without model calls. If approved
but qualification fails, preserve that result and stop this protocol; unused capacity
is not permission for another experiment. Negative semantic findings remain reportable,
but an unqualified runtime prevents claiming the full week-one release complete.
