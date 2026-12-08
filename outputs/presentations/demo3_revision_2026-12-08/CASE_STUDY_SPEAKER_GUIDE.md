## 1. Can Language Models Understand
What an Update Actually Changes?

Sai · 30 seconds

We ask a practical question: when a source publishes an update, can a language model identify exactly what changed while preserving everything the evidence leaves unchanged? In this final demo, we show the integrated SafeRev workflow, its source and model evidence, the engineering improvements since our earlier demos, and the next validation gates. Our core goal is now represented by a testable path from source observation to controlled state revision.

User request and supplied presentation brief, pages 1–5.

## 2. Would you change the road status?

Sai · 70 seconds

Ask for a show of hands before revealing your interpretation. The end estimate changes. Vehicle impact stays the same. The source gives no actual completion status. Return to this case when you introduce the host decision. Work was estimated to end October 22. Vehicle impact was listed as all lanes open. The estimate moved to October 16. Vehicle impact still said all lanes open. Which field would you edit? What evidence would establish that the work actually finished?

Supplied brief, pages 3, 15 and 39; authored teaching illustration, not a measured model result.

## 3. How far did we get toward the original goal?

Sai · 60 seconds

Name one artifact from each demo: the original notice, the field comparison, then the saved processing history. The integration exercise on the next slide shows which pieces we connected under controlled conditions. Keep the source notice so a reviewer can recover the original wording. Compare two versions and identify the exact field that changed. Carry the observation through processing, keep a decision history and show saved evidence to a reviewer.

Supplied brief, pages 2, 22–27; docs/project/STATE.md, December 7 checkpoint.

## 4. We exercised the whole path twice

Sai · 50 seconds

Explain why a second cycle matters: a collector sees familiar items again. The team must handle repeat intake while preserving a legitimate new version. Ten mock requests and sixteen authored processing stages exercised the connections. The next research question is how an admitted real model performs on retained inputs. Simulated feed requests produced source records. The software prepared versions and queued them for processing. Repeated intake exercised duplicate handling. The system retained eight prepared and applied versions across the two cycles. The saved catalog showed version history. Each authored proposal and verification stage could be traced to its input.

SafeRev Post-Demo-2 Presentation Brief, December 8, 2026, page 8.

## 5. A missed collection window exposed a clock bug

Sai · 60 seconds

Explain a lease as a time-limited claim on a piece of work. A worker must know that it still owns the assignment before writing back. This defect became visible only when the stages ran together. Tie the fix back to the reason we rehearsed a complete two-cycle workflow. During an offline pipeline run, a worker found that its assignment had already expired. The example used a synthetic time. The queue checked ownership against the actual local clock. The team used the queue clock for the assignment. The connected exercise could then retain its full history.

SafeRev Post-Demo-2 Presentation Brief, December 8, 2026, page 9.

## 6. The complete evidence-to-result workflow

Sai · 90 seconds

Read this workflow from left to right. Observation preserves the source material and its timing before any interpretation. Comparison asks whether the versions refer to an appropriate identity and scope. The model then proposes a limited judgment about fields, rather than receiving permission to rewrite an entire record. A separate verification pass reviews the candidate against source evidence. That can reveal problems or disagreements, but it remains a model judgment. The host then checks the conditions for an executable update, including permission and the expected old state. Finally, the system records both the outcome and its history. Rejection, uncertainty and failure are useful outcomes because they explain why a value stayed unchanged. The workflow also has two different destinations. A private operational path retains detailed source and stage evidence. A public interface receives only reviewed saved information. Local controlled tests exercise the connected software path. The missing operational milestone is a qualified real runtime completing the admitted workload. This diagram explains the design and implemented boundaries, not an assertion that every connection is currently active in production.

docs/PROJECT_REQUIREMENTS.md, intended final workflow; docs/project/ARCHITECTURE.md, December 4 composition; supplied brief, pages 2, 11–12, 18.

## 7. What survives when the GPU job ends?

Sai · 80 seconds

Walk through an interruption immediately after collection. Identify what exists on disk and what decision still requires a model. Contrast this with an interruption after a raw response is retained. Ask how a reviewer could distinguish those two situations. The collector saves the original notice and a work item identifying what needs processing. Retained stage records show where work stopped and whether a model response arrived. The website reads the reviewed saved result. A visitor can inspect it after the allocation ends.

