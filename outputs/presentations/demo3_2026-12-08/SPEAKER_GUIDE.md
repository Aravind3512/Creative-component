# Demo 3 speaker guide

27 minutes of main content, plus questions. Sai: slides 1–12 (13:30). Aravind: slides 13–24 (13:30). Rehearse near 125 words per minute, including short pauses to inspect diagrams. The script contains 3156 words.

## 1. Can Language Models Understand What an Update Actually Changes?

Sai — 0:30; cumulative 0:00–0:30

Our project asks whether a language model can identify the particular information an update supports changing while preserving facts that the update leaves unchanged. Today we present the work after Demo 2, the practical constraints we encountered, and what our evidence supports. We will show both progress and limitations.

Sources:

- User request and supplied presentation brief, pages 1–5.

## 2. What should an update actually change?

Sai — 1:10; cumulative 0:30–1:40

Consider a road-work notice. The earlier record says work ends at six o’clock. A later message moves that estimate to eight o’clock. A useful system should update the declared end time while keeping the bridge and direction the same. It should also resist an attractive but unsupported conclusion: the estimate alone does not confirm that the road has reopened. This is the selective revision problem. A summary can mention the new time and still fail to preserve the right state. SafeRev makes the individual decision inspectable: what changed, which prior fact it refers to, what stayed the same, and where the evidence stops. This example is authored to explain the method. Later we will show a historical Iowa source comparison and actual retained model responses, each labeled separately. Keep these questions in mind throughout the workflow: did we change the right field, preserve the rest, and avoid inventing a conclusion?

Sources:

- Supplied brief, pages 3, 15 and 39; authored teaching illustration, not a measured model result.

## 3. A stronger platform, with an unfinished study

Sai — 1:00; cumulative 1:40–2:40

The strongest result of this phase is the engineering platform around the research question. We connected more of the evidence path, made pending and failed work easier to inspect, and improved how a visitor discovers the project’s model evidence. The low points are equally important. We do not have a retained qualified Nova real-pair result in the supplied evidence. The original benchmark and reference prerequisites remain open. The tested frontend also differs from the hosted release captured in our brief. We will explain why these gaps matter and what workarounds are already implemented. A final academic presentation can give a complete account of the work without calling every research gate complete. Our contribution is a clearer and more testable path to answering the question, together with preserved evidence of where the current approach fails.

Sources:

- Supplied brief, pages 2, 22–27; docs/project/STATE.md, December 7 checkpoint.

## 4. Demo 2 established the research foundation

Sai — 0:50; cumulative 2:40–3:30

Demo 2 had already moved beyond single-alert summaries. It included four source families, retained raw evidence, scoped claims, and a guarded path from proposal through separate verification to recorded state. The demonstration also included the Iowa road-work comparison, authored scorecards and failed model attempts. We treat all of that as our historical baseline. The original study still needed coverage, frozen inputs, separate reference production and a qualified runtime. Our later work connects the engineering dependencies around those requirements and makes their evidence easier to inspect. A polished interface should communicate progress without making an incomplete experiment look finished.

Sources:

- SafeRev Post-Demo-2 Presentation Brief, December 8, 2026, page 8.

## 5. What changed after Demo 2

Sai — 1:00; cumulative 3:30–4:30

The work since Demo 2 has three main increments. November established durable operational boundaries and a read-only public projection. December fourth connected root and child acquisition, prepared evidence, local queues, authored revision stages and evaluation controls into an offline path. December seventh added the finite Nova route and a hosted shell. December eighth broadened monitoring, improved source-time interpretation and made historical LLM responses discoverable. Each increment has a different evidence level. Local controls demonstrate software composition. Observed collection demonstrates what a source returned. A hosted capture shows what a visitor saw. None alone establishes model accuracy or completes the benchmark. The next slides explain how these increments fit together.

Sources:

- SafeRev Post-Demo-2 Presentation Brief, December 8, 2026, page 9.

## 6. The complete evidence-to-result workflow

Sai — 1:30; cumulative 4:30–6:00

