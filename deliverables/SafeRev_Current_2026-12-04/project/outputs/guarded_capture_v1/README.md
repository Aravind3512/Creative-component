# Step 2.4 — Bounded capture with durable transport evidence

capture_guard.py wraps the unchanged frozen worker for one four-source cycle. It
requires externally pinned config/collection/implementation hashes, a fresh store,
four request attempts, no retries/redirects and an explicit UTC/window/wall limit.
It forwards only exact configured public endpoint/filter requests. No source
parsing, model call, claim change, signup or credential operation occurs.

Before dispatch it retains a transport pending receipt linked to the worker's unique
pending attempt ID. Transport chunks are fsynced before HTTP decoding. Decoded worker
bodies and transport bodies have distinct hashes/layer labels. Exhausted streams do
not establish complete feeds. Byte/time exhaustion stops further dispatch; partials,
errors and interrupted attempts remain. A process interruption preserves transport
partials even when the worker's buffered decoded bytes have not yet been persisted.
Interrupted worker rows retain conservative charge and a pointer-by-attempt-ID to
the transport evidence. Existing stores cannot be silently retried or overwritten.

Six focused tests cover successful binding, failed partials, process interruption,
byte exhaustion, real wall deadline and repeat/pin denial. Full suite: 601 pass in
16.62s; Ruff no-cache and strict Mypy (49 files) pass. These are additional boundary
tests; existing worker/decoder/registry coverage was reused.

First real cohort: outputs/collection_v1/seq3-intake-20261014T051154Z/.
Window: October 14 05:11:54–05:14:54 UTC (Chicago October 14 00:11:54–00:14:54).
Four approved root-endpoint GET attempts, each HTTP 200; 4,453,873 decoded bytes and
411,190 compressed transport-body bytes retained. Both layers' hashes and attempt
bindings verified with logged metadata-only access. Original raw/frozen data is
separate. No CAP body followups or additional static download occurred. Fresh source
text was not displayed to the chat agent. Membership/policy result is a separate
receipt; capture success alone grants no eligibility, reservation or quota credit.
