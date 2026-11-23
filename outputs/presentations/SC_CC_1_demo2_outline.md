# SC_CC_1 Demo 2 — Submission Slide Outline

**Project:** Can LLMs Understand What an Update Changes?  
**Team:** SC_CC_1 · Sai Ujwal · Aravind Adari  
**Presentation:** October 27, 2026  
**Research evidence through:** October 24, 2026  
**Length:** 20:00 · 18 slides · one handoff · 2:40 demo  
**Presenters:** Sai, Slides 1–9 (10:00); Aravind, Slides 10–18 (10:00)  
**Exports:** The existing PDF and PPTX predate this no-backup revision; regenerate after content review.

## Prompt used

> Create a submission-ready Demo 2 outline from current repository evidence. Include no backup or optional slides. Keep the presentation to exactly 20 minutes with two equal uninterrupted presenter sections, one handoff and a demo under three minutes. Focus on progress since Demo 1. Use concise, distinct audience bullets; put explanations and technical qualifications in speaker cues. Cover source processing, evidence, relationship inspection, scoped claims, guarded workflows, real-data comparison, model outcomes, scorecard, software practices, risks, client communication, GitLab delivery status and a dated next-step plan. Distinguish real-source observations, authored examples, operational tests, and semantic accuracy. Never imply unfinished research is complete. Finish with Thank You / Questions.

## Run of show

| # | Slide | Presenter | Time | End |
|---:|---|---|---:|---:|
| 1 | Can LLMs Understand What an Update Changes? | Sai | 0:30 | 0:30 |
| 2 | The problem: update without collateral change | Sai | 0:45 | 1:15 |
| 3 | What changed since Demo 1 | Sai | 1:00 | 2:15 |
| 4 | Four source families, one evidence pipeline | Sai | 1:10 | 3:25 |
| 5 | Preserve evidence from collection to result | Sai | 1:10 | 4:35 |
| 6 | Reconstruct history cautiously | Sai | 1:15 | 5:50 |
| 7 | Store claims at the right level of detail | Sai | 1:10 | 7:00 |
| 8 | Keep evaluation records within their permission | Sai | 1:00 | 8:00 |
| 9 | Real Iowa example: dates changed; status unknown | Sai | 2:00 | 10:00 |
| 10 | From source evidence to a checked proposal | Aravind | 0:50 | 10:50 |
| 11 | The host, not the model, controls application | Aravind | 0:55 | 11:45 |
| 12 | Durable jobs make failures inspectable | Aravind | 0:50 | 12:35 |
| 13 | What model tests established—and did not | Aravind | 0:55 | 13:30 |
| 14 | Score the needed change and preservation | Aravind | 1:10 | 14:40 |
| 15 | Demo: inspect, score, review a failure | Aravind | 2:40 | 17:20 |
| 16 | Fixes that protect data and decisions | Aravind | 0:55 | 18:15 |
| 17 | How we build, test and report progress | Aravind | 1:10 | 19:25 |
| 18 | Status, next milestones, questions | Aravind | 0:35 | 20:00 |

Rehearse in speaker order without interleaving. Sai owns the first 10 minutes; Aravind owns the second 10. Keep the demo to 2:40 and do not trigger new collection or inference during the presentation.

---

## Slide 1 — Can LLMs Understand What an Update Changes?

**Sai · 0:30**

**On slide**
- Can an update change only the facts it supports?
- Demo 2 · SC_CC_1
- Sai Ujwal · Aravind Adari

**Say**
- Briefly introduce Sai and the team.
- Preview the talk: new capabilities, evidence, and remaining work.

**Visual:** Clean white cover; title first, small source-to-revision motif.

## Slide 2 — The problem: update without collateral change

**Sai · 0:45**

**On slide**
- A new message may change some facts and leave others untouched.
- A safe system must add, revise, preserve or defer.
- A matching quotation alone does not prove correctness.

**Say**
- An illustrative road-work message changes an estimated end time. Location remains the same; actual reopening is still unknown.
- The project asks which stored claims evidence supports changing, which to preserve, and when to defer.
- Demo 1 showed a controlled revision transaction; Demo 2 focuses on the source history and safeguards needed to study this reliably.

