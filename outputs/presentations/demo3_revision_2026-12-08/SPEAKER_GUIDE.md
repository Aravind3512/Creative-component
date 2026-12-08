# SafeRev Demo 3 — speaker guide

Main talk: 26 slides, 28:50 total. Sai 13:30; Aravind 15:20. Slides 27–31 are optional discussion/evidence.

## Run of show

### 1. Can Language Models Understand What an Update Actually Changes? — Sai (0:30)

We ask a practical question: when a source publishes an update, can a language model identify exactly what changed while preserving everything the evidence leaves unchanged? In this final demo, we show the integrated SafeRev workflow, its source and model evidence, the engineering improvements since our earlier demos, and the next validation gates. Our core goal is now represented by a testable path from source observation to controlled state revision.

Evidence: User request and supplied presentation brief, pages 1–5.

### 2. What should an update actually change? — Sai (1:10)

Consider a road-work notice. The earlier record says work ends at six o’clock. A later message moves that estimate to eight o’clock. A useful system should update the declared end time while keeping the bridge and direction the same. It should also resist an attractive but unsupported conclusion: the estimate alone does not confirm that the road has reopened. This is the selective revision problem. A summary can mention the new time and still fail to preserve the right state. SafeRev makes the individual decision inspectable: what changed, which prior fact it refers to, what stayed the same, and where the evidence stops. This example is authored to explain the method. Later we will show a historical Iowa source comparison and actual retained model responses, each labeled separately. Keep these questions in mind throughout the workflow: did we change the right field, preserve the rest, and avoid inventing a conclusion?

Evidence: Supplied brief, pages 3, 15 and 39; authored teaching illustration, not a measured model result.

### 3. From research goal to an inspectable system — Sai (1:00)

Our initial goal was to understand whether a model can identify the specific change supported by a new source version. We now have an inspectable path around that question: four source families, retained source evidence and versions, scoped candidate claims, separate model proposal and verification, a host check before any recorded change, and a read-only public interface for saved evidence. These are substantial engineering milestones, and they bring the system close to the intended end-to-end design. The final research judgment still depends on qualified real-model execution and a completed benchmark; we discuss those gates together near the end rather than attaching a caveat to every mechanism. This slide sets up what the audience should look for: a version, a proposed interpretation, an independent check, and the final recorded state.

Evidence: Supplied brief, pages 2, 22–27; docs/project/STATE.md, December 7 checkpoint.

### 4. What we brought forward from Demos 1 and 2 — Sai (0:50)

Demo 1 established the first version of the four-source intake and raw-evidence trail. Demo 2 added scoped claims, source history, bounded exposure and model-stage records. Our final work builds on those foundations; it does not count old experiments as new results. The key point is progression: from observing one update, to comparing versions, to controlling an evidence-backed revision and exposing its trace in a usable interface. The following slides show the new integration and visibility that connect those earlier pieces.

Evidence: SafeRev Post-Demo-2 Presentation Brief, December 8, 2026, page 8.

### 5. What we completed after Demo 2 — Sai (1:00)

We made three linked improvements. First, acquisition and durable handoffs keep exact source bytes, identity, work reservations and stage receipts together. Second, we connected a finite compute route and local controls so a model job can be admitted and inspected without requiring an always-on GPU. Third, we improved monitoring and the public-facing experience, including source coverage, version history and discoverable historical model responses. The work progresses from evidence to operations to explanation. We will show one detailed workflow for each area and then a short source-history walkthrough. These are concrete engineering improvements; the closing roadmap names the remaining research and hosting validation.

Evidence: SafeRev Post-Demo-2 Presentation Brief, December 8, 2026, page 9.

### 6. The complete evidence-to-result workflow — Sai (1:30)

Read this workflow from left to right. Observation preserves the source material and its timing before any interpretation. Comparison asks whether the versions refer to an appropriate identity and scope. The model then proposes a limited judgment about fields, rather than receiving permission to rewrite an entire record. A separate verification pass reviews the candidate against source evidence. That can reveal problems or disagreements, but it remains a model judgment. The host then checks the conditions for an executable update, including permission and the expected old state. Finally, the system records both the outcome and its history. Rejection, uncertainty and failure are useful outcomes because they explain why a value stayed unchanged. The workflow also has two different destinations. A private operational path retains detailed source and stage evidence. A public interface receives only reviewed saved information. Local controlled tests exercise the connected software path. The missing operational milestone is a qualified real runtime completing the admitted workload. This diagram explains the design and implemented boundaries, not an assertion that every connection is currently active in production.

