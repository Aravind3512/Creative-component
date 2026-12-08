# SafeRev Demo 3 rehearsal guide

5068 core spoken words. Timing estimates exclude headings, citations and pauses.

## 1. Can Language Models Understand What an Update Actually Changes?

Sai · 0:00–0:41 at 180 words/min

- Our aim is to measure a model’s ability to revise a record selectively. A correct edit needs three things: a source statement, the right field, and a record of the resulting decision.

- Our project records those choices so somebody else can inspect them after the run. I will cover the research aim, progress, sources and integrated software test.

- Aravind will explain the historical model cases, the public interface, finite compute and the remaining milestones. The unit we examine is a field in a versioned record. That choice makes the research question testable. For example, we can inspect separately whether the estimated end time changed correctly and whether the vehicle impact survived unchanged. A single score for the overall summary would hide those two decisions.

Optional detail · skip for the main route
- We will show what our final implementation can capture, what the controlled tests exercised, and what the historical model responses actually establish. An update can change one field, leave another field intact and leave a third field unresolved.

Evidence: User request and supplied presentation brief, pages 1–5.

## 2. What the team delivered

Sai · 0:41–1:32 at 180 words/min

- Each row pairs an original project goal with a specific artifact. The Iowa notices demonstrate source comparison. Model behavior is visible in separate historical cases. The hosted page makes the project accessible between compute allocations.

- We now have an inspectable path around that question: four source families, retained source evidence and versions, scoped candidate claims, separate model proposal and verification, a host check before any recorded change, and a read-only public interface for saved evidence. These are substantial engineering milestones, and they bring the system close to the intended end-to-end design.

- The three artifacts on screen can be reviewed independently. Someone checking the source comparison needs the retained notices. Someone checking the model interpretation needs the original response and the verifier judgment. Someone checking delivery needs the saved public view and its release status. Putting those artifacts alongside their goals shows where our evidence is strongest and what remains to be demonstrated.

Optional detail · skip for the main route
- Each artifact answers a different part of the original research question. Our initial goal was to understand whether a model can identify the specific change supported by a new source version.
- The final research judgment still depends on qualified real-model execution and a completed benchmark; we discuss those gates together near the end rather than attaching a caveat to every mechanism.

Evidence: Supplied brief, pages 2, 22–27; docs/project/STATE.md, December 7 checkpoint.

## 3. Four sources expose different kinds of change

Sai · 1:32–2:54 at 180 words/min

- Our intake covers four source families. We chose to keep their differences visible because the meaning of an update depends on how its publisher represents it. A road notice has a direction and a declared work interval. A transit alert can describe service impact. A public warning can point back to another message.

- For weather alerts, a reference provided by the sender is a useful lead when we inspect history. The reference tells us which earlier message the sender named. We still need to locate that message and inspect its contents before describing the exact change.

- For road work, we can often express a narrower comparison. If two versions describe the same eastbound item, we can inspect the date fields individually. A new estimate can be recorded while the vehicle impact field stays intact. This gives us a tractable example for development.

- The delayed archive adds a timing complication. What we see depends on the archive page and the limit imposed on retrieval. A visitor looking at that page should know which slice we obtained. We keep the family and observation time with the records so a later comparison retains that context.

- The design consequence is that we can share the storage and review workflow while keeping source-specific comparison rules. That gives us a consistent way to inspect work across families without assuming a weather message and a road-work record use identical fields. It also makes the choice of source visible when we interpret a result.

Evidence: Supplied presentation brief, pages 10–15.

## 4. Progress across the three demos

Sai · 2:54–3:48 at 180 words/min

- A saved message made single-alert inspection possible. Paired messages made revision measurable. Connecting the stages let us test duplicate intake, handoffs, failures and history together. This is the new engineering result that the final demonstration adds.

- We made three linked improvements. First, acquisition and durable handoffs keep exact source bytes, identity, work reservations and stage receipts together. Second, we connected a finite compute route and local controls so a model job can be admitted and inspected without requiring an always-on GPU. Third, we improved monitoring and the public-facing experience, including source coverage, version history and discoverable historical model responses.

