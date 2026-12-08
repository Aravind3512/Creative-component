# SafeRev final project review

Planned duration 26:50 including exhibit walkthroughs.

## 1. Can Language Models Understand What an Update Actually Changes?

Sai · 0:45

Our aim is to measure a model’s ability to revise a record selectively. A correct edit needs three things: a source statement, the right field, and a record of the resulting decision. We will show what our final implementation can capture, what the controlled tests exercised, and what the historical model responses actually establish.

Begin by defining the unit of analysis. An update can change one field, leave another field intact and leave a third field unresolved. Our project records those choices so somebody else can inspect them after the run. Sai will cover the research aim, progress, sources and integrated software test. Aravind will explain the historical model cases, the public interface, finite compute and the remaining milestones.

Evidence: User request and supplied presentation brief, pages 1–5.

## 2. What the team delivered

Sai · 1:35

Read the table across. Each row pairs an original project goal with a specific artifact. The Iowa notices demonstrate source comparison. Model behavior is visible in separate historical cases. The hosted page makes the project accessible between compute allocations. Each artifact answers a different part of the original research question.

Our initial goal was to understand whether a model can identify the specific change supported by a new source version. We now have an inspectable path around that question: four source families, retained source evidence and versions, scoped candidate claims, separate model proposal and verification, a host check before any recorded change, and a read-only public interface for saved evidence. These are substantial engineering milestones, and they bring the system close to the intended end-to-end design. The final research judgment still depends on qualified real-model execution and a completed benchmark; we discuss those gates together near the end rather than attaching a caveat to every mechanism. This slide sets up what the audience should look for: a version, a proposed interpretation, an independent check, and the final recorded state.

Evidence: Supplied brief, pages 2, 22–27; docs/project/STATE.md, December 7 checkpoint.

## 3. Progress across the three demos

Sai · 1:35

Explain the development sequence from the artifacts. A saved message made single-alert inspection possible. Paired messages made revision measurable. Connecting the stages let us test duplicate intake, handoffs, failures and history together. This is the new engineering result that the final demonstration adds.

We made three linked improvements. First, acquisition and durable handoffs keep exact source bytes, identity, work reservations and stage receipts together. Second, we connected a finite compute route and local controls so a model job can be admitted and inspected without requiring an always-on GPU. Third, we improved monitoring and the public-facing experience, including source coverage, version history and discoverable historical model responses. The work progresses from evidence to operations to explanation. We will show one detailed workflow for each area and then a short source-history walkthrough. These are concrete engineering improvements; the closing roadmap names the remaining research and hosting validation.

Evidence: SafeRev Post-Demo-2 Presentation Brief, December 8, 2026, page 9.

## 4. How inputs move through SafeRev

Sai · 2:10

Follow the arrows across the top row and back across the lower row. Weather, road work, transit and archived alerts are the inputs. Collection retains original source bytes, source time and observation time. Matching and comparison select versions of one identity and prepare the fields under review. An admitted work item carries exact inputs to a finite model job. Its proposal goes to a separate verification pass. The host checks permission and the expected previous value, then records the outcome and history. A reviewed export feeds the read-only website. The controlled run exercised the connected software with authored model stages. Nova qualification is the next operational step.

Read this workflow from left to right. Observation preserves the source material and its timing before any interpretation. Comparison asks whether the versions refer to an appropriate identity and scope. The model then proposes a limited judgment about fields, rather than receiving permission to rewrite an entire record. A separate verification pass reviews the candidate against source evidence. That can reveal problems or disagreements, but it remains a model judgment. The host then checks the conditions for an executable update, including permission and the expected old state. Finally, the system records both the outcome and its history. Rejection, uncertainty and failure are useful outcomes because they explain why a value stayed unchanged. The workflow also has two different destinations. A private operational path retains detailed source and stage evidence. A public interface receives only reviewed saved information. Local controlled tests exercise the connected software path. The missing operational milestone is a qualified real runtime completing the admitted workload. This diagram explains the design and implemented boundaries, not an assertion that every connection is currently active in production.

