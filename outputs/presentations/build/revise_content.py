"""Apply the user's eleven presentation annotations to the reviewed content base."""
import json
import re
from pathlib import Path

BASE=Path(__file__).resolve().parents[1]
source=BASE/'SC_CC_1_demo2_outline.md'
original=source.read_text()
old=json.loads((BASE/'build/content.json').read_text())
durations=[30,45,45,75,60,60,75,75,75,75,75,60,50,50,75,60,75,45,160,75,45,45,60,10]
optional={8,10,15,17}
# Title, audience-facing bullets, explanation, visual direction.
data=[
('SafeRev: Evidence-Guided Information Updates',
 ['Demo 2: source history, guarded revision and outcome evaluation','SC_CC_1 · Sai Ujwal · Aravind Adari','October 27, 2026'],
 ['Introduce the team and the project focus. The formal research question remains: Can Language Models Understand What an Update Actually Changes?', 'The talk emphasizes the software and research infrastructure added since Demo 1, what we can demonstrate, and the next integration milestones.'],
 'White cover with a clear title and one meaningful subtitle; no dark background.'),
('Four decisions for an incoming update',
 ['ADD a new, explicitly supported fact.','REVISE an existing fact; PRESERVE unrelated facts.','DEFER a decision when essential context is missing.'],
 ['Use one illustrative road-work message: work now ends at 20:00 and a new detour is open. The existing catalog identifies Bridge A, eastbound.', 'Add the explicitly stated detour fact; revise the old 18:00 end time to 20:00; retain the location; leave actual reopening unresolved because the message does not establish it.', 'ADD concerns a new claim, not merely receiving a new message. This illustration explains decisions; it is not a newly executed real WZDx example. The specific real-domain mapper still has its documented four-field boundary.'],
 'One illustrative message above four decision rows, with concrete outputs. Explain the update concept here once.'),
('Demo 1: a guarded revision transaction',
 ['A typed proposal identified the action, target and evidence.','Application checks ran before any state change.','Successful edits saved the before-and-after record in SQLite.'],
 ['Replace the toy Zone A-D grid with a detailed software transaction: input and existing claims, a proposed operation with its evidence, validation on a copy, and a persisted before-and-after receipt.', 'The original controlled scenario supported this transaction. Live NWS retrieval was demonstrated through a separate path. Do not claim a real alert was already driving the controlled revision executor.', 'Demo 2 adds source history, broader ingestion, a richer claim contract, durable jobs and evaluation tools to this baseline.'],
 'Four-stage transaction with the concrete information produced at each stage; no repeated road or zone before/after example.'),
('Features developed since Demo 1',
 ['Four-source workspace with source-specific parsing.','Message-history graphs and scoped comparison tools.','Persistent review pipeline, recovery and outcome scorecards.'],
 ['Name the new capabilities directly: four source formats, traceable evidence and relationship inspection, claims with location/time/citations, persistent proposal/review history, and methods with scoped scoring.', 'Each following slide covers a distinct developed capability or a concrete engineering issue, rather than restating the update rule.', 'The complete real-data model route is still an integration milestone. Demonstrated source tools and supplied test workflows do not constitute a finished real-model study.'],
 'A flat feature overview: source workspace, history inspection, scoped data model, durable pipeline, evaluation. Each has one concrete user benefit.'),
('One workspace for four source formats',
 ['NWS: weather alerts and declared message references.','FEMA IPAWS: archived emergency alerts.','GTFS-Realtime and WZDx: transit notices and road work.'],
 ['We expanded the original weather-only collection path to four source families in one workspace.', 'CAP alerts use declared identities and references. Transit records retain affected routes/stops and separate active periods. Road-work records retain event, location, direction and update times.', 'Explain those differences through the source blocks, without an extra caveat sentence below the slide. Manual bounded fetching and archive timing stay in technical notes.'],
 'Four clean source blocks, without decorative boxes or a footnote. Put archive context inside the IPAWS description.'),
('Traceable evidence behind each result',
 ['Retain the original source file and a digital fingerprint.','Link normalized records and analysis results to that source.','Keep collection receipts, failures and version history.'],
 ['The new evidence path makes a result inspectable: the original bytes are retained before processing, their hash identifies the saved content, and later records point back to it.', 'This lets the team reproduce a comparison and diagnose whether a problem came from collection, parsing or model output.', 'Receipts, normalized records, the dataset registry and the model-attempt ledger have separate responsibilities. A hash checks retained bytes, not the truth of a source claim.'],
 'A full-width evidence chain with five labeled artifacts; one practical benefit below, with no repeated global application workflow.'),
('Message history: connect related versions',
 ['Build candidate links from declared references or source rules.','Detect missing parents, conflicts, branches and cycles.','Inspect message history before preparing a comparison.'],
 ['This is the chain/graph feature. Each node is a message version; a directed connection represents a source-supported candidate relationship to another version.', 'The software checks source identity and ordering. Similar wording alone cannot create a link.', 'The illustration shows what the logic can diagnose. It is an authored structural example, not evidence that a real three-message chain was recovered or that the current UI is an interactive graph canvas.'],
 'One large editable graph with a linked pair, branch and missing predecessor. Label it simply as a message-linking example.'),
('Recovering missing alert history',
 ['An update can name an earlier message that was not collected.','We audited 113 saved alerts and their declared references.','Missing history is now visible before comparison.'],
 ['Explain the reason for the audit first: a later message may depend on an older alert that is absent from our saved collection.', 'The historical audit found 15 candidate links and seven pairs with incomplete older history. These are counts of retained records and structural relationships, not accuracy rates.', 'Valid header-only cancellations were normalized rather than discarded. Recovery probes found mentions of missing identifiers but not the exact missing message bodies. No three-message path was resolved in this saved corpus.'],
 'Problem → audit → result. Use 113 records,15 candidate links and7 context gaps with words explaining each count; remove the unhelpful NWS/IPAWS bar chart.'),
('A richer claim model for place, time and evidence',
 ['Store event identity separately from the reported fact.','Retain location, direction and active time periods.','Attach the source version and citations to each claim.'],
 ['Focus on a concrete data-model change. The earlier prototype used a simpler claim representation; the additive ScopedClaim contract records the context needed for real-source comparison.', 'Two directions of the same road or two separate operating periods must not collapse into one undifferentiated status.', 'The visual explains the stored fields and their purpose. Do not repeat the change/preserve/deferral story from Slide 2. Unknown fields remain explicit, and legacy artifacts stay unchanged.'],
 'Before/now data-model comparison with a compact field map and the practical result: different places and time windows stay distinct.'),
('Selecting a record without exposing the evaluation set',
 ['A saved feed can contain both development and reserved records.','Deliver only the permitted feature and required context.','Bind that view to its original capture and current permissions.'],
 ['Explain the engineering obstacle: permission to inspect one record did not permit opening every sibling record in the same saved feed.', 'The selected-feature view preserves the parent hash, feature identity and transformation history. Admission and pair certification add separate checks.', 'The earlier full-envelope denial remains retained. This selection protects evaluation exposure and does not grant new source or model-delivery authority.'],
 'One source envelope, one selected development feature and reserved siblings left outside the delivered view.'),
('Real-data milestone: an Iowa road-work comparison',
 ['Compared the same IA-92 eastbound feature across two versions.','Two estimated schedule fields changed; vehicle impact stayed unchanged.','Missing event status remained unresolved.'],
 ['This is a real saved Iowa DOT road-work record. Estimated start moved from October19 to October14; estimated end moved from October22 to October16.', 'Show UTC and estimated labels beside the dates. These source schedule changes do not establish that work actually began or ended on those dates.', 'Six observations contained two distinct versions, producing one bounded development pair. Vehicle impact remained all-lanes-open; event status was not supplied. This did not grant global quota credit or permission to execute a real-domain edit.'],
 'A clean two-version comparison with exact saved UTC dates. Keep source identity, estimated dates, vehicle impact and absent status visible.'),
('New inspection tools: compare, explain and export',
 ['Inspect a comparison row and its reason.','Open source citations and context diagnostics.','Export the result for review and reproduction.'],
 ['Show the actual scoped comparison interface as a newly developed inspection tool. Explain the row-level outcome, supporting context/citations and export control.', 'The captured view uses supplied authored WZDx examples. It demonstrates software behavior without a model call or catalog mutation.', 'Conclude Sai Ujwal’s section. Handoff once: Aravind will explain proposal/review stages, execution safeguards, evaluation and the engineering results.'],
 'Large genuine comparison screenshot with three short callouts: row-level reasons, context/citations, export. No repeated decision-flow diagram.'),
('Proposal and separate verification',
 ['The proposer receives source evidence and suggests operations.','A separate pass checks those operations against the evidence.','Both raw responses and disagreements are retained.'],
 ['Aravind introduces himself at the single midpoint handoff.', 'The first stage produces a candidate change; the second stage evaluates the proposal against source evidence. Separate passes do not guarantee statistically independent judgments.', 'Responses are saved before parsing. A verifier’s supporting label is evidence to inspect; it is not permission for the model to write application state.'],
 'Two distinct input/output lanes for proposal and verification, feeding retained records and a host-controlled application gate.'),
('Application safeguards beyond model approval',
 ['Check permission, evidence bindings and expected old values.','Apply permitted operations and their history atomically.','Reject an operation that cannot produce a valid change.'],
 ['Use O1 as a concrete safeguard result. In actual calls on authored tests, a model proposed replacing unchanged content and a verification pass supported it; the host rejected the non-executable operation.', 'O1 completed two authored cases/four calls operationally. That is evidence that the host boundary can reject the bad operation, not a model accuracy result.', 'Current real-domain assessment remains application-disabled. The general controlled executor and that real-domain path have distinct capabilities.'],
 'Three host checks, followed by a compact O1 evidence strip: unchanged content → proposed REPLACE → verifier support → host rejection.'),
('Persistent jobs and restart-safe history',
 ['Save stage artifacts, raw attempts and job transitions.','Reuse a completed stage after an interruption.','Prevent duplicate model calls and repeated application.'],
 ['SQLite stores job, attempt and transition history. Restart handling identifies the completed stage and reuses its saved artifact.', 'Controlled recovery tests verify that completed inference is not repeated and that a completed job returns the same receipt without applying a second edit.', 'Failed or partial responses stay visible. Terminal O1/Q2/C2 outcomes cannot be turned into permission to retry by restarting the interface.'],
 'A horizontal stage timeline interrupted once, then resumed from its stored artifact; a preserved attempt count makes the benefit concrete.'),
('Runtime bottlenecks and our response',
 ['Local operational test: two authored cases completed.','Real-input attempt: context fit, but the call timed out.','Cloud attempt: HTTP401 required connection and accounting follow-up.'],
 ['Explain what each experiment taught us. O1 exercised the two-stage software on authored cases. Q2 accepted the full input within context but returned zero bytes before the180second timeout. C2 failed authentication with HTTP401.', 'Q2 used6,085input tokens plus512reserved output within8,192context; this retained attempt did not fail because the declared packet exceeded that context. The runtime cause has not been proven.', 'The response is staged qualification: the isolated ISU bundle/runbook is prepared, Linux/Nova access is secured, and target runtime/model qualification is the next step. C2 rejection/completion accounting remains unresolved. No server or GPU workload is claimed as already run.'],
 'Experiment → observed bottleneck → next response. Use a small context-fit arithmetic diagram and a concrete compute/connection action, not three unexplained experiment IDs.'),
('Five methods prepared for comparison',
 ['Preserve all and metadata-only baselines.','Direct prompting and structured proposals.','Aggressive replace-all as an isolated offline stress comparison.'],
 ['These are five implemented comparison methods, not five demonstrated successful real-model strategies.', 'The controlled development harness exercised20family/method combinations, with8fixture updates applied. The study remains to be frozen and run.', 'The replace-all method is confined to the isolated offline comparison. It is not an automatic production action.'],
 'Five flat strategy lanes with one short behavior each; group the two baselines, two model methods and offline stress method without card clutter.'),
('Scorecard: missed changes and collateral edits',
 ['Count required changes that actually occurred.','Check whether unrelated claims were preserved.','Keep rejected, failed and unrun cases in the accounting.'],
 ['Show the supplied WZDx scorecard profiles. Expected outcomes achieve1/1required change and preserve5/5unaffected claims. Preserve everything achieves0/1and5/5. Changing an unaffected claim achieves1/1but preserves only4/5.', 'The point is practical: leaving everything untouched avoids collateral edits but misses the required revision; changing an unrelated fact is a different error.', 'These are supplied authored outcomes and structural measurements. They are not measured LLM semantic accuracy. Decision/state agreement and unmeasured outcomes are retained separately.'],
 'One editable grouped bar chart with explicit count denominators: required changes(out of1) and unrelated claims preserved(out of5), comparing the three supplied profiles.'),
('Demonstration: inspect a result end to end',
 ['Saved real road-work comparison.','Supplied-outcome scorecard.','Retained real-input timeout history.'],
 ['Keep the demo to2:40:0:00–0:50saved real report;0:50–1:45scorecard;1:45–2:40retained Q2 metadata.', 'Preload permitted views; use the saved report if a current admission check fails. Do not expose reserved siblings, start a fresh capture, or rerun a stopped model experiment.', 'Show what the interface records and how a reviewer can inspect it, rather than repeating the general update rules.'],
 'A readable genuine scorecard screenshot and a small timed route. Retained failure-history screenshot can support the final demo step or backup.'),
('Major bugs fixed and why they mattered',
 ['Source identity: prevent a reference matching the wrong provider.','Registry races: reject a write when screened data changed.','Network decoding: bound expansion and reject incomplete responses.'],
 ['Explain four concrete corrections. Source-scoped identity fixes cross-source resolution. UI input binding discards stale exports after edits. Registry pins and compare-and-swap reject changes made after screening. Decoder v2 bounds decompressed output, verifies stream completion and preserves budget charges on failure.', 'For each correction, connect the trigger to its user consequence: wrong history, misleading export, invalid dataset selection, or excessive/invalid input.', 'This slide is required in the20minute route. The complete14item register and the distinction between fixed defects and instrumentation gaps remain in Backup7.'],
 'Four concise issue/fix/benefit rows. Emphasize practical protection and keep implementation terms such as compare-and-swap in notes.'),
('What the tests protect in practice',
 ['A bad operation cannot leave a partial catalog update.','Restarting cannot repeat a completed call or edit.','Changed inputs and failed outcomes cannot disappear from review.'],
 ['Explain tests as controlled failure scenarios, not a large unexplained number. A batch with one invalid operation must leave the catalog unchanged; a resumed job must reuse completed stages; edited inputs must invalidate stale exports; the scorecard must retain failed/rejected/unrun cases.', 'Actual regression entry points: tests/test_state.py::test_unknown_target_raises_without_partial_state; tests/test_research_pipeline.py::test_resume_between_completed_stages_without_repeating_inference and test_duplicate_completed_job_returns_same_receipt_without_reapplication; tests/test_research_ui.py::test_annotation_draft_saves_and_invalidates_export_on_edit; tests/test_scoped_scorecard.py status-accounting cases.', 'The latest saved suite had1,264passed,oneLinux-only skip and21subtests; Ruff and strictMypy112files passed. Those are dated software checks, not a fresh run for this slide revision and not a semantic accuracy measurement.'],
 'Four failure scenarios paired with the practical protection each test checks. Keep the historical suite count secondary.'),
('Current delivery and next integration milestones',
 ['Delivered: source inspection, guarded test workflows and scoring.','Integration focus: connect both model stages to the real-data route.','Compute next: qualify the secured ISU Linux and Nova GPU access.'],
 ['Use constructive progress language: delivered capabilities, integration priorities and next compute phase.', 'The usable local software can inspect source history, compare a bounded real road-work pair, run controlled guarded workflows, resume jobs and score supplied outcomes.', 'Current integration work still includes runtime qualification, C2 accounting, the actual two-stage real-data bridge, frozen evaluation and repeatable target runs. Access is secured; workload execution has not yet occurred. Do not turn positive framing into a completed-study or GPU-performance claim.'],
 'A delivery ladder: Demonstrable today → Next integrated run → Compute qualification. Use precise milestones rather than Needs proof or Available, unused.'),
('Next steps: proposed biweekly plan',
 ['Oct28–Nov10: qualify the server and model workload.','Nov11–24: connect the workflow and freeze evaluation.','Nov25–Dec8: run comparisons and address data gaps.','Dec9–22: reproduce results and review release readiness.'],
 ['Present four proposed two-week windows anchored after Demo2. Each window depends on the prior technical gates.', 'Target proof precedes the real two-stage integration/freeze; fixed results and coverage evidence precede reproduction and closure review.', 'These are planning windows, not an approved final-deadline extension. Confirm the course deadline and delivery requirements. Original research budgets, reserved-data and reference gates remain unchanged.'],
 'A four-step roadmap with dates, one action and one tangible exit artifact per window. Put detailed scheduling qualifications in notes.'),
('Thank You / Questions',
 ['SC_CC_1 · Sai Ujwal · Aravind Adari','Questions and feedback'],
 ['Thank the audience and invite questions about the developed features, engineering decisions, bugs, demonstration or next milestones.', 'Both presenters should be ready to discuss documented contributions. Technical backups follow this slide and are outside the timed talk.'],
 'White closing slide, navy title and teal team names; no new claims or dense text.')
]
assert sum(durations[:12])==750 and sum(durations[12:])==750
assert sum(durations[i-1] for i in optional if i<=12)==150
assert sum(durations[i-1] for i in optional if i>12)==150
def section(body,name):
    m=re.search(r'^### '+re.escape(name)+r'\n(.*?)(?=^### |\Z)',body,re.M|re.S)
    return m.group(1).strip().rstrip('-\n ') if m else ''
