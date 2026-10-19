# Approved180second experiment: failed and stopped

Same two packets were explicitly approved under180second timeout/job365 with
context4096/output256. Original six reservations and previous protocol records
remain in the SAME research.sqlite. before_amendment.sqlite preserves its prior state.
Distinct immutable experiment identity permits this authorized repeat only.

Case1 returned a complete HTTP/Ollama envelope with done:true and done_reason:length;
its model JSON content is unfinished. Raw1640bytes retained before parsing, exported
exactly as case_1_raw_response.json, with1924input/256generated tokens observable.
Gateway rejected output limit; no JSON repair, verification or application. Case
UTC90.386s/monotonic90.394s. This is not a timeout under the new180second bound.
Owned server reported slot idle and truncated=0 (input), then was stopped.

Case2 was NOT dispatched because the approved protocol stops on first failed case.
Seven cumulative reservations, zero study calls. All old/new catalogs unchanged;
no semantic accuracy established. Study/runtime gate remains closed. Unused budget
is not permission for another experiment. No tests/typechecks ran during inference.

Inspect manifest/sidecar, raw response, result, summary, preservation and exact
server log. Never rerun this failed experiment automatically. Full release still
requires qualified model operation, real admission and allW1–W7acceptance gates.