Read this workflow from left to right. Observation preserves the source material and its timing before any interpretation. Comparison asks whether the versions refer to an appropriate identity and scope. The model then proposes a limited judgment about fields, rather than receiving permission to rewrite an entire record. A separate verification pass reviews the candidate against source evidence. That can reveal problems or disagreements, but it remains a model judgment. The host then checks the conditions for an executable update, including permission and the expected old state. Finally, the system records both the outcome and its history. Rejection, uncertainty and failure are useful outcomes because they explain why a value stayed unchanged. The workflow also has two different destinations. A private operational path retains detailed source and stage evidence. A public interface receives only reviewed saved information. Local controlled tests exercise the connected software path. The missing operational milestone is a qualified real runtime completing the admitted workload. This diagram explains the design and implemented boundaries, not an assertion that every connection is currently active in production.

Sources:

- docs/PROJECT_REQUIREMENTS.md, intended final workflow; docs/project/ARCHITECTURE.md, December 4 composition; supplied brief, pages 2, 11–12, 18.

## 7. Collection, compute and the website run separately

Sai — 1:20; cumulative 6:00–7:20

An important post-Demo-2 design decision was to separate collection, model processing, and the website. A visitor opening Streamlit should not be responsible for keeping a collector alive, and the website should not require a GPU to remain allocated. The collection clock gathers bounded source observations and records outcomes. The compute clock processes admitted work in finite jobs when the scheduler makes resources available. The website clock serves a sanitized read-only result or explicitly reports that qualified results are unavailable. Between those clocks, durable storage provides the handoff. This design addresses the practical limits of university computing: jobs can wait in a queue, time out, or end when their allocation expires. Ending a GPU allocation should leave an inspectable receipt rather than erase the public result. The scheduled source-only monitoring route is already observed in GitHub Actions. The full operational model and managed-service path still need their own admission and target-environment evidence. We therefore label each connection as tested, observed, or pending rather than drawing every arrow as an active production service.

Sources:

- SafeRev Post-Demo-2 Presentation Brief, December 8, 2026, page 10.

## 8. Retain work so interruption stays visible

Sai — 1:05; cumulative 7:20–8:25

Durability means retaining enough evidence to understand work after a process ends. The path preserves original source material, assigns a work item, and records each processing stage. Pending, running, failed, deferred and completed are distinct processing states. Raw responses and parsed outcomes remain separate, so a parsing failure cannot quietly become a replacement answer. Before an update commits, the host checks the expected old state. This helps prevent a stale worker from overwriting a newer value. Completed stages support recovery, while an ambiguous attempt remains visible for inspection. Local database and disposable PostgreSQL tests exercise these contracts. Actual cross-host recovery and managed-service permissions still require validation in the intended environment.

Sources:

- SafeRev Post-Demo-2 Presentation Brief, December 8, 2026, page 11.

## 9. Bound acquisition before handing work onward

Sai — 1:05; cumulative 8:25–9:30

An NWS index can advertise linked alert bodies. Retrieving those bodies costs additional requests and bytes, so the newer integration treats that as a separate bounded step. The selected child proposal binds to the completed parent evidence and its own finite reservations. Source bytes, decoding behavior, campaign identity and prepared-bundle checks stay connected through intake. This matters when retrieval is partial, interrupted or inconsistent with the proposed input. Unknown work remains explicit. It does not automatically become success or free capacity to repeat. Controlled offline transports exercised the connected path. That demonstrates testable acquisition and handoff boundaries, while actual campaigns and reserved model access still need their own admission evidence.

Sources:

- SafeRev Post-Demo-2 Presentation Brief, December 8, 2026, page 12.

## 10. Monitoring now exposes more source coverage

Sai — 1:10; cumulative 9:30–10:40

