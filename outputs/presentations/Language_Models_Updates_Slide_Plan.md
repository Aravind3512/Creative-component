# Can Language Models Understand What an Update Actually Changes?

## The honest account of the original delivery

The original biweekly delivery added four research tools around an existing single-alert application and deterministic executor. It did not complete an autonomous model revision system.

1. **Reference inspection:** resolve source-scoped identifiers and CAP tuples, identify missing or conflicting references, and accept bounded normalized uploads. The earlier application could analyze one alert but did not expose this reference-review workflow.
2. **Annotation drafts:** capture relationship, decision, affected scope, evidence, and notes with copied source records and content fingerprints. Editing inputs invalidates outdated exports. These were review drafts, not a finished benchmark.
3. **Offline replay:** exercise six controlled situations on copied state, try example or custom proposals, and show rejection and before/after behavior. The executor already existed; the replay and evaluation workflow were new.
4. **Baseline scoring:** make decision correctness, final-state correctness, unaffected-claim preservation, and mutation denominators explicit. Preserve-all performed poorly on required changes, but those results were not model accuracy.

The source audit and fixes to reference identity, deduplication, mutable inputs, and stale UI results were additional concrete work. This is useful infrastructure progress, but the concern about limited research results is fair: the original milestone did not deliver verified real chains, reviewed gold labels, or an independent accuracy study.

## What later work adds to the story

The new presentation covers all completed work, as requested: header-only cancellation support, source-completeness diagnostics and recovery attempts, paired Astra silver annotations, a frozen rubric separating lifecycle from claims and history, exact-field evidence audits, an exploratory group-level split, reproducible decision replay, and a fixture-only explicit-value adapter. These later additions are not retroactively attributed to the original report.

## Design and speaking rules

Light backgrounds, dark navy text, teal evidence accents, amber limits. No week labels or Zone A/Zone B example. Use one main point per slide. Explanations belong in notes. Eighteen main slides total 20:00, with three optional reference slides. There are no generic test-count achievement slides in the main talk. Tables and charts remain editable; generated conceptual illustrations are embedded images.

## 1. Can Language Models Understand What an Update Actually Changes?

**Time:** 0:00–0:35.

**Content and purpose:** This project studies what a later public-safety message changes about earlier information. Today I will focus on the work that now exists: the source inspection tools, findings from our saved alerts, the agent annotation pilot, and the controls around proposed edits. The main story is how actual data changed our design. We now have a clearer view of both the implemented research workflow and the parts still needed before real-data revision can run end to end.

**Visual design:** Light conceptual river, bridge, town and linked public-safety alert documents on the right. Clear white space behind the title.

**Evidence:** docs/PROJECT_WORKLOG.md; /Users/aravindadari/Downloads/LLMUPEQT3.pdf, slide 1

## 2. What we actually added

**Time:** 0:35–2:05.

**Content and purpose:** The starting application already fetched four kinds of alerts, preserved source records, and analyzed one selected alert with a local model. The first set of additions made relationships and revisions inspectable. We implemented an explicit-reference inspector, evidence-bound annotation drafts, replay on copied state, and a preserve-all baseline scorecard. These were research tools around an existing executor. Later work extended the parser to header-only cancellations, audited missing history, created paired model annotation runs, froze a clearer rubric, and added an exploratory comparison and an explicit-value adapter. The substantive progress is the ability to examine and reproduce these stages separately. We have not completed a model that automatically revises real alert state correctly. That distinction matters: there is real engineering and data work to discuss, but we should describe it as an increasingly usable research prototype rather than claim the original research question is solved. The rest of the talk shows the evidence behind those capabilities.

**Visual design:** Editable before-and-now capability matrix with five rows. Pale teal current-capability column, white background.

**Evidence:** outputs/W6_implementation_notes.md; docs/PROJECT_WORKLOG.md; outputs/explicit_value_adapter_notes.md

## 3. The application and research workflow

**Time:** 2:05–3:10.

