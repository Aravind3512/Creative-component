# Authored scoped input/prior-state boundary — narrow offline prerequisite

Human explicitly approved the narrow offline method/input-transform prerequisite
extension. This unit implements **only the authored packet boundary** in
`src/saferev/scoped_packet.py`. It uses existing scoped claim/source context types
and never loads real/reserved source paths, invokes models, extracts claims, writes
registry state, executes claims or selects a runtime.

The packet binds its exact current/direct/bounded-older/prior-provenance document
set, retains complete/partial/unknown prior-inventory status and scope/time gaps,
and checks prior citations against indexed supplied fields. It rejects duplicate
claims/documents, native-version conflicts, missing-source contradictions, current
version leakage into prior state, unchecked-copy extras and any execution flag
except literal false. Returned bytes are detached/immutable and externally hashed;
prior-state hash includes the full scoped snapshots and inventory uncertainty.
Serialization is canonical and bounded during encoding; reading checks the external
packet hash, source transform file pin, schema and canonical byte identity.

AUTHORED_PACKET.json is synthetic, not collected source or silver. The transform
pin detects file drift; it is not a complete runtime/dependency freeze. Supplied
field-to-raw derivation, source authenticity, role isolation and semantic entailment
remain unverified. A caller-supplied COMPLETE fixture inventory is an authored
assertion, not measured real-world completeness. No production/reserved mode exists.

Checks: 103 focused packet/claim-contract tests, full 728 tests including prior
count regressions, full-repository Ruff no-cache, strict Mypy 55 source files, frozen
pilot and exact saved packet/replay/CAP reproduction PASS. Retained initial Ruff
line-length diagnostic and initial 23-test pass. Review found the draft freeze
discarded unknown unchecked-copy extras by dumping first; direct recursive instance
validation fixes that, with top-level/nested regressions. No real packet used the
draft. Review was by the coordinator; independent closure is not claimed.

Next prerequisite: implement/review the authored preserve-all method boundary,
retaining INACTION as an unsupported semantic judgment rather than PRESERVE. Full
method/input freeze, real extraction/mapping, all runtime/role manifests, source
coverage and two isolated reference passes remain open. Do not advance Step 2.6.
