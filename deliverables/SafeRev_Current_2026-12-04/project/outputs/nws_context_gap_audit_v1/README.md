# Retained NWS context-gap audit — October 15, 2026

Bounded Step 2.5 investigation of the 64 attempts from the completed v5 import,
using its externally pinned card/result, original proof bundle and current
19,768-record metadata index. No new source collection, model request, CAP body
decoding, semantic review, context resolution, readiness promotion or quota credit.

`audit_context.py` is a single-use evidence wrapper around the existing import
auditor. Run from the repository root with `PYTHONDONTWRITEBYTECODE=1
.venv/bin/python outputs/nws_context_gap_audit_v1/audit_context.py`. It refuses to
replace its start receipt. Do not rerun in this folder; a future changed-evidence
audit needs a new additive folder. Partial/failure receipts must be retained.
The script appends four structural ACCESS events and requires the original ledger
prefix, every preexisting tracked file and proof byte to remain intact. Snapshot
the active ledger after execution before any GitHub checkpoint.

## What can be established from the retained material

| Question / gap | Retained evidence and result | Required next evidence or capability |
| --- | --- | --- |
| Are these the imported records, with bound source bytes and a complete current index? | The existing import verifier checks the exact v5 card/result, all original proofs, imported versions, event counters and index equality against current registry versions. This verifies provenance and inventory; it does not satisfy profile context. | Already established for this checkpoint if `import_reverification.json` and `checks.json` pass. It is not a newly discharged context gap. |
| Why do NWS records carry IPAWS context-gap codes? | `cap_validation.py:263–271` checks declared profile codes separately from carrier family. Declared IPAWS-profile records get the dissemination gap; Updates/Cancels also get the related-unexpired-set gap. | Do not remove the requirements merely because the carrier is NWS. Profile declaration alone does not establish conformance or dissemination. |
| Can dissemination context be discharged for the 64 affected attempts? | The saved reports retain the gap. `CapCaptureContext` represents capture/transport identity, not dissemination channels. `assess_nws_attachment` passes that capture context to `validate_cap_fields`; no `IpawsUseContext` input is accepted. | Identify externally source-bound channel/use evidence with provenance. The separate `check_ipaws_context` helper requires provenance for assertions about channels, must-carry or expected originator and retains unresolved/semantic/authentication limits. A reviewed way to validate and apply such evidence would still be needed. No resolution is established here. |
| Can the related-unexpired reference-set gap be discharged for the 48 affected attempts? | Reports retain the gap. The separate context helper explicitly retains completeness as unverified for Updates/Cancels. A complete registry index means all registered records are represented, not that all relevant source messages were acquired. | A source-bound, time-specific related-message inventory with defensible coverage, expiry/identity checks and all required retained bodies. Reference tuples or an active/filtered response alone cannot prove completeness. No resolution is established here. |
| Can the unsupported public-context/non-Actual-public failures be cleared? | One attempt retains both hard issue codes and the ordinary-public-context gap. `group_registry._resolve` protects non-context failures from being erased by a context replacement. | Preserve this exclusion. Added dissemination or reference proof cannot silently turn this source version into an eligible ordinary public claim. |

There are **zero newly discharged gaps** in this audit. This is a result about the
audited reports and supported validation path. It does **not** claim that every file
elsewhere in the repository has been searched or that no useful source evidence can
ever be obtained. Source bodies were only hashed by the existing verifier; their
text was not interpreted. No fresh body fields were extracted by this wrapper.

## Evidence and checks

- `started.json`, `registry_before.json`: actual start and retained ledger boundary.
- `import_reverification.json`: fresh import-proof/current-index verification.
- `attempt_context_matrix.json`: one row per pinned report, opaque record/attempt IDs,
  fixed gap/issue codes and unchanged readiness only; no alert text or labels.
- `proof_pins.json`: report/index/implementation-policy hashes.
- `summary.json`, `checks.json`: actual fixed-code counts, preservation and ledger
  mutation boundaries. No semantic accuracy claim.
- `source_graph_checks.json`: graph lookup, both-direction direct trace and exact-path
  coverage for five source paths; best effort. Exact source resolves two unrelated
  `sha256`/`next` symbol hits. Tests/data are outside the source-only graph.
- Verification logs and `verification.json` record 27 focused tests and a fresh
  full run of 692 tests in 21.83 seconds, Ruff, strict Mypy, frozen pilot and saved
  report reproduction. These checks do not measure semantic correctness.
- `github_checkpoint.json` records the pushed evidence checkpoint and remote-ref
  verification; its receipt is saved in a subsequent documentation checkpoint.

## Next immediate gate

Prepare a bounded provenance inventory for candidate **retained** dissemination and
related-message coverage evidence, logging structural access before parsing. That
inventory must distinguish a genuinely source-bound assertion from a profile flag,
publisher hint or transport header. If no adequate evidence is established, specify
the narrow missing acquisition/proof requirement before requesting a new card. Any
future context-application code needs separate review, preserved hard failures and
an additive current index; do not reimport the consumed v5 run or promote these nodes
as part of this audit. All Step 2.5 quotas and reference-freeze gates remain open.