**Content and purpose:** The project has several roles, and separating them helps explain what actually runs. The Streamlit application fetches bounded snapshots through NWS, FEMA IPAWS, GTFS-Realtime, and WZDx adapters. It saves the original material and can send one selected alert to local qwen3:4b for structured analysis. The annotation pilot is a separate offline workflow using paired Astra medium runs on saved CAP message pairs. Python validators audit the results. The revision executor is also deterministic Python, and the new adapter still runs only on controlled fixtures. Specialist development agents helped build and review components, but they are not a deployed swarm inside the application. Our intended next architecture stays small: supply a source-bound input, request one bounded proposal, and validate it before any execution. Keeping those responsibilities distinct avoids treating a model response as an automatic state change.

**Visual design:** Four numbered responsibility bands with compact diagrams-as-text: source collection, local analysis, offline annotation, deterministic execution. Distinguish live UI and offline research.

**Evidence:** README.md; docs/PROJECT_WORKLOG.md; outputs/agent_annotations/README.md

## 4. Relationships come from explicit references

**Time:** 3:10–4:20.

**Content and purpose:** A later CAP message can explicitly identify an earlier message using its sender, identifier, and timestamp. We implemented a resolver that looks up that declaration inside the same source family. It reports a candidate link when the record is available and unambiguous. Missing, conflicting, self-referential, or non-chronological references produce diagnostics. This replaces the temptation to link messages simply because their wording or locations look similar. During implementation we found that leaving the source out of the lookup could match across feed families. We corrected the index and added a regression case. Another fix made identical content stored at different paths count as the same snapshot. Reference resolution is useful evidence about structure, but it cannot authenticate the message or tell us that the full history is present. The following example shows what we can inspect once a real pair is resolved.

**Visual design:** Light reference diagram with two independent examples. Right-hand explanatory text names source, sender, identifier and timestamp.

**Evidence:** src/saferev/chains.py; outputs/W6_implementation_notes.md

## 5. A real warning changes its stated end time

**Time:** 4:20–5:50.

**Content and purpose:** This pair comes from the saved NWS CAP files for the Iowa River at Wapello. The earlier headline states an end time of September 25 at 1:00 PM Central Daylight Time. The later headline states September 26 at 9:00 AM. We verified both excerpts against the raw XML headline fields. The later record declares the earlier record as its direct predecessor. This gives us a specific question to study: does the headline-stated end time for this named warning change? It is deliberately narrower than asking whether every statement in the alert changed. It also differs from the CAP message expiry field. Both saved annotation runs propose APPLY for this target, but those are model-produced silver decisions. We have not executed this edit on a real claim state. The available parent also refers to older missing history, so we can inspect this pair without calling the entire chain complete. This is the kind of bounded real-data example that now guides the project.

**Visual design:** Two large aligned date/time excerpts with the unchanged target above them. Small source-field label and a visible context caveat. No synthetic reopening example.

**Evidence:** outputs/agent_annotations/v2_update_targets.json; outputs/agent_annotations/v2_updates_a.json; outputs/agent_annotations/v2_updates_b.json; raw XML fields cited in those files; outputs/CAP_source_completeness_notes.md

## 6. Ten excluded cancellation records now parse

**Time:** 5:50–7:00.

**Content and purpose:** The original CAP parser expected an info block containing alert-body information. Ten saved messages lacked that block, so the earlier audit excluded them. We inspected the records and added support specifically for header-only Cancel messages. We retain their identifiers and explicit references, mark the absent body, and prevent the text-analysis path from trying to summarize nonexistent content. The saved corpus now parses all 113 XML files. Seven of the ten cancellations have a locally resolved reference and three remain unmatched. Adding those seven candidate edges brought the link count from eight to fifteen. This was a concrete parser and workflow improvement, not merely a new chart. It also exposed a critical semantic boundary: cancelling an alert does not itself tell us that a road reopened or that an incident ended. That distinction later shaped the annotation rubric.