Evidence: docs/PROJECT_REQUIREMENTS.md, intended final workflow; docs/project/ARCHITECTURE.md, December 4 composition; supplied brief, pages 2, 11–12, 18.

## 5. One Iowa update revised two estimates

Sai · 1:45

Read the first two rows as a change in what the agency estimated. Read the third as a value that the system must preserve. The fourth row identifies an inference that exceeds the source information. This pair gives the audience a concrete definition of a correct scoped comparison.

This is the retained Iowa road-work comparison that appeared in Demo 2. We include it because it makes selective revision concrete, not because it is a new experiment. The two retained versions refer to an Iowa DOT IA-92 eastbound record. Both declared estimates changed: the start moved from October nineteenth to October fourteenth, and the end from October twenty-second to October sixteenth, at the displayed UTC times. Vehicle impact stayed all-lanes-open. The source did not supply an event status that establishes completion. These observations support a bounded comparison of fields. They do not prove a complete incident history, a confirmed reopening, or that a language model interpreted the pair correctly. The interface should make the changed and preserved fields easy to see while leaving the unresolved condition visible. That is the evidence Sai’s source workflow hands to the model and execution layers.

Evidence: Supplied brief, Figure 10 on page 41, rendered from original Demo 2 slide 11. Dates are October 2026, UTC.

## 6. Monitoring makes coverage visible

Sai · 1:30

Use the Iowa example to explain the denominator. The two notices can share an identity while adding two saved versions. These units let a reviewer distinguish coverage from revision history. Individual feeds have their own limits, which the monitor records alongside the observations.

These numbers quantify a bounded source collection, not hazards across the whole country. Inspected means source entries examined within the configured response limits. Retained means observations kept after checks. An identity is one tracked source item; a version is one retained observation of it, so one identity may have several versions. In the verified snapshot, the system retained 1,561 versions across 1,390 identities. NWS inspected 467 entries and retained 466. Iowa retained 510. MBTA retained 108, with four projection-size rejections. The delayed FEMA archive returned 100 entries and reached the configured page ceiling. This accounting improves on the earlier twenty-record display ceiling and makes partial coverage explicit. Counts from an earlier hosted screenshot belong to an older snapshot and should not be combined with these values.

Evidence: Supplied brief, page 13 and evidence R6–R7, pages 30–31. https://github.com/Aravind3512/Creative-component/actions/runs/48098733191 https://github.com/Aravind3512/Creative-component/blob/6b963dea24ef919894a1da106ee327bd3da1b724/monitor.json

## 7. Inspecting a source update

Sai · 1:50

Demonstrate the saved view by locating the snapshot label, source filter and history selector. Use the Iowa example to explain why collecting an older source message later must not replace the latest known state. A dated snapshot is sufficient for this demonstration and makes the evidence reproducible.

This screenshot shows the tested monitoring view. Begin at the source and snapshot label, then use the source filter to locate one retained identity. A tracked identity is a single source item that can have several observed versions. Read its source-issued time and the time our collector saw it; these are different clocks. Then compare a field across versions and inspect the saved timeline. The page may say the snapshot is stale; that tells us when this saved view was made, not that the underlying event is resolved. The view also shows rejected entries and coverage limits. Paging affects what the audience sees on screen, not what the collector was allowed to inspect. This walkthrough explains how the interface supports the research question: which specific field changed, which stayed the same, and which conclusion the source does not establish.

Evidence: SafeRev Post-Demo-2 Presentation Brief, December 8, 2026, page 15.

## 8. A two-cycle test exercised the connected workflow

Sai · 1:45

Explain why the second cycle matters. A familiar item can reappear with a legitimate revision, or the same intake can be repeated. Keeping a durable identity and version history lets the software account for both situations. An early check expected only current records. Inspecting the catalog showed why all eight versions belonged in the result. Hand off to Aravind for the separate evidence about actual model behavior.

In the controlled test, simulated source requests exercised all four source families over two cycles. Think through a single item arriving in the first cycle and returning in the second. It can keep the same identity and still have a legitimate new version. A check that only reads the current catalog will miss that prior version. Retaining eight applied versions provides the material for reviewing this distinction. The authored stages let us exercise the connection between software components without treating those outputs as observations of a model.