- One practical benefit of connecting the stages was that it exposed assumptions each stage had made about the others. A collector can save a valid record and a queue can enforce a valid lease, yet an example can still fail if the collector and queue use incompatible clocks. Integration work gave us an opportunity to discover those failures before interpreting them as research outcomes.

Optional detail · skip for the main route
- The work progresses from evidence to operations to explanation. These are concrete engineering improvements; the closing roadmap names the remaining research and hosting validation.

Evidence: SafeRev Post-Demo-2 Presentation Brief, December 8, 2026, page 9.

## 5. How inputs move through SafeRev

Sai · 3:48–4:56 at 180 words/min

- Follow the arrows across the top row and back across the lower row. Weather, road work, transit and archived alerts are the inputs.

- Collection retains original source bytes, source time and observation time. Matching and comparison select versions of one identity and prepare the fields under review.

- An admitted work item carries exact inputs to a finite model job. Its proposal goes to a separate verification pass. The host checks permission and the expected previous value, then records the outcome and history. A reviewed export feeds the read-only website.

- The controlled run exercised the connected software with authored model stages. Nova qualification is the next operational step. Finally, the system records both the outcome and its history. Rejection, uncertainty and failure are useful outcomes because they explain why a value stayed unchanged.

- The workflow also has two different destinations. A private operational path retains detailed source and stage evidence.

- The arrow from the private catalog to the public website is a publication step. The public view receives the reviewed projection. It can be served after the model job has ended because reading an existing decision does not require another model call. The arrows before that point represent work with different costs, permissions and retained evidence.

Optional detail · skip for the main route
- Observation preserves the source material and its timing before any interpretation. Comparison asks whether the versions refer to an appropriate identity and scope.
- The model then proposes a limited judgment about fields, rather than receiving permission to rewrite an entire record. A separate verification pass reviews the candidate against source evidence.
- That can reveal problems or disagreements, but it remains a model judgment. The host then checks the conditions for an executable update, including permission and the expected old state.
- A public interface receives only reviewed saved information. Local controlled tests exercise the connected software path.
- The missing operational milestone is a qualified real runtime completing the admitted workload. This diagram explains the design and implemented boundaries, not an assertion that every connection is currently active in production.

Evidence: docs/PROJECT_REQUIREMENTS.md, intended final workflow; docs/project/ARCHITECTURE.md, December 4 composition; supplied brief, pages 2, 11–12, 18.

## 6. The source clock and the collection clock can disagree

Sai · 4:56–6:14 at 180 words/min

- Suppose one notice is issued at noon and another at one. Our collector could encounter the one o’clock message first and the noon message afterward. The last item written to disk would then be the older source statement. This is an illustrative ordering example.

- If we used arrival order alone, an earlier estimate could overwrite a later one. A reviewer would see an apparent revision that the publisher never made. Keeping both timestamps gives us the information to identify this situation when comparing versions.

- The two timestamps serve different readers. Someone investigating collection can see when the system obtained the record. Someone investigating meaning can see which statement the publisher issued later. A single last-updated label would leave those readers with different interpretations of the same display.

- This check also helps when a feed is incomplete. We can record that we observed an older version and keep the evidence available, while protecting the newer recorded state. That distinction matters in the next comparison because its two dates are facts inside the notice, separate from either timestamp on the message itself.

- The estimates inside a road notice introduce a third kind of time. An estimated end date tells us when the publisher expects work to end. It can move backward between two successively issued notices. That is a legitimate change in the estimate even though the notices themselves were issued in forward chronological order.

Evidence: Supplied presentation brief, pages 13–15.

## 7. One Iowa update revised two estimates

Sai · 6:14–7:12 at 180 words/min

- This is the retained Iowa road-work comparison that appeared in Demo 2. We include it because it makes selective revision concrete, not because it is a new experiment.

- The two retained versions refer to an Iowa DOT IA-92 eastbound record. Both declared estimates changed: the start moved from October nineteenth to October fourteenth, and the end from October twenty-second to October sixteenth, at the displayed UTC times.