matches=list(re.finditer(r'^## Slide (\d+): .+$',original,re.M))
backup_at=original.index('# Backup slides — after Thank You / Questions')
prefix=original[:matches[0].start()]
prefix=prefix.replace('**Language and structure refined:** October 25, 2026; research results remain those of the stated evidence snapshot','**Language, structure and visual review:** revised October 25, 2026 in response to the annotated deck; research results retain the stated evidence snapshot')
prefix=prefix.replace('08, 10, 17 and 20','08, 10, 15 and 17').replace('Slides08/10/17/20','Slides08/10/15/17')
prefix=prefix.replace('- Render only **On-slide bullets** and the specified visual on each slide. Use the plain-language labels consistently.','- Use a pure-white background on every slide. Render only essential audience-facing text and meaningful visuals; move production notes and nonessential caveats off canvas.')
prefix=prefix.replace('- Keep speaker cues, technical details, citations, timing and production instructions off the slide canvas unless a citation or limitation must be visible.','- Keep speaker cues, technical detail, references and production instructions in English notes. Keep necessary source/evidence distinctions concise and place them beside the relevant example.')
# Replace the complete timing table.
start=prefix.index('| Slide | Topic | Speaker |')
end=prefix.index('\n**Equal participation:**',start)
rows=['| Slide | Topic | Speaker | Duration | 20-minute route | 25-minute baseline |','| --- | --- | --- | --- | --- | --- |']
base=core=0
fmt=lambda n:f'{n//60:02}:{n%60:02}'
for i,((title,*_),seconds) in enumerate(zip(data,durations),1):
    speaker='Sai Ujwal' if i<=12 else 'Aravind Adari'
    route='Extension — omit' if i in optional else f'{fmt(core)}–{fmt(core+seconds)}'
    rows.append(f'| {i:02} | {title} | {speaker} | {seconds//60}:{seconds%60:02} | {route} | {fmt(base)}–{fmt(base+seconds)} |')
    base+=seconds
    if i not in optional: core+=seconds
