# Approved bounded runtime recovery — October 18, 2026

The user explicitly approved this amendment: “Approve this bounded recovery proposal”.
This authorizes its bounded implementation and dispatch after the preconditions below;
it is not another tracker. The user reaffirmed the FULL week-one release target.
Status remains in STATE.md and the canonical worklog. Original failures and research
targets are unchanged.

## Evidence and constraint

The four frozen qualification cases consumed five reservations: three annotation
ReadTimeout failures and one complete annotation/verification pair with a rejected
proposal. The two-case gate failed. Source index0 was valid in the complete pair's
input despite verification claiming otherwise. Availability/suspend gaps and concurrent
checks confound timing; no warm-start or calendar-throughput claim is established.

Three reservations remain under the current qualification cap of eight. A clean
qualification of a revised runtime needs two NEW two-stage cases (four calls).
The proposal therefore needs explicit permission to reallocate one of the existing
104 total attempts; it does not silently reset earlier consumption.

## Exact amendment proposed

- Qualification ceiling: **9**, including all five existing reservations.
- Study ceiling: **95**, preserving the **104 overall ceiling**.
- Two additional fixed authored cases; at most four additional calls, no retries.
  Both must return valid annotation and separate verification in the new runtime.
  The prior complete pair is retained but does not qualify this revised runtime.
- Study: keep all **12 authored cases**, select up to **3 eligible real pairs**
  deterministically before performance inspection, giving at most15cases/90calls.
  At least one real admitted pair is still required for the full release. The original
  four-source benchmark targets remain unchanged; the fourth possible week-one pair
  is outside this bounded study, not erased from evidence.
- Existing qwen3:4b digest, temperature0, timeout90, zero retries and serial dispatch
  remain. Proposed development configuration: **context4096, generation256**.
  This is a working-memory/short-output hypothesis, not a measured speedup promise.
  Preserve the old interface/configuration and all its evidence.
- New versioned gateway must explicitly explain source indices as a zero-based list,
  request concise reasons, retain raw outputs and host-bound evidence, and reject
  truncation/incomplete responses. Do not repair the earlier verification answer.

Exact source packets, hashes and proposed configuration:
[proposed_inputs.json](../../outputs/week_one_runtime_recovery_proposal_v1/proposed_inputs.json).
Case1 has unchanged MONITOR instruction; case2 changes PREPARE to EVACUATE, with
stable authored geography/time. These are runtime cases, not real sources or
independent semantic accuracy evidence. No external execution permits were issued.

The existing configuration validator intentionally rejects the proposed context/interface.
After approval, implement the new version and additive budget revision, test frozen
legacy behavior and cumulative counts, run required checks, and pin the resulting
code/configuration before calls. Never overwrite the original manifest or initialize
a replacement ledger. Retain the original cap record and append the approved revision.

## Preconditions and stopping rules

Resolve the last request's completion with fresh process/server evidence. Do not reuse
an earlier idle log. Use the installed local server only, temporarily; no downloads,
charges, permanent services or changes to unrelated applications. During the four-call
batch do not run tests/type checks alongside inference. Record UTC and monotonic
intervals and observable model metrics separately; sleep/availability interruption
remains an interruption, not a zero-time operation. Retain a single fixed case order.

If either new case fails, preserve the failure and stop this recovery protocol without
extra calls, altered cases or budget extension. If both pass, freeze the chosen runtime
and study inputs/methods before studying admitted development evidence. Full release
still requires W1–W7, real admission, recovery checks and verified GitHub persistence.
This amendment cannot guarantee the local runtime will qualify.

## Approval (supersedes the original requested decision)

Approved: **9 qualification / 95 study / 104 total**, two new fixed cases and
versioned4096/256 development configuration. Existing failures remain counted.
Implementation and qualification results belong in the canonical worklog/state.