- Vehicle impact stayed all-lanes-open. The source did not supply an event status that establishes completion. The interface should make the changed and preserved fields easy to see while leaving the unresolved condition visible. These versioned fields give us a defined input for the next comparison.

- An operational use of this comparison would require particular care with the word ended. The revised interval can be expressed precisely without asserting that work actually finished. A driver who sees all lanes open might also be tempted to infer completion, but that field had the same value in the earlier notice. It supplies no new confirmation of the event status.

Optional detail · skip for the main route
- The fourth row identifies an inference that exceeds the source information. This pair gives the audience a concrete definition of a correct scoped comparison.
- These observations support a bounded comparison of fields. They do not prove a complete incident history, a confirmed reopening, or that a language model interpreted the pair correctly.

Evidence: Supplied brief, Figure 10 on page 41, rendered from original Demo 2 slide 11. Dates are October 2026, UTC.

## 8. A source link gives a comparison a starting point

Sai · 7:12–8:32 at 180 words/min

- Matching two passages because they sound similar would be risky. Two road notices can name the same highway while referring to different directions or work intervals. Even a perfectly accurate extraction of a date would produce a misleading change if we paired the wrong records.

- We first establish what item is being discussed. Where the source explicitly names a predecessor, that is evidence of the relationship the sender declared. It does not by itself establish that we have all intermediate messages or that we have independently authenticated the entire sequence.

- Then we narrow the comparison to a scope. In the Iowa case the eastbound item and its estimates are specific enough to compare. A sentence about a neighboring segment would need its own treatment. Similar wording cannot substitute for matching the record and field.

- Finally we read the actual values in the two versions. A quotation can establish that a phrase appeared. Deciding what state change it supports still requires interpretation. Keeping both versions lets a reviewer check each step, including the decision to leave a field unresolved when the record gives no completion status.

- Scope also gives us a fairer way to assess an answer. If the requested edit applies to one direction of travel, preserving the claim for the opposite direction is part of doing the task correctly. A summary mentioning the correct road and the new date could still lose this distinction by applying the update too broadly.

Evidence: Project requirements and supplied brief, pages 8 and 15.

## 9. Monitoring makes coverage visible

Sai · 8:32–9:31 at 180 words/min

- The two notices can share an identity while adding two saved versions. These units let a reviewer distinguish coverage from revision history. Individual feeds have their own limits, which the monitor records alongside the observations. These numbers quantify a bounded source collection, not hazards across the whole country.

- Inspected means source entries examined within the configured response limits. Retained means observations kept after checks. An identity is one tracked source item; a version is one retained observation of it, so one identity may have several versions. In the verified snapshot, the system retained 1,561 versions across 1,390 identities.

- Counts from an earlier hosted screenshot belong to an older snapshot and should not be combined with these values.

- The gap between the two totals tells us that the snapshot contains historical versions for some identities. It does not tell us how many separate incidents occurred or how many of those versions changed meaning. Two versions might differ only in their representation. We therefore use the totals to describe collection coverage and inspect the pair before deciding what changed.

Optional detail · skip for the main route
- NWS inspected 467 entries and retained 466. Iowa retained 510.
- MBTA retained 108, with four projection-size rejections. The delayed FEMA archive returned 100 entries and reached the configured page ceiling.

Evidence: Supplied brief, page 13 and evidence R6–R7, pages 30–31. https://github.com/Aravind3512/Creative-component/actions/runs/48098733191 https://github.com/Aravind3512/Creative-component/blob/6b963dea24ef919894a1da106ee327bd3da1b724/monitor.json

## 10. An index and its linked notices need separate budgets

Sai · 9:31–10:48 at 180 words/min

- Some source responses act like an index. The first response can tell us that an alert exists and provide a link to its body. Reading the index and retrieving every linked body are different operations, with different request and storage costs.

- The team therefore treats the linked bodies as additional bounded work. A collector preserves the original index, selects the bodies within the allowed budget, and keeps a receipt for each retrieval. A later reviewer can tell which advertised item led to which saved response.