SafeRev Post-Demo-2 Presentation Brief, December 8, 2026, page 10.

## 8. Retain work so interruption stays visible

Sai · 65 seconds

Durability means retaining enough evidence to understand work after a process ends. The path preserves original source material, assigns a work item, and records each processing stage. Pending, running, failed, deferred and completed are distinct processing states. Raw responses and parsed outcomes remain separate, so a parsing failure cannot quietly become a replacement answer. Before an update commits, the host checks the expected old state. This helps prevent a stale worker from overwriting a newer value. Completed stages support recovery, while an ambiguous attempt remains visible for inspection. Local database and disposable PostgreSQL tests exercise these contracts. Actual cross-host recovery and managed-service permissions still require validation in the intended environment.

SafeRev Post-Demo-2 Presentation Brief, December 8, 2026, page 11.

## 9. Bound acquisition before handing work onward

Sai · 65 seconds

An NWS index can advertise linked alert bodies. Retrieving those bodies costs additional requests and bytes, so the newer integration treats that as a separate bounded step. The selected child proposal binds to the completed parent evidence and its own finite reservations. Source bytes, decoding behavior, campaign identity and prepared-bundle checks stay connected through intake. This matters when retrieval is partial, interrupted or inconsistent with the proposed input. Unknown work remains explicit. It does not automatically become success or free capacity to repeat. Controlled offline transports exercised the connected path. That demonstrates testable acquisition and handoff boundaries, while actual campaigns and reserved model access still need their own admission evidence.

SafeRev Post-Demo-2 Presentation Brief, December 8, 2026, page 12.

## 10. Why one road notice can appear more than once

Sai · 70 seconds

Explain why dividing the difference into an incident count would be unjustified. The counts describe records and their saved history. Ask a listener to name the identity and the two versions in the Iowa example. The eastbound Iowa road record keeps its identity across the two notices. Each saved observation preserves the fields available at that point. Those versions make the revised estimate visible. The collection contained 1,561 versions across 1,390 identities. Some tracked items therefore had more than one saved version.

Supplied brief, page 13 and evidence R6–R7, pages 30–31.

https://github.com/Aravind3512/Creative-component/actions/runs/48098733191

https://github.com/Aravind3512/Creative-component/blob/6b963dea24ef919894a1da106ee327bd3da1b724/monitor.json

## 11. Follow one record from source to history

Sai · 100 seconds

This screenshot shows the tested monitoring view. Begin at the source and snapshot label, then use the source filter to locate one retained identity. A tracked identity is a single source item that can have several observed versions. Read its source-issued time and the time our collector saw it; these are different clocks. Then compare a field across versions and inspect the saved timeline. The page may say the snapshot is stale; that tells us when this saved view was made, not that the underlying event is resolved. The view also shows rejected entries and coverage limits. Paging affects what the audience sees on screen, not what the collector was allowed to inspect. This walkthrough explains how the interface supports the research question: which specific field changed, which stayed the same, and which conclusion the source does not establish.

SafeRev Post-Demo-2 Presentation Brief, December 8, 2026, page 15.

## 12. The Iowa example changes estimates only

Sai · 70 seconds

This is the retained Iowa road-work comparison that appeared in Demo 2. We include it because it makes selective revision concrete, not because it is a new experiment. The two retained versions refer to an Iowa DOT IA-92 eastbound record. Both declared estimates changed: the start moved from October nineteenth to October fourteenth, and the end from October twenty-second to October sixteenth, at the displayed UTC times. Vehicle impact stayed all-lanes-open. The source did not supply an event status that establishes completion. These observations support a bounded comparison of fields. They do not prove a complete incident history, a confirmed reopening, or that a language model interpreted the pair correctly. The interface should make the changed and preserved fields easy to see while leaving the unresolved condition visible. That is the evidence Sai’s source workflow hands to the model and execution layers. Aravind will now explain the compute and user-facing result story.

Supplied brief, Figure 10 on page 41, rendered from original Demo 2 slide 11. Dates are October 2026, UTC.