**Visual design:** Native stacked bar chart separates 103 previously parsed records from ten newly supported header-only Cancels. Adjacent 7 linked / 3 unmatched figures.

**Evidence:** outputs/CAP_cancellation_notes.md; outputs/CAP_cancellation_audit.json; docs/PROJECT_WORKLOG.md

## 7. A resolved pair can still have missing history

**Time:** 7:00–8:25.

**Content and purpose:** We then audited declared ancestry rather than only checking the immediate link. Two Update children refer to another direct predecessor whose body is missing from our corpus. For those cases, the directly referenced state is incomplete. Five other pairs have their immediate parent available, but that parent refers to an older missing record. These are different problems, so the manifest records them separately. In total seven candidate pairs have incomplete declared ancestry. The fifteen accepted edges use thirty different endpoints. We have pairs, not a recovered three-message sequence. That finding changed the plan: we could not responsibly claim five complete real chains just because we had several links. We now have a reproducible list of gaps and a context warning for each pair. Even the other eight pairs only have their declared ancestry present within our saved snapshot, which is a narrower statement than complete real-world incident history.

**Visual design:** Large two-row missing-context diagram, with three compact counts in a right column. Missing nodes use amber, available records use teal.

**Evidence:** outputs/CAP_source_completeness_groups.json; outputs/CAP_source_completeness_notes.md

## 8. We tried to recover the missing predecessors

**Time:** 8:25–9:25.

**Content and purpose:** We did not stop at flagging gaps. We checked sixteen saved NWS JSON envelopes for the seven missing predecessor tuples. The tuples appeared in references, but no primary feature contained the exact missing record. We also tried the direct NWS alert endpoint for seven identifiers, which returned 404 responses, and seven exact-prefix FEMA archive queries, which returned empty results. A known local identifier returned a record under the same FEMA filter, so we had a control for the query mechanism. These attempts retrieved no missing alert records. That is a useful negative result because it prevents us from treating mentions of a record as possession of its content. It does not prove the alerts never existed or cannot be found elsewhere. The available evidence supports an explicitly incomplete pilot while stronger collection remains future work.

**Visual design:** Three-row evidence table: saved envelopes, NWS endpoint, FEMA archive. Result column shows exactly what each attempt returned. Bottom takeaway distinguishes lookup failure from nonexistence.

**Evidence:** outputs/CAP_saved_envelope_recovery_notes.md; outputs/CAP_official_archive_probe_notes.md

## 9. Paired agents exposed a labeling ambiguity

**Time:** 9:25–10:45.

**Content and purpose:** We used the higher-capability Astra model at medium effort for two independent annotation runs over the same fifteen raw pairs. Independent here means separate runs, not different model families or a human ground truth. We saved both original outputs and audited coverage, identifiers, references, and exact source quotations. The runs agreed on all eight Update decision categories, but disagreed on all seven cancellations. One interpretation of PRESERVE meant retaining a historical statement. Another interpretation of DEFER meant that the current incident condition was unknown. This was not a reason to force a majority answer. It showed that the decision target in our first rubric was ambiguous. We retained the disagreement and an additional adjudication artifact, then revised the rules for subsequent passes. The labels are silver data useful for development. Agreement between these runs is consistency evidence, not an independent estimate of model accuracy.

**Visual design:** Two-lane annotation workflow illustration. Below it, one concise comparison of agreement versus disagreement, with a visible silver-data label.

**Evidence:** outputs/agent_annotations/README.md; outputs/agent_annotations/audit.json; outputs/agent_annotations/adjudication.json

## 10. What APPLY, PRESERVE, and DEFER mean

**Time:** 10:45–12:10.

