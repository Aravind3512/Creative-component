# Saved-envelope recovery and NWS event-cue review

Prepared October 4, 2026 (America/Chicago). Run
`.venv/bin/python -m saferev.recovery_audit` to reproduce
`CAP_saved_envelope_recovery_audit.json` from the existing source manifest, saved
`nws-*.json` feed envelopes, and saved pair XML. This is read-only; it does not fetch,
replace, or synthesize a CAP record.

| Check | Result |
| --- | ---: |
| Saved NWS JSON envelopes checked | 16 |
| Distinct missing predecessor tuples affecting candidate pairs | 7 |
| Tuples appearing as a JSON feature's own sender/identifier/sent | 0 |
| Tuples appearing in a JSON feature's `references` | 7 |
| Distinct parent P-VTEC event cues among the seven NWS pairs | 7 |

The seven missing tuples are **mentioned**, but the saved envelopes contain no
primary feature with those exact CAP identities. A reference mention supplies a
pointer, not the predecessor's text or an additional chain node. Candidate indices
2 and 12 need the missing record directly at the child; indices 1, 5, 9, 10, and 14
need an older predecessor cited by the available parent. The JSON output records
each tuple, affected candidate index, and the envelope files that mention it.

The existing broad NWS review group contains seven flood-warning pairs. Their saved
parent and child XML each have a matching within-pair P-VTEC event cue, but the seven
pairs have seven different event tracking numbers: 0067, 0068, 0069, 0072, 0073,
0075, and 0076. This is **evidence that the one review group combines distinct VTEC
event tracks**, not proof of seven independent physical floods or complete chains.
The group remains a conservative leakage guard while the split policy is reviewed.
NWS [VTEC guidance](https://www.weather.gov/media/vtec/VTEC_explanation10-24.pdf)
describes the office, phenomenon, significance, and event tracking number fields.

The four Georgia DOT Cancel pairs still share a headline but have separate explicit
CAP references and no comparable event key in this audit. Their broader review group
also remains a leakage guard; shared wording alone does not merge them into a chain.

**Recovery limit.** The saved envelopes do not recover the seven missing CAP messages.
The [NWS API documentation](https://www.weather.gov/documentation/services-web-api)
states that `/alerts` contains alerts from the past seven days and directs users to
NCEI for an official archive. These missing records were issued September 21, about
two weeks before this review. An attempted web open of one direct alert URL returned
an internal tool error, which is inconclusive about endpoint availability. No live
record was added or counted as recovered.

**Next immediate step.** Investigate an official archive or other saved source for
the exact seven predecessor tuples. Validate any retrieved bytes and sender/time/ID
before adding them to the corpus. If unavailable, keep the seven pairs marked as
incomplete context and choose a split policy that does not present them as complete
chains.