Evidence: docs/PROJECT_REQUIREMENTS.md, intended final workflow; docs/project/ARCHITECTURE.md, December 4 composition; supplied brief, pages 2, 11–12, 18.

### 7. Collection, compute and the website run separately — Sai (1:20)

An important post-Demo-2 design decision was to separate collection, model processing, and the website. A visitor opening Streamlit should not be responsible for keeping a collector alive, and the website should not require a GPU to remain allocated. The collection clock gathers bounded source observations and records outcomes. The compute clock processes admitted work in finite jobs when the scheduler makes resources available. The website clock serves a sanitized read-only result or explicitly reports that qualified results are unavailable. Between those clocks, durable storage provides the handoff. This design addresses the practical limits of university computing: jobs can wait in a queue, time out, or end when their allocation expires. Ending a GPU allocation should leave an inspectable receipt rather than erase the public result. The source-only monitoring route has an observed run in GitHub Actions. The full operational model and managed-service path still need their own admission and target-environment evidence. We therefore label each connection as tested, observed, or pending rather than drawing every arrow as an active production service.

Evidence: SafeRev Post-Demo-2 Presentation Brief, December 8, 2026, page 10.

### 8. Retain work so interruption stays visible — Sai (1:05)

Durability means retaining enough evidence to understand work after a process ends. The path preserves original source material, assigns a work item, and records each processing stage. Pending, running, failed, deferred and completed are distinct processing states. Raw responses and parsed outcomes remain separate, so a parsing failure cannot quietly become a replacement answer. Before an update commits, the host checks the expected old state. This helps prevent a stale worker from overwriting a newer value. Completed stages support recovery, while an ambiguous attempt remains visible for inspection. Local database and disposable PostgreSQL tests exercise these contracts. Actual cross-host recovery and managed-service permissions still require validation in the intended environment.

Evidence: SafeRev Post-Demo-2 Presentation Brief, December 8, 2026, page 11.

### 9. Bound acquisition before handing work onward — Sai (1:05)

An NWS index can advertise linked alert bodies. Retrieving those bodies costs additional requests and bytes, so the newer integration treats that as a separate bounded step. The selected child proposal binds to the completed parent evidence and its own finite reservations. Source bytes, decoding behavior, campaign identity and prepared-bundle checks stay connected through intake. This matters when retrieval is partial, interrupted or inconsistent with the proposed input. Unknown work remains explicit. It does not automatically become success or free capacity to repeat. Controlled offline transports exercised the connected path. That demonstrates testable acquisition and handoff boundaries, while actual campaigns and reserved model access still need their own admission evidence.

Evidence: SafeRev Post-Demo-2 Presentation Brief, December 8, 2026, page 12.

### 10. A broader snapshot, with counts defined — Sai (1:10)

These numbers quantify a bounded source collection, not hazards across the whole country. Inspected means source entries examined within the configured response limits. Retained means observations kept after checks. An identity is one tracked source item; a version is one retained observation of it, so one identity may have several versions. In the verified snapshot, the system retained 1,561 versions across 1,390 identities. NWS inspected 467 entries and retained 466. Iowa retained 510. MBTA retained 108, with four projection-size rejections. The delayed FEMA archive returned 100 entries and reached the configured page ceiling. This accounting improves on the earlier twenty-record display ceiling and makes partial coverage explicit. Counts from an earlier hosted screenshot belong to an older snapshot and should not be combined with these values.

Evidence: Supplied brief, page 13 and evidence R6–R7, pages 30–31.; https://github.com/Aravind3512/Creative-component/actions/runs/48098733191; https://github.com/Aravind3512/Creative-component/blob/6b963dea24ef919894a1da106ee327bd3da1b724/monitor.json

### 11. Follow one record from source to history — Sai (1:40)

This screenshot shows the tested monitoring view. Begin at the source and snapshot label, then use the source filter to locate one retained identity. A tracked identity is a single source item that can have several observed versions. Read its source-issued time and the time our collector saw it; these are different clocks. Then compare a field across versions and inspect the saved timeline. The page may say the snapshot is stale; that tells us when this saved view was made, not that the underlying event is resolved. The view also shows rejected entries and coverage limits. Paging affects what the audience sees on screen, not what the collector was allowed to inspect. This walkthrough explains how the interface supports the research question: which specific field changed, which stayed the same, and which conclusion the source does not establish.

Evidence: SafeRev Post-Demo-2 Presentation Brief, December 8, 2026, page 15.

### 12. The Iowa example changes estimates only — Sai (1:10)