**Content and purpose:** A claim is a stored statement about something, such as a warning end time or whether a particular bridge is closed. APPLY means the evidence supports a proposed change. In the current fixture adapter, that means replacing an existing value. PRESERVE means keep the selected claim unchanged because there is an explicit basis to do so. It does not change or add a statement, and silence alone is not proof that the old claim remains true. DEFER means we cannot responsibly decide with the available evidence. The system makes no edit, but it records why the decision is unresolved. A new statement is a different operation: ADD. For example, an update could introduce a bridge closure that is not already represented. The core executor already supports adding a supplied claim with a unique identifier and an exact source quote. However, automatically deciding whether a live statement is new, duplicate, or a correction is unfinished, and the newer fixture adapter does not accept ADD. We should extend that pathway only after defining entity, location, time, and duplicate checks. Alert cancellation and retention of the original record remain separate from all of these claim decisions.

**Visual design:** Editable action/meaning/example table, followed by a clearly labeled ADD support boundary. Detailed lifecycle separation stays in speaker notes.

**Evidence:** outputs/agent_annotations/RUBRIC_v2.md; outputs/agent_annotations/v2_updates_audit.json; outputs/agent_annotations/v2_cancels_audit.json; src/saferev/state.py; src/saferev/schemas.py; src/saferev/proposal_adapter.py

## 11. A headline alone can miss an important update

**Time:** 12:10–13:15.

**Content and purpose:** The suffix correction is useful as evidence of a broader failure mode: comparing headlines alone can miss a change in the underlying alert. In this saved search-alert pair, the headline stayed the same while agency message fields changed a name suffix from III to IV. We are not claiming that this correction proves a different identity or that the model understood it. We can point to the exact fields and preserve their source records. A useful comparison must then ask which statement changed, which entity it concerns, and where and when that statement applies. Those questions determine whether the system should revise an existing claim or propose a new one. As an illustrative future use case, an update might retain the flood-warning headline but introduce a bridge closure in its description. If that closure is genuinely new, it could need ADD; if it changes an existing closure, it could need REPLACE. This bridge example is not an observed case in our pilot. It motivates the missing scope and duplicate checks. Our completed source packet now retains indexed fields and scope questions, but it does not perform this semantic classification or execute real claim changes.

**Visual design:** Evidence table connecting the actual unchanged headline and changed agency field to their consequence. Scope questions and one explicitly illustrative new-claim use case beneath.

**Evidence:** outputs/agent_annotations/v2_updates_a.json, candidate 11; src/saferev/agent_annotation_v2_update_audit.py; docs/PROJECT_WORKLOG.md; outputs/development_packet_notes.md; src/saferev/state.py

## 12. Related examples stay together in evaluation

**Time:** 13:15–14:20.

**Content and purpose:** We created a fixed development and evaluation manifest using conservative review groups. Related flood-warning pairs stay together, as do related road-closure pairs, rather than being randomly scattered across the split. There are three groups and nine pairs in development and three groups and six pairs in the subset named test. However, all fifteen examples had already been inspected and annotated before the split. It is therefore exploratory, not a blind test. The composition is also uneven: development contains seven Updates and two Cancels, while evaluation contains only one Update and five Cancels. All seven incomplete pairs are in development. Reporting those denominators is essential because six evaluation pairs do not mean six evaluated claim changes. The split is useful infrastructure for consistent development, but future independently reserved events are still needed for stronger evaluation.

**Visual design:** Native stacked horizontal chart: development 7 Updates + 2 Cancels, exploratory evaluation 1 Update + 5 Cancels. Show 3 review groups on each side and the prior-exposure limitation.

**Evidence:** outputs/CAP_event_split_notes.md; outputs/CAP_event_level_dev_test_split.json

## 13. The comparison separates decision and state behavior

**Time:** 14:20–15:35.

**Content and purpose:** We now have two comparison paths with different meanings. The original controlled replay runs six developer-authored cases through the existing executor. Its preserve-all baseline matches one expected decision and two expected final states, while preserving nine of nine unaffected claims. It makes no edits, so unsupported-mutation rate is undefined. The newer saved-data decision replay compares preserve-all behavior with both saved annotation runs. Development contains five APPLY and two DEFER Update labels plus two lifecycle-only Cancels. Exploratory evaluation contains one APPLY Update and five lifecycle-only Cancels. Cancel claim-scoring denominators remain zero. That report does not generate fresh model predictions or execute real-data edits. Separating the two reports avoids turning a label comparison into a claim about correct final state. The completed work is a reproducible comparison workflow with explicit denominators and limits.

