# Runtime decision after the approved recovery stopped

Status: **APPROVED** by the user: “Approve bounded 180-second experiment”. The accepted recovery stopped after
its first case timed out. Case2 was not dispatched. Six qualification reservations
are consumed, study0; all failures and raw evidence remain. Execution status stays
in the canonical worklog/state.

## Evidence and limitation

The4096/256 run consumed90.136gateway seconds with zero received response bytes.
The owned server recorded1924prompt tokens, active generation, then cancellation,
slot release and idle; truncated=0. This supports testing a longer deadline, not a
claim that a longer deadline will succeed. No tests/type checks overlapped inference.
The failed output is unavailable; partial log progress is not a semantic answer or
complete token accounting. Existing M1/8GiB runtime remains unqualified.

## Approved local experiment

- Reuse the two exact approved recovery packets without editing source bytes or
  selecting by semantic performance. The first is an **explicit repeat under a
  changed timeout**, not a new independent case; original failure remains counted.
- Pin a new experiment manifest/configuration: same qwen3:4b digest, context4096,
  generation256, temperature0, input cap20000characters, retries0; timeout changes
  from90 to180seconds. Job bound365seconds for two stages. No software checks
  concurrent, no warm-up or hidden model calls, no model download.
- At most four new calls, one annotation and one separate verification per packet,
  in the same fixed order. Both cases must finish valid stages within declared
  limits. Valid disagreement may qualify operation; it does not prove accuracy.
- Revise cumulative ceilings explicitly from9/95 to **10 qualification /94 study**,
  keeping **104 total** and all six old reservations. Preserve old contracts and
  manifests; append a new operator-authorized revision and experiment identity.
  This requires new guard tests: do not weaken the existing no-resampling key.
- Stop on the first failed case. No further retries/case changes or extensions.
  Resolve server completion before another request; retain interruption and raw
  bytes before parsing. Do not dispatch case2 when case1 failed.
- Keep12authored+up to3real study cases; at most90planned study calls. A180second
  timeout raises nominal study waiting to4.5hours, excluding setup/checks. Reforecast
  the study phase from3 to5active hours using2hours of the original3.5hour contingency.
  Remaining contingency1.5hours;24hour total and20hour feature cutoff remain. This
  is an estimate, not proof of available execution time. Total actual active time
  remains unknown across earlier availability gaps.
- If qualified, freeze methods/input/runtime before study. No W1–W7 acceptance
  condition or original benchmark target is waived. Real admission remains required.

## Resource alternative

Prepare a resource request from these measured needs instead of more local inference.
Hardware, GPU memory, permitted runtime, access, storage and model availability must
be confirmed. No request sending, provisioning, hosted charges, credentials changes
or model installation is authorized. A supplied machine still needs a separate
pinned runtime qualification; more hardware is not proof of correctness.

Continue authored software and safe development admission alongside preparation. The
existing failed recovery is terminal and must never resume automatically. This authorizes the bounded new experiment after tested guard/configuration pinning,
not another project tracker or revised completion claim.