This is the retained Iowa road-work comparison that appeared in Demo 2. We include it because it makes selective revision concrete, not because it is a new experiment. The two retained versions refer to an Iowa DOT IA-92 eastbound record. Both declared estimates changed: the start moved from October nineteenth to October fourteenth, and the end from October twenty-second to October sixteenth, at the displayed UTC times. Vehicle impact stayed all-lanes-open. The source did not supply an event status that establishes completion. These observations support a bounded comparison of fields. They do not prove a complete incident history, a confirmed reopening, or that a language model interpreted the pair correctly. The interface should make the changed and preserved fields easy to see while leaving the unresolved condition visible. That is the evidence Sai’s source workflow hands to the model and execution layers. Aravind will now explain the compute and user-facing result story.

Evidence: Supplied brief, Figure 10 on page 41, rendered from original Demo 2 slide 11. Dates are October 2026, UTC.

### 13. Finite compute shapes the operating design — Aravind (1:10)

Nova supplies finite compute resources for model jobs. Slurm allocates resources according to availability and account rules. Login, staging, allocation, qualification and inference are separate milestones. Our project uses a six-hour operating constraint. That is our constraint, not a universal university policy. The finite presentation route is shorter still. The retained setup evidence included runtime modules and instructional GPU availability. Direct agent SSH authentication failed, so the user used OnDemand for staging and verified the transfer checksums. Submission alone did not establish success. The route requires the expected allocation before model dispatch. Keeping this worker separate from the website lets reviewed saved results remain available while analysis waits or a job ends.

Evidence: Supplied brief, pages 4, 16, 23, 26.; https://research.it.iastate.edu/nova; https://research.it.iastate.edu/guides/slurm

### 14. Qualification and host permission are separate gates — Aravind (1:15)

The finite presentation path makes the proposed workload concrete before a model call. It pins the runtime binary, model digest, source-pair certificate, account, GPU resources, and time window. Its plan is limited to two hours, no more than two thirty-minute GPU jobs, and at most ten calls: eight calls for four authored qualification cases, followed by at most two calls for one real development pair if qualification passes. Negative verifier cases check whether the separate review can reject a wrong candidate. Calls are reserved durably before dispatch, raw responses are retained before parsing, and a failed or unknown attempt is not silently resampled. Annotation and verification still do not grant execution permission. The host checks source binding, expected old values, scope, and final state transitions. Local tests exercised this software with a deterministic transport; they did not qualify a real Nova runtime. Those controls remain useful even when the actual model is unavailable, because they make the conditions for a future real result reviewable.

Evidence: deploy/nova/PRESENTATION_RELEASE.md; src/saferev/operations/finite_model.py.; Supplied brief, page 18. Real Nova qualification remains unverified.

### 15. Make the research evidence easy to discover — Aravind (1:00)

The earlier LLM page opened on an empty qualified-results view. That hid useful retained experiments and made the project appear less complete than its evidence justified. The refreshed interface opens on saved historical responses and provides a direct homepage route to them. It preserves monitoring, comparisons, demonstrations and scorecards. A reader can distinguish the source observation, model proposal, verifier judgment and host outcome. Historical evidence remains useful when no qualified operational result is available. The improvement is discoverability with honest labeling, rather than simply a new appearance. This is the tested frontend from draft PR number four. It is separate from the hosted interface in the supplied screenshots.

Evidence: Supplied brief, page 19 and Figure 4.; https://github.com/Aravind3512/Creative-component/pull/4

### 16. Hosted release and tested preview differ — Aravind (1:30)

The two groups of pictures answer different questions. The hosted screenshots show what a visitor could actually access at the verified address: the older public shell, an empty published snapshot, and explicit not-qualified and not-run states. Those screens are not evidence that collection never occurred elsewhere; they describe that publication backend. The preview screenshots show the newer implementation using an existing dated public monitoring snapshot. It has source and status filters, retained versions, history, paging, and a clear historical LLM results view. Because that snapshot is old relative to capture time, the stale warning is meaningful and remains visible. We should not replace it with a green indicator merely to improve the presentation. Walk through the homepage research action, then the analysis view, then the distinction between a model proposal and recorded state. The website walkthrough is read-only: do not click retrieval controls, submit a Slurm job, or initiate inference during the talk. If the network fails, these pictures preserve the exact teaching points. Showing hosted and preview states honestly also explains the next deployment task without claiming that task already happened.

Evidence: Supplied brief, Figures 1, 4, pages 32 and 35.; https://saferev-sc-cc-1.streamlit.app/; https://github.com/Aravind3512/Creative-component/pull/4; Authoring check: web tool could not independently inspect the hosted URL. These are supplied dated captures.

### 17. Our published statement is transparent about evidence — Aravind (0:55)

