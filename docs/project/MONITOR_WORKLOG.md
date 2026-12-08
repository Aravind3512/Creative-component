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

## Coverage and original research UX revision
- Baseline: 88 retained versions, GTFS 18 visible/2 rejected/1 compacted (run 48011317734). The first 20 limit remained in scheduled collection.
- Added broad NWS GeoJSON index scan, WZDx/GTFS bounded scan and 100-row IPAWS archive page; 1,000 ceiling for current feeds, 1,500 retained per family. NWS index and exact CAP capture are distinct representations. Out-of-order source clocks cannot replace newer state. Added paginated UI and original demo analysis/scorecard views.
- Added authored evidence-ablation development runner and explicit offline/local/API switch. No actual model calls or qualified findings were produced by this change. Current upstream coverage, new regression tests, and hosted app need verification.

- Expanded run [48013680978](https://github.com/Aravind3512/Creative-component/actions/runs/48013680978): 60 tests passed; collection and publication succeeded. Snapshot 2026-12-08T07:48:52.911020Z: 1,150 retained versions, 1,120 identities; latest batch NWS 436/437 (one excluded), GTFS 97/101 (4 oversized projection rejections, 6 compacted), WZDx 487/487, IPAWS 100/100 (archive page ceiling reached). This is not an active hazard count.
- Follow-up: distinguish current NWS index presence from refresh-due status and mark changes across capture representations noncomparable; restore the documented real-source comparison and historical model attempt outcomes in the demo view. New tests pending until exact revision runs.

## Deployment convergence — 2026-12-08
- Confirmed main lacked the unified entrypoint and UI modules; public_app.py still launched legacy UI. Synchronize public frontend and collector files on main and recovery branch. Both hosted entrypoints now use unified UI; legacy export uses legacy_public_app.py and retains its minimal allowlist.
- Replace dated fallback with verified public observation snapshot 26c20d45cb90e98fea336f373e3636a85f22b49f, 1151 retained versions. Show a release marker, explicit LLM analysis navigation, accessible demo even if research publication unavailable, and 25/50/100/200 rows-per-page controls independent of collection ceiling. No new model calls or research claims. Tests must verify release and legacy export separately.
