# Approved P1: lossless offline input preparation

Authority: docs/project/WEEK_ONE_STUDY_INPUT_DECISION_2026-10-20.md and the user's
“Prepare lossless study inputs (recommended)” reply. No inference, installation,
allocation change, protected parent read or registry write. Attempt counters12/0.

Final preparation: revision_2/summary.json and configuration.json. Each of six saved
inputs has original, compact and decoded canonical JSON with SHA256 and exact byte/
character sizes. Source/citation/raw text is unchanged. Real verification candidate
is an AUTHORED feasibility shape, never a model judgment or reference answer.

| Real input | Old source table chars | New envelope chars |
| --- | ---: | ---: |
| Annotation |18319|13552|
| Verification shape |28842|14603|

The511character decoding instructions are separate overhead. Smaller characters do
not establish4096token context fit, which must also accommodate the system message,
chat template/schema treatment and output. Codec is not wired into an inference
path and O1 operation does not automatically qualify it.

Review found table indices depended on original JSON insertion order. Canonical
normalization/sorted traversal fixes this; regression checks encoding from serialized
originals. Initial top-level preparation/source/failure logs are retained, not silently
replaced. The original configuration pins source_at_preparation.py.txt; final config
pins current study_input.py. Other initial issues: invalid CONFIRM fixture and Ruff
line lengths, corrected before final checks.23focused/0.50s,1112full/36.38s, Ruff and
strict Mypy99files pass. No UI change.

Installed tooling: Ollama bundles a native llama-server; its local help bytes are
retained. Upstream documents a tokenization-only endpoint and disabling warmup:
[llama.cpp server documentation](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md#post-tokenize-tokenize-a-given-text).
This documents capability, not proof the installed build has run it. The bounded
count_tokens.py uses only the existing exact installed binary/GGUF, loopback health
and tokenize requests, generation0/warmup disabled; it always stops its owned process.
It cannot call completion/embedding endpoints or download anything. Any failure is
retained without retry. Token counts do not constitute annotation or qualification.

## Actual existing-tool token counts

Token-only measurement completed18.2728seconds: real annotation5009tokens, verification
shape5491tokens, decoding instructions98extra. Therefore4096cannot fit even the
payloads. Ten health checks/seven tokenizations; warmup disabled,0generated tokens/
inference attempts; owned server exit0 and port closed. Exact token arrays and
token_counts.json retained. This is not positive8192fit or model qualification.

Final report/status supersedes preparation-time UNMEASURED fields in immutable
revision_2/summary.json. No current tests repeated for this data-only save.
