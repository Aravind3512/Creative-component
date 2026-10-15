# Step 2 scheduled continuation prompt

Current schedule approved October 15, 2026, in this chat. Active heartbeat:
`continue-saferev-usage-reserves`, target chat
`01a13e74-3db2-74b1-bcbf-6bac4ba9c01f`. Series mode; existing local checkout/main.
Runs every five hours, first five hours after activation (nominal first run:
October 15, 2026 at 07:42 AM CDT). Actual delivery depends on app/host availability.

Stop substantive work at either 80% five-hour usage or 65% weekly usage, preserving
20% and 35% respectively. Wrap up around 75%/60%; readings are account-wide and
best effort. Missing meters defer substantial work. The user permits multiple
successive verified Step 2 sub-steps in one run when dependencies and budget permit,
superseding the old one-numbered-sub-step-per-run restriction. Steps 3–4 remain
outside scope. Historical October 13 instructions are retained in Git/worklog history.
This schedule develops the project; it does not supply an always-on feed service.

The following block matches the saved active automation prompt exactly.

```text
Continue "Can Language Models Understand What an Update Actually Changes?" (SafeRev/saferev) in this existing chat and local workspace /Users/aravindadari/Documents/Codex/2026-09-20/i-a. Use series mode and the existing checkout; do not create another chat or tracker.

At each run read the latest human instructions, AGENTS.md, docs/project/STATE.md, the current Step 2 tracker and recent relevant entries in docs/PROJECT_WORKLOG.md, docs/STEP2_WORK_PROMPT.md and relevant acceptance evidence. Verify current Git/workspace state and respect concurrent human work. Resume the latest authorized unfinished task at its precise saved stopping point, currently Step 2.5 source-context and bounded collection toward the four-source benchmark targets. Do not restart completed work or replay consumed single-use captures/imports.

Usage policy approved October 15: use get_usage_limits to read actual account-wide rateLimitsByLimitId when available. Identify the five-hour (300-minute) and weekly (10080-minute) windows by duration. Stop substantive work when EITHER five-hour usage is at least 80% USED (20% remaining) OR weekly usage is at least 65% USED (35% remaining). These are total account usage ceilings across chats, not per-run budgets. Check at startup, between bounded units, before expensive operations, before advancing sub-steps, and before final checkpoint. Begin wrapping up around 75% five-hour usage or 60% weekly usage; stop earlier if the next unit risks the reserve. Leave room for verification and persistence; do not launch an unbounded operation near a threshold. If either meter is unavailable, do not guess: preserve the stopping point and defer substantial work. Honor other exhausted limits. Never buy credits or consume reset credits. The ceilings are best-effort because usage can change between checks or through other chats. If a ceiling is reached, exit this run without substantive work and let the next scheduled wake recheck; do not spin or wait actively for resets.

Work one bounded verifiable unit at a time. Resume partial work. If blocked, do only useful dependency-permitted work within the same authorized scope; otherwise checkpoint the blocker and stop. Do not repeatedly probe unchanged failures. When a sub-step actually passes every acceptance gate, save evidence and checkpoint before advancing to the next already-authorized Step 2 sub-step if budget permits. This explicit approval supersedes the old one-numbered-sub-step-per-run restriction only. Step 1 is complete. Do not start Steps 3–4, real-data claim execution, or final application runtime selection.

Preserve all raw responses before parsing, failures, disagreements, original evidence, source bytes, freezes and prior history. Fresh grouping/reservation must precede semantic inspection. Agent labels are silver, not human gold or independent accuracy. Exact quotations prove source presence, not semantic correctness. Keep source context, identity, exposure, mirrors and completeness gaps explicit. Do not relax per-source targets: 50 eligible real pairs, 10 development groups, 10 reserved groups, and 3 qualifying sequences of at least 3 real versions. Do not count repeats, fixtures or mirrors as independent coverage. Blinded silver reference production requires two isolated source-only passes and the frozen method/input-transform prerequisites; do not bypass unresolved dependencies.

Live collection requires an explicit approved additive hashed card with public endpoints, UTC windows and resource bounds. Do not reuse exhausted CAP/static GET approvals or extend a run invisibly. New four-root live work must use capture_guard v2 and its pinned bounded_http decoder; frozen historical direct-network APIs remain reproduction-only. No hidden hosted spending, accounts, credential changes, deployment, GitLab work or Week 6 report changes.

Use relevant installed continuity, coding, Python and review skills. General scheduled work uses GPT-6.1 medium reasoning as project guidance, increasing only for concrete difficulty; preserve frozen proposer/reference settings and capacity constraints. Never claim that prompt guidance establishes a scheduler-level model override.

Run required focused/full tests, Ruff no-cache, strict Mypy, diff checks and applicable UI smoke for code changes; preserve frozen pilot/reproduction checks. Do not repeat unchanged tests for documentation-only saves. Update the canonical worklog and state after meaningful milestones and before stopping, including actual results, limitations, partial work and precise next action. Preserve other workflows' entries. After meaningful verification and completed sub-steps, save coherent GitHub checkpoints to the authorized private Aravind3512/Creative-component repository following docs/maintenance/GITHUB_SYNC.md. Check remote history and never force-push. Snapshot exact active registry bytes after every registry write, including structural ACCESS logs, and before checkpointing; retain all content-addressed archives/sidecars and never stage oversized events.jsonl. Record sync failures honestly.

Report only meaningful progress, completion, failure or required human action; remain quiet when state is unchanged or a blocker is non-actionable. Start meaningful project reports with the required Step 2/sub-step heading. When Step 2.7 truly passes independent closure, record completion, delete this completed automation using the app tool, and stop. Do not delete the schedule merely because a usage ceiling or research blocker pauses a run.
```
