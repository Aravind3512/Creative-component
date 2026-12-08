# SafeRev monitoring worklog — 2026-12-08

## Verified starting point
- GitHub Actions run [48006842246](https://github.com/Aravind3512/Creative-component/actions/runs/48006842246): collect and publish succeeded, 23 focused tests passed.
- Snapshot [9eaebe2](https://github.com/Aravind3512/Creative-component/commit/9eaebe2319d85a3a9f48a7d585abbc41948d7ea2), generated 2026-12-08T07:01:31.548399Z, contains 76 real source observations: NWS 19, FEMA 20, MBTA 17, Iowa 20. MBTA partial (3 rejected). No verified second collection at the starting point.
- Streamlit hosted interactive session could not be inspected from the available browser. The homepage previously read qualified research publication, not monitoring observations.

## Changes under review
- Source-specific message/display-window semantics, no inferred hazard resolution; stale GTFS carrier check; road window with missing event_status; bounded rejection categories and envelope count.
- Homepage reads source monitoring separately from qualified research results.
- Remote snapshot errors show the dated, already-public bootstrap snapshot with current status unknown; no fake records or hidden freshness.
- Stable record identity selection, explicit status filters, formatted fields and evidence, GitHub workflow and engineering worklog links.
- Added populated AppTest, archive filter, fallback, status and diagnostic regression tests. Tests written, execution of new revision must be verified from GitHub Actions.
- Existing source data branch and private research gate unchanged. No Nova/model calls.

## Remaining
CAP reference graph and cross-source overlap, more complete geographical coverage and pagination, multi-cycle source ordering and retention, source-specific schedules, private repository/security audit, browser/mobile/accessibility and real hosted deployment smoke. Keep upstream records and model claims distinct. Do not present bounded samples as total active hazards. Never publish private logs or credentials.

## Second collection and follow-up recovery
- Run [48010790189](https://github.com/Aravind3512/Creative-component/actions/runs/48010790189): 52 focused and legacy-public tests passed, collection and publication succeeded. Snapshot 2026-12-08T07:28:48.791425Z retained 87 identities. Three GTFS records exceeded the 3,500-byte public projection cap; all four sources returned data.
- NWS feed envelope had 434 records and Iowa had 487; only the first 20 were sampled. Do not claim complete coverage.
- Follow-up candidate adds compact affected-entity previews with exact count/digest, explicit CAP reference links without unsafe event merging, and a direct collection-run link. Bounds remain unchanged; test and publish exact revision before claiming success.