- Consider a run that stops halfway through the selected bodies. The index still has evidential value. It tells us what was advertised at the time. Only the bodies actually retrieved support detailed field comparisons. That distinction would disappear if we marked the entire feed simply complete or failed.

- Once the evidence is prepared, its identity follows the queued item. The next process can check that it is working from the same material the collector retained. This prevents an apparently minor acquisition detail from changing the input to a downstream comparison after the work has already been planned.

- This is also why we record exclusions. In the retained transit snapshot, four observations exceeded the projection-size limit. Keeping that rejection count allows a reviewer to tell the difference between a feed with few entries and a collector that received additional entries it could not represent within its configured limits.

Evidence: Supplied presentation brief, page 12.

## 11. Inspecting a source update

Sai · 10:48–11:32 at 180 words/min

- A tracked identity is a single source item that can have several observed versions. Then compare a field across versions and inspect the saved timeline.

- The page may say the snapshot is stale; that tells us when this saved view was made, not that the underlying event is resolved. The view also shows rejected entries and coverage limits.

- Paging affects what the audience sees on screen, not what the collector was allowed to inspect.

- A reviewer can reproduce the interpretation by starting with the same saved snapshot. First identify which family supplied the item. Then locate its earlier and later observations. Finally read the source time on both. That procedure gives us a defensible answer even if the public feed has since changed and the original item has disappeared from the current listing.

Optional detail · skip for the main route
- A dated snapshot is sufficient for this demonstration and makes the evidence reproducible. This screenshot shows the tested monitoring view.

Evidence: SafeRev Post-Demo-2 Presentation Brief, December 8, 2026, page 15.

## 12. A two-cycle test exercised the connected workflow

Sai · 11:32–12:30 at 180 words/min

- A familiar item can reappear with a legitimate revision, or the same intake can be repeated. Keeping a durable identity and version history lets the software account for both situations.

- An early check expected only current records. Inspecting the catalog showed why all eight versions belonged in the result. In the controlled test, simulated source requests exercised all four source families over two cycles. Think through a single item arriving in the first cycle and returning in the second.

- Retaining eight applied versions provides the material for reviewing this distinction. The authored stages let us exercise the connection between software components without treating those outputs as observations of a model.

- The exercise used ten simulated source requests. Each of the eight prepared versions passed through two authored stages, giving sixteen retained stage outcomes. Those quantities describe different units of work. Reading them in sequence makes it possible to identify whether a particular version reached processing and whether both stages left a trace. That is the test of the plumbing we intended to run.

Optional detail · skip for the main route
- It can keep the same identity and still have a legitimate new version. A check that only reads the current catalog will miss that prior version.

Evidence: SafeRev Post-Demo-2 Presentation Brief, December 8, 2026, page 11.

## 13. An interrupted worker leaves an inspectable receipt

Sai · 12:30–13:47 at 180 words/min

- An interruption can happen at several points, and each leaves different evidence. Immediately after intake, a reviewer may have a complete source observation and an outstanding work item. The system can identify the exact input even though interpretation has not happened yet.

- Later in the process, the model may return text that cannot be parsed as a valid proposal. Saving the raw response before parsing preserves the difference between a missing response and an unusable response. That difference matters when we investigate why no catalog update appeared.

- There is another timing issue at the point of writing. A worker can start with one old value and return after another worker has updated it. Checking the expected old state at the moment of writing keeps that stale proposal from displacing a newer value.

- These design choices explain why we keep more than a success flag. Pending work, a failed model attempt, a rejected edit and a completed update each require a different follow-up. This is the bridge between Sai’s source and integration evidence and Aravind’s examination of actual model decisions.

- A useful investigation starts by locating the last durable artifact. If an original response exists, parsing is a sensible place to look. If only a queue entry exists, we need the worker or scheduler receipt first. That small difference saves the team from debugging a model judgment that never took place.

Evidence: Supplied presentation brief, pages 10–12.

## 14. Model agreement still requires a host decision

Aravind · 13:47–15:05 at 180 words/min