## 13. Finite compute shapes the operating design

Aravind · 70 seconds

Nova supplies finite compute resources for model jobs. Slurm allocates resources according to availability and account rules. Login, staging, allocation, qualification and inference are separate milestones. Our project uses a six-hour operating constraint. That is our constraint, not a universal university policy. The finite presentation route is shorter still. The retained setup evidence included runtime modules and instructional GPU availability. Direct agent SSH authentication failed, so the user used OnDemand for staging and verified the transfer checksums. Submission alone did not establish success. The route requires the expected allocation before model dispatch. Keeping this worker separate from the website lets reviewed saved results remain available while analysis waits or a job ends.

Supplied brief, pages 4, 16, 23, 26.

https://research.it.iastate.edu/nova

https://research.it.iastate.edu/guides/slurm

## 14. Qualification and host permission are separate gates

Aravind · 75 seconds

The finite presentation path makes the proposed workload concrete before a model call. It pins the runtime binary, model digest, source-pair certificate, account, GPU resources, and time window. Its plan is limited to two hours, no more than two thirty-minute GPU jobs, and at most ten calls: eight calls for four authored qualification cases, followed by at most two calls for one real development pair if qualification passes. Negative verifier cases check whether the separate review can reject a wrong candidate. Calls are reserved durably before dispatch, raw responses are retained before parsing, and a failed or unknown attempt is not silently resampled. Annotation and verification still do not grant execution permission. The host checks source binding, expected old values, scope, and final state transitions. Local tests exercised this software with a deterministic transport; they did not qualify a real Nova runtime. Those controls remain useful even when the actual model is unavailable, because they make the conditions for a future real result reviewable.

deploy/nova/PRESENTATION_RELEASE.md; src/saferev/operations/finite_model.py.

Supplied brief, page 18. Real Nova qualification remains unverified.

## 15. Make the research evidence easy to discover

Aravind · 60 seconds

The earlier LLM page opened on an empty qualified-results view. That hid useful retained experiments and made the project appear less complete than its evidence justified. The refreshed interface opens on saved historical responses and provides a direct homepage route to them. It preserves monitoring, comparisons, demonstrations and scorecards. A reader can distinguish the source observation, model proposal, verifier judgment and host outcome. Historical evidence remains useful when no qualified operational result is available. The improvement is discoverability with honest labeling, rather than simply a new appearance. This is the tested frontend from draft PR number four. It is separate from the hosted interface in the supplied screenshots.

Supplied brief, page 19 and Figure 4.

https://github.com/Aravind3512/Creative-component/pull/4

## 16. Hosted release and tested preview differ

Aravind · 90 seconds

The two groups of pictures answer different questions. The hosted screenshots show what a visitor could actually access at the verified address: the older public shell, an empty published snapshot, and explicit not-qualified and not-run states. Those screens are not evidence that collection never occurred elsewhere; they describe that publication backend. The preview screenshots show the newer implementation using an existing dated public monitoring snapshot. It has source and status filters, retained versions, history, paging, and a clear historical LLM results view. Because that snapshot is old relative to capture time, the stale warning is meaningful and remains visible. We should not replace it with a green indicator merely to improve the presentation. Walk through the homepage research action, then the analysis view, then the distinction between a model proposal and recorded state. The website walkthrough is read-only: do not click retrieval controls, submit a Slurm job, or initiate inference during the talk. If the network fails, these pictures preserve the exact teaching points. Showing hosted and preview states honestly also explains the next deployment task without claiming that task already happened.

Supplied brief, Figures 1, 4, pages 32 and 35.

https://saferev-sc-cc-1.streamlit.app/

https://github.com/Aravind3512/Creative-component/pull/4

Authoring check: web tool could not independently inspect the hosted URL. These are supplied dated captures.

## 17. Our published statement is transparent about evidence

Aravind · 55 seconds

The public release explains the research question and method. Its hosted capture also states the limits: Not Qualified, Not Run and zero published records. Those are runtime, study and publication states. They do not mean that upstream sources have no alerts or that no engineering work exists. The newer preview exposes observations and historical model responses more clearly, but a tested preview does not establish the hosted release. We can support a public research interface and a more inspectable platform. We are not claiming a published paper or a final performance result. Stronger claims must follow stronger retained evidence.