prefix=prefix[:start]+'\n'.join(rows)+'\n'+prefix[end:]
new=[]
for i,(title,bullets,cues,visual) in enumerate(data,1):
    body=original[matches[i-1].end():matches[i].start() if i<len(matches) else backup_at]
    technical=section(body,'Technical detail for questions')
    evidence=section(body,'Evidence')
    if i==21:
        evidence+='\n- [Atomic execution tests](../../tests/test_state.py), [restart tests](../../tests/test_research_pipeline.py), [stale export tests](../../tests/test_research_ui.py), [outcome accounting tests](../../tests/test_scoped_scorecard.py).'
    seconds=durations[i-1]
    duration=f'{seconds//60}:{seconds%60:02} — '+('EXTENSION; omit in the 20-minute route' if i in optional else 'CORE')
    parts=[f'## Slide {i:02}: {title}',f'**Presenter:** {"Sai Ujwal" if i<=12 else "Aravind Adari"}',f'**Duration:** {duration}','### On-slide bullets','\n'.join('- '+b for b in bullets),'### Speaker cues','\n'.join('- '+c for c in cues)]
    if technical:parts+=['### Technical detail for questions',technical]
    parts+=['### Visual placeholder','- '+visual]
    if evidence:parts+=['### Evidence',evidence]
    new.append('\n\n'.join(parts)+'\n\n---\n\n')
