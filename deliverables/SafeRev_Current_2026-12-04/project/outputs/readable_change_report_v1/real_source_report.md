# Source change report

This compares two source observations. It does not decide whether the model understands the change.

- Possible changes: 2
- Same supported field values: 1
- Cannot decide: 1

## What changed and what stayed the same

| Field | Before | After | Finding |
| --- | --- | --- | --- |
| Vehicle impact | all-lanes-open | all-lanes-open | Same supported field value |
| Event status | Not available — do not infer a value | Not available — do not infer a value | Cannot decide |
| Scheduled start | 2026-10-19T13:00:00+00:00 \(estimated\) | 2026-10-14T13:00:00+00:00 \(estimated\) | Possible change |
| Scheduled end | 2026-10-22T23:00:00+00:00 \(estimated\) | 2026-10-16T23:00:00+00:00 \(estimated\) | Possible change |

## Why these findings are limited

- **Vehicle impact:** Bound field values compared; semantic judgment/applicability remain unresolved
- **Event status:** Field is absent, unknown or unsupported; no inference from other fields
- **Scheduled start:** Bound field values compared; semantic judgment/applicability remain unresolved
- **Scheduled end:** Bound field values compared; semantic judgment/applicability remain unresolved

- Only vehicle impact, event status, scheduled start and scheduled end are covered.
- Older ancestry, intermediate observations and assertion applicability remain unknown.
- Scheduled dates do not establish observed reopening or inferred event status.
- Source quotations prove presence, not semantic correctness.
- LLM annotation: not included in this source-only report.
- Separate LLM verification: not included in this source-only report.
- Execution: not authorized. The report applies no catalog changes.
- Global benchmark quota credit: zero.

## Source identity and evidence

Observation relationship: CHANGED\_OBSERVATION.

### Before observation

- Publisher: Iowa DOT
- Event identity: wzdx-event:7e2dbbbb203a374454092a1071723beae2f8bdf9061ddb16f85a5ba26bd2b817
- Version: d16f4ecde7f3ca7da40bb6d596564234e04c450ddebd9441d252443b30f652a6
- Selected-view SHA-256: 93bc9fb06b975be4254399bae07b257169946930c84ec40411f3296c5c4519c3
- Parent capture SHA-256: 2d99105949d12b3a1c08324b4cd4381dc87b51ecf8cabfd9cc4e71f10fe21cce
- Mapping SHA-256: 238c18b66ebf5c0ab3a9455d985d37a7ed1f60e2f5843b267d173f1bc8ff270c

**Vehicle impact — quoted evidence**

- /features/0/id: OpenTMS-Event24619017995
- /features/0/geometry: \{&quot;coordinates&quot;:\[\[-92.695809,41.288789\],\[-92.695809,41.288789\]\],&quot;type&quot;:&quot;MultiPoint&quot;\}
- /features/0/properties/core\_details/road\_names: \[&quot;IA-92&quot;\]
- /features/0/properties/core\_details/direction: eastbound
- /features/0/properties/vehicle\_impact: all-lanes-open

**Scheduled start — quoted evidence**

- /features/0/id: OpenTMS-Event24619017995
- /features/0/geometry: \{&quot;coordinates&quot;:\[\[-92.695809,41.288789\],\[-92.695809,41.288789\]\],&quot;type&quot;:&quot;MultiPoint&quot;\}
- /features/0/properties/core\_details/road\_names: \[&quot;IA-92&quot;\]
- /features/0/properties/core\_details/direction: eastbound
- /features/0/properties/start\_date: 2026-10-19T13:00:00Z
- /features/0/properties/start\_date\_accuracy: estimated

**Scheduled end — quoted evidence**

- /features/0/id: OpenTMS-Event24619017995
- /features/0/geometry: \{&quot;coordinates&quot;:\[\[-92.695809,41.288789\],\[-92.695809,41.288789\]\],&quot;type&quot;:&quot;MultiPoint&quot;\}
- /features/0/properties/core\_details/road\_names: \[&quot;IA-92&quot;\]
- /features/0/properties/core\_details/direction: eastbound
- /features/0/properties/end\_date: 2026-10-22T23:00:00Z
- /features/0/properties/end\_date\_accuracy: estimated

### After observation

- Publisher: Iowa DOT
- Event identity: wzdx-event:7e2dbbbb203a374454092a1071723beae2f8bdf9061ddb16f85a5ba26bd2b817
- Version: 24d9af018e797d23856df8ae9eebd669047e456b40850da0de50a510c6a9b2dd
- Selected-view SHA-256: e836fdf5577df1e451bad812ccf98be1b22dd486e4fe2e3b7137b7c35cb21a8d
- Parent capture SHA-256: cad807faee40b4711b5eacf0994a9459a04abc7ada02ac35eaab8f0acfc6dcb7
- Mapping SHA-256: 238c18b66ebf5c0ab3a9455d985d37a7ed1f60e2f5843b267d173f1bc8ff270c

**Vehicle impact — quoted evidence**

- /features/0/id: OpenTMS-Event24619017995
- /features/0/geometry: \{&quot;coordinates&quot;:\[\[-92.695809,41.288789\],\[-92.695809,41.288789\]\],&quot;type&quot;:&quot;MultiPoint&quot;\}
- /features/0/properties/core\_details/road\_names: \[&quot;IA-92&quot;\]
- /features/0/properties/core\_details/direction: eastbound
- /features/0/properties/vehicle\_impact: all-lanes-open

**Scheduled start — quoted evidence**

- /features/0/id: OpenTMS-Event24619017995
- /features/0/geometry: \{&quot;coordinates&quot;:\[\[-92.695809,41.288789\],\[-92.695809,41.288789\]\],&quot;type&quot;:&quot;MultiPoint&quot;\}
- /features/0/properties/core\_details/road\_names: \[&quot;IA-92&quot;\]
- /features/0/properties/core\_details/direction: eastbound
- /features/0/properties/start\_date: 2026-10-14T13:00:00Z
- /features/0/properties/start\_date\_accuracy: estimated

**Scheduled end — quoted evidence**

- /features/0/id: OpenTMS-Event24619017995
- /features/0/geometry: \{&quot;coordinates&quot;:\[\[-92.695809,41.288789\],\[-92.695809,41.288789\]\],&quot;type&quot;:&quot;MultiPoint&quot;\}
- /features/0/properties/core\_details/road\_names: \[&quot;IA-92&quot;\]
- /features/0/properties/core\_details/direction: eastbound
- /features/0/properties/end\_date: 2026-10-16T23:00:00Z
- /features/0/properties/end\_date\_accuracy: estimated

## Report binding

Format: saferev-source-change-report-v1.
Comparison SHA-256: bba058a8e93d8c8c9ed32300ab4aa01616f45236b056dc9b84f862ef4390e49d.
This hash binds the saved comparison; it does not renew source eligibility.
