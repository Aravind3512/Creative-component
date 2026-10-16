# Authored JSON locator boundary — offline prerequisite

`src/saferev/authored_json.py` implements the next bounded unit in
`outputs/typed_mapping_plan_v1/PLAN.md`, under the retained narrow offline approval.
It receives only caller-supplied synthetic bytes and external manifest, packet,
transform and implementation SHA256 pins. It opens no source paths, URLs, registry,
labels or real/reserved loader; the only implementation file read is its own pin.
Existing packet/method/protocol modules and their saved artifacts are unchanged.

The separately versioned manifest binds each source identity to exact raw fixture
bytes using `authored-json-fields-v1`: exactly `schema_version` and an object
`payload`. Every scalar leaf under payload has one typed object-key/array-index
locator. Every packet SourceField has one exact decoded-string binding. Raw blobs
must cover the packet documents exactly; duplicate identities, duplicate raw blobs,
paths or field bindings fail explicitly. Field presence is checked without casting
numbers, booleans or null into normalized source text. JSON numbers with a fraction
use type `number`; integer tokens use `integer`; neither coerces into the other.
Duplicate object keys, nonfinite numbers, invalid UTF-8 and excessive inputs fail.
Bounds: 1 MB each manifest/packet, 1 MB aggregate raw bytes, 32 sources, 4,096 visited
payload nodes and depth 32 per source, and 1 MB incrementally encoded output.

Saved two exact synthetic raw blobs, canonical packet, manifest/schema and result.
The fixtures are derived only from the existing authored packet, with new raw hashes
propagated consistently through supplied identities/context/prior citations. No real
corpus content was loaded into the new reader. Exact prior ledger/index hashes and
ten prior dependency files are retained in verification.json.

`RAW_HASH_AND_DECODED_JSON_PATH_NOT_RAW_BYTE_OFFSETS` describes provenance accurately:
escaped JSON spelling is retained in the raw blob while field equality uses decoded
characters. Empty containers are not scalar observations. An unbound scalar string
may be observed without becoming a packet field; every supplied packet field still
requires binding. Nothing extracts claim targets, infers meaning, authenticates
publishers or creates operation intentions. AUTHORED_FIXTURE tags and a source hash
cannot prove actual role isolation or that arbitrary supplied content is label-free.

Coordinator code review and boundary checks only, not independent semantic review.
Tests cover four external pins; changed packet/raw bytes; duplicate keys/locators/
field bindings/sources; missing source/field; wrong text/index/type; bool versus int;
finite numeric/null handling; recursive unchecked extras; input/node/depth limits;
escaped spelling and output expansion from less than 20 KB raw bytes past the 1 MB
output cap. Original Ruff formatting diagnostics and initial passes are retained.
No UI change; applicable frozen pilot and in-memory packet/replay/CAP reproduction
checks pass without overwriting saved reports. See exact final check logs.

This verifies a synthetic presence boundary, not the complete metadata method,
source-aware extraction, claim correspondence, full five-method/input freeze,
reference production or Step 2 closure. Next bounded unit: predeclare the authored
selector/geography comparison interface using these bound observations, preserving
unknown status/namespaces and avoiding semantic operations; time/value and target
correspondence follow their own gates. Current real-source context, exposure,
identity, mirror and coverage shortfalls remain unchanged.

Final verification: 157 focused tests (0.68s), full 782 tests including retained
count regressions (19.14s), whole-repository Ruff no-cache, strict Mypy 58 source
files, frozen pilot and all three exact in-memory reproductions PASS.