- The new display contains actual saved model responses, not newly invented examples labeled as AI output. They come from the October 20 O1 experiment, which used two authored inputs and completed four calls.

- In the first case, the prior and new value were both MONITOR. The model nevertheless proposed APPLY with a REPLACE operation, and the separate verifier returned SUPPORTED.

- The host rejected that replacement because the content was unchanged. In the second case, the authored new value changed from PREPARE to EVACUATE.

- The model again proposed a replacement and verification was supportive, but the host accepted an assessment only. Execution was not authorized, so the catalog retained PREPARE.

- Equal before and after hashes support the unchanged-state claim. These cases demonstrate why separate verification is useful but insufficient, and why host-controlled execution remains necessary.

- The model experiment itself predates Demo 2; making its evidence visible and easier to interpret is the new frontend contribution. We do not convert two exposed authored cases into a model accuracy percentage, a qualified live service, or evidence of successful real-world emergency decisions.

- This distinction also explains why a count of accepted changes would be an inadequate model score. The first unchanged catalog reflects a correctly rejected redundant write. The second reflects a permission boundary on a meaningful proposed edit. A responsible evaluation first classifies those scenarios and only then measures the specific behavior it intended to test.

Optional detail · skip for the main route
- In the first, the model recommended replacing an instruction with its existing value. In the second, the source instruction changed but the run permitted assessment only.
- Looking solely at the unchanged catalogs would obscure two different explanations. Saved responses and the host decision make those explanations checkable.

Evidence: Supplied brief, page 21 and Figures 6–7. https://github.com/Aravind3512/Creative-component/blob/87e807cc69fac1b6dd42d92981a61fc2a1842ed9/outputs/week_one_operational_o1/summary.json

## 15. The scorecard measures change and preservation separately

Aravind · 15:05–16:20 at 180 words/min

- This exhibit tests the evaluator itself. We supplied the expected catalog and deliberately constructed several different outcomes for the same three authored road-work cases. Because the errors are known in advance, we can check whether the scorer distinguishes them.

- Look at the preserve-everything profile. All five unaffected claims remain intact, which sounds excellent until we inspect the required change. That change was missed. A preservation measure on its own would reward a system that simply kept yesterday’s catalog forever.

- Now look at the last profile. The required change did occur, but a second field that should have stayed intact was altered. A measure that asks only whether the requested edit happened would give this output full credit. Checking unaffected fields exposes the extra damage.

- The expected profile satisfies both conditions. This is why we need explicit denominators and a recorded after-state. The figures here describe how our scorer responds to supplied software controls. They are useful for validating the measurement method before a real study supplies the outcomes to be measured.

- There is a third result in the scorecard beyond the two field counts. Across the three authored cases, the expected profile matched the completed decision and state three times, the preserve-everything profile once, and the extra-edit profile twice. That case-level view shows how a single incorrect field can affect the disposition of a whole case.

Evidence: outputs/scoped_outcome_scorecard_v1/README.md

## 16. Missing results need their own accounting

Aravind · 16:20–17:38 at 180 words/min

- We also tested an uncomfortable case for any evaluation report: what happens when a planned run produces no final state. In this authored profile the three scheduled cases had different outcomes. One was rejected, one failed and one remained unrun.

- The rejected candidate intended the required change and also an unsupported edit. The recorded catalog stayed unchanged. Comparing the candidate with the prior state tells us what the proposed action would have done. Comparing the recorded catalog tells us what the system actually did.

- For the failed and unrun cases we lack a measured after-state. Calling their fields preserved would quietly reward missing data. In this profile the scorer could measure one preserved unaffected claim and marked four others unmeasured. The distinction is visible even when the resulting summary looks less tidy.

- This accounting changes the interpretation of a ratio. One preserved claim out of one measured claim carries a very different meaning from five out of five with all cases completed. Retaining the number of scheduled cases alongside the measured claims lets a reviewer see both the outcome and how much evidence supports it.

- Zero denominators deserve explicit treatment. If the catalog records no changes at all, a fraction asking what proportion of recorded changes were unsupported has no denominator. Reporting a clean zero would make that run look more informative than it is. The evaluator preserves the undefined ratio alongside the underlying counts.