The first monitoring version sampled only twenty records per source. Actual responses showed why that was misleading as a user experience: the weather and Iowa road-work envelopes contained hundreds of entries. The newer collector inspects up to one thousand records for current feeds and one hundred records for the delayed IPAWS archive page, within existing byte and timeout bounds. A verified December 8 collection inspected 467 NWS entries and retained 466, retained 510 Iowa records, and retained 108 MBTA observations with four projection-size rejections. IPAWS returned one hundred archive entries and explicitly reached its page ceiling. These are source observations, not nationwide hazard counts. The retained snapshot at that verification contained 1,561 versions across 1,390 identities. The screenshots in this brief use an earlier dated public snapshot, so their counts are smaller and must not be mixed with the later run. The key improvement is transparent accounting: coverage limits, excluded records, compacted scope, rejected records, identities, and retained versions are shown separately.

Sources:

- Supplied brief, page 13 and evidence R6–R7, pages 30–31.
- https://github.com/Aravind3512/Creative-component/actions/runs/48098733191
- https://github.com/Aravind3512/Creative-component/blob/6b963dea24ef919894a1da106ee327bd3da1b724/monitor.json

## 11. Inspect source history before interpreting it

Sai — 1:40; cumulative 10:40–12:20

This is the first short walkthrough, using saved screenshots rather than depending on the network during the presentation. Start with the tested monitoring view. Explain the data origin and the displayed snapshot time before mentioning any count. The saved preview is deliberately stale at capture time, so unknown or stale is the correct status; it is not evidence that every source currently has zero issues. Then identify the source filters, search field, status/history selector, and paging controls. Paging affects what the user sees, not the collector's acquisition ceiling. Select one retained identity and follow its source time, observation time, structured fields, and timeline. If explicit CAP predecessor references are available, describe them as source-declared links, not as an authenticated complete event history. Use the original Iowa comparison to illustrate a supported change in declared dates while vehicle impact remains the same and event status is absent. That comparison is historical and deterministic; it is not a fresh model outcome. This walkthrough connects the data-accounting improvements to the research question: which field changed, which did not, and which cannot be established. Aravind will now explain the compute and frontend integration around that evidence path.

Sources:

- SafeRev Post-Demo-2 Presentation Brief, December 8, 2026, page 15.

## 12. The Iowa example changes estimates only

Sai — 1:10; cumulative 12:20–13:30

This is the retained Iowa road-work comparison that appeared in Demo 2. We include it because it makes selective revision concrete, not because it is a new experiment. The two retained versions refer to an Iowa DOT IA-92 eastbound record. Both declared estimates changed: the start moved from October nineteenth to October fourteenth, and the end from October twenty-second to October sixteenth, at the displayed UTC times. Vehicle impact stayed all-lanes-open. The source did not supply an event status that establishes completion. These observations support a bounded comparison of fields. They do not prove a complete incident history, a confirmed reopening, or that a language model interpreted the pair correctly. The interface should make the changed and preserved fields easy to see while leaving the unresolved condition visible. That is the evidence Sai’s source workflow hands to the model and execution layers. Aravind will now explain the compute and user-facing result story.

Sources:

- Supplied brief, Figure 10 on page 41, rendered from original Demo 2 slide 11. Dates are October 2026, UTC.

## 13. Finite compute shapes the operating design

Aravind — 1:10; cumulative 13:30–14:40

Nova supplies finite compute resources for model jobs. Slurm allocates resources according to availability and account rules. Login, staging, allocation, qualification and inference are separate milestones. Our project uses a six-hour operating constraint. That is our constraint, not a universal university policy. The finite presentation route is shorter still. The retained setup evidence included runtime modules and instructional GPU availability. Direct agent SSH authentication failed, so the user used OnDemand for staging and verified the transfer checksums. Submission alone did not establish success. The route requires the expected allocation before model dispatch. Keeping this worker separate from the website lets reviewed saved results remain available while analysis waits or a job ends.

Sources:

- Supplied brief, pages 4, 16, 23, 26.
- https://research.it.iastate.edu/nova
- https://research.it.iastate.edu/guides/slurm

## 14. Qualification and host permission are separate gates

Aravind — 1:15; cumulative 14:40–15:55