Supplied brief, Figures 1–3, pages 32–34, and pages 4, 20. Public question and labels transcribed from supplied hosted captures.

## 18. Two model agreements led to two different decisions

Aravind · 100 seconds

Pause after describing each input. Ask for the predicted final catalog before revealing the host decision. Explain the distinction between whether a change is supported and whether the run has permission to apply it. The model proposed replacement. The verifier supported it. The host rejected the redundant edit. The model again proposed replacement. The verifier supported it. This run authorized assessment only. The first catalog kept MONITOR. The second kept PREPARE. Agreement alone could not write to either catalog.

Supplied brief, page 21 and Figures 6–7.

https://github.com/Aravind3512/Creative-component/blob/87e807cc69fac1b6dd42d92981a61fc2a1842ed9/outputs/week_one_operational_o1/summary.json

## 19. How we checked the final recorded outcome

Aravind · 65 seconds

Discuss why checking a screen or a success flag would miss this distinction. Explain how a retained prior version allows reviewers to reconstruct the change. The structural scorecard can inspect software behavior on authored cases. A model accuracy estimate requires the separate study. For each authored case, state which fields should change and which should be preserved. Read the catalog after the run. Compare the resulting fields with the expectation and retain failures. An early integration check expected only current records. Inspection showed eight historical versions belonged in the result.

Supplied brief, page 22. Local full-suite and debt figures corroborated by draft PR #4 description.

https://github.com/Aravind3512/Creative-component/pull/4

https://github.com/Aravind3512/Creative-component/actions/runs/48106348745

## 20. A container setting exposed a compute roadblock

Aravind · 80 seconds

The first retained CPU staging attempt failed before a model pull was confirmed. The script expected Ollama on loopback port 11435, but the server log showed the containerized process listening at its default address and port. Inspecting the module wrapper revealed that Ollama was launched through Apptainer. Setting an ordinary shell variable was therefore not sufficient evidence that the container used it. The correction added APPTAINERENV_OLLAMA_HOST and APPTAINERENV_OLLAMA_MODELS so those settings explicitly override image defaults. The three Slurm scripts were syntax checked, the user applied the correction remotely, and a corrected CPU staging job was submitted. The retained project record does not yet establish the retry's final pins or a successful inference result, so we leave that status pending. The engineering lesson is to test the real launch boundary: shell, module wrapper, container environment, server listener, and client endpoint all have to agree. We should not explain this particular failure as a bad model answer or insufficient GPU capacity.

SafeRev Post-Demo-2 Presentation Brief, December 8, 2026, page 17.

## 21. Three source bugs improved our interpretation rules

Aravind · 75 seconds

Several fixes concerned interpretation rather than network availability. For weather, message expiration can mean that a refresh is due; it does not independently prove that the hazard ended. A message may still appear in the current active index. For transit, the feed timestamp is a carrier clock, not the issue time of every individual alert, and declared display periods need separate handling. For road work, estimated windows and a missing event_status cannot be converted into a confirmed completion state. We also prevented older source timestamps from replacing newer retained observations. Another subtle issue was representation migration: switching from a CAP-derived projection to an NWS GeoJSON index can change fields even when there is no demonstrated semantic revision. Those comparisons are labeled noncomparable. Large transit affected-entity lists can be represented by a bounded preview, exact count, and digest, while remaining oversized projections are counted as rejections. These corrections improve what the interface communicates, but do not remove upstream coverage gaps or turn every retained observation into verified operational truth.

SafeRev Post-Demo-2 Presentation Brief, December 8, 2026, page 14.

## 22. What changed when a reviewer questioned our numbers?

Aravind · 55 seconds

Use this as a specific example of responding to feedback. Identify the comment as presentation feedback. Describe progress reports and agenda requests as the documented channels used to communicate work and open questions. A reviewer of the earlier deck asked what the collection numbers actually quantified. We defined identity and version and used two notices about the same road to show the difference. A second saved estimate adds a version to the history of an existing item. The item count can stay the same.

Supplied brief, pages 24, 27 and 29.

