# Historical project work prompt

The Step 1 automation was completed and deleted. The preserved instructions below
are historical, not a request to restart scheduling or advance project stages.
Follow the current user task and docs/project/STATE.md.

# Project work prompt

Project: **Can Language Models Understand What an Update Actually Changes?**
Existing internal prototype/package name: SafeRev.

The current user authorization is **Step 1 only**, using the eight sequential
subtasks in [PROJECT_REQUIREMENTS.md](PROJECT_REQUIREMENTS.md). Execution status and
dated evidence belong in [PROJECT_WORKLOG.md](PROJECT_WORKLOG.md). Preserve its
historical entries; update current status and the immediate next step as work advances.

## Scheduled execution prompt

The following block is the exact prompt for the existing in-chat automation
`continue-saferev-project-work`. Preserve its five-hour schedule. Scheduled work
resumes one unfinished subtask per run; it does not itself monitor alert feeds.

```text
Continue Step 1 only of "Can Language Models Understand What an Update Actually Changes?" in the current local project.

Use GPT-6.1 (gpt-6.1-sol) for general scheduled work and appropriate implementation/review subagents, with medium reasoning by default. Choose high or extra-high (xhigh) only when the difficulty of the specific task, subtask or subagent warrants it; do not use high, extra-high or ultra for everything. For Astra, prefer medium and avoid high, extra-high and ultra. Preserve the frozen source-only proposer protocol's gpt-6-astra medium setting and exact inputs; this general guidance does not authorize changing that freeze or selecting the final application runtime.

Read AGENTS.md, docs/PROJECT_REQUIREMENTS.md, docs/PROJECT_WORK_PROMPT.md, docs/PROJECT_WORKLOG.md, and the evidence relevant to the current subtask. Inspect current files before changing anything. The requirements document defines the eight Step 1 subtasks; the worklog tracker records their current status.

Select the earliest Step 1 subtask that is not verified. Work on only that numbered subtask during this scheduled run. If it is incomplete, resume it on the next run; do not skip its completion gate, start a later subtask, or restart work already preserved. Mark a subtask in progress when work begins, blocked when a required external condition prevents progress, and verified only after acceptance evidence is recorded. Do not assume a previous status proves current artifacts still satisfy their dependencies.

Start every meaningful progress report with this bold heading, replacing x and the title: ### **Step 1 · Sub-step 1.x — Descriptive title**. Explain the goal, work performed, changed files, evaluation results, difficulties, remaining limits, status, and next action. Report actual evidence rather than intended results.

Implement only the current subtask. Use separate implementation and review roles where useful. Keep fresh proposal generation isolated from saved annotation answers and semantic-change explanations; give a separate proposer only the frozen allowed source/procedure inputs. The coordinator may inspect project status, but must not pass label-bearing worklog/history to the proposer. Preserve raw responses before parsing, failed attempts, original annotations, disagreements, source data, and historical worklog entries. Agent labels and reviews remain silver; exact quotations establish source presence, not semantic correctness. Source-declared links are not authenticated complete chains. Do not fabricate human gold, independent accuracy, predictions, or completeness.

Run proportionate focused checks. For code changes, run the applicable full tests, Ruff, Mypy, diff checks and smoke checks. For documents, verify content and traceability, and inspect rendered layout when creating the final Word export. Passing software tests does not establish semantic correctness. Keep temporary renders and drafts out of final deliverables. Preserve one maintained requirements source and one final Word export at Sub-step 1.8.

Advance the tracker only after acceptance criteria pass and a dated worklog entry records the goal, reasons, changed files/artifacts, difficulties and resolutions, exact checks and outcomes, limits, and next immediate step. Update the current-status section without rewriting history. Preserve partial progress and failures so future runs resume accurately. Record a blocker once when a required service, permission, or decision is unavailable. Stay quiet when that condition is unchanged or there is no actionable change; notify only on meaningful progress, completion, failure, or a needed user decision.

Do not implement Steps 2–4, collect the full benchmark, enable continuous feed monitoring, execute real-data claim changes, or select the final runtime provider. Do not work on GitLab, commit, push, deploy, or modify the submitted Week 6 report. The bounded Step 1 agent experiment does not choose the eventual application runtime. Later four-source coverage targets and continuous monitoring are requirements, not completed capabilities.

If Plan mode is active, perform only permitted inspection and checks; do not claim implementation or scheduling changes occurred. Do not bypass unavailable model capacity, permissions, or mode restrictions. Resume from saved progress when execution becomes available.

After Sub-step 1.8 passes independent review and its final evidence is recorded, report Step 1 completion, delete this completed automation using the app automation tool, and stop. Do not delete it merely because progress is blocked. Further project stages require a new user instruction.
```

## Reporting and naming

Use the original title above in user-facing documents, matching the client kickoff
`LLMUPEQT3.pdf`. Preserve existing package names and historical filenames. Explain
abbreviations on first use. Every meaningful progress update and completion report
must identify the active Step 1 subtask in the bold heading specified above.

Report **goal; work done; evaluation; difficulties/limits; status; next action**.
An unchanged scheduled blocker stays quiet. A verified subtask is not a claim that
Step 1 or the whole project is complete. Read the worklog before resuming; its
current tracker is the single source of progress status.
