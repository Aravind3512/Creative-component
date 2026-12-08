# SafeRev final demo

Planned 27:55 including guided exhibit walkthroughs.

## 1. Can Language Models Understand What an Update Actually Changes?

Sai · 0:55

Picture opening a road notice you read yesterday. You recognize the highway and the direction. One date has moved. If you maintain a record that other people rely on, a single verb suddenly matters. Saying the work ended is a different claim from saying the agency changed its estimate. We built SafeRev around that distinction. We will follow the two saved versions, show the engineering that lets us keep their history, and open the record of what happened when a model actually recommended an edit.

Most of us have seen the same thing happen with a delivery estimate. We understand that an updated arrival date says something about the estimate. We would wait for a delivery confirmation before marking the parcel received. Public road and transit records create a similar editing problem, except the person maintaining the record may be a model that never sees the road. The next slide gives us the actual fields that were available to it.

Evidence: User request and supplied presentation brief, pages 1–5.

## 2. Same road. Different estimate.

Sai · 1:50

Read the two notices in the order we observed them. Trace the start estimate across the page, then the end estimate. The calendar dates in the later version are earlier. That makes it tempting to tell a neat story that the crew finished ahead of schedule. The only evidence here is that the agency revised its estimates. Now trace the vehicle impact field. Its value is identical. Finally look for a statement that work finished. Neither notice supplies one. This is a source comparison we retained during development. We know what the two records say without needing to guess what happened on the road.

Point to the date pairs individually. October nineteenth becomes October fourteenth for the start. October twenty-second becomes October sixteenth for the end. Each date is part of a declared time interval. The source can revise that interval for reasons we cannot see in the feed. The road name and direction give us a way to locate the item, and the shared vehicle impact gives us something concrete to preserve. A reviewer can check every word of that account against the saved pair.

Evidence: Supplied brief, pages 3, 15 and 39; authored teaching illustration, not a measured model result.

## 3. SafeRev keeps three conclusions separate

Sai · 1:30

Say the revised entry aloud as you would explain it to a colleague. The work estimate moved earlier on the same eastbound road, and the listed impact stayed the same. Stop there. Everything we built afterward serves this very small editing decision. A reviewer needs the old entry, the newer statement, and a way of seeing which field somebody tried to replace. If we throw away the first notice when the second arrives, even a perfectly worded summary cannot show us what changed. That is where our first demo began.

Think of the update as a pencil mark on one part of a form. A person reviewing our work should be able to put a finger on the old value and another finger on the revision. An empty status field deserves just as much care as a filled field because filling it with an inference creates a new assertion. That is why we describe the intended change at the level of individual fields and keep the surrounding record available.

Evidence: Supplied brief, pages 2, 22–27; docs/project/STATE.md, December 7 checkpoint.

## 4. We learned to keep the first notice

Sai · 1:40

Tell the progression from the perspective of the person who returns a day later. At first we could show them the source message. Once we retained and related versions, we could point to an actual changed field. The final engineering task was to carry that evidence between processes and keep it available when a job ended. To exercise the connections we needed more than two carefully chosen files. We built a controlled run that made the collector encounter familiar work again.

One way to experience the progression is to imagine a reviewer arriving after each demonstration. After the first, we could hand over a notice. After the second, we could explain how one notice related to another and show a guarded revision example. For the final demonstration, the reviewer can follow a work item through its stages and inspect what was retained afterward. Each step answers a question left by the previous one. The integration exercise gave us a practical way to test these handoffs.

Evidence: SafeRev Post-Demo-2 Presentation Brief, December 8, 2026, page 8.

## 5. The second collection cycle exposed a bug

Sai · 1:40

A temporary assignment prevents two workers from both treating an item as their own. Imagine collecting the updated road notice and putting it on a desk with a time stamped claim ticket. If the issuing clock and the checking clock disagree, the ticket can appear expired the instant someone picks it up. That is what our integration rehearsal exposed. We corrected the time used for the assignment and exercised the full path. This mattered because a failure to reach the model could otherwise look, from the website, just like an absence of changes.

