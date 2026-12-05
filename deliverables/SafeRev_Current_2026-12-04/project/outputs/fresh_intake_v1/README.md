# Step 2.4 — Receipt-bound structural intake checkpoint

This verified partial boundary connects capture receipts to metadata screening.
It does not close Step 2.4, reserve records or grant real-data quota credit.

`src/saferev/fresh_intake.py::inspect_fresh_capture` logs structural access before
receipt/raw integrity binding and again before carrier/source decoding. It calls
the existing frozen worker's separate receipt validator, checks the externally
pinned canonical config and four-source endpoint contract, and returns metadata
nodes, original receipt values, material hashes and issues. It makes no network,
model or claim call. Exposed evidence folders cannot be adopted as fresh stores.

IPAWS nodes retain source identity, explicit originalMessage pointer, derived UTF-8
body hash and parent envelope provenance. Invalid rows/encoding conflicts remain
issues without erasing later rows. NWS indices remain metadata with missing CAP-body
receipts. They reuse the validated carrier envelope; a fallback JSON parser cannot
silently bypass its UTF-8 contract. GTFS config static-version assertions are not
accepted as evidence; unknown context stays unknown. WZDx declared version, event
clock/content keys and complete spatial candidate scope remain separate. Unsupported
versions/errors survive as issues. Raw envelopes remain separate non-version nodes;
sharing one envelope does not merge unrelated entities.

Every produced version retains an unresolved membership and policy/context gate.
The function cannot assign or authorize semantic access. Source policy/schema,
IPAWS use context, GTFS static compatibility and complete component checks must be
accepted with evidence before later reservation. The metadata index functions
screen these nodes against the complete prior registry; temporary integration tests
show that exposed overlap and tied WZDx event-clock conflicts never gain reservation.
Local access logs are not enforced model-role isolation or source authentication.

21 focused tests use mock transports and temporary stores only. The full suite
passed 562 tests in 13.92s, including existing Streamlit AppTests. Ruff no-cache,
strict Mypy (45 files), diff and original frozen pilot checks pass. All 486 protected
baseline files remain unchanged; packet/replay/CAP reports and evaluation/capture
freezes reproduce. No original report was overwritten. See verification.json.

Next: evidence-backed source policy/context acceptance and the pinned end-to-end
collection/grouping manifest before Step 2.5. No fresh capture, assignment, real pair,
reference or model output was produced. The future method/input-transform freeze
still gates reserved silver references, as selected by the user. The approved static
GET budget remains consumed; do not repeat it.
