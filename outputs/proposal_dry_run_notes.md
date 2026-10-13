# Proposal contract and read-only dry run

October 9, 2026. Project: **Can Language Models Understand What an Update Actually Changes?**

`src/saferev/proposal_dry_run.py` checks supplied proposals for all five development
headline end-time targets. It rebuilds the source packet and compares the saved copy
before checking the batch. It does not call a model, read annotation answers, invoke
the executor, or write output files. Results go to standard output.

```sh
# Inspect the exact machine-readable input contract.
.venv/bin/python -m saferev.proposal_dry_run --schema
# Check a separately produced proposal file (replace this placeholder path).
.venv/bin/python -m saferev.proposal_dry_run --proposals /path/to/proposals.json
```

## Input contract

A batch requires `protocol_version: headline-proposal-dry-run-v1`, a
`packet_sha256`, a nonblank producer name, and exactly five items. Compute the
packet digest using `packet_digest` on the source-packet JSON; it hashes UTF-8 JSON
with sorted keys, compact separators, and unescaped Unicode, so file indentation
does not matter. Producer metadata is self-reported, not authenticated.

Each item names the candidate index and the exact fixed claim question (domain,
entity, predicate, geography, validity time, and optional claim ID). Every target
must appear exactly once. Allowed decisions:

- APPLY: different old/new values and parent/child evidence.
- PRESERVE: the same value on both sides and parent/child evidence.
- DEFER: a nonblank reason, without replacement values or change evidence.

Evidence specifies an indexed field such as `alert/info[1]/headline[1]` and an
exact quotation. Each value must occur in its corresponding quotation, and each
quotation must occur in the specified field on the correct source side. This
version accepts headline evidence only, matching the five-target pilot. Scope
metadata must match the packet exactly. Missing direct predecessors prohibit
APPLY/PRESERVE. Older-history gaps remain visible in the report.

## What passing means

`VALID_FOR_REVIEW` means the structure and source-presence checks passed.
`semantic_status: NOT_EVALUATED` remains on every result. Matching scope metadata
does not prove that a quotation concerns the right entity, location, or time.
A full headline can pass as an explicit value: no semantic date extraction occurs.
PRESERVE records its reason but does not establish that preservation is justified.
No Claim objects, before/after state, or accuracy scores are produced. ADD and real
state execution remain unsupported. Invalid batches fail without any state mutation.

## Verification

Fifteen new authored contract cases plus the existing suite total **178 passing
tests**, including Streamlit AppTest smoke coverage. Tests cover real-packet binding,
source fields, duplicates, scope mismatch, tampering, malformed operations, DEFER,
PRESERVE, CLI execution, and revalidation of unchecked model copies. They deliberately
expose the semantic limit rather than claiming that quotation checks understand dates.
Ruff passes repository-wide; strict Mypy passes 25 source files. All 214 previously
recorded data/output hashes remain unchanged, and the saved packet and decision replay
reproduce exactly. These authored fixtures are not fresh model predictions or labels.

Next: produce a separate, explicitly identified proposal pilot using only the source
packet and this schema, retaining raw model output and prompt/version provenance.
Run these structural checks, then review semantic field-to-value and scope mapping
before any executor integration. Keep the original silver annotations separate.
