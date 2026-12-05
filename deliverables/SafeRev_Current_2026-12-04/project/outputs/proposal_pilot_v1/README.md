# Frozen source-only proposal pilot

Project: **Can Language Models Understand What an Update Actually Changes?**

Protocol: `headline-source-only-pilot-v1`, procedure snapshot dated October 9, 2026
(America/Chicago). **Step 1 · Sub-step 1.2 was verified October 11, 2026** after
independent procedure review, reproducibility, software and preservation checks.
Completion evidence is in the [worklog](../../docs/PROJECT_WORKLOG.md). Preflight
alone does not establish semantic validity. See [current handoff](../../docs/project/STATE.md).

It contains no fresh model attempt or semantic review. Execution of claim changes
remains disabled. Sub-step 1.3 may begin only after 1.2 is verified, in a later
scheduled run. Preserve the frozen artifacts unchanged.

## Canonical inputs

| Artifact | Role |
| --- | --- |
| [protocol.json](protocol.json) | Exact file, canonical JSON, task and code hashes; validation versions; requested model settings; output/retry policy |
| [proposer_prompt.txt](proposer_prompt.txt) | Exact instructions, decision shapes and evidence rules sent to the proposer |
| [proposal_schema.json](proposal_schema.json) | Generated `ProposalBatch` JSON Schema, checked against the current Python contract |
| [../development_packet.json](../development_packet.json) | Existing source-only packet, reused in place; no duplicate packet is stored |
| [../../src/saferev/pilot_protocol.py](../../src/saferev/pilot_protocol.py) | Read-only reconstruction, drift checks and exact task renderer |

The packet contains candidate indices **1, 5, 9, 10 and 14**, ten NWS CAP records,
curated headline-end-time questions, indexed source fields and 118 provenance hashes.
Every target has missing older ancestry; no target has a missing direct predecessor
in the saved pair. The five targets share one conservative review group and have
already been inspected in development. They are not an untouched test set.

The packet's canonical SHA-256 is
`6708e4a05cd8ff06111de8153d707931d77c4f05b3268ac62d70dbf92f2bb4e4`.
The schema's canonical SHA-256 is
`33030f6d69650b7b263b6f863e64dd396bb633e1cdb3b4ba4f5198b670a012e5`.
The complete UTF-8 proposer task is **86,959 bytes**, with SHA-256
`7f22f8838cdb8a07c0aad7f6a8562e5e5e24405ed6bd8b3813285d6e78503b52`.
Raw-file hashes are separately recorded in `protocol.json`; indentation-independent
canonical hashes and raw-byte hashes have different purposes and must not be confused.

## Reproduce the preflight

Run from the project root with the existing `.venv` environment:

```sh
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m saferev.pilot_protocol
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m saferev.pilot_protocol --task
```

The first command reports `FROZEN_INPUTS_VALID`; the second prints the exact task to
standard output. Neither writes a packet, calls a model, opens the analysis database,
or invokes the state executor. Do not run the packet builder's writing CLI to prepare
this experiment. Preflight already rebuilds it in memory from the saved source corpus,
audit, manifest, split policy and curated target questions and checks identity.

The task consists of the prompt's bytes, one newline, a compact sorted-key JSON object
with exactly `packet_sha256`, `source_packet` and `proposal_schema`, and one final
newline. JSON retains Unicode (`ensure_ascii=False`). It contains the full packet,
including source instruction fields and provenance paths, treated as inert data.

Preflight binds all 16 local modules in the packet/checker dependency closure and
records Python 3.14.3, Pydantic 2.13.5, pydantic-core 2.46.5 and HTTPX 0.28.1. Schema
identity alone would miss Python cross-field validators, so code identity and the
prompt's decision rules are also part of the freeze. Unknown manifest metadata,
duplicate JSON keys, changed value types, settings, code, sources or schema cause
failure. Hashes detect drift; they do not authenticate source authorship or prove
semantic correctness. Existing dependency installation remains unchanged.

After this freeze is verified, preserve these artifacts. A later mismatch blocks the
run; do not overwrite the protocol to make the check pass. If a procedure change is
necessary, preserve this version, document why and explicitly freeze a new version
before inference. The preflight has no command to replace the manifest.

## Sub-step 1.3 operator procedure

1. Check the worklog gate and run preflight. Inspect this directory for an existing
   attempt before making a call. Capture hashes of protected source data, annotation
   runs, database and prior outputs so they can be compared after the run.