The fix has a narrow interpretation. It tells us the rehearsal and queue agreed about when an assignment was valid. It does not decide what the source meant. This distinction helped us debug the right layer. Before interpreting an apparent missing update, we can check whether the worker actually had a valid assignment and whether processing recorded an outcome. That is a more informative starting point than repeatedly rerunning the same work and losing the first failure.

Evidence: Project state, December 4 controlled pipeline exercise. SafeRev Post-Demo-2 Presentation Brief, December 8, 2026, page 9.

## 6. Two cycles gave us a history we could inspect

Sai · 1:45

Walk the group through the reason for two cycles. During a later collection the team can see a familiar source item again. Sometimes its fields have changed, sometimes the exact intake repeats. The system has to keep the evidence that belongs to each observation and handle repeat intake consistently. An early check counted only current entries. Reading the saved catalog showed why that check was wrong: earlier versions belonged in the history. The exercise used controlled requests and authored model stages. The part we actually demonstrated here was the movement of evidence through the connected software.

Trace one imagined item through the three stages on screen. The collector delivers a version. The processing path keeps a proposal and a verification record. The saved history lets a later reviewer recover the result. Then repeat the trace for a later cycle observing that same item. Even though the identity is familiar, the new version may carry a change. Seeing both cycles on the same path helped us check that history survived across the handoff.

Evidence: Project state, December 4 controlled pipeline exercise. docs/PROJECT_REQUIREMENTS.md, intended final workflow; docs/project/ARCHITECTURE.md, December 4 composition; supplied brief, pages 2, 11–12, 18.

## 7. A disappearing notice taught us to keep looking

Sai · 1:40

Return briefly to the road. A missing notice tomorrow would leave us with exactly the same unanswered completion question. Feed behavior adds another twist: the time we collect a message and the time the source issued it are different. The newest arrival on our machine can carry older information. We added rules for interpreting these situations and kept the source history visible. A reviewer who sees only the latest row loses the context that explains why a seemingly newer arrival was set aside. Let us look at the view designed for that reviewer.

There is a simple reason to keep two timestamps. A notice issued at noon may reach a collector after another notice issued at one. The order in which we learned something and the order in which the source said it are different facts. Preserving both helps explain a skipped replacement. The same care applies to formatting changes. If two representations cannot safely be compared, the honest output is a label explaining the comparison limit.

Evidence: SafeRev Post-Demo-2 Presentation Brief, December 8, 2026, page 10.

## 8. One item can have several saved versions

Sai · 2:05

Walk the screenshot slowly. Start with the snapshot label so the audience knows which saved view they are looking at. Point to the filter, then the identity and history controls. An identity is the item that persists across observations. A version is one saved observation of that item. On our Iowa example we would count the same road item once and keep both notices. This distinction answered an actual presentation reviewer who could not tell what our totals measured. End by tracing the path from the source label to the saved history. Hand off to Aravind: we can now identify the field that changed, and the next decision is whether a proposed edit may be recorded.

Allow a few seconds for people to locate each control as you point. Start at the page heading, move to the source filter, then trace where the history begins. Explain that opening a different page of results changes the visible list. The acquisition limit was set when the collector ran. A visitor can inspect the saved material without launching collection. This is part of the reason the website can be used in a classroom even when the cluster is unavailable.

Evidence: SafeRev Post-Demo-2 Presentation Brief, December 8, 2026, page 15.

## 9. A model suggestion passes through two decisions

Aravind · 1:40

Take the handoff with the Iowa estimate still in mind. Even a sensible proposal needs to refer to the right old value. Suppose a worker read the first notice and another job recorded a newer estimate before the first worker returned. The original worker would now be acting on an outdated record. Checking the old state at the moment of writing helps prevent that. To see why agreement between two model stages is only part of the decision, turn to two historical cases where we retained real model responses to authored inputs.