Evidence: outputs/scoped_outcome_scorecard_v1/README.md

## 17. Reviewers can inspect the saved model response

Aravind · 17:38–18:38 at 180 words/min

- Follow the stages in their processing order. The important frontend improvement was making these historical responses discoverable and legible to reviewers. A visitor can inspect a saved result without starting a new model job. The earlier LLM page opened on an empty qualified-results view.

- That hid useful retained experiments and made the project appear less complete than its evidence justified. The refreshed interface opens on saved historical responses and provides a direct homepage route to them.

- It preserves monitoring, comparisons, demonstrations and scorecards. A reader can distinguish the source observation, model proposal, verifier judgment and host outcome. This is the tested frontend from draft PR number four. It is separate from the hosted interface in the supplied screenshots.

- The original response is especially valuable when a compact label looks persuasive. A label such as supported can leave a reader wondering which field the verifier considered and whether the proposal changed any content. Opening the saved case puts that judgment back beside its input and recorded outcome. We can explain a disagreement or a redundant proposal from evidence the audience can inspect.

Optional detail · skip for the main route
- Historical evidence remains useful when no qualified operational result is available. The improvement is discoverability with honest labeling, rather than simply a new appearance.

Evidence: Supplied brief, page 19 and Figure 4. https://github.com/Aravind3512/Creative-component/pull/4

## 18. A timeout stopped one historical run before verification

Aravind · 18:38–19:54 at 180 words/min

- The historical Q2 attempt answers a different question from the two cases with completed responses. Here the input was real, and the first stage failed to produce a response. The measurements tell us how far the run reached before it stopped.

- The input and reserved output fit the configured context. That check established that the request fit within the planned text capacity. It could not establish that the server would finish processing within the time available. Text capacity and elapsed runtime are separate constraints.

- After about three minutes, the annotation attempt timed out with zero response bytes. There was no proposed edit to send for separate verification, so verification never ran. The planned control case was also left undispatched. We retained those outcomes explicitly.

- That failure has a useful diagnostic interpretation. It gives us no evidence about which change the model would have recommended, but it identifies an operational condition the qualification process must address. Treating it as a semantic deferral would confuse an unavailable answer with a deliberate judgment about uncertain evidence.

- The difference between this run and the earlier completed pair of model judgments matters for reporting. We can discuss the content of a returned proposal and compare it with the verifier. Here, the useful comparison is between what we scheduled and what actually ran. That keeps an operational failure visible in the experiment record.

Evidence: outputs/presentations/SC_CC_1_demo2_outline.md, Q2 operational evidence.

## 19. The published release states the research question

Aravind · 19:54–20:48 at 180 words/min

- The published page presents a research question and reviewed release information. Its saved status represents that release at capture time. This design lets the team publish material suitable for visitors while retaining detailed working evidence privately. The public release explains the research question and method.

- Its hosted capture also states the limits: Not Qualified, Not Run and zero published records. Those are runtime, study and publication states. They do not mean that upstream sources have no alerts or that no engineering work exists. The newer preview exposes observations and historical model responses more clearly, but a tested preview does not establish the hosted release.

- The hosted view gives us a stable reference point for a presentation. It also avoids giving every visitor permission to start a collector or spend cluster time. A public snapshot can be regenerated after the team reviews an eligible result, while earlier saved evidence stays available privately for investigation. That separation is central to the delivery decision.

Optional detail · skip for the main route
- We can support a public research interface and a more inspectable platform. We are not claiming a published paper or a final performance result.
- Stronger claims must follow stronger retained evidence.

Evidence: Supplied brief, Figures 1–3, pages 32–34, and pages 4, 20. Public question and labels transcribed from supplied hosted captures.

## 20. Finite server time shaped the design

Aravind · 20:48–21:49 at 180 words/min

- The source bytes, queued work and completed stage records need to survive the job. Separating these schedules also allows inspection when staging fails.

- The finite plan reserves a bounded window and makes qualification a prerequisite for processing the real pair. Nova supplies finite compute resources for model jobs.

