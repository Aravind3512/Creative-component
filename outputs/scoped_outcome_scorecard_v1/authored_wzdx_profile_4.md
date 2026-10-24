# Authored scoped outcome scorecard

Controlled structural agreement only; no independent semantic accuracy is measured.
LLM annotation: not run. Separate LLM verification: not run. Model calls: 0.
Execution: not authorized. Recorded snapshots are supplied offline fixture outcomes.
No study runtime/input/method freeze or real-data quota credit is granted.

Method/profile: Rejected / failed / pending
Input SHA-256: b8def839185c1dfa27b31f37e8c4741ebc46d645ae0f7535b9212eedc96a0029
Scheduled cases: 3; supplied outcomes: 2.
COMPLETED: 0; REJECTED: 1; FAILED: 1; NOT_RUN: 1
Explicit DEFER decisions: 0.

| Measure | Intended snapshot | Recorded snapshot |
| --- | --- | --- |
| Cases with measurable snapshots / scheduled | 1/3 (33.3%) | 1/3 (33.3%) |
| Exact expected states / measured | 0/1 (0.0%) | 0/1 (0.0%) |
| Expected claim changes achieved / measured expected changes | 1/1 (100.0%) | 0/1 (0.0%) |
| Unaffected claims preserved / measured unaffected claims | 0/1 (0.0%) | 1/1 (100.0%) |
| Unsupported claim changes / measured changes | 1/2 (50.0%) | 0/0 (undefined) |

Completed cases with both matching decision and recorded state: 0/3 scheduled cases.
A matching unchanged state cannot turn a rejection, failure or missing run into success.
Missed changes include wrong final values. Unexpected changes include unsupported additions, removals or edits outside the declared expected change set.
Only exact supplied fields are compared; provenance-only refreshes do not count as content changes. Claim IDs are stable fixture correspondence keys; no text rematching.

Intended unmeasured: 0 expected changes, 4 unaffected claims; unavailable cases: authored\-WZDX\-2, authored\-WZDX\-3.
Recorded unmeasured: 0 expected changes, 4 unaffected claims; unavailable cases: authored\-WZDX\-2, authored\-WZDX\-3.

| Case | Status | Expected decision | Recorded decision | Reason |
| --- | --- | --- | --- | --- |
| authored\-WZDX\-1 | REJECTED | APPLY | APPLY | Authored rejection; original catalog retained |
| Intended: achieved=\[&\#x27;authored\-WZDX\-access&\#x27;\]; missed=\[\]; preserved=\[\]; altered unaffected=\[&\#x27;authored\-WZDX\-access\-signage&\#x27;\]; unexpected=\[&\#x27;authored\-WZDX\-access\-signage&\#x27;\]; wrong=\[\] | | | | |
| Recorded: achieved=\[\]; missed=\[&\#x27;authored\-WZDX\-access&\#x27;\]; preserved=\[&\#x27;authored\-WZDX\-access\-signage&\#x27;\]; altered unaffected=\[\]; unexpected=\[\]; wrong=\[\] | | | | |
| authored\-WZDX\-2 | FAILED | PRESERVE | Not measured | Authored failure; after\-state was not measured |
| authored\-WZDX\-3 | NOT_RUN | DEFER | Not measured | No outcome supplied for this scheduled authored case |