The separate verifier gets another opportunity to inspect the candidate against the source. The saved response records what that stage judged. The host has a different job because it is responsible for changing the catalog. It can check the run permissions and the expected old value in a way a model opinion alone cannot establish. When these three decisions are visible, a reviewer can explain the outcome even when the proposed change sounds completely plausible.

Evidence: Supplied brief, pages 4, 16, 23, 26.
https://research.it.iastate.edu/nova
https://research.it.iastate.edu/guides/slurm

## 10. Both reviewers agreed. Both catalogs stayed unchanged.

Aravind · 2:05

Read the two cases as different stories. In the first, changing a field to the value it already has would create a spurious edit. In the second, the authored instruction genuinely changed. The model identified a replacement, but the run was authorized only to assess it. A reader looking at the two final catalogs would see the same outcome in both: the old value remained. The saved response and host decision explain why. These historical cases predate Demo Two. What the final interface adds is a way for a visitor to find those responses and understand the difference directly.

Give the audience time to read the recorded value at the bottom of each panel. In the first case the redundant change is visible in the words themselves. In the second, the difference between the input and the stored catalog reflects permission. If we looked only at whether the catalog changed, we would collapse these two different reasons into a single statistic. The stage records are what make the outcome interpretable. Two cases are enough to illustrate the distinction.

Evidence: Supplied brief, page 21 and Figures 6–7.
https://github.com/Aravind3512/Creative-component/blob/87e807cc69fac1b6dd42d92981a61fc2a1842ed9/outputs/week_one_operational_o1/summary.json

## 11. A visitor can read the model’s original response

Aravind · 1:50

Use this saved view as a short tour. Locate the case before reading the answer. Trace one proposal, then its verifier response, then the resulting decision. Read the words that establish what the model actually proposed. In the unchanged case a supported replacement still left the catalog untouched. A reviewer can reconstruct this without accepting our verbal interpretation on trust. Keep this screen distinct from the publicly hosted capture. The preview shows the improved inspection experience the team tested. The public release gives a visitor a read-only entry point and a statement of the research question.

Move from the case name to the saved response and pause. A viewer can see the model output as retained, including an answer that did not become an edit. Then point to the verification and host decision. In a spoken demo this order matters. Starting with the final value hides the reasoning path. Starting with the source and walking forward makes each judgment something the audience can examine. These are saved historical responses being displayed in a tested preview.

Evidence: Supplied brief, page 19 and Figure 4.
https://github.com/Aravind3512/Creative-component/pull/4

## 12. We published the question and a read-only project view

Aravind · 1:20

Read our published question once: Can language models understand what an update actually changes? The site gives a reviewer a stable place to understand the purpose and read the release information. The captured hosted release and the tested interface on the preceding slide represent different versions. The engineering decision connecting them is to publish saved information. A visitor can open the website while the computing cluster is busy or a model job has already ended. That separation became especially important when we moved toward the university server.

The public surface and private research trail serve different readers. The private side retains the detailed work needed to investigate a failure. The public side presents reviewed information with an identifiable snapshot. A visitor can return to the same release without consuming a model call. That is useful both for reproducibility and for a small academic team working inside finite computing windows.

Evidence: Supplied brief, Figures 1–3, pages 32–34, and pages 4, 20. Public question and labels transcribed from supplied hosted captures.

## 13. The server job started, but the client heard nothing

Aravind · 1:55

Explain a port as the numbered door at which one process expects another to answer. Both processes can start, yet a client knocking at the wrong door hears nothing. We tracked the mismatch into the container settings. The corrected staging script explicitly passed the intended host and model directory into the container. A retry submission is the last documented step for that correction. Finite cluster time is why we kept the job small and the source evidence durable. A future run can begin from the exact retained input even after the earlier allocation has ended.

