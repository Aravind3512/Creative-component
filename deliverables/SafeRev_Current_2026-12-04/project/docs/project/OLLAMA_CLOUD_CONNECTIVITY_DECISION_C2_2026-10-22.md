# C2 — Authored-only Ollama cloud connection diagnostic

Version: `ollama-cloud-authored-connectivity-c2-v1`. Proposed after approved offline
C1; approval and execution status belong in the canonical STATE/worklog.

## Decision requested

Approve implementation of a separately bounded actual dispatcher and **at most two
cloud generation calls**, using the existing signed-in Ollama relay and included
account access only. No purchase, subscription change or additional metered charge
is authorized. If access requires payment, sign-in changes, a model pull or account
changes, stop and report. C1 itself remains mock-only.

This is the next smallest test of SafeRev's project connection, not a real-data study
or full model qualification. Alternatives: keep the tested offline preparation only;
or provide an explicitly approved different endpoint/account route later. Recommended:
C2, with the following finite bounds. No actual call occurs before approval.

## Fixed data and runtime

- Exactly one already-authored NWS fixture. Frozen source-only input:
  `outputs/ollama_cloud_c1_preparation_v1/c2_authored_input.json`, SHA256
  `7247c441792318d4c7fe104e564d9e6447fc368be5ace60bc68d40516e2232ee`.
  This is controlled authored evidence, not a real capture or independent coverage.
- LLM annotation receives only that packet and scoped extraction. Separate LLM
  verification receives original evidence and the actual candidate facts, without
  annotation reasoning, host verdicts, saved model/reference answers or mock returns.
- Relay: `http://127.0.0.1:11434/api/chat`, model `gemma4:31b-cloud`; canonical cloud
  inventory ID `gemma4:31b`. Pin C1 request/response configuration and dependency
  hashes from `outputs/ollama_cloud_c1_preparation_v1/configuration.json` in the new
  immutable C2 manifest before dispatch. Never silently substitute a provider/model.
- Standard chat schema instructions and strict host JSON validation; no assumed cloud
  server grammar support, Qwen raw framing or Qwen token-count proof. Public model
  descriptor is not an immutable weights pin. Cloud token fit, option enforcement
  and performance are unqualified until observed; record missing usage as unknown.
- Request temperature0, generation cap512 tokens, maximum encoded input20000characters,
  full request64000UTF8bytes, retained response1000000bytes, content16384bytes.
  No silent truncation. Two calls imply at most1024 requested generated tokens;
  this is not a guarantee of server-side enforcement or billing measurement.
- Each call timeout180seconds; whole two-stage case365seconds after preflight.
  Optional at most3 read-only local metadata GETs, each5seconds/1MB. Maximum
  nominal aggregate client waiting380seconds; it does not bound unresolved remote
  compute after a timeout. Run one call at a time; no concurrent model calls/checks.

## Dispatch, accounting and failure behavior

Create a distinct immutable C2 identity, externally approved nonapplying permit,
configuration/input/implementation pins, and durable reservation before each dispatch.
Existing thirteen qualification reservations remain intact; C2 can reach at most
fifteen. **Caps16qualification/88study/104total do not change.** Old Q2 and other
terminal experiments remain stopped; C2 is not their resume or reuse authority.
No study dispatch is authorized. No application permit or catalog write is authorized.

Persist raw bytes before parsing, including failures; no retries, resampling, repair,
format stripping, fallback, extra cases, pulls or installations. Stop on the first
operational failure. A schema-valid but host-rejected candidate may receive separate
verification, as in approved O1; rejection remains nonexecutable. Wrong IDs, malformed
JSON, incomplete/length stops, substitution, HTTP/auth/limit errors or timeout fail
operational completion and prevent remaining dispatch. Valid disagreement is a
completed judgment, not accuracy. Preserve both model and host decisions.

After timeout/interruption, mark backend completion unknown and stop subsequent
inference until supported completion/termination evidence exists. Do not kill the
user-owned daemon or claim a client disconnect canceled remote work. Completed stages
resume from retained artifacts with zero redispatch. Deterministic interruption,
duplicate reservation, stale permit and refusal tests precede actual calls, followed
by required full checks and private checkpoint. C2 implementation/checks estimate
60–90 active minutes; this is a forecast, not an extension or completion promise.
Historical total active time remains unknown; fixed deadline/budgets do not reset.

## Meaning of the result and later steps

Passing requires one valid annotation and separate verification within bounds with
raw responses, observable identity/usage/timing, host disposition, persistent counters
and no catalog mutation. Passing confirms only this authored cloud connection and
contract. It does not prove semantic accuracy, real-data suitability, full two-case
qualification, study readiness or original project completion.

After C2, separately decide real selected-view cloud delivery and the actual domain
worker bridge, then fixed real qualification. A later four-call/two-case plan cannot
fit the remaining single qualification slot and would need an explicit allocation
amendment; do not infer it here. Preserve all failures rather than changing criteria
to obtain a pass. No real/aggregate/protected/reserved input is sent under C2.

Official routing and auth: [Ollama cloud](https://docs.ollama.com/cloud),
[authentication](https://docs.ollama.com/api/authentication),
[cloud structured-output limitation](https://docs.ollama.com/capabilities/structured-outputs).