- Slurm allocates resources according to availability and account rules. Login, staging, allocation, qualification and inference are separate milestones. The finite presentation route is shorter still. The retained setup evidence included runtime modules and instructional GPU availability.

- We used OnDemand for staging and verified the transfer checksums. Submission alone did not establish success. The route requires the expected allocation before model dispatch. Keeping this worker separate from the website lets reviewed saved results remain available while analysis waits or a job ends.

- Recovery after an allocation ends depends on the handoff between stages. The website can continue to display saved information, the queue can preserve the identity of waiting work, and the stage record can show whether a call returned. The team can then investigate the specific missing receipt before requesting another scarce compute window.

Optional detail · skip for the main route
- Our project uses a six-hour operating constraint. That is our constraint, not a universal university policy.

Evidence: Supplied brief, pages 4, 16, 23, 26. https://research.it.iastate.edu/nova https://research.it.iastate.edu/guides/slurm

## 21. The finite Nova plan caps the cost of one real pair

Aravind · 21:49–23:08 at 180 words/min

- The server plan makes the cost of a demonstration visible before we submit it. We identify the exact runtime, the model and the retained real pair. This prevents a change of model or input halfway through a run from being mistaken for an equivalent result.

- The four qualification cases consume most of the call budget. Each has a proposal and a separate verification stage, which accounts for up to eight calls. We need those cases because starting a server successfully tells us little about whether the required stages can complete in the intended environment.

- A passing qualification leaves up to two calls for the selected real pair. Together these fit the ten-call ceiling. The plan also has a finite allocation window. A job running out of time is therefore an observable outcome with a clear stopping condition.

- The server plan is separate from the presentation timetable. Its purpose is reproducibility and bounded resource use. A reviewer should be able to recover the exact inputs, the calls actually attempted and the saved output for each stage before the result is made available through the reviewed public projection.

- The plan allows at most two thirty-minute GPU jobs within the two-hour operating window. An available GPU and a reachable model service are separate requirements. Staging can be checked before committing scarce compute time. That separation was useful in our project because the first documented server failure appeared during staging.

Evidence: Supplied brief, pages 16–18 and December 7 finite model plan.

## 22. Three bugs and the changes they prompted

Aravind · 23:08–24:11 at 180 words/min

- The clock mismatch kept work from being processed. Source ordering could make an older statement appear newer. The Nova failure occurred before model inference. The corrected job was submitted; its receipt is the next evidence needed to confirm staging.

- The first retained CPU staging attempt failed before a model pull was confirmed. The script expected Ollama on loopback port 11435, but the server log showed the containerized process listening at its default address and port.

- Inspecting the module wrapper revealed that Ollama was launched through Apptainer. Setting an ordinary shell variable was therefore not sufficient evidence that the container used it.

- The correction added APPTAINERENV_OLLAMA_HOST and APPTAINERENV_OLLAMA_MODELS so those settings explicitly override image defaults. The three Slurm scripts were syntax checked, the user applied the correction remotely, and a corrected CPU staging job was submitted.

- These three defects produced similar symptoms from a distance: a reviewer might see no new recorded change. Their remedies were completely different. We needed the queue clock for ownership, source times for ordering, and the actual listening address for the server. Inspectable intermediate evidence let us diagnose the precise layer where each failure arose.

Optional detail · skip for the main route
- The retained project record does not yet establish the retry's final pins or a successful inference result, so we leave that status pending. The engineering lesson is to test the real launch boundary: shell, module wrapper, container environment, server listener, and client endpoint all have to agree.
- We should not explain this particular failure as a bad model answer or insufficient GPU capacity.

Evidence: SafeRev Post-Demo-2 Presentation Brief, December 8, 2026, page 17.

## 23. How we checked the interface candidate

Aravind · 24:11–25:30 at 180 words/min

- We used several forms of verification because each catches a different kind of problem. A focused test can exercise the exact frontend behavior that changed. A broader suite checks whether that change broke an existing interaction elsewhere in the candidate.