The finite presentation path makes the proposed workload concrete before a model call. It pins the runtime binary, model digest, source-pair certificate, account, GPU resources, and time window. Its plan is limited to two hours, no more than two thirty-minute GPU jobs, and at most ten calls: eight calls for four authored qualification cases, followed by at most two calls for one real development pair if qualification passes. Negative verifier cases check whether the separate review can reject a wrong candidate. Calls are reserved durably before dispatch, raw responses are retained before parsing, and a failed or unknown attempt is not silently resampled. Annotation and verification still do not grant execution permission. The host checks source binding, expected old values, scope, and final state transitions. Local tests exercised this software with a deterministic transport; they did not qualify a real Nova runtime. Those controls remain useful even when the actual model is unavailable, because they make the conditions for a future real result reviewable.

Sources:

- deploy/nova/PRESENTATION_RELEASE.md; src/saferev/operations/finite_model.py.
- Supplied brief, page 18. Real Nova qualification remains unverified.

## 15. Make the research evidence easy to discover

Aravind — 1:00; cumulative 15:55–16:55

The earlier LLM page opened on an empty qualified-results view. That hid useful retained experiments and made the project appear less complete than its evidence justified. The refreshed interface opens on saved historical responses and provides a direct homepage route to them. It preserves monitoring, comparisons, demonstrations and scorecards. A reader can distinguish the source observation, model proposal, verifier judgment and host outcome. Historical evidence remains useful when no qualified operational result is available. The improvement is discoverability with honest labeling, rather than simply a new appearance. This is the tested frontend from draft PR number four. It is separate from the hosted interface in the supplied screenshots.

Sources:

- Supplied brief, page 19 and Figure 4.
- https://github.com/Aravind3512/Creative-component/pull/4

## 16. Hosted release and tested preview differ

Aravind — 1:30; cumulative 16:55–18:25

The two groups of pictures answer different questions. The hosted screenshots show what a visitor could actually access at the verified address: the older public shell, an empty published snapshot, and explicit not-qualified and not-run states. Those screens are not evidence that collection never occurred elsewhere; they describe that publication backend. The preview screenshots show the newer implementation using an existing dated public monitoring snapshot. It has source and status filters, retained versions, history, paging, and a clear historical LLM results view. Because that snapshot is old relative to capture time, the stale warning is meaningful and remains visible. We should not replace it with a green indicator merely to improve the presentation. Walk through the homepage research action, then the analysis view, then the distinction between a model proposal and recorded state. The website walkthrough is read-only: do not click retrieval controls, submit a Slurm job, or initiate inference during the talk. If the network fails, these pictures preserve the exact teaching points. Showing hosted and preview states honestly also explains the next deployment task without claiming that task already happened.

Sources:

- Supplied brief, Figures 1, 4, pages 32 and 35.
- https://saferev-sc-cc-1.streamlit.app/
- https://github.com/Aravind3512/Creative-component/pull/4
- Authoring check: web tool could not independently inspect the hosted URL. These are supplied dated captures.

## 17. The public release states its research status

Aravind — 0:55; cumulative 18:25–19:20

The public release explains the research question and method. Its hosted capture also states the limits: Not Qualified, Not Run and zero published records. Those are runtime, study and publication states. They do not mean that upstream sources have no alerts or that no engineering work exists. The newer preview exposes observations and historical model responses more clearly, but a tested preview does not establish the hosted release. We can support a public research interface and a more inspectable platform. We are not claiming a published paper or a final performance result. Stronger claims must follow stronger retained evidence.

Sources:

- Supplied brief, Figures 1–3, pages 32–34, and pages 4, 20. Public question and labels transcribed from supplied hosted captures.

## 18. Model agreement still required a host decision

Aravind — 1:40; cumulative 19:20–21:00