Evidence: SafeRev Post-Demo-2 Presentation Brief, December 8, 2026, page 11.

## 9. Model agreement still requires a host decision

Aravind · 2:15

Trace each case down its column. In the first, the model recommended replacing an instruction with its existing value. In the second, the source instruction changed but the run permitted assessment only. Looking solely at the unchanged catalogs would obscure two different explanations. Saved responses and the host decision make those explanations checkable.

The new display contains actual saved model responses, not newly invented examples labeled as AI output. They come from the October 20 O1 experiment, which used two authored inputs and completed four calls. In the first case, the prior and new value were both MONITOR. The model nevertheless proposed APPLY with a REPLACE operation, and the separate verifier returned SUPPORTED. The host rejected that replacement because the content was unchanged. In the second case, the authored new value changed from PREPARE to EVACUATE. The model again proposed a replacement and verification was supportive, but the host accepted an assessment only. Execution was not authorized, so the catalog retained PREPARE. Equal before and after hashes support the unchanged-state claim. These cases demonstrate why separate verification is useful but insufficient, and why host-controlled execution remains necessary. The model experiment itself predates Demo 2; making its evidence visible and easier to interpret is the new frontend contribution. We do not convert two exposed authored cases into a model accuracy percentage, a qualified live service, or evidence of successful real-world emergency decisions.

Evidence: Supplied brief, page 21 and Figures 6–7. https://github.com/Aravind3512/Creative-component/blob/87e807cc69fac1b6dd42d92981a61fc2a1842ed9/outputs/week_one_operational_o1/summary.json

## 10. Reviewers can inspect the saved model response

Aravind · 1:50

Show the case identity before reading the output. Follow the stages in their processing order. The important frontend improvement was making these historical responses discoverable and legible to reviewers. A visitor can inspect a saved result without starting a new model job.

The earlier LLM page opened on an empty qualified-results view. That hid useful retained experiments and made the project appear less complete than its evidence justified. The refreshed interface opens on saved historical responses and provides a direct homepage route to them. It preserves monitoring, comparisons, demonstrations and scorecards. A reader can distinguish the source observation, model proposal, verifier judgment and host outcome. Historical evidence remains useful when no qualified operational result is available. The improvement is discoverability with honest labeling, rather than simply a new appearance. This is the tested frontend from draft PR number four. It is separate from the hosted interface in the supplied screenshots.

Evidence: Supplied brief, page 19 and Figure 4. https://github.com/Aravind3512/Creative-component/pull/4

## 11. The published release states the research question

Aravind · 1:35

Distinguish the public release shown here from the tested inspection preview on the previous slide. The published page presents a research question and reviewed release information. Its saved status represents that release at capture time. This design lets the team publish material suitable for visitors while retaining detailed working evidence privately.

The public release explains the research question and method. Its hosted capture also states the limits: Not Qualified, Not Run and zero published records. Those are runtime, study and publication states. They do not mean that upstream sources have no alerts or that no engineering work exists. The newer preview exposes observations and historical model responses more clearly, but a tested preview does not establish the hosted release. We can support a public research interface and a more inspectable platform. We are not claiming a published paper or a final performance result. Stronger claims must follow stronger retained evidence.

Evidence: Supplied brief, Figures 1–3, pages 32–34, and pages 4, 20. Public question and labels transcribed from supplied hosted captures.

## 12. Finite server time shaped the design

Aravind · 1:35

Explain the practical constraint: a university GPU allocation can end before a reviewer returns. The source bytes, queued work and completed stage records need to survive the job. Separating these schedules also allows inspection when staging fails. The finite plan reserves a bounded window and makes qualification a prerequisite for processing the real pair.

