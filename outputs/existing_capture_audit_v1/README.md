# Step 2.1 — Existing exposed capture audit

October 13, 2026 (America/Chicago). This additive audit inventories existing source
bytes and mechanical observations. It does not fetch feeds, reserve fresh groups,
produce silver labels, execute claims or establish benchmark eligibility.

## Findings

| Evidence | Current observed count | Interpretation |
| --- | --- | --- |
| Raw source-content files | 170: 113 XML, 44 JSON, 13 protobuf | Plus `.gitkeep`, a sentinel, not a capture; prior file inventories reporting 171 included it |
| CAP XML | 48 locally named NWS, 65 IPAWS; all 113 parse | Filename families are not source authentication |
| CAP relationships | 15 legacy candidates, 37 reference issues, six conservative groups | Seven pairs have incomplete ancestry; no resolved three-message component |
| GTFS snapshots | 13, with 199 adjacent mechanical changed-record observations | 81 IDs have three distinct payloads; these are not verified sequences or eligible pairs |
| WZDx snapshots | 13, with 1,564 adjacent mechanical changed-record observations | 1,460 changes have tied event update clocks despite increasing feed clocks |
| New reserved groups | 0 | All existing files remain exposed/development-only |
| Byte-identical raw groups / decode failures | 0 / 0 | No duplicates removed and no failed input silently replaced |

The 44 JSON envelopes are 16 local NWS, 15 IPAWS and 13 WZDx files. Envelope
records may mirror XML; raw files, representations, records and revision pairs
are separate counting units. The inventory excludes only the `.gitkeep` sentinel.

The script hashes complete GTFS entity protobuf bytes and canonical full WZDx
features, including metadata. Differences may be metadata-only confirmations;
they are not semantic changes or quota-eligible revisions. Comparison order uses
feed clocks solely to describe adjacent observations. Stream continuity remains
unverified. Snapshot absence is diagnostic, not incident resolution. Three distinct
payloads do not prove three correctly ordered versions under frozen source policy.
For WZDx, tied event clocks remain conflicts; increasing feed generation does not
repair event chronology. GTFS static-feed version is absent in the inspected headers.

## Reproduction and boundary checks

From the repository root:

```sh
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python outputs/existing_capture_audit_v1/audit.py
PYTHONDONTWRITEBYTECODE=1 .venv/bin/pytest -q -p no:cacheprovider outputs/existing_capture_audit_v1/test_audit.py
.venv/bin/mypy --cache-dir=/dev/null --strict src outputs/existing_capture_audit_v1/audit.py
```

The script writes JSON to stdout only. Do not redirect it over frozen reports.
`audit.json` is the final result; `audit_initial.json` preserves the first draft
before static-check corrections. Two final runs reproduce byte-identically.
Controlled tests cover clock ties/regressions, unknown clocks/static versions,
absence, duplicate IDs, offset-less dates and unchecked-copy revalidation. They do
not count toward source coverage. Verification/preservation receipts accompany this
folder; existing source/application modules remain unchanged.

## Collection prerequisites and next gate

1. Pin a separately hashed collection/split manifest before fresh collection:
   streams/publisher namespaces, windows/resource bounds, version/static-feed
   identities, the frozen v1 assignment encoding/salt, mirror/group screening,
   exposure logs, and explicit missing-field/quarantine behavior.
2. Add a capture-only boundary that journals retrieval time, endpoint/filters,
   response status, bytes/hash, schema/decoder binding, completeness/pagination,
   retries/failures and restart state. Do not infer these from filesystem mtimes
   or analysis creation timestamps. Keep immutable bytes and each capture receipt.
3. Implement source-aware decoding/linking without mutating the frozen legacy
   closure: CAP all-info/language/area context and strict triples; GTFS full selectors,
   independent periods and static-feed binding; WZDx version-specific headers,
   data-source identity, geometry/lanes and independent feed/event clocks.
4. Screen fresh structural intake against the complete exposed registry and mirrors
   before reservation; preserve deterministic inherited assignments and quarantine
   ambiguity. Reserve semantic access/reference production remains gated by the
   frozen evaluation protocol, including method/input-transform freeze.

Existing adapters are bounded UI inspection paths: CAP selects one English info,
GTFS ignores fields outside its model, and WZDx normalized properties omit geometry
and feed header/source list. These are integration gaps, not newly failing tests.
Configured endpoint defaults are known from code, but raw filenames cannot certify
historical endpoint/filter/retrieval context. Endpoint availability was not checked.

Step 2.1 acceptance is inventory/provenance-gap and mechanical-candidate accounting,
exact historical reproduction, deterministic new-report reproduction, boundary
checks and preservation. Final benchmark quotas remain NOT_ASSESSED/unmet; no
capture, label, reservation, collector or method execution was performed. Next is
Step 2.2: pin the collection/capture contracts and implement an offline-tested
capture-only worker boundary before any fresh live run.
