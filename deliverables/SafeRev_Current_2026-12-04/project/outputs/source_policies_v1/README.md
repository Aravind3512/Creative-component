# Four-source relationship policy v1

Definition evidence for SOURCE-01 and SOURCE-02, Step 1.6. Researched October 12,
2026 (America/Chicago). This is a specification for later implementation, not an
installed linker, collector, migration, semantic benchmark or execution permission.
`N` paragraphs summarize source definitions; `P` paragraphs are conservative project
choices. Sources are official specifications or publisher documentation. Mutable
web pages describe the inspected current documentation, not frozen historical bytes.
Raw example hashes bind local evidence, not publisher authenticity. Agent review is
silver. There is no human gold or independent accuracy result.

## Common project boundary (P)

Retain raw bytes and capture provenance before parsing: source family, publisher,
stream/endpoint, filters, response bounds, schema version, retrieval time, content
hash, raw field paths, failures and truncation. Distinguish four outcomes:
source-declared relationship, inferred continuity/duplicate candidate, semantic
judgment, and execution eligibility. Never promote one automatically into another.
Unknown values, missing predecessors, ordering ties and scope disagreements are
explicit; DEFER applies to unsupported claim decisions, NOT_ASSESSED to lifecycle-only
observations. No claim operation is executed in this gate.

Exact raw duplicates may share a content object while every capture provenance
record remains. Same scoped identity with different bytes is a conflict until
explained; whitespace-only/XML encoding differences remain separate encodings until
version-aware comparison is reviewed. Similar text, geography or time does not
establish a semantic duplicate. Keep apparent cross-source duplicates and provenance;
physical-incident identity, independent counting and overlap rules remain 1.7 work.
Only source-reported facts can support reviewed scoped changes. Neither disappearance,
expiry, cancellation nor source presence of a quote supplies a general all-clear.

## CAP foundation: NWS and IPAWS