**Visual:** Message entering a small set of facts: changed, unchanged, unknown.

## Slide 3 — What changed since Demo 1

**Sai · 1:00**

**On slide**
- From a controlled example to four source formats.
- From isolated claims to version history and scoped comparisons.
- From a prototype transaction to persistent inspection and scoring.

**Say**
- Since Demo 1, we added source ingestion and evidence retention, relationship inspection, a richer claim model, durable research workflows, and outcome scoring.
- The software is broader and more inspectable; real-data model evaluation and the fixed study remain incomplete.

**Visual:** Demo 1 → research infrastructure → current demonstrable state. Do not list every feature twice.

## Slide 4 — Four source families, one evidence pipeline

**Sai · 1:10**

**On slide**
- Weather alerts and archived emergency alerts.
- Transit service notices and road-work updates.
- Preserve each source’s own identity, timing and geography.

**Say**
- The sources are National Weather Service alerts, FEMA archived IPAWS alerts, GTFS-Realtime transit notices, and WZDx work-zone records.
- Each source has its own parser and keeps source-specific fields. FEMA here is an archive, not live emergency dispatch.
- Fetching is manual and bounded; it is not continuous monitoring.
- Technical detail: CAP uses declared sender/identifier/time references; transit can include separate active periods and route selectors; WZDx includes work-zone identity, geometry and estimated dates.

**Visual:** Four distinct inputs converging on a normalized record.

## Slide 5 — Preserve evidence from collection to result

**Sai · 1:10**

**On slide**
- Retain original source bytes.
- Link parsed records and findings to their exact input.
- Keep receipts and failed attempts for review.

**Say**
- Show the evidence trail: source capture → parsed record → comparison or model attempt → inspectable result.
- Digital fingerprints detect byte changes and bind a result to its input; they do not prove a source claim is true.
- Collection, parsing, dataset eligibility and model quality are separate checks.
- Retaining failures prevents timeouts or rejected responses from disappearing.

**Visual:** Four-node evidence trail with a visible failure branch.

## Slide 6 — Reconstruct history cautiously

**Sai · 1:15**

**On slide**
- Link versions through declared references or source rules.
- Flag missing parents, conflicts and invalid ordering.
- Treat links as candidates until context is checked.

**Say**
- Message versions are graph nodes; candidate relationships are directed links.
- Similar wording or nearby timestamps alone do not establish an update relationship.
- In the retained CAP corpus, 113 records parsed and 15 candidate links were found; seven pairs lacked complete older context. No three-message path was resolved.
- These are development-corpus counts, not accuracy or complete-history evidence.

**Visual:** Candidate pair, missing parent and conflict; label candidate links clearly.

## Slide 7 — Store claims at the right level of detail

**Sai · 1:10**

**On slide**
- Record what happened, where and when.
- Keep affected entities and time periods distinct.
- Attach source evidence to each claim.

**Say**
- A broad sentence is difficult to revise safely because place, affected lane or route, validity period and status can change independently.
- The scoped claim contract separates these dimensions and keeps citations with the claim.
- A missing current claim does not automatically mean retraction; ambiguous matches should defer.
- Technical detail: matching uses entity, predicate, geography and affected scope; value, activity and validity are assessed separately.

**Visual:** One claim separated into fact, place, affected part, time and evidence.

## Slide 8 — Keep evaluation records within their permission

**Sai · 1:00**

**On slide**
- Select only the permitted development record and context.
- Bind the view to its capture and current checks.
- Keep reserved records sealed.

**Say**
- A saved feed can contain development and reserved examples together. Permission to inspect one does not authorize opening or sending every sibling to a model.
- The selected view keeps source identity and transformation history; a separate admission check controls its use.
- This is an exposure safeguard, not proof that the full benchmark is complete.

**Visual:** One permitted record projected from an envelope; reserved siblings stay closed.

## Slide 9 — Real Iowa example: dates changed; status unknown

**Sai · 2:00**

**On slide**
- Same IA-92 eastbound feature, two saved versions.
- Estimated start: Oct 19 → Oct 14; end: Oct 22 → Oct 16.
- Vehicle impact stayed the same; event status was absent.