https://github.com/Aravind3512/Creative-component/pull/4

## 23. GitLab progress is traceable to a reviewed merge

Aravind · 55 seconds

The academic GitLab repository has a reviewed source-only synchronization. Merge request 1 was merged into main, and its academic files were preserved. The later finalization delta exists as a separate candidate branch; the project record says that branch has not yet been pushed or reviewed. This distinction matters because the private development repository contains evidence and data that are not appropriate for GitLab synchronization. For the rubric, the concrete update is a completed reviewed merge plus an accurately labeled next checkpoint, not a claim that every finalization change is already on GitLab.

docs/project/STATE.md, December 4 and December 7 GitLab checkpoints.

## 24. Compute and source limits define the next validation

Aravind · 55 seconds

Our main workaround for finite compute is to retain pending work, run bounded jobs and serve reviewed saved results. This improves continuity without promising an immediate GPU allocation. Separating website and model lifecycles also avoids tying the public interface to a running model server. Source limits need a different response: show timestamps, stale warnings and excluded counts rather than imply complete coverage. For fallible model judgments, use separate verification and host checks while completing the original evaluation prerequisites. These mechanisms help feasibility and inspection. Their actual operational validation is still a separate requirement. The table pairs each limitation with the evidence we still need.

SafeRev Post-Demo-2 Presentation Brief, December 8, 2026, page 23.

## 25. What happens after the final demo?

Aravind · 55 seconds

Sai can explain the evidence needed to identify a comparable source pair. Aravind can explain the qualification criteria and what happens if a stage stops. These milestones depend on scheduler access and the preceding outcome. Check the corrected Nova job receipt and record the exact model and runtime identifiers. Use the finite allocation for authored qualification cases. A passing result admits one real Iowa pair. Retain the pair’s proposal, verification and host decision. Complete the reference and benchmark prerequisites for a broader study.

docs/project/STATE.md, December 7–8; presentation run of show.

## 26. The final contribution: evidence before revision

Aravind · 30 seconds

SafeRev now connects the practical pieces required to ask a difficult question of a language model. It retains what the source actually said, compares scoped versions, separates proposal from verification, requires a host decision before change and makes the evidence discoverable. We also have a bounded operating design for compute and a public read-only surface that distinguishes saved evidence from an unqualified model result. The next research gates are qualified real-model operation and the original benchmark and reference prerequisites. The main contribution of this final demo is an inspectable system and an honest evidence trail for the selective-revision question. Thank you.

SafeRev Post-Demo-2 Presentation Brief, December 8, 2026, page 24.

## 27. Questions and discussion

Both · 0 seconds

Sai can lead source, identity, scope and coverage questions. Aravind can lead compute, frontend and model-stage questions. Use backup slides for exact hosted status or historical results. Questions are additional to the 27-minute main talk.

Supplied brief, pages 28–31.

## 28. Backup: hosted status as captured

Both · 0 seconds

This is the supplied December 8 hosted system-status capture. Point to Not Qualified, Not Run and zero published versions. It describes that publication backend, not upstream source absence. The web tool could not independently recheck the site while authoring this deck.

Supplied brief, Figure 3, page 34.

## 29. Backup: inspect the saved model response

Both · 0 seconds

This tested-preview screenshot displays historical O1 evidence. Distinguish the actual model proposal, separate verification and host outcome. The input is authored, the experiment predates Demo 2, and no new inference ran during capture.

Supplied brief, Figure 7, page 38.

## 30. Backup: bug and roadblock ledger

Both · 0 seconds

Use this table to answer follow-ups on triggers, observed failures, corrections and remaining limits. A historical timeout with zero response bytes is a failed attempt, not a semantic deferral. A submitted retry is not a completed runtime result.

Supplied brief, pages 14, 17, 22, 26–29, 44; docs/PROJECT_WORKLOG.md, December 7.

## 31. Backup: evidence and terminology

Both · 0 seconds

Key sources are supplied in native notes on the relevant slides. Status facts use the supplied dated brief and read-only GitHub observations. No application test suite, collection, model experiment, deployment or reserved evaluation was run to create this deck.

SafeRev Post-Demo-2 Presentation Brief, December 8, 2026, pages 30–31.