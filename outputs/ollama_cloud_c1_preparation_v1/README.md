# C1 offline cloud preparation — actual software evidence

Approved C1 delivers a separate MockTransport-only request/response adapter for the
existing signed-in Ollama cloud relay route. It cannot make a live HTTP request.
Actual model calls0, uploads0, downloads0, charges0; qualification/study13/0 unchanged.
This is mocked software evidence, not account access, model qualification or accuracy.

Final checks: focused55passed in2.50seconds; full1178passed in35.85seconds;
Ruff no-cache pass; strict Mypy105files pass. No UI was changed; existing UI tests
are included in the full suite. Maintained diff check is recorded before checkpoint.

The adapter preserves full lossless inputs, source-bound candidate facts and raw
responses before strict parsing. It rejects unknown IDs, model substitution,
incomplete/capped JSON, tools, malformed output, reference/reason leakage, oversized
inputs/responses and live transports. Failure paths do not repair or retry. Mock
HTTP failures and interrupted partial raw streams are retained. The existing domain
worker still rejects this provider; actual admission/worker integration is unfinished.

configuration.json pins implementation/dependencies/schemas/library versions. The
mock requests/raw records are explicitly simulated; never use mock answers as
reference annotations or disclose them to a later proposer. c2_authored_input.json
is the fixed source-only authored input for the proposed separate C2 diagnostic.

Review fixes: corrected test fixture DEFER/preserve inconsistency without weakening
native validation; corrected the expected bounded streaming prefix; corrected a
mistyped focused-test filename and an explicit NativeReview import required by
strict Mypy. Initial failed logs are retained. Final metadata also hashes schema,
parser, bounded HTTP and verifier-fact dependencies; earlier passing suite/config
are retained as before_dependency_pins files, followed by a new full passing suite.

Unqualified: actual sign-in/API access, Gemma token fit, provider option enforcement,
immutable remote weights, cloud latency and actual two-stage real outcomes. No
server-enforced grammar is assumed: official Ollama cloud documentation says cloud
structured outputs are unsupported. Host validation remains mandatory.

Next decision: docs/project/OLLAMA_CLOUD_CONNECTIVITY_DECISION_C2_2026-10-22.md.
C1 does not authorize its actual calls or real-source cloud delivery.