**Say**
- Walk through the saved WZDx comparison and readable report.
- Exact source estimates in UTC: start 2026-10-19 13:00 → 2026-10-14 13:00; end 2026-10-22 23:00 → 2026-10-16 23:00.
- Vehicle impact remained “all lanes open.” The source lacked event status, so the report leaves it undecided.
- Six observations reduced to two distinct contents and one bounded development pair. This is a source comparison—not an LLM judgment, a three-version chain, permission to apply an edit or global benchmark credit.
- Handoff: “I’ve shown how we preserve and compare the source. Aravind will explain proposals, safeguards, evaluation and what remains.”

**Visual:** Before/after with dates highlighted, impact checked, status marked “not provided”; label estimates and UTC.

**Evidence:** outputs/readable_change_report_v1/real_source_report.md · outputs/wzdx_pair_certificate_v1/actual_result.json

## Slide 10 — From source evidence to a checked proposal

**Aravind · 0:50**

**On slide**
- One model pass proposes a scoped change.
- A separate pass checks it against the source.
- Retain both responses and disagreements.

**Say**
- Aravind introduces himself at the sole handoff.
- Annotation and verification are separate stages, but separate prompts do not guarantee independent errors, particularly when the same model is used.
- The model suggests; the application validates and records. Verifier approval is not write permission.

**Visual:** Two lanes: source → proposal; source + proposal → verification; retained records → host gate.

## Slide 11 — The host, not the model, controls application

**Aravind · 0:55**

**On slide**
- Check source, permission and expected previous values.
- Save an eligible edit and its history together—or save neither.
- Reject unsupported or stale operations.

**Say**
- O1 gives a concrete safeguard result: on authored cases, a model proposed replacing unchanged content and the verifier supported it; the host rejected the non-executable operation.
- O1 completed two authored cases and four calls operationally. It did not measure accuracy.
- Current real-domain assessment remains application-disabled.

**Visual:** Three host checks followed by an O1 “proposal rejected” result.

## Slide 12 — Durable jobs make failures inspectable

**Aravind · 0:50**

**On slide**
- Save each stage and raw response.
- Resume without repeating completed stages.
- Inspect failures without launching another run.

**Say**
- Jobs, attempts, stage artifacts and terminal outcomes persist in SQLite.
- Recovery tests check stage reuse and retention of failures.
- The Q2 panel is read-only. It shows a real-input annotation timeout; verification never started.
- Recovery evidence is not a successful real-data model run.

**Visual:** Stages marked saved, failed and not run.

## Slide 13 — What model tests established—and did not

**Aravind · 0:55**

**On slide**
- Authored cases completed both model stages.
- Real annotation timed out with zero response bytes.
- Cloud request failed authentication; study has not run.

**Say**
- O1: two authored cases, four calls, operational-only.
- Q2: 6,085 input + 512 reserved output tokens fit the 8,192 context. Annotation timed out around 180 seconds with zero response bytes; verification and the control case were not dispatched.
- C2 returned HTTP 401. That is authentication evidence, not a model-quality result.
- Latest retained counters: 14 qualification reservations, zero study attempts. Stopped protocols are not restarted.

**Visual:** Three outcomes: authored complete, real timeout, authentication rejected. Do not chart these as accuracy.

**Evidence:** outputs/week_one_operational_o1/summary.json · outputs/week_one_context_q2/summary.json · outputs/ollama_cloud_c2_connectivity_v1/result.json

## Slide 14 — Score the needed change and preservation

**Aravind · 1:10**

**On slide**
- Count required changes in the recorded result.
- Check whether unrelated claims stayed unchanged.
- Keep rejected, failed and unrun cases visible.

**Say**
- In supplied authored profiles, expected outcomes achieve 1/1 required changes and preserve 5/5 unaffected claims. Preserve-everything achieves 0/1 and 5/5. Changing an unaffected claim preserves 4/5.
- Doing nothing avoids collateral edits but misses a required update; changing too much causes a different error.
- These supplied outcomes demonstrate the scorer, not model accuracy or the final study.
- Intended versus recorded outcomes are separate; failed and unrun cases remain visible; zero-denominator rates are undefined.

