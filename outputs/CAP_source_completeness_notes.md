# Saved CAP source-completeness and review-group manifest

Prepared October 4, 2026 (America/Chicago) from the current saved XML corpus. Run
`.venv/bin/python -m saferev.source_manifest` to reproduce
`CAP_source_completeness_groups.json`. The command reads `data/raw/*.xml`, confirms the
candidate-link order against `CAP_cancellation_audit.json`, and does not fetch or change
source records.

| Observation | Current result |
| --- | ---: |
| Unique normalized saved CAP snapshots | 113 |
| Source-declared candidate links | 15 |
| Reference issues from the existing inspector | 37 |
| Saved messages with one or more unresolved/rejected declared references | 29 |
| Candidate pairs whose declared ancestor closure is incomplete | 7 |
| Accepted reference components containing three or more messages | 0 |
| Conservative leakage-review groups among candidate pairs | 6 |

**Direct vs ancestral gaps.** The two Update children at candidate indices 2 and 12 each
cite another direct predecessor missing from the saved corpus. Five other NWS Update
pairs (indices 1, 5, 9, 10, 14) have their direct child reference resolved, but their
available parent cites an older missing message. Therefore seven candidate pairs have
incomplete **declared ancestry**. The other eight pairs have their declared ancestors
present *within this snapshot*; that is not independent verification that the source
history or real incident is complete.

**Grouping for later evaluation.** Seven NWS flood-warning pairs form one deliberately
coarse review group because they share sender, event type, and parent issue date. Four
GDOT I-285 closure/cancellation pairs form another because they share sender, event
type, and parent headline. Four other pairs remain singleton review groups. These
groups are **leakage guards**, not established event identities. They keep obviously
related examples together if a whole-event split is later attempted; broad grouping
may also combine distinct incidents. The JSON records each group's rule and members.

**Why this matters.** Counting the 15 resolved edges as 15 complete chains would hide
older missing warnings. Splitting closely related flood or road-closure pairs across
development and test sets would also make evaluation look stronger than it is. The
manifest supplies a reproducible queue of unresolved/rejected references and marks
the completeness limit for every saved message and candidate pair.

**What remains uncertain.** Matching a declared reference does not authenticate a
message or its issuer. The local IPAWS/NWS classification still follows saved-file
naming. `declared_ancestor_closure_present` means all references declared by records
reachable in this saved snapshot resolved through the existing inspector; it does not
detect omitted declarations, missing records outside the sample, or semantic errors.
The grouping rules have not been independently reviewed as incident identities.

**Next immediate step.** Review the six leakage groups and prioritize recovery of the
missing NWS predecessor tuples. If enough real events become sufficiently complete,
freeze an event-level development/test manifest; otherwise keep the pilot explicitly
incomplete and run missing-context diagnostics rather than claiming five complete
chains.
