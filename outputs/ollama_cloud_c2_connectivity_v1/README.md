# C2 authored-only cloud connection — terminal authentication failure

Actual2026-10-22T05:59:14Z: one approved cloud annotation request via local Ollama
relay/gemma4:31b-cloud returned HTTP401 Unauthorized in0.103647seconds. Exact25byte
raw rejection retained; no validated annotation or verification dispatch. C2 is
FAILED_STOPPED. Actual qualification14/study0, unchanged caps16/88/104. No retries,
extra charges purchased, downloads, account changes, real captures or replay.
Token/billing usage unavailable. This does not measure Gemma inference speed/accuracy.

Before dispatch: focused40pass2.88seconds, full1192pass39.77seconds, Ruff no-cache,
strict Mypy106files, CLI help smoke and maintained diff pass. Deterministic tests
cover malformed/capped/wrong-ID/HTTP/timeout failures, raw retention, stage/terminal
resume, duplicate/extra/interrupted reservations, stale permit/input/config/pin and
expired deadline. No UI changed. Actual CLI terminal resume1.78seconds returned the
same failure with byte-identical SQLite and no network/counter writes. All21old tables
and first13attempts compare equal to before_c2.sqlite. before/after backups retained.

Generic backend flag remains unresolved because HTTP401 lacks done:true; a separately
supported auth rejection/completion receipt is required before any later dispatch.
Do not stop the user-owned daemon, rerun C2 or consume its unused slot. Actual requests
and responses are separate from mock tests. Model agreement/valid JSON would not be
independent accuracy even if authenticated calls had completed.

Reproduce terminal result from repository root (no generation for terminal C2):

```sh
.venv/bin/python scripts/run_cloud_c2.py --database outputs/week_one_qualification_v1/research.sqlite --manifest-sha256 242b8219ba2571490e8cda929b41477c952e5db4166d97500939682c0bd4b18c --result outputs/ollama_cloud_c2_connectivity_v1/result.json
```

Current blocker/action is canonical STATE/worklog. Proposed next protocol:
docs/project/OLLAMA_CLOUD_AUTH_DECISION_C3_2026-10-22.md. Sign-in is user-performed;
no credential values belong in source, logs or chat. C3 is not approved by this README.