**Visual design:** Two distinct editable evidence tables: six controlled-case baseline results, and saved real-pair category replay denominators. Clear dataset labels prevent conflation.

**Evidence:** outputs/W6_controlled_baseline.json; outputs/CAP_decision_replay_notes.md; outputs/CAP_decision_replay.json

## 14. The adapter rejects proposals for stale state

**Time:** 15:35–16:55.

**Content and purpose:** The most recent code addition is an explicit-value proposal adapter for controlled fixtures. Previously, an operation could identify its target without carrying a full expected-old-state precondition. The adapter now requires the expected claim snapshot and an explicit replacement value. Immediately before execution it compares that snapshot with the current state. If the state has changed, the proposal fails instead of applying a stale edit. It also checks source identity and exact evidence on both sides, blocks APPLY when a direct predecessor is missing, and keeps lifecycle actions separate from claim edits. A named DEFER carries its reason. NOT_ASSESSED carries no claim edit. The execution still works on copied state and leaves inputs unchanged. These are meaningful safeguards against mechanical errors, but this adapter intentionally remains fixture-only. Real claim targets include geography and validity-time dimensions that still need a validated mapping. A quotation guard also cannot determine whether the edit's meaning is correct.

**Visual design:** Editable compact precondition table using a clearly illustrative deadline example. Show expected stored value versus actual value, rejection outcome, and the separate lifecycle output.

**Evidence:** outputs/explicit_value_adapter_notes.md; src/saferev/proposal_adapter.py; tests/test_proposal_adapter.py

## 15. The bugs led to concrete design changes

**Time:** 16:55–17:55.

**Content and purpose:** The implementation challenges helped us decide which boundaries needed explicit checks. Source-scoped indexing prevents one feed's reference from resolving against another feed's record. Content fingerprints prevent identical snapshots at different file paths from becoming artificial conflicts. Copying records into drafts protects provenance from later caller edits. Binding exports and replay results to their inputs prevents an earlier answer from remaining visible after the user changes the form or proposal. The newest adapter adds a full expected-state guard before applying a replacement. We have regression cases for these behaviors, but their value in this talk is the failure they prevent, rather than the number of tests. Those checks concern identity and execution correctness. They do not remove the separate research problem of judging the meaning of a proposed revision.

**Visual design:** Four concise problem-to-fix rows, each with a visible outcome. Source identity, duplicate content, stale exports, and stale claim state. Avoid test-command logos.

**Evidence:** outputs/W6_implementation_notes.md; outputs/explicit_value_adapter_notes.md

## 16. What is usable now and what remains unfinished

**Time:** 17:55–18:50.

**Content and purpose:** The usable outcome is a local alert workspace plus an offline research pipeline. We can inspect source-declared pairs, expose missing context, preserve annotation evidence, reproduce model-produced label comparisons, and exercise guarded edits on controlled cases. Several core research pieces remain incomplete: we have no recovered long-chain benchmark, no independent semantic accuracy measurement, and no validated execution of proposals on real CAP claim state. The model annotations remain silver. The split remains exploratory. This is a more precise account of progress than replaying the same synthetic reopening story, and it gives us a clear engineering boundary for the next step. We should advance the real-data input and proposal interface before adding more runtime agents or presenting the prototype as autonomous.

**Visual design:** Two-column status matrix with explicit implemented and unfinished behaviors. Five rows, no percentages or exaggerated progress gauge.

**Evidence:** docs/PROJECT_WORKLOG.md; outputs/explicit_value_adapter_notes.md

## 17. Next: proposals from the completed source packet

**Time:** 18:50–19:40.

