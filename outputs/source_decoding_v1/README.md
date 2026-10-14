# Step 2.3 — CAP structural decoding checkpoint

October 13, 2026 (America/Chicago). This is the first bounded checkpoint inside
Step 2.3. The complete four-source gate remains **in progress**.

## What is implemented

`src/saferev/cap_policy.py` supplies `decode_cap`, `inspect_cap` and a stdout-only
legacy audit CLI. It is separate from frozen CAP/chains/capture-worker modules.
Inputs are original bytes with a revalidated context and expected SHA-256; malformed
sources retain hash/path/failure information. Inspection re-decodes byte inputs,
rather than trusting an edited decoded record. Inputs have byte/node/depth/reference/
batch bounds and DTD/entity declarations are rejected, including UTF-16/32 tokens.

All XML **element** tags/namespaces, attributes, parser-decoded text/tails and indexed
paths are retained; original bytes remain in the existing raw store. Comment/PI,
prefix/entity spelling and original line-ending fidelity remain available only from
those original bytes, not the element view. Every info language and area association,
including polygons/circles/geocodes/altitude/ceiling/resources/extensions, remains
separate. No language block or geographic union is selected as the complete source.

Source times retain original parser-decoded lexical fields and independent UTC
views. Missing effective records the CAP sent default; empty/malformed effective
is invalid, not absent. Onset/expiry stay unknown when missing. Language absence/null
is marked as a default. Sent/reference identity requires the CAP numeric-offset
format, including its UTC `-00:00` convention; nonconforming strings stay present
and cannot create eligible identity order. These rules were rechecked against
[OASIS CAP 1.2, sections 3.2.1–2](https://docs.oasis-open.org/emergency/cap/v1.2/CAP-v1.2-os.html)
on October 13 and implement the unchanged frozen source policy.

Strict reference matching uses family, stream namespace, issuer sender, opaque
identifier and UTC sent instant. Carrier metadata is separate from issuer identity.
All declared reference tokens stay visible; no malformed triple falls back to an ID.
Conflicting same-identity/different-byte alternatives, self/tied/future links and
cycles are explicit. A declared cycle cannot be silently repaired by dropping the
future edge and accepting the remaining edge. Direct gaps and inherited older gaps
remain distinct. Duplicate byte versions retain every supplied capture outcome and
conservatively combine metadata gaps rather than selecting the last receipt.

`source_order_eligible` means only this strict reference identity/chronology gate;
it does **not** certify complete source-policy, XSD/profile or dataset eligibility.
`capture_metadata_complete` reports supplied fields, not independent receipt
verification. Benchmark and semantic status stay NOT_ASSESSED; authenticity stays
NOT_AUTHENTICATED and execution stays false. Header-only Cancel is lifecycle-only,
never a retraction, restoration or all-clear claim.

## Existing exposed evidence

`cap_report.json` records 113/113 decoded XML, 15 identity/time-order candidates,
37 missing references, zero complete-capture-metadata pairs and 24 additional info
blocks beyond one block per record. Family/stream names are **local filename hints**;
historical retrieval/endpoint/truncation information is unknown. No raw data was
removed, relabeled reserved, or repaired. This is a structural audit, not silver
reference production, source authentication or semantic accuracy.

From the repository root, reproduce the report on stdout:

```sh
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m saferev.cap_policy
PYTHONDONTWRITEBYTECODE=1 .venv/bin/pytest -q -p no:cacheprovider tests/test_cap_policy.py
```

The CLI reads only the existing exposed `data/raw` XML and never overwrites a saved
report. API schemas and verification/preservation receipts accompany this directory.
Controlled negative fixtures do not contribute to real-source coverage.

## What remains before 2.3 can close

- Bind real capture receipts and carrier envelopes to decoded records; preserve
  failed/partial records and source-only access logs rather than invent provenance.
- Validate required CAP body fields, dates/areas/distribution and declared IPAWS
  profiles. This checkpoint is not an XSD validator or signature authenticator;
  profile codes and public/test-context gaps are retained without conformance claims.
- Implement GTFS full selectors, independent periods, static-feed/version identity,
  duplicate/tied/differential handling and conservative candidate order.
- Implement WZDx version-aware feed/source/event identity, geometry/lanes/directions,
  independent clocks, disappearance and explicit eligibility/quarantine diagnostics.
- Verify all four policies together before any grouping/reservation advancement.

Next scheduled run resumes this same 2.3 row. It must not start 2.4–2.7 simply because
this checkpoint's software tests pass. No source/model request, live collector,
reservation, claim execution, provider choice or schedule modification occurred.