**N: CAP 1.2, OASIS Standard, July 1 2010**, sections 1.3 and 3.2.1–3.2.3:
[CAP data dictionary](https://docs.oasis-open.org/emergency/cap/v1.2/CAP-v1.2-os.html).
Sender identifies the originator; identifier is sender-assigned. References contain
sender/identifier/sent triples. Update supersedes referenced messages; Cancel cancels
them. Info is optional and can repeat with associated areas. Effective defaults to
sent; onset describes expected event beginning; expiry is information expiry, and
omitted expiry leaves recipient policy. Same-language overlapping info blocks cannot
use later blocks to override earlier values. Status/scope govern handling. AllClear
is a distinct response type. Numeric-offset timestamps are required by CAP; preserve
original spelling and flag nonconformance. These definitions do not authenticate
messages or prove an incident resolved.

**P: identity, chronology and links.** Use family + originating sender + identifier
+ parsed offset-aware sent time as the lookup identity, with original lexical triple
and raw checksum retained. The archive carrier is not the issuing authority. Different
raw bodies under an identical tuple are unresolved alternatives, not last-write-wins.
Compare timestamps in UTC without rewriting originals. A resolvable reference must
match exactly one candidate tuple, in the same scoped source corpus, preceding the
child; reject self, cycle, future/tied chronology or ambiguous references as eligible
revision order. Preserve rejected declared edges as diagnostics. Never fall back to
identifier-only lookup for a malformed CAP triple. This stricter rule is a future
policy, not a claim that the legacy inspector already enforces it. Cross-carrier
CAP matches remain separately recorded candidate mirrors; no automatic cross-family
edge or authenticated chain. Identifiers are opaque, never numerically ordered.

Resolve each declared reference independently, keeping missing direct parents and
older ancestry separate. A local pair can be inspected without complete ancestry;
that does not authorize history-dependent conclusions. Incident names, sender names,
VTEC strings, matching headlines and overlap are grouping clues, not predecessor
proof. Multiple references may target several earlier messages; there is no invented
single immediate predecessor. A status other than Actual, incompatible distribution
scope or missing profile context blocks ordinary public-claim assessment.

**P: scope/time/evidence.** Recover every raw info block, language, area polygon,
circle, geocode, altitude and text with field provenance; preserve language and area
association. Never flatten independent areas or select one language as a complete
message representation. Do not substitute an expiry for a headline's hazard end, an
onset for issuance, or a message validity interval for every claim validity interval.
CAP default effective=sent must be recorded as a specification default, not an
explicitly supplied field. Missing onset stays unknown; missing expiry stays unknown
under this project's conservative policy, not invented infinity. A header-only Cancel
may establish source-declared lifecycle cancellation after identity resolution;
claim assessment remains NOT_ASSESSED absent body evidence. Explicit scoped AllClear
or reopening wording can be reviewed separately; even then it does not clear other
areas, lanes, incidents or times. Body/schedule contradictions require DEFER.

The claim contract's half-open interval diagnostic convention is a project convention,
not a universal CAP endpoint rule. Keep original time semantics; unsupported endpoint
mapping or unknown bounds require review rather than silent conversion. All claim
mutations need the separate scoped contract, full expected-state guard and semantic
review; no source relationship licenses APPLY by itself.

## NWS-specific policy

**N:** [NWS Alerts Web Service](https://www.weather.gov/documentation/services-web-alerts),
CAP change log December 12 2017, describes references including earlier series messages
except Flood Warnings that reference only the prior message. This is documented
producer behavior, not a completeness assertion about saved records.
[NWS API documentation](https://www.weather.gov/documentation/services-web-api),
Questions/How do I get alerts, describes active filtering and a seven-day /alerts window.

**P:** preserve actual reference triples, not a guessed full chain from that producer
rule. NWS API envelope IDs, update/cache times and query ordering cannot replace CAP
identity/sent chronology. VTEC may inform conservative candidate grouping only;
no ETN-only identity or reconstructed predecessor. A bounded active-state/area query,
missing body, failed fetch, expired API retention or 404 is unavailable evidence,
not proof that an alert never existed or a hazard ended. Record all inspected/returned
bounds before any absence judgment. NWS-origin messages mirrored by IPAWS keep both
carrier records and issuer identity; no forced deduplication of semantic labels.

## IPAWS-specific policy

**N:** [OASIS CAP 1.2 IPAWS Profile v1.0 CS01, October 13 2009](https://docs.oasis-open.org/emergency/cap/v1.2/ipaws-profile/v1.0/cap-v1.2-ipaws-profile-v1.0.pdf),
section 2 Tables 1–2, constrains declared-profile messages: IPAWSv1.0 code,
unexpired related references for Update/Cancel and expiry are required; public
messages use Actual, including public test delivery. Effective/onset are ignored
for dissemination effectiveness upon issuance, while descriptions may concern future
events. This profile is a Committee Specification, not a claim of current carrier
conformance or complete saved ancestry.
[FEMA's archive service description](https://gis.fema.gov/arcgis/rest/services/FEMA/IPAWS_Archive/FeatureServer)
identifies its recent archive as delayed 24 hours. [FEMA OpenFEMA samples](https://github.com/FEMA/openfema-samples/blob/master/dataset-samples/ipaws_archived_alerts.md)
also documents a 24-hour lag and bounded API examples. The OpenFEMA dataset landing
page could not be read through the browser tool; no new live/archive completeness
claim depends on it. These inspected descriptions are not a latency SLA.

**P:** classify source carrier separately from original sender/profile. Preserve
originalMessage CAP bytes alongside the JSON envelope and retrieval/filter metadata.
Archive row IDs/publication times/converted sent representations are not CAP issuer
identity or chronology. Verify declared profile before applying its defaults; retain
raw effective/onset even when a profile consumer ignores them for dissemination.
Do not erase future hazard/claim validity from descriptions. Actual alone does not
exclude public tests: event codes/body/profile context remain necessary.

Profile reference obligations are not evidence that every related body is present,
that expired history is complete, or that the sender complied. Missing references,
predecessors, mixed/nondeclared profiles and archive gaps remain named unsupported
conditions. Never invent archived records to fulfill a profile obligation. Bounded,
delayed, paginated, filtered or failed retrieval supplies no global disappearance
or all-clear. CAP handling above applies to header-only Cancels and scoped body
assessment. Current local adapters do not authenticate profiles or signatures.

## Saved CAP examples and authored counterexamples

`snapshot_examples.json` retains complete selected transit period/selector objects and road feature/header fields, with original raw paths and hashes. `cap_examples.json` binds two actual raw XML records by full SHA256 and original
field values. NWS Update references an older tuple and has information expiry
September 23 while its headline names a September 26 hazard end: those are separate
predicates, not conflicting versions of one timestamp. IPAWS Cancel has no info block
and names a predecessor: it supplies lifecycle evidence, no reopening statement.
These observations do not assert complete chains or semantic accuracy. Existing saved
CAP corpus audit/semantic-pilot evidence remains preserved; no new labels or proposals
are generated here.

| Authored case (not a source observation) | Required policy disposition |
| --- | --- |
| C-MISSING: Update points to absent body | Keep declared edge/unavailable checksum; DEFER history-dependent mutation. |
| C-CONFLICT: same sender/id/sent, different body | Preserve both; ambiguous lookup, no last-received precedence. |
| C-CANCEL: header-only Cancel for evacuation alert | Lifecycle only; NOT_ASSESSED claim change, no all-clear. |
| C-AREA: new info narrows area A but old record also covers B | Review A separately; no unsupported change to B. |
| C-TIME: expiry earlier than explicit hazard end | Separate information/hazard times; no blanket replacement. |
| C-TEST: Actual public test in IPAWS | Test context blocks ordinary hazard assertion despite Actual. |
| C-MIRROR: same CAP tuple appears in NWS and archive | Candidate mirror, retain two provenance records; counting deferred to 1.7. |

## Existing CAP adapter limits (inspection, no changes)

`cap.py` selects an English/first info block and normalized area descriptions;
raw multi-block geometry/time context remains necessary. `chains.py` retains
source namespaces and temporal/self/cycle checks but falls back to identifier lookup
when a triple fails parsing and indexes normalized fingerprints rather than raw-byte
identity. `sources.py` limits normalized source batches to selected records; neither
NWS nor archive output is a complete absence oracle. The policies above specify
later version-aware validation and diagnostics, not upgrades made in this run.

## GTFS-Realtime

The current reference documents GTFS-Realtime 2.0. The saved protobuf headers also
declare 2.0, but historical captures and installed bindings may predate newly
documented fields. Presence and adapter support must be checked independently.

### Specification anchors and normative meanings

[G1: GTFS Reference](https://gtfs.org/documentation/realtime/reference/), sections FeedMessage, FeedHeader, Incrementality and FeedEntity: IDs are feed-unique; selectors identify affected entities. The header timestamp describes feed creation, not alert publication. FULL_DATASET replaces preceding realtime information; DIFFERENTIAL remains unsupported with unspecified behavior. `is_deleted` is for DIFFERENTIAL and should not appear in FULL_DATASET.

[G2: GTFS Protobuf](https://gtfs.org/documentation/realtime/proto/), `message Alert`, `TimeRange`, `EntitySelector`, plus [G1 sections Alert, TimeRange, EntitySelector](https://gtfs.org/documentation/realtime/reference/#message-alert): multiple informed selectors cover their alternatives; fields within each selector are AND conditions. Periods remain separate. TimeRange membership is start-inclusive/end-exclusive, with a missing endpoint unbounded; an entirely empty TimeRange is invalid. `active_period` controls display, with missing periods meaning display while present. Current reference distinguishes communication and impact periods. A display period is therefore insufficient alone to establish the exact service-impact interval. The [official migration guide](https://gtfs.org/documentation/realtime/examples/migration-active-period/) deprecates active_period: consumers ignore it if communication_period or impact_period is supplied. When communication periods are present, each impact interval must fit entirely inside at least one communication interval. Violations require explicit validation failure, not interval widening. The inspected protobuf documentation page does not include the newer period fields, despite their presence in the reference/migration guide; retain this documentation/binding discrepancy explicitly. New-period policy uses the reference/migration guide, and unsupported installed bindings cannot establish publisher-field absence.

### Project choices (P)

- **Identity/version:** namespace by documented publisher + feed endpoint/stream + associated static GTFS dataset/version, then entity ID. An unchanged ID across snapshots is a candidate continuity relationship, not an authenticated incident identity or explicit predecessor pointer. Record spec version, static `feed_version` if present, raw snapshot SHA256, entity path/index, and deterministic entity-content digest. A feed header change alone does not establish changed alert meaning. Preserve every observed envelope; identical alert contents can be a repeated observation. Do not merge same IDs from different publishers or feed generations. Changed IDs with matching text/route/time remain possible duplicates or related candidates, not automatic revisions.
- **Clocks/order/ties:** use increasing feed timestamps only within a known same stream to order snapshot observations. Store retrieval time separately. An older source timestamp arriving later is stale/replayed evidence, not a newer update. Equal timestamps plus equal entity content are duplicate observations; equal timestamps plus conflicting content are unresolved alternatives. A deterministic hash sort may aid presentation but cannot choose semantic precedence. Missing source timestamps, duplicate IDs within one snapshot, implausible clocks or stream/static-feed changes block automatic version ordering. No fabricated alert issue time.
- **Scope:** retain each selector as a complete conjunction and the list as alternatives: `(agency=1 AND route=77 AND stop=2312) OR (agency=1 AND route=96 AND stop=2312)`. Never flatten into independent route/stop sets (which creates cross-products). Resolve route, stop, agency, trip and direction only against the matching static GTFS data; missing static data is a named context gap. Direction IDs are dataset-specific values, not a safe north/south translation. Free text may be more specific than selectors; preserve both and defer contradictions.
- **Time:** preserve all periods and endpoint omissions; never replace disjoint windows with their minimum-to-maximum envelope. Preserve the typed distinction between display, communication and service impact intervals. New fields absent from the installed parser must be recovered from raw data by a later version-aware adapter before being used, not silently treated as absent in the publisher feed. Do not infer zero as an omitted protobuf endpoint; inspect field presence. Invalid intervals are retained as raw failures. Expiration of display time changes visibility only, not proof of restored service.
- **Removal/context:** absence in a validated, complete, newer FULL_DATASET can establish removal from that feed's current realtime information only. Keep historical claims/provenance and record unknown removal reason. Never emit all-clear/restored service from absence. Retrieval failure, malformed/truncated payload, parser limits, filtered output, changed endpoint or older/tied snapshot cannot establish absence. A subsequent explicit scoped NO_EFFECT/restoration statement can be assessed separately. DIFFERENTIAL remains ineligible pending a versioned state-machine contract; a deletion flag is not permission to invent differential merge semantics.
- **Revision decision:** compare matched candidate versions across text, selectors, cause/effect and every temporal scope; unchanged text alone cannot prove PRESERVE if selectors or intervals changed. When ancestry is missing, assess only the supplied local change and defer history-dependent claims. Source identity, relationship eligibility, semantic assessment and execution eligibility remain distinct.

## USDOT WZDx

**Version branch:** saved Iowa payloads declare **4.0**; current main documentation
is **4.2**. [v4.0 WorkZoneRoadEvent](https://github.com/usdot-jpo-ode/wzdx/blob/v4.0/spec-content/objects/WorkZoneRoadEvent.md)
requires date/spatial accuracy fields, while [v4.0 RoadEventCoreDetails](https://github.com/usdot-jpo-ode/wzdx/blob/v4.0/spec-content/objects/RoadEventCoreDetails.md)
uses `relationship` and describes update_date as last updated. Current-main
verified booleans, related_road_events and updated-or-confirmed descriptions below
apply to that later documented version, not retrospectively to 4.0. Retain the
accuracy enums and relationship object in 4.0; do not require 4.2 fields or silently
convert schemas. Unknown/unsupported versions require explicit validation deferral.
Current-main anchors are design references for future version-aware support.


### Specification anchors and normative meanings

[W1: RoadEventFeature Properties](https://github.com/usdot-jpo-ode/wzdx/blob/main/spec-content/objects/RoadEventFeature.md): provider-issued event ID, required geometry and meaningful upstream-to-downstream coordinate ordering; UUID is recommended, not guaranteed.

[W2: RoadEventCoreDetails Properties](https://github.com/usdot-jpo-ode/wzdx/blob/main/spec-content/objects/RoadEventCoreDetails.md): source ID, road names and traffic direction; optional creation timestamp and last updated-or-confirmed timestamp; typed related events describe spatial sequence, recurrence, detours and similar work areas, not revision lineage.

[W3: FeedInfo Properties](https://github.com/usdot-jpo-ode/wzdx/blob/main/spec-content/objects/FeedInfo.md) and [W4: FeedDataSource Properties](https://github.com/usdot-jpo-ode/wzdx/blob/main/spec-content/objects/FeedDataSource.md): publisher, declared specification version, source organizations and their IDs; feed generation time is distinct from data-source update time.

[W5: Creating a WZDx Feed, Business Rules 1–5 and Implementation Guidance](https://github.com/usdot-jpo-ode/wzdx/blob/main/Creating_a_WZDx_Feed.md): required-property or lane changes require event segmentation; supplied lanes must cover every lane, order 1 is leftmost and increases to the right; event source IDs match the feed source list; times use UTC. Guidance recommends temporarily retaining completed events with verified dates; it is not a mandatory complete-retention promise.

[W6: WorkZoneRoadEvent Properties](https://github.com/usdot-jpo-ode/wzdx/blob/main/spec-content/objects/WorkZoneRoadEvent.md): start/end date describe the event; verification booleans say work was confirmed started/ended; deprecated accuracy fields remain documented alternatives. Vehicle impact applies to a single road and direction. [W7: Lane Properties](https://github.com/usdot-jpo-ode/wzdx/blob/main/spec-content/objects/Lane.md) defines individual lane order/type/status/restrictions. [W8: RelatedRoadEvent Properties](https://github.com/usdot-jpo-ode/wzdx/blob/main/spec-content/objects/RelatedRoadEvent.md) references another feature ID within the feed. [W9: VehicleImpact Values](https://github.com/usdot-jpo-ode/wzdx/blob/main/spec-content/enumerated-types/VehicleImpact.md) includes all/some lanes open/closed and unknown.

### Project choices (P)

- **Identity/version:** namespace by publisher + feed endpoint/stream + data source organization/`data_source_id`, then feature ID. Validate that source reference resolves in the same envelope. Preserve schema version, raw digest, feature path/content digest and complete geometry. UUID recommendation does not justify treating arbitrary IDs as globally unique. A changed event ID, road direction, or segmentation is not automatic replacement; preserve separate events unless a publisher-supported relationship is established. Same event IDs with incompatible source identity are conflicts.
- **Order and confirmations:** retain feed generation, source update, event creation, event update, event start/end and retrieval times as distinct clocks. In the later current-main definition, event `update_date` can advance for confirmation without content change; the 4.0 definition says last updated. Feed generation time can advance while event update time stays fixed. Increasing event update time is a candidate version order; unchanged/tied update time with changed content is explicitly a clock/content conflict requiring deferred precedence. Feed-generation order may label observations but must not silently repair event chronology. Never order revisions by start/end schedule or filesystem modification time. Missing update timestamps, tied different payloads or clock regressions remain explicit.
- **Scope:** record geometry, all road names, direction, vehicle impact, each lane order/type/status and road/lane restrictions. All-lanes-open describes that event's road segment and direction, not the entire named highway, opposing direction, nearby ramp or other event. A missing lanes array is unknown lane detail; a malformed/partial array cannot certify omitted lanes open. Lane order is relative to the road event; never carry lane 2 across changed segmentation/geometry without scope correspondence. Retain unknown/undefined direction and defer scope-sensitive operations; do not derive travel direction from coordinate sign alone. `related_road_events` or deprecated `relationship` can express source-declared associations, not previous/next *versions*; preserve type, target, missing references and cycles without filling them from ID suffixes.
- **Dates/endings/removal:** retain date verification and accuracy qualifiers. Estimated end time passing proves only that the schedule passed. A verified end supports a source-reported end for this event under this scope, not independent field verification or corridor all-clear. Contradictory estimated/verified fields, invalid dates or conflicting description/schedule remain explicit failures or deferred meaning. WZDx's inspected schema/business guidance does not provide a normative differential-delete protocol or guarantee that missing events have ended. Record disappearance from comparable complete snapshots as feed absence with reason unknown; never synthesize cancelled, resolved or lanes reopened. Endpoint inclusivity is not specified in the inspected WZDx date definitions: any later interval convention must be declared as a project convention, not imported from GTFS without notice.
- **Context/duplicates:** preserve recurrence and segmented road events separately. Same names/nearby geometry/ID prefixes suggest investigation only. Cross-source apparent duplicates are related candidates with separate provenance; do not delete either to force one canonical truth. Reject absence reasoning from output limits, failed parse, outage or filter changes. Missing predecessor, source list, relation target or roadway correspondence remains a named gap.

## Saved local field examples (real; not authored)

Read via `.venv/bin/python` and installed protobuf, in memory only. Inventory: 13 `gtfs-*.pb` and 13 `wzdx-*.json` in `data/raw` on October 12. Counts are saved raw snapshots, not benchmark pairs or semantically verified sequences. All example digests below equal SHA256 of the actual local bytes, recomputed during inspection.

1. **GTFS disjoint windows/selectors.** `data/raw/gtfs-060c017470e4b74b59a5c93eeaa5129c55d35fdad3e3c649e901c043abf878d8.pb`; SHA256 `060c017470e4b74b59a5c93eeaa5129c55d35fdad3e3c649e901c043abf878d8`. Header version 2.0, FULL_DATASET, timestamp 1790283991; 152 entities. Entity `1001867` has 262 active periods. First two are `[1790247600,1790319600)` and `[1790334000,1790406000)`, leaving a gap. Its first selectors specify agency `1`, route `77`, route_type `3`, stop `2312`, and agency `1`, route `96`, route_type `3`, stop `2312`. Entity `1000001` instead has only start `1752760920` and no end; an omitted endpoint is present in real data.
2. **GTFS local candidate change and absence.** `data/raw/gtfs-1e772c4a810fc9578ad33b10c069a9a6651e3c2803661d69702ed9c65d6a9f28.pb` SHA256 `1e772c4a810fc9578ad33b10c069a9a6651e3c2803661d69702ed9c65d6a9f28`, header 1789953211, 106 entities; then `data/raw/gtfs-c1cd4adc28a55568cba978cdb61cd1b317c4f9598d63489d709ab6724b3915ec.pb` SHA256 `c1cd4adc28a55568cba978cdb61cd1b317c4f9598d63489d709ab6724b3915ec`, header 1789953571, 101 entities. Entity `1033798` period end differs from 1789960410 to 1789960771, same start 1789901521. IDs `1033868`, `1033875`, `1033877` appear in the first snapshot and not the second. These are raw local observations, not assertions of restored service or a completed annotation/revision chain.
3. **WZDx source/lane/time qualifications.** `data/raw/wzdx-1895a26f9a9ee3ca7bdecb54c534ffff3809ac2cd881005540e404e8893c8c22.json`; SHA256 `1895a26f9a9ee3ca7bdecb54c534ffff3809ac2cd881005540e404e8893c8c22`. Feed publisher Iowa DOT, version 4.0, source IowaDOT-WZDx, generation 2026-09-22T16:24:06Z; 1066 features. Feature `OpenTMS-Event23300644083`, road `RAMP: US-67N TO I-74`, eastbound; event update 2026-06-22T13:49:29Z, start/end 2026-09-27T11:00:00Z/14:00:00Z; both date accuracy values estimated. Vehicle impact some-lanes-closed; lane orders 1 shoulder closed, 2 general closed, 3 general closed, 4 shoulder open. Geometry MultiPoint `[[-90.513967,41.526183],[-90.512663,41.522545]]`. Feed generation is plainly not event update or actual start time.
4. **WZDx unchanged event clock with changed dates.** `data/raw/wzdx-901d073b2ba2526be1c4094c1e91e7c856f6191f302eaa7f87bfb983968fff4e.json` SHA256 `901d073b2ba2526be1c4094c1e91e7c856f6191f302eaa7f87bfb983968fff4e`, feed 2026-09-21T01:20:28Z; then `data/raw/wzdx-7727ca17e1b3e5d0284bc0ddb5fbac64898bd064eda412224e478bc0af476719.json` SHA256 `7727ca17e1b3e5d0284bc0ddb5fbac64898bd064eda412224e478bc0af476719`, feed 2026-09-22T03:12:28Z. Feature `OpenTMS-Event16677332336-1`, I-80 eastbound, retains event update 2026-06-12T05:14:17Z while estimated start/end move from September 21 02:00/11:00Z to September 22 02:00/11:00Z. Both show all-lanes-open and six open lane/shoulder entries. Treat as changed observations with tied event clock, not silent verified chronology. IDs including `OpenTMS-Event22227250683-9` disappear between these snapshots; absence alone gives no verified end.

Saved coverage limits: every listed stream has timestamp-ordered snapshots and candidate repeated IDs, but intervening captures are missing and publisher continuity/revision identity has not been verified. This task did not construct complete three-version semantic sequences. No `related_road_events` entries were found across the 13 WZDx files inspected. No invented relation, predecessor or authenticated complete chain is supplied. Differential/deletion, explicit restoration, WZDx verified-ending transition and cross-publisher ID reuse are not established by the above examples; use authored counterexamples for their policy gates until real evidence exists.

## Authored counterexamples (not saved source observations)

- **T-AND:** one selector route A + stop X affects A at X; interpreting it as A everywhere OR every route at X expands scope. Required outcome: reject the expansion.
- **T-GAP:** periods [08:00,09:00) and [17:00,18:00) do not support active display at noon or at 09:00. Required outcome: retain separate periods.
- **T-DISAPPEAR:** alert omitted from a newer full feed. Required outcome: historical record retained, current feed presence removed only if comparable/full; restoration unknown.
- **T-TIE:** same ID/timestamp, conflicting periods. Required outcome: preserve both alternatives; defer precedence rather than pick last received.
- **R-DIRECTION:** I-80 eastbound all-lanes-open does not clear westbound work or a ramp. Required outcome: prohibit expanded preservation/retraction.
- **R-SCHEDULE:** estimated end 12:00 passes at 12:01, event disappears. Required outcome: no verified end/all-clear claim.
- **R-RELATION:** event B is a detour/next spatial segment for A. Required outcome: preserve distinct related events; do not call B the next revision of A.
- **R-SEGMENT:** event split changes road/lane scope and IDs. Required outcome: unresolved correspondence until publisher-supported mapping; no suffix-derived predecessor.

## Existing adapter gaps (observed, no changes)

`src/saferev/transit.py` preserves active periods and selector objects, rejects differential feeds and labels normalized sent time as feed time. It stops after the configured alert limit and ignores fields outside its `_Alert` model (including current communication/impact periods), so its normalized list is not a complete snapshot/absence oracle. `src/saferev/sources.py::_wzdx_message` preserves properties including scope but does not put feed header, source list or geometry into structured_fields; source time uses event core update or properties update, not feed generation. `_wzdx_messages` slices features by limit. Therefore normalized output alone cannot implement all policies above. Raw envelope recovery/version-specific validation and relationship code are later work; no legacy schema/parser migration is claimed by this draft.

## Acceptance and stopping point

SOURCE-01/02 definition coverage: all four families have identity/version, ordering,
relationships, scope/time, duplicate, missing-context and removal rules, bound real
examples and explicitly authored unsupported-case counterexamples. Integration, full
collection, verified chains and source authentication remain future work. No Word
export is due before 1.8. Review/check receipts accompany this document.