Nova supplies finite compute resources for model jobs. Slurm allocates resources according to availability and account rules. Login, staging, allocation, qualification and inference are separate milestones. Our project uses a six-hour operating constraint. That is our constraint, not a universal university policy. The finite presentation route is shorter still. The retained setup evidence included runtime modules and instructional GPU availability. Direct agent SSH authentication failed, so the user used OnDemand for staging and verified the transfer checksums. Submission alone did not establish success. The route requires the expected allocation before model dispatch. Keeping this worker separate from the website lets reviewed saved results remain available while analysis waits or a job ends.

Evidence: Supplied brief, pages 4, 16, 23, 26. https://research.it.iastate.edu/nova https://research.it.iastate.edu/guides/slurm

## 13. Three bugs and the changes they prompted

Aravind · 1:55

Explain the distinction between a data interpretation defect and an execution defect. The clock mismatch kept work from being processed. Source ordering could make an older statement appear newer. The Nova failure occurred before model inference. The corrected job was submitted; its receipt is the next evidence needed to confirm staging.

The first retained CPU staging attempt failed before a model pull was confirmed. The script expected Ollama on loopback port 11435, but the server log showed the containerized process listening at its default address and port. Inspecting the module wrapper revealed that Ollama was launched through Apptainer. Setting an ordinary shell variable was therefore not sufficient evidence that the container used it. The correction added APPTAINERENV_OLLAMA_HOST and APPTAINERENV_OLLAMA_MODELS so those settings explicitly override image defaults. The three Slurm scripts were syntax checked, the user applied the correction remotely, and a corrected CPU staging job was submitted. The retained project record does not yet establish the retry's final pins or a successful inference result, so we leave that status pending. The engineering lesson is to test the real launch boundary: shell, module wrapper, container environment, server listener, and client endpoint all have to agree. We should not explain this particular failure as a bad model answer or insufficient GPU capacity.

Evidence: SafeRev Post-Demo-2 Presentation Brief, December 8, 2026, page 17.

## 14. Feedback changed how we explain the data

Aravind · 1:30

Report the feedback channel accurately. The comment came from a reviewer of the presentation. Progress reports and agenda requests are separate documented communication channels. The team used a concrete example to answer the concern rather than adding another unexplained statistic.

The project’s communication challenge is to let a reviewer distinguish the source observation, a model suggestion, a host decision and the public release. We responded by adding source and snapshot labels, an identity history view, raw-response inspection and explicit processing status. This reduces the need for a presenter to translate internal logs for every audience question. We also kept the public research statement separate from operational status, so a visitor can see what the project asks and what result is actually available. This slide describes the review workflow supported by the interface; it does not imply undocumented client meetings or approvals.

Evidence: Supplied brief, pages 24, 27 and 29. https://github.com/Aravind3512/Creative-component/pull/4

## 15. Academic delivery is traceable in GitLab

Aravind · 1:20

Describe the reviewed merge as the completed academic handoff. The later finalization edits have a distinct status. Preserving that distinction lets reviewers see exactly what was submitted and where further review is required.

The academic GitLab repository has a reviewed source-only synchronization. Merge request 1 was merged into main, and its academic files were preserved. The later finalization delta exists as a separate candidate branch; the project record says that branch has not yet been pushed or reviewed. This distinction matters because the private development repository contains evidence and data that are not appropriate for GitLab synchronization. For the rubric, the concrete update is a completed reviewed merge plus an accurately labeled next checkpoint, not a claim that every finalization change is already on GitLab.

Evidence: docs/project/STATE.md, December 4 and December 7 GitLab checkpoints.

## 16. Future work and timing

Aravind · 1:55

Close with the dependency that matters most. A qualified real-pair result would connect the retained Iowa input, real model stages and host decision in one reviewable artifact. The later benchmark establishes the broader research evidence. Treat the durations as planning estimates and the two-hour window as the bounded Nova plan.

The two-hour plan includes at most two thirty-minute GPU jobs. Qualification must succeed before the real pair is admitted. If a stage stops, the retained response and receipt identify the point that needs investigation. The first research deliverable is one complete, inspectable decision on a retained pair. The broader evaluation requires enough source coverage, a separate reference process and a frozen method. The duration of that phase depends on the remaining coverage review.

Evidence: docs/project/STATE.md, December 7–8; presentation run of show.