The public release explains the research question and method. Its hosted capture also states the limits: Not Qualified, Not Run and zero published records. Those are runtime, study and publication states. They do not mean that upstream sources have no alerts or that no engineering work exists. The newer preview exposes observations and historical model responses more clearly, but a tested preview does not establish the hosted release. We can support a public research interface and a more inspectable platform. We are not claiming a published paper or a final performance result. Stronger claims must follow stronger retained evidence.

Evidence: Supplied brief, Figures 1–3, pages 32–34, and pages 4, 20. Public question and labels transcribed from supplied hosted captures.

### 18. Model agreement still required a host decision — Aravind (1:40)

The new display contains actual saved model responses, not newly invented examples labeled as AI output. They come from the October 20 O1 experiment, which used two authored inputs and completed four calls. In the first case, the prior and new value were both MONITOR. The model nevertheless proposed APPLY with a REPLACE operation, and the separate verifier returned SUPPORTED. The host rejected that replacement because the content was unchanged. In the second case, the authored new value changed from PREPARE to EVACUATE. The model again proposed a replacement and verification was supportive, but the host accepted an assessment only. Execution was not authorized, so the catalog retained PREPARE. Equal before and after hashes support the unchanged-state claim. These cases demonstrate why separate verification is useful but insufficient, and why host-controlled execution remains necessary. The model experiment itself predates Demo 2; making its evidence visible and easier to interpret is the new frontend contribution. We do not convert two exposed authored cases into a model accuracy percentage, a qualified live service, or evidence of successful real-world emergency decisions.

Evidence: Supplied brief, page 21 and Figures 6–7.; https://github.com/Aravind3512/Creative-component/blob/87e807cc69fac1b6dd42d92981a61fc2a1842ed9/outputs/week_one_operational_o1/summary.json

### 19. Engineering verification supports the integrated workflow — Aravind (1:05)

The reported frontend candidate passed 1,681 local tests, with one platform skip and twenty-one subtests. Its focused set passed eighty-three tests, and GitHub Actions repeated that focused set on Python 3.11. Changed frontend lint and new-module strict typing also passed. An installed-wheel smoke check covered the packaged historical resource. Development failures, including a missing timestamp in a fixture and an initial build-backend issue, remained in the record. Broader checks still report 143 Ruff findings and 139 existing strict-Mypy diagnostics. We therefore name the scope of each pass. These are retained engineering results, not fresh application checks for this presentation and not a measurement of semantic accuracy.

Evidence: Supplied brief, page 22. Local full-suite and debt figures corroborated by draft PR #4 description.; https://github.com/Aravind3512/Creative-component/pull/4; https://github.com/Aravind3512/Creative-component/actions/runs/48106348745

### 20. A container setting exposed a compute roadblock — Aravind (1:20)

The first retained CPU staging attempt failed before a model pull was confirmed. The script expected Ollama on loopback port 11435, but the server log showed the containerized process listening at its default address and port. Inspecting the module wrapper revealed that Ollama was launched through Apptainer. Setting an ordinary shell variable was therefore not sufficient evidence that the container used it. The correction added APPTAINERENV_OLLAMA_HOST and APPTAINERENV_OLLAMA_MODELS so those settings explicitly override image defaults. The three Slurm scripts were syntax checked, the user applied the correction remotely, and a corrected CPU staging job was submitted. The retained project record does not yet establish the retry's final pins or a successful inference result, so we leave that status pending. The engineering lesson is to test the real launch boundary: shell, module wrapper, container environment, server listener, and client endpoint all have to agree. We should not explain this particular failure as a bad model answer or insufficient GPU capacity.

Evidence: SafeRev Post-Demo-2 Presentation Brief, December 8, 2026, page 17.

### 21. Three source bugs improved our interpretation rules — Aravind (1:15)

Several fixes concerned interpretation rather than network availability. For weather, message expiration can mean that a refresh is due; it does not independently prove that the hazard ended. A message may still appear in the current active index. For transit, the feed timestamp is a carrier clock, not the issue time of every individual alert, and declared display periods need separate handling. For road work, estimated windows and a missing event_status cannot be converted into a confirmed completion state. We also prevented older source timestamps from replacing newer retained observations. Another subtle issue was representation migration: switching from a CAP-derived projection to an NWS GeoJSON index can change fields even when there is no demonstrated semantic revision. Those comparisons are labeled noncomparable. Large transit affected-entity lists can be represented by a bounded preview, exact count, and digest, while remaining oversized projections are counted as rejections. These corrections improve what the interface communicates, but do not remove upstream coverage gaps or turn every retained observation into verified operational truth.