The new display contains actual saved model responses, not newly invented examples labeled as AI output. They come from the October 20 O1 experiment, which used two authored inputs and completed four calls. In the first case, the prior and new value were both MONITOR. The model nevertheless proposed APPLY with a REPLACE operation, and the separate verifier returned SUPPORTED. The host rejected that replacement because the content was unchanged. In the second case, the authored new value changed from PREPARE to EVACUATE. The model again proposed a replacement and verification was supportive, but the host accepted an assessment only. Execution was not authorized, so the catalog retained PREPARE. Equal before and after hashes support the unchanged-state claim. These cases demonstrate why separate verification is useful but insufficient, and why host-controlled execution remains necessary. The model experiment itself predates Demo 2; making its evidence visible and easier to interpret is the new frontend contribution. We do not convert two exposed authored cases into a model accuracy percentage, a qualified live service, or evidence of successful real-world emergency decisions.

Sources:

- Supplied brief, page 21 and Figures 6–7.
- https://github.com/Aravind3512/Creative-component/blob/87e807cc69fac1b6dd42d92981a61fc2a1842ed9/outputs/week_one_operational_o1/summary.json

## 19. Engineering checks passed within defined scopes

Aravind — 1:05; cumulative 21:00–22:05

The reported frontend candidate passed 1,681 local tests, with one platform skip and twenty-one subtests. Its focused set passed eighty-three tests, and GitHub Actions repeated that focused set on Python 3.11. Changed frontend lint and new-module strict typing also passed. An installed-wheel smoke check covered the packaged historical resource. Development failures, including a missing timestamp in a fixture and an initial build-backend issue, remained in the record. Broader checks still report 143 Ruff findings and 139 existing strict-Mypy diagnostics. We therefore name the scope of each pass. These are retained engineering results, not fresh application checks for this presentation and not a measurement of semantic accuracy.

Sources:

- Supplied brief, page 22. Local full-suite and debt figures corroborated by draft PR #4 description.
- https://github.com/Aravind3512/Creative-component/pull/4
- https://github.com/Aravind3512/Creative-component/actions/runs/48106348745

## 20. A container setting broke Nova staging

Aravind — 1:20; cumulative 22:05–23:25

The first retained CPU staging attempt failed before a model pull was confirmed. The script expected Ollama on loopback port 11435, but the server log showed the containerized process listening at its default address and port. Inspecting the module wrapper revealed that Ollama was launched through Apptainer. Setting an ordinary shell variable was therefore not sufficient evidence that the container used it. The correction added APPTAINERENV_OLLAMA_HOST and APPTAINERENV_OLLAMA_MODELS so those settings explicitly override image defaults. The three Slurm scripts were syntax checked, the user applied the correction remotely, and a corrected CPU staging job was submitted. The retained project record does not yet establish the retry's final pins or a successful inference result, so we leave that status pending. The engineering lesson is to test the real launch boundary: shell, module wrapper, container environment, server listener, and client endpoint all have to agree. We should not explain this particular failure as a bad model answer or insufficient GPU capacity.

Sources:

- SafeRev Post-Demo-2 Presentation Brief, December 8, 2026, page 17.

## 21. Source interpretation needed explicit corrections

Aravind — 1:15; cumulative 23:25–24:40

Several fixes concerned interpretation rather than network availability. For weather, message expiration can mean that a refresh is due; it does not independently prove that the hazard ended. A message may still appear in the current active index. For transit, the feed timestamp is a carrier clock, not the issue time of every individual alert, and declared display periods need separate handling. For road work, estimated windows and a missing event_status cannot be converted into a confirmed completion state. We also prevented older source timestamps from replacing newer retained observations. Another subtle issue was representation migration: switching from a CAP-derived projection to an NWS GeoJSON index can change fields even when there is no demonstrated semantic revision. Those comparisons are labeled noncomparable. Large transit affected-entity lists can be represented by a bounded preview, exact count, and digest, while remaining oversized projections are counted as rejections. These corrections improve what the interface communicates, but do not remove upstream coverage gaps or turn every retained observation into verified operational truth.

Sources:

- SafeRev Post-Demo-2 Presentation Brief, December 8, 2026, page 14.

## 22. Important unresolved issues stay on the record

Aravind — 0:55; cumulative 24:40–25:35