**Content and purpose:** The source-only input packet for five NWS headline end-time targets is now complete. The next task is a separate proposal contract and dry-run workflow. The packet retains the target's domain, entity, predicate, geography, and validity-time scope, the exact parent and child source fields, and missing-history diagnostics. It excludes the saved silver decision and semantic-change prose so a proposer does not simply read the answer. We can next request separately produced proposals, define the real-data claim mapping, and compare bounded results without enabling unsafe automatic execution. We should also collect fresh events reserved before annotation for future evaluation. This sequence keeps the next sprint concrete: prepare trustworthy inputs first, then connect and evaluate the proposal stage.

**Visual design:** Four numbered implementation steps with clear input/output. Source packet, independent proposal, scope mapping, controlled comparison. Only the first step marked immediate.

**Evidence:** docs/PROJECT_WORKLOG.md, Immediate next step; outputs/development_packet_notes.md

## 18. A clearer path to evidence-based revision

**Time:** 19:40–20:00.

**Content and purpose:** We have built the tools to inspect relationships, preserve evidence, and constrain revision mechanics. Real data also showed where our assumptions were too strong. The next goal is a source-bound proposal workflow whose behavior we can evaluate honestly. Thank you.

**Visual design:** Light conceptual river, bridge, town and linked public-safety alert documents on the right. Clear white space behind the title.

**Evidence:** docs/PROJECT_WORKLOG.md

## 19. Backup: what the verification actually checks

**Time:** Optional backup.

**Content and purpose:** Use this slide only if someone asks how we checked the implementation. Pytest cases cover source-bound matching, conflicting snapshots, exact evidence fields, copied inputs, export invalidation, replay rejection, missing context, and expected-state guards. Streamlit AppTest exercises interface paths, and the earlier browser walkthrough checked downloaded annotations, invalidated exports, valid replay, and invalid-quote rejection. Ruff checks static code issues. Mypy checks type contracts. Compilation checks syntax. The latest recorded code milestone passed 157 tests. None of those figures is a model-accuracy score, and we did not rerun application tests simply to make this presentation. Live fetching and new model inference are separate checks. The speaker guide points to the exact test files and historical execution notes. Pytest runs automated Python test cases. Streamlit AppTest simulates interactions with the application interface. Ruff checks code for common issues and style problems. Mypy checks whether values match declared types. Compilation checks whether Python can parse the source code. These checks do not establish model understanding or accuracy.

**Visual design:** Optional technical appendix with a behavior-to-check mapping. One modest historical suite count in a footer, no quality or model-accuracy claim.

**Evidence:** tests/test_chains.py; tests/test_annotations.py; tests/test_benchmark.py; tests/test_research_ui.py; tests/test_proposal_adapter.py; outputs/W6_implementation_notes.md; docs/PROJECT_WORKLOG.md

## 20. Reference: abbreviations used in this talk

**Time:** Optional backup.

**Content and purpose:** Use as an optional reference when a term needs explanation. LLM: Large language model. CAP: Common Alerting Protocol: a standard alert format. NWS: National Weather Service. FEMA: Federal Emergency Management Agency. IPAWS: Integrated Public Alert and Warning System. GTFS-Realtime: General Transit Feed Specification Realtime. WZDx: Work Zone Data Exchange

**Visual design:** Editable two-column glossary with short plain-language definitions.

**Evidence:** Project source adapters and terminology; docs/PROJECT_WORKLOG.md; LLMUPEQT3.pdf

## 21. Reference: research terms in plain language

**Time:** Optional backup.

**Content and purpose:** Use as an optional reference when a term needs explanation. Claim / state: One stored statement / the collection of stored statements. Silver labels: Model-produced annotations that can contain errors. Gold labels: Verified reference annotations; this pilot has none. Baseline: A simple method used as a comparison point. Fixture / replay: An authored test case / rerunning saved inputs. Provenance: The source and history supporting a record. Adapter / rubric: A format-connecting component / labeling rules

**Visual design:** Editable two-column glossary with short plain-language definitions.

**Evidence:** Project source adapters and terminology; docs/PROJECT_WORKLOG.md; LLMUPEQT3.pdf