Evidence: SafeRev Post-Demo-2 Presentation Brief, December 8, 2026, page 14.

### 22. Stakeholder communication shaped the final interface — Aravind (0:55)

The project’s communication challenge is to let a reviewer distinguish the source observation, a model suggestion, a host decision and the public release. We responded by adding source and snapshot labels, an identity history view, raw-response inspection and explicit processing status. This reduces the need for a presenter to translate internal logs for every audience question. We also kept the public research statement separate from operational status, so a visitor can see what the project asks and what result is actually available. This slide describes the review workflow supported by the interface; it does not imply undocumented client meetings or approvals.

Evidence: Supplied brief, pages 24, 27 and 29.; https://github.com/Aravind3512/Creative-component/pull/4

### 23. GitLab progress is traceable to a reviewed merge — Aravind (0:55)

The academic GitLab repository has a reviewed source-only synchronization. Merge request 1 was merged into main, and its academic files were preserved. The later finalization delta exists as a separate candidate branch; the project record says that branch has not yet been pushed or reviewed. This distinction matters because the private development repository contains evidence and data that are not appropriate for GitLab synchronization. For the rubric, the concrete update is a completed reviewed merge plus an accurately labeled next checkpoint, not a claim that every finalization change is already on GitLab.

Evidence: docs/project/STATE.md, December 4 and December 7 GitLab checkpoints.

### 24. Compute and source limits define the next validation — Aravind (0:55)

Our main workaround for finite compute is to retain pending work, run bounded jobs and serve reviewed saved results. This improves continuity without promising an immediate GPU allocation. Separating website and model lifecycles also avoids tying the public interface to a running model server. Source limits need a different response: show timestamps, stale warnings and excluded counts rather than imply complete coverage. For fallible model judgments, use separate verification and host checks while completing the original evaluation prerequisites. These mechanisms help feasibility and inspection. Their actual operational validation is still a separate requirement. The table pairs each limitation with the evidence we still need.

Evidence: SafeRev Post-Demo-2 Presentation Brief, December 8, 2026, page 23.

### 25. A shared presentation, with a clear next-step plan — Aravind (0:55)

Our final talk is deliberately split around the workflow. Sai explains the research problem, source collection, version history and Iowa example. I then explain finite compute, model-stage evidence, the public interface, fixes and next gates. That gives both presenters substantial ownership of the explanation and creates one clear handoff at the source-to-compute boundary. The next project sequence is to verify the hosted release against the reviewed preview, complete the bounded Nova qualification, run the admitted real pair if qualification passes, and then satisfy the original reference and benchmark gates before making a stronger research claim. These are ordered milestones with observable receipts, not a promise of a result on a date.

Evidence: docs/project/STATE.md, December 7–8; presentation run of show.

### 26. The final contribution: evidence before revision — Aravind (0:30)

SafeRev now connects the practical pieces required to ask a difficult question of a language model. It retains what the source actually said, compares scoped versions, separates proposal from verification, requires a host decision before change and makes the evidence discoverable. We also have a bounded operating design for compute and a public read-only surface that distinguishes saved evidence from an unqualified model result. The next research gates are qualified real-model operation and the original benchmark and reference prerequisites. The main contribution of this final demo is an inspectable system and an honest evidence trail for the selective-revision question. Thank you.

Evidence: SafeRev Post-Demo-2 Presentation Brief, December 8, 2026, page 24.

## Backup and Q&A

### 27. Questions and discussion

Sai can lead source, identity, scope and coverage questions. Aravind can lead compute, frontend and model-stage questions. Use backup slides for exact hosted status or historical results. Questions are additional to the 27-minute main talk.

### 28. Backup: hosted status as captured

This is the supplied December 8 hosted system-status capture. Point to Not Qualified, Not Run and zero published versions. It describes that publication backend, not upstream source absence. The web tool could not independently recheck the site while authoring this deck.

### 29. Backup: inspect the saved model response

This tested-preview screenshot displays historical O1 evidence. Distinguish the actual model proposal, separate verification and host outcome. The input is authored, the experiment predates Demo 2, and no new inference ran during capture.

### 30. Backup: bug and roadblock ledger

Use this table to answer follow-ups on triggers, observed failures, corrections and remaining limits. A historical timeout with zero response bytes is a failed attempt, not a semantic deferral. A submitted retry is not a completed runtime result.

### 31. Backup: evidence and terminology

Key sources are supplied in native notes on the relevant slides. Status facts use the supplied dated brief and read-only GitHub observations. No application test suite, collection, model experiment, deployment or reserved evaluation was run to create this deck.