The important unresolved issues deserve a visible place near the end. The newer ablation provider needs raw-response retention and bounded-transport review, so later comparisons can audit exactly what the model returned. The public UI should not automatically run that development path. Tested source and hosted behavior also need verification together. Broader lint and type diagnostics remain despite the changed frontend passing its checks. Finally, software fixes cannot create a valid benchmark. Coverage, frozen inputs and separate reference production still govern performance claims. Each issue has different acceptance evidence. Keeping these limits visible gives the next phase a concrete starting point.

Sources:

- Supplied brief, pages 24, 27 and 29.
- https://github.com/Aravind3512/Creative-component/pull/4

## 23. Work around constraints without hiding them

Aravind — 0:55; cumulative 25:35–26:30

Our main workaround for finite compute is to retain pending work, run bounded jobs and serve reviewed saved results. This improves continuity without promising an immediate GPU allocation. Separating website and model lifecycles also avoids tying the public interface to a running model server. Source limits need a different response: show timestamps, stale warnings and excluded counts rather than imply complete coverage. For fallible model judgments, use separate verification and host checks while completing the original evaluation prerequisites. These mechanisms help feasibility and inspection. Their actual operational validation remains a separate requirement. The table pairs each limitation with the evidence we still need.

Sources:

- SafeRev Post-Demo-2 Presentation Brief, December 8, 2026, page 23.

## 24. The contribution is a clearer path to evidence

Aravind — 0:30; cumulative 26:30–27:00

The contribution since Demo 2 is a more connected research platform and a clearer presentation of its evidence. The next gates are hosted-release verification, finite runtime qualification and the original study prerequisites. We end with the same question: does the model change the right facts while preserving the rest? Our work makes that question more testable and failures more visible. Thank you.

Sources:

- SafeRev Post-Demo-2 Presentation Brief, December 8, 2026, page 24.

## 25. Questions and discussion

Both — 0:00; optional discussion/backup

Sai can lead source, identity, scope and coverage questions. Aravind can lead compute, frontend and model-stage questions. Use backup slides for exact hosted status or historical results. Questions are additional to the 27-minute main talk.

Sources:

- Supplied brief, pages 28–31.

## 26. Backup: hosted status as captured

Both — 0:00; optional discussion/backup

This is the supplied December 8 hosted system-status capture. Point to Not Qualified, Not Run and zero published versions. It describes that publication backend, not upstream source absence. The web tool could not independently recheck the site while authoring this deck.

Sources:

- Supplied brief, Figure 3, page 34.

## 27. Backup: inspect the saved model response

Both — 0:00; optional discussion/backup

This tested-preview screenshot displays historical O1 evidence. Distinguish the actual model proposal, separate verification and host outcome. The input is authored, the experiment predates Demo 2, and no new inference ran during capture.

Sources:

- Supplied brief, Figure 7, page 38.

## 28. Backup: bug and roadblock ledger

Both — 0:00; optional discussion/backup

Use this table to answer follow-ups on triggers, observed failures, corrections and remaining limits. A historical timeout with zero response bytes is a failed attempt, not a semantic deferral. A submitted retry is not a completed runtime result.

Sources:

- Supplied brief, pages 14, 17, 22, 26–29, 44; docs/PROJECT_WORKLOG.md, December 7.

## 29. Backup: evidence and terminology

Both — 0:00; optional discussion/backup

Key sources are supplied in native notes on the relevant slides. Status facts use the supplied dated brief and read-only GitHub observations. No application test suite, collection, model experiment, deployment or reserved evaluation was run to create this deck.

Sources:

- SafeRev Post-Demo-2 Presentation Brief, December 8, 2026, pages 30–31.

## Screenshot demonstration fallback

Use slides 11 and 15–18, then backups 26–27. Announce capture date and hosted/preview label first. Point to the timestamp and stale warning. Explain the saved workflow if the network is unavailable. No live job or model call is needed.

## Optional 25-minute cut

Remove 20 seconds each from slides 6, 7, 11, 16, 18 and 20. Preserve exact historical host outcomes, six-hour qualifier and release distinction. Questions remain additional.
