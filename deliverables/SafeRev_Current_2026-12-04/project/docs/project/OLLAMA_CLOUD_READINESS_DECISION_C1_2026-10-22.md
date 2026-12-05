# Decision C1 — prepare the supplied Ollama cloud route for SafeRev

Version: `ollama-cloud-readiness-c1-preparation`. Proposed; approval/execution status
belongs only in STATE/worklog. This card is not inference or study authority.

## The concrete first decision

Recommended: authorize offline preparation of a separate SafeRev cloud adapter for
the existing signed-in Ollama relay at http://127.0.0.1:11434/api/chat, targeting the
Gemma4 31B cloud model associated with the user's Codex selection. No sign-in, API-key
creation/extraction, account changes, model download or installation is included.
Keep the current local Qwen gateway, frozen Q2 inputs/code and saved evidence intact.

Codex configuration names gemma4:31b:cloud. Official Ollama library lists
`gemma4:31b-cloud` for the relay; direct cloud inventory lists `gemma4:31b`, descriptor
`221b330d11a8` at audit time. These identifiers are route-specific, not interchangeable
strings. The descriptor is provider metadata, not an immutable local GGUF SHA-256.
Preparation must make the selected route/model explicit and refuse silent fallback.

This phase permits **zero inference calls, source uploads, charges and attempt-limit
changes**. It uses authored/mock transport checks only; it does not establish account
inference access, speed or semantic quality. No real, protected or reserved content
is sent anywhere by preparation. Actual cloud data delivery, included-cost constraints
and a fixed qualification allocation require a separate concrete proposal afterward.

## What preparation must make reviewable

- Explicit, separately versioned provider/model/endpoint configuration; no silent
  inheritance from Codex, no secret values in code/UI/artifacts, no credential scraping.
- Cloud-compatible chat framing. Do not carry Qwen-specific raw prompt/tokenizer
  claims into Gemma. State what full-input/context and output bounds can actually be
  verified; retain unknowns instead of claiming exact token fit without evidence.
- Ollama currently documents cloud structured outputs as unsupported. Put the
  response schema in the prompt and validate the returned JSON strictly in SafeRev;
  retain raw bytes before parsing, reject invalid/unknown IDs and never repair/retry
  until agreement. Host schema and execution guards remain unchanged. No claim that
  prompt-only JSON is guaranteed, and no assumption that local generation options
  are enforced by the cloud service without verification.
- Mocked checks for correct route/model, malformed/refused/truncated responses,
  timeouts, output-byte bounds, raw retention, no fallback/retries and no state apply.
- Required focused/full tests, Ruff, strict Mypy and maintained diff checks for code
  changes; UI smoke only if UI changes are necessary. Existing feature ownership
  stays in model_runtime; no frontend redesign or service installation.
- A later finite qualification proposal specifying the actual route, account/access
  prerequisites, permitted data, request/token/time bounds, case/configuration pins,
  stop rules, counters, cloud revision limits and recorded measurements. No cloud
  dispatch before that proposal is approved and its prerequisites pass.

Planning estimate:45–75active minutes for this offline preparation and checks,
not measured completion time. Historical cumulative active time is UNKNOWN; reforecast
before a long implementation unit, preserving the24hour plan/20hour cutoff and fixed
October25deadline. This card grants no extension or acceptance waiver.

## Existing limits and later decisions remain intact

Actual13qualification/0study, ceilings16/88/104. Only three numerical qualification
slots remain, and stopped Q2 capacity is not a new experiment. A later two-case,
two-stage four-call protocol would need an explicit new allocation decision, such
as17qualification/87study/104total; that example is NOT approved here. No counters
reset. Study dispatch and real-model domain-worker/replay changes are outside C1.

## Alternatives

1. Direct cloud API preparation instead: https://ollama.com/api/chat with the exact
   inventory model ID. Official docs require an API key; no OLLAMA_API_KEY binding
   is present in the current process. Do not ask the user to paste a key into chat
   or read credential stores. Use an approved secret binding if this route is chosen.
2. Keep SafeRev local-only. The existing timeout remains unresolved; no new local
   resampling is authorized and full week-one acceptance remains unmet.

## Sources checked October22,2026

- https://docs.ollama.com/cloud — relay/direct routes, route-specific names and existing-app sign-in.
- https://docs.ollama.com/api/authentication — local relay sign-in and direct API authentication.
- https://docs.ollama.com/capabilities/structured-outputs — cloud structured-output limitation.
- https://ollama.com/library/gemma4/tags — relay model tag.
- https://ollama.com/api/tags — direct public model inventory; no account or inference proof.
- Local findings: outputs/ollama_access_check_2026-10-22/metadata.json.