2. Obtain the exact rendered task and verify its UTF-8 hash. Pass **that string alone**
   as the new agent's `message`. Do not prepend coordinator notes, worklog text,
   earlier conversations, silver decisions, rationales, audit results, or suggested
   answers. Source packet provenance names do not authorize opening other files.
3. Use `collaboration.spawn_agent` with a unique attempt task name,
   `model="gpt-6-astra"`, `reasoning_effort="medium"`, and `fork_turns="none"`.
   No provider substitution is allowed. The proposer is instructed to use no tools,
   files, browsing, extra context, or additional agents. Do not send it corrective
   follow-ups. Record actual reported model metadata and visible tool activity.
4. Record the invocation and save the **exact returned response text before parsing**
   in a new `attempt_01/` directory. Preserve partial responses, refusal text and
   transport errors too. Use exclusive file creation: do not overwrite an attempt.
   If raw preservation fails, stop before parsing or retrying and record the blocker.
5. Parse the saved raw text as JSON with duplicate-key rejection, without stripping
   code fences, repairing values or adding missing fields. Validate with
   `saferev.proposal_dry_run.ProposalBatch`, then call
   `saferev.proposal_dry_run.check_saved_proposals` for a valid batch. Record exact
   parsing/schema/checker exceptions and any instruction or isolation deviations.
6. Account for all five required targets, including missing, repeated, unparseable,
   refused or rejected results. A batch that cannot pass the checker has no eligible
   structural result; do not fill in absent predictions. Record returned target IDs
   where they can be parsed, with unassessed reasons for the required IDs otherwise.
7. Recheck frozen identities and protected file hashes. A genuine invalid/refused
   response is an experimental outcome, not permission to retry until it passes.
   Model unavailability before a usable attempt remains a blocker. Preserve partial
   progress and let the next run resume the same subtask.

The isolation boundary is procedural. The agent interface still supplies system/tool
context, and does not expose a per-agent filesystem/tool sandbox here. No tool use is
permitted by the task, but do not claim that access was technically disabled. If tool
activity cannot be observed, record isolation as unverified. Observed unauthorized
access or answer contamination is a protocol deviation: preserve it, flag it, and do
not count that run as a clean source-only attempt or silently replace it.

The interface exposes no explicit temperature, top-p, seed, fixed model snapshot, or
output-token limit for this invocation. These are **uncontrolled**, not guessed
defaults. Record any service metadata actually returned; otherwise mark it unknown.
The same task can be reconstructed byte-for-byte; model output is not guaranteed
deterministic. This experiment does not select the eventual application runtime.

## Attempts, failures and retry

Each attempt records `invocation.json`, `raw_response.txt` when any text was returned,
`parse_report.json`, `structural_report.json`, and `outcomes.json`. A stage that did not
run must say `NOT_RUN` with a reason, rather than resemble a successful result. Exact
invocation fields are in the protocol. Never fabricate a response for a service error.
If a call is still active at a checkpoint, retain its agent ID and resume/wait for it;
do not start a duplicate invocation.

Allow **one retry only** for a transient transport/service failure before usable model
output. Use a fresh context with identical frozen input/settings and a distinct
`attempt_02/` directory. Retain the first attempt, its partial text/error, timestamps
and retry justification. Both attempts count in the outcome record. Do not retry for
invalid JSON, a missing target, structural rejection, a refusal, a semantic
disagreement, or an unwanted decision. Capacity/quota or persistent service
unavailability is a blocker; do not switch models or bypass availability constraints.

Structural success means packet/target/shape/indexed-field/quotation checks passed.
It does not approve the proposed fact, geographic scope, time interpretation or
PRESERVE judgment. Sub-step 1.4 separately reviews those meanings as model-produced
**silver**. No branch of this procedure executes a claim edit. Prior corpus exposure
and potentially correlated model errors prevent independent accuracy claims.

## Verification evidence

Focused regression coverage is in
[test_pilot_protocol.py](../../tests/test_pilot_protocol.py). It checks exact task
reconstruction and CLI output, only allowlisted file reads, no writes, source/schema/
code drift, setting and unknown-metadata injection, type drift, ambiguous manifest
JSON and paths outside the project. The worklog records actual full-suite, Ruff,
Mypy, smoke, preservation and independent review outcomes when this gate is closed.
