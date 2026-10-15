# Retained NWS context provenance — October 15, 2026

Step 2.5 continuation after the context-gap audit. This inventory examines **73
pinned acquisition metadata files**: 71 JSON files and two read-only capture
databases. Pins come from the previous audit's committed preservation inventory;
structural ACCESS events precede parsing. Raw CAP/JSON bodies, static ZIPs and labels
are not interpreted. No collection/model request, context resolution, readiness
promotion or quota credit is granted.

## Concrete findings

| Retained evidence | Observed scope | Consequence |
| --- | --- | --- |
| Approved NWS body card and 64 receipts | 64 selected advertised URLs, 397 omitted; deterministic sorted-prefix selection; every selected URL has a retained HTTP 200 receipt | The acquisition completed its finite plan. This does not establish that the selected URLs include all relevant related messages. The 397 omitted URLs are not automatically 397 missing required references. |
| Body receipt completeness | All 64 explicitly retain `capture_completeness=UNKNOWN` | Successful transport does not supply a complete related-unexpired message set. |
| Two root NWS configurations and receipts | `/alerts/active`, with one retained NWS receipt in each bounded cohort; no history-completeness assertion | Active snapshots are not complete historical related-message inventories. |
| Two root IPAWS configurations and receipts | `$top=100`, `$orderby=sent desc`, with one retained IPAWS receipt per cohort | These are bounded archive slices, with no retained pagination-completion assertion in this scope. They cannot establish global completeness. |
| Explicit context-proof key inventory | No matches for the seven named channel/provenance/coverage fields in the 71 JSON files | No explicit proof in the forms sought was established in this acquisition metadata. This is not an exhaustive search of all source-body content or all repository files. |

The files and raw bytes retain their original meaning and limitations. No unknown
value was filled by default; no old capture card was upgraded or reused for a new
request. The original two capture windows are recorded in `root_capture_bounds.json`.

`REQUIRED_CONTEXT_PROOFS.md` defines the concrete next evidence gate. **More downloads
alone will not close the dissemination gate.** Any later acquisition needs a
source-specific, approved additive card and a defensible link to the missing proof.

## Verification and limits

- `inventory.py` is an evidence script, run once from the repository root using
  `.venv/bin/python outputs/nws_context_provenance_v1/inventory.py` with
  `PYTHONDONTWRITEBYTECODE=1`. It refuses to overwrite its start receipt. A future
  changed-evidence run needs a new additive output folder.
- `proof_pins.json`, `metadata_key_inventory.json` and `root_capture_bounds.json`
  make the named candidate scope and observed metadata auditable. The seven key
  names are exactly listed in the script; differently named assertions or sealed
  source-body fields were not exhaustively searched.
- `summary.json` records results and the exact before/after ledger hashes. Exactly
  two structural ACCESS events are permitted; no VERSION/LINK/CONTEXT/ASSIGNMENT.
  All 1,311 preexisting tracked files stayed unchanged during the inventory.
- The prior complete-index verification is reused only after exact index hash,
  exact full ledger-prefix preservation and structural-only append checks. The
  expensive 359-proof full import audit was not needlessly repeated.
- SQLite was opened with `mode=ro&immutable=1`; only NWS/IPAWS receipt metadata was
  selected, bounded at 101 rows and checked to contain exactly two rows per store.
  Database/config pins and all original files are checked again before publication.
- Software/check logs and `verification.json` give actual results. No independent
  reviewer, live availability measurement, semantic accuracy or authentication
  assessment is claimed. Source-only graph coverage is best effort; metadata files
  and tests are outside its indexed scope.

NWS context remains blocked, and Step 2.5 remains in progress. Preserve the last
bound WZDx contribution as historical until it is rebound to the newer index; the
current inventory creates no new source coverage.