**Visual:** Grouped bars for required changes (out of 1) and unaffected claims preserved (out of 5), labeled “authored examples.”

**Evidence:** outputs/scoped_outcome_scorecard_v1/README.md

## Slide 15 — Demo: inspect, score, review a failure

**Aravind · 2:40 maximum**

**On slide**
- Inspect a saved real-source comparison.
- Contrast supplied scorecard outcomes.
- Review the retained timeout record.

**Demo sequence**

| Time | Action | Point |
|---|---|---|
| 0:00–0:50 | Open saved IA-92 report | Changed estimates, unchanged impact, missing status |
| 0:50–1:40 | Open authored outcome scorecard | Required change and preservation; identify fixture |
| 1:40–2:30 | Inspect Q2 metadata | Zero response bytes; verification not dispatched |
| 2:30–2:40 | Close | “The source comparison works; the real model study remains.” |

**Say**
- Use saved artifacts/screenshots if the interface is unavailable. Do not fetch new data, expose reserved records or trigger inference.
- Saved source-view verification once took about 66 seconds; that is custody/software-check time, not inference time.
- Stop at 2:40; do not navigate into unrelated features.

**Visual:** Three genuine screenshots, one per demo stage; check that no private or reserved data appears.

## Slide 16 — Fixes that protect data and decisions

**Aravind · 0:55**

**On slide**
- Match references within the correct source identity.
- Reject registry writes if screened data changes.
- Bound decompression and detect incomplete streams.

**Say**
- Source-scoped identity prevents resolving a reference against the wrong provider.
- Header-only CAP cancellations are retained rather than discarded for lacking an information block.
- Compare-and-swap registry checks reject writes after screened data changes.
- The bounded decoder limits decompressed output and verifies stream completion. Controlled tests reproduce these cases; no real-source corruption is claimed.

**Visual:** Three trigger → fix → protection rows.

## Slide 17 — How we build, test and report progress

**Aravind · 1:10**

**On slide**
- Python contracts, SQLite history, Streamlit inspection.
- Test invalid edits, restart and stale results.
- Share dated evidence; verify GitLab delivery requirements.

**Say**
- The engineering loop is bounded implementation, success/failure-path tests, retained evidence and a versioned checkpoint.
- Latest retained full software check, dated October 24: 1,264 passed, one platform-specific test skipped, 21 subtests passed; Ruff and strict Mypy also passed.
- These are historical software checks, not a fresh run for this presentation or semantic-accuracy evidence.
- Private GitHub checkpoints are verified. Confirm whether this course also requires an update through GitLab; do not claim GitLab is current until checked.
- Progress reports and agenda requests are communication records, not proof of client approval.

**Visual:** Change → regression checks → evidence → checkpoint; small Python / SQLite / Streamlit / pytest labels.

**Evidence:** outputs/scoped_outcome_scorecard_v1/README.md · docs/maintenance/GITHUB_SYNC.md

## Slide 18 — Status, next milestones, questions

**Aravind · 0:35**

**On slide**
- Working: source inspection, authored workflows and outcome scoring.
- Next: qualify runtime, connect real-data stages, freeze the study.
- Thank you — questions?

**Say**
- ISU Linux and Nova access is available, but the project runtime, model workload and performance were not qualified in the evidence snapshot.
- Next gates: resolve authentication accounting and study budget; qualify one bounded runtime; integrate real-data annotation and separate verification; freeze and run the five-method study; reproduce outcomes and report remaining source gaps.
- Future dates are proposals, not approved commitments. Confirm course deadline and GitLab requirements.

**Visual:** Three exits: runtime receipt → frozen study/results → reproducible release report; end on Thank You / Questions.

## Final slide-production rules

- Keep no more than three short bullets on each slide; move explanations into speaker notes.
- Label authored examples, real-source observations and operational results directly.
- Do not claim continuous monitoring, completed real-model evaluation, benchmark closure, semantic accuracy or target-GPU speed.
- Do not combine corpus counts, model calls, test counts and scorecard denominators into one metric.
- There are no backup or optional slides. Rehearse the 10-minute speaker sections sequentially.
