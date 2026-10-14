# Registry race correction — October 14, 2026

Fixes Astra finding 1 from outputs/code_review_20261014/ASTRA_REVIEW.md. Original
review, reproduction and actual intake evidence remain unchanged. This is an
additive working-code amendment, not a rewrite of the frozen worker or protocols.

Membership now pins the ledger before registry-dependent screening. Its final
structural audit append performs a compare-and-swap under the registry lock and
returns the resulting digest while still locked. Ingest compares against exactly
that head. An intervening writer at either gap therefore aborts before membership
versions/assignments are added, retaining pending/failure evidence. The caller must
explicitly resume with a complete current index; no automatic retry or balancing.

GroupRegistry.ingest_with_receipt returns components, digest and assignment count
under the commit lock. Existing ingest callers retain the list-of-components API.
Membership builds its result/index for that committed snapshot, rather than reading
counters or the digest after another writer may have advanced it. Later writes can
make the index stale; the existing exact-coverage loader rejects that stale index.
This does not make filesystem writes/index publication a crash-atomic transaction.
Interrupted post-commit index publication still requires explicit recovery.

Three regressions cover second writers after screening, after the guarded audit,
and immediately after commit. The first two abort without fresh versions or
assignments, and retain failure receipts. The last retains accurate commit metadata
and detects a stale index at the next read. The new tests reuse existing development fixtures, including already-exposed WZDx
bytes, with mocked transport and temporary stores; they are not fresh quota data. The original historical race reproducer
now stops with the expected stale-access error; its original source/log remain.

Checks: 36 focused tests; 621 full tests (15.73s), including existing AppTests;
Ruff no-cache; strict Mypy51 files; diff checks; frozen pilot; in-memory saved
packet/replay/legacy CAP reproduction. No UI change/browser or live request/model
invocation. No independent Astra re-review was performed in this run. Verification,
source before/after hashes, patch and preservation receipt are alongside this note.
The patch uses zero context (git apply --unidiff-zero) to avoid whitespace-only
context diagnostics; verify exact parent/source pins before applying it.
Exact v1 encoding/salt/domain function source matches the parent snapshot.

Two compression findings remain open; four-root live collection stays on hold.
No actual registry, index, capture or classification was rewritten. Coverage quotas
and reference-method freeze dependencies remain unmet. Step2 is incomplete.

The separately approved NWS window expired at18:00UTC without execution. Original
cards remain unchanged; the working dependency changes also invalidate their pins.
Do not renew/extend/re-pin those cards silently. A future run requires an additive
current contract and explicit approval of a new window within its chosen bounds.