An allocation is a scheduled period in which a job gets resources. Waiting for that period, starting the service and running the actual model are distinct parts of the process. In this case the failure happened during staging. That tells us where to spend effort. Confirm that the service can be reached at the expected address and that the intended model files can be identified. Only then does the qualification workload become the meaningful next test.

Evidence: SafeRev Post-Demo-2 Presentation Brief, December 8, 2026, page 17.

## 14. A reviewer changed how we explain the evidence

Aravind · 1:35

Give the comment its context. A reviewer could see the numbers on screen but could not tell what those numbers described. We responded by changing the order of the explanation. First identify the road; then show its two observations. The audience can now interpret a history count by picturing the original example. Alongside progress reports and agenda requests, this is a documented example of feedback changing a deliverable. For another kind of reviewer, the academic repository provides the corresponding record of what source code was delivered.

The change is observable in the way we tell this story. At the opening we gave the road name, the two notices and the actual fields. A person hearing the word version later has a concrete example to attach to it. This also helps when the frontend shows an older saved snapshot. A reviewer can ask which observation and which item a number belongs to, then locate the underlying record.

Evidence: Retained feedback on the earlier Demo 3 deck, slide 10. Supplied brief, pages 24, 27 and 29.
https://github.com/Aravind3512/Creative-component/pull/4

## 15. The academic handoff has a review trail

Aravind · 1:20

Describe what a reviewer can verify in GitLab. The academic repository retained its own files and history while receiving a source-only synchronization. Merge request one is the completed review milestone. Later finalization edits were prepared as a separate candidate. This gives the team a defensible account of exactly which work made it into the course repository. Return to the original road notice. We now have a way to retain both versions, explain the suggested change, inspect an actual model decision and follow reviewed engineering work back to its source.

The two repositories have different delivery needs. The academic repository can show reviewable source changes while preserving course files. The private development repository holds the full research history and supporting evidence. Preparing the source export gave the team a concrete boundary for the academic handoff. For the audience, the visible milestone is a reviewed merge that can be located later.

Evidence: docs/project/STATE.md, December 4 and December 7 GitLab checkpoints.

## 16. Back on IA-92, the estimate is the whole story

Aravind · 1:25

Close the loop with the audience that has followed this record from the opening. A small change in a source record can lead to a much larger claim when a summary smooths over the distinction between an estimate and an event. We can point to each declared date and the impact field in the source comparison. In our controlled exercise we followed versions through the integrated software. In the historical model cases we showed why the final catalog looked the way it did. The next milestone brings those lines of work together on an admitted real pair.

The most important sentence we can say about the road is deliberately modest and precise. Its declared dates changed. Everything that follows depends on that distinction. The source history makes the statement checkable, the model stages make a suggestion inspectable, and the host makes the writing decision traceable. These are the pieces we have built and exercised at different evidence levels. Our final slide gives the order in which we would connect them for the real pair.

Evidence: SafeRev Post-Demo-2 Presentation Brief, December 8, 2026, page 24.

## 17. Future work, in the order we would do it

Aravind · 1:40

Distinguish proposed planning estimates from a confirmed allocation. The two-hour window is the existing finite plan and includes at most two thirty-minute GPU jobs. A passing qualification is the prerequisite for using the real pair. Allow a working day or two to inspect the saved stages and verify the public presentation of the result. The GitLab finalization candidate has its own review step. The broader benchmark needs a coverage and reference review before its duration can be estimated responsibly. End here with the immediate deliverable: a traceable decision on the same Iowa update the audience now understands.

Use the time estimates as a sequence the team can plan around. If the staging receipt is incomplete, the qualification window waits. If qualification fails, the team retains that outcome and investigates it before admitting a real pair. If it succeeds, the next concrete deliverable is the pair of stage responses and a host decision attached to the original input. Those are the artifacts a reviewer can inspect before the team attempts the broader research evaluation.

Evidence: docs/project/STATE.md, December 7–8; presentation run of show.