- The retained candidate report recorded sixteen hundred and eighty-one local tests passing with one platform skip. The focused set of eighty-three tests also passed in the recorded continuous integration run. The environment and scope accompany the numbers so another reviewer knows what was exercised.

- The packaged historical resource also received an installed-wheel smoke check. That matters for this particular interface. A developer can have a data file available in a checkout even when a person installing the software would be unable to open it. Testing the packaged version checks that delivery boundary.

- Those checks support a specific engineering claim about the candidate. They say nothing by themselves about whether a model understands a new alert. For the research claim we still need comparable inputs, independent reference preparation and complete outcome accounting. The scorecard examples showed what that eventual accounting needs to distinguish.

- The candidate report still listed broader lint and typing findings outside the focused checks. We recorded those alongside the successful run so someone picking up the code can distinguish the verified interface changes from the remaining maintenance work. That same habit of naming scope applies to our research reporting and the academic repository handoff.

Evidence: Supplied brief, page 22 and retained focused CI run 48106348745.

## 24. Feedback changed how we explain the data

Aravind · 25:30–26:20 at 180 words/min

- The comment came from a reviewer of the presentation. Progress reports and agenda requests are separate documented communication channels. The team used a concrete example to answer the concern rather than adding another unexplained statistic. The project’s communication challenge is to let a reviewer distinguish the source observation, a model suggestion, a host decision and the public release.

- We responded by adding source and snapshot labels, an identity history view, raw-response inspection and explicit processing status. This reduces the need for a presenter to translate internal logs for every audience question.

- This was a substantive change in how we communicate a measurement. The old explanation asked a reviewer to infer its unit from the dashboard. The revised explanation identifies a road item and its two observations first. The audience can then restate what a version count means in ordinary language, and follow the same distinction in any later source family.

Optional detail · skip for the main route
- We also kept the public research statement separate from operational status, so a visitor can see what the project asks and what result is actually available.

Evidence: Supplied brief, pages 24, 27 and 29. https://github.com/Aravind3512/Creative-component/pull/4

## 25. Academic delivery is traceable in GitLab

Aravind · 26:20–27:00 at 180 words/min

- The academic GitLab repository has a reviewed source-only synchronization. Merge request 1 was merged into main, and its academic files were preserved. The later finalization delta exists as a separate candidate branch; the project record says that branch has not yet been pushed or reviewed. This distinction matters because the private development repository contains evidence and data that are not appropriate for GitLab synchronization.

- The split also keeps the academic delivery reproducible. A reviewer of the academic merge can identify the reviewed source tree without needing access to all the private capture history. A reviewer investigating a research attempt can follow its retained evidence in the private project record. The separate finalization candidate gives us a concrete next review item.

Optional detail · skip for the main route
- The later finalization edits have a distinct status. Preserving that distinction lets reviewers see exactly what was submitted and where further review is required.

Evidence: docs/project/STATE.md, December 4 and December 7 GitLab checkpoints.

## 26. Future work

Aravind · 27:00–28:10 at 180 words/min

- First we need to confirm the corrected Nova staging outcome and record the exact runtime and model identifiers. Those details let a reviewer connect a future result to the environment that produced it.

- Next we will run the authored qualification cases. Passing those checks admits the retained Iowa pair for proposal and separate verification. If a stage fails, its saved receipt tells us what needs investigation.

- We will inspect the resulting catalog state and host decision alongside both raw responses. Once the result has been reviewed, we can check the public snapshot against the release we intend visitors to see.

- The academic finalization candidate still needs submission and review. Keeping that checkpoint explicit lets reviewers distinguish the completed merge from subsequent project work.

- For the broader study we need adequate coverage, a separate reference process and a frozen benchmark. Those prerequisites give the eventual evaluation a consistent basis for comparing methods.

- Success on the real pair would produce more than a model sentence. We would expect an identified prior version, a fixed later version, a raw proposal, a separately retained verification and a host decision explaining the recorded state. Those artifacts would let another reviewer reconstruct the run before the team expanded the study to a broader set of cases.

Evidence: docs/project/STATE.md, December 7–8; presentation run of show.