tail=original[backup_at:]
# Feature/bug trace remains at the same numbered subjects. Additions improve specificity.
tail=tail.replace('Slides **08, 10, 17 and 20**','Slides **08, 10, 15 and 17**')
source.write_text(prefix+''.join(new)+tail)
change_map={
 '1':'Pure-white background on all36 slides, including title and closing pages.',
 '2':'Meaningful SafeRev title and subtitle naming source history, guarded revision and evaluation.',
 '3':'ADD is explicit on Slide02; notes distinguish adding a supported claim from ingesting a message.',
 '4':'Removed the Zone A-D grid. Slide02 uses one detailed illustrative road-work message; Slide03 explains the actual guarded transaction rather than repeating the update example.',
 '5':'Slide04 is a concrete Demo2 feature overview. Each following slide has a distinct software/research purpose.',
 '6':'Removed nonessential canvas caveats, including the IPAWS footer. Necessary archive/evidence context is part of labels or English notes.',
 '7':'Slide08 now explains the missing-history problem, audit action, count meanings and practical result.',
 '8':'Slide09 now explains the added claim data model and separation of place/time, rather than another update-decision example.',
 '9':'Slide21 explains four simulated failure scenarios, expected protection and real regression entry points; saved suite count is secondary.',
 '10':'Slide22 uses Delivered, Integration focus and Compute next. It retains honest next-stage qualifications in notes.',
 '11':'New feature overview and dedicated implementation slides; explicit runtime bottlenecks and responses; major bug fixes and practical impacts remain in the required20minute route. Varied layouts replace repeated left-bullet/right-box compositions.'
}
(BASE/'REVIEW_CHANGES.md').write_text('# Demo 2 annotated review — October 25, 2026\n\n'+'\n'.join(f'- **Comment {k}:** {v}' for k,v in change_map.items())+'\n\nTiming:24main/12backup;25:00preparation and20:00required. Omit08,10,15,17. One handoff after12;12:30/10:00per speaker. Major bugs(Slide20) and practical tests(Slide21) remain core.\n\nEvidence: research claims retain the October24snapshot; no new source collection, research model attempt or target-server execution. Original deck is retained under revisions/v1 and in Git checkpoint d683d4de5affa9ba0e94891044b45be8b2b5fb91.\n')
print('Revised24main slides; preserved12technical backups; timings1500/1200seconds.')
