# Step 2.5 — Proposed bounded NWS CAP-body collection

The worker and immutable proposal are ready; no body endpoint request is authorized
or has been made. Existing permission covers four root source endpoints. This card
adds only single-resource CAP URLs explicitly advertised in the pinned NWS index.

- Window: October 14, 2026, 12:00–18:00 UTC (7 am–1 pm America/Chicago).
- At most 64 GET attempts, no retries or redirects, no credentials/model/claim calls.
- 5,000,000 bytes per response; 64,000,000 conservative transport-byte charge and
  independently bounded decoded-byte charge; at most 180 wall seconds.
- Accept application/cap+xml and request identity encoding. Supported unexpected
  gzip/deflate responses expand under explicit bounds; unsupported/truncated forms
  remain failures with transport evidence.
- Selection: source-advertised current/reference URI fields only, UTF-8 byte sort,
  deduplication retaining duplicate provenance, first 64. No URL reconstruction,
  text/semantic selection, quota balancing or split preference.
- 64 selected URLs, 397 omitted URLs, zero rejected URI-provenance entries. Complete
  advertised/omitted provenance is retained in the proposal. The bounded index is
  not a complete-feed or currently-active-at-body-retrieval guarantee.

nws_body.py preserves fsynced controller/request/response/interruption receipts and
transport partials before decoding. Known complete byte counts release reservations;
uncertain transport/decode failures retain conservative budget charge. The card pins
one fresh store so another output path cannot repeat the request budget. Existing
stores, expired windows, changed implementation/dependency pins or altered URI
selection fail without new requests. URI validation rejects redirects to other hosts,
credentials, query/fragment additions, reserved index routes, traversal and controls.

The original parent index is seq3-intake-20261014T051154Z; the proposed body window
is explicitly later and the controller rejects a parent older than its declared
24-hour bound. Parent raw/source data remain unchanged. Approval must create an
additive approved card retaining this proposal's hash; do not edit the proposal or
silently extend its window. Its card SHA256 is in proposal_pins.json.

Capture remains source-only raw intake. Typed direct-body binding/index attachments,
complete current exposure screening and assignment are required before semantic
access or quota credit. None is implied by HTTP success. Reserved reference production
also waits for the future method/input-transform freeze. The exposure-index pin in
the proposal is a recorded snapshot; later admission must use the complete then-current
registry. No reference labels or Step 3–4 work is authorized.

Eight focused tests cover the new integration/resource risks. Full suite 611 passed
in 16.57s; Ruff no-cache and strict Mypy (50 files) pass. Existing decoder/worker tests
were reused. All current source/evidence and original frozen inputs remain intact
apart from the already documented working registry/test changes.

Official API grounding: NWS documents CAP products as an alternative to its JSON
representation and lists application/cap+xml as the CAP media type. This supports a
separate product-body request rather than treating index JSON as CAP XML.
[Alerts Web Service](https://www.weather.gov/documentation/services-web-alerts),
[API Web Service](https://www.weather.gov/documentation/services-web-api).
