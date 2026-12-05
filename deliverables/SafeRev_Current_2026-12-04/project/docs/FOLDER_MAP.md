# Project folder map

Project: **Can Language Models Understand What an Update Actually Changes?**
Organized October 13, 2026 (America/Chicago). This is the single navigation index;
files bound into research evidence keep their original paths and names.

## Start here: current documents

| Document | Purpose |
| --- | --- |
| [Requirements](PROJECT_REQUIREMENTS.md) / [final Word export](PROJECT_REQUIREMENTS.docx) | Canonical specification and verified Step 1 export; preserved unchanged |
| [Week-one PRD](project/WEEK_ONE_PRD_2026-10-18.md) | Accepted local release/study scope, critique, resource bounds and completion gates |
| [Worklog](PROJECT_WORKLOG.md) | Single live tracker, historical evidence and next immediate task |
| [Current state](project/STATE.md) | Compact recovery and handoff snapshot |
| [Architecture](project/ARCHITECTURE.md) | Actual modules, environment and verification commands |
| [Decisions](project/DECISIONS.md) | Settled choices, limitations and superseding decisions |
| [Session record](project/SESSION_LOG.md) | Historical transfer checkpoint |
| [Step 1 scheduled prompt](PROJECT_WORK_PROMPT.md) | Preserved instructions for the completed, deleted automation |
| [Step 2 scheduled prompt](STEP2_WORK_PROMPT.md) | Exact active five-hour continuation prompt; resumable complete increments under the week-one budget |

Step 1's eight gates are verified. SEQ3 is in Step2.5: bounded captures and conservative
imports are retained, but source eligibility/coverage and reference gates remain open. Follow
current user instructions and the state/worklog instead of old scope wording in
frozen requirements, reports or the historical scheduled prompt.

## Application, data and runtime

| Location | Purpose and retention |
| --- | --- |
| [app.py](../app.py), [package](../src/saferev/), [tests](../tests/) | Working application, research tools and regression checks |
| [pyproject.toml](../pyproject.toml), [README](../README.md), [AGENTS](../AGENTS.md) | Dependencies, setup and project instructions |
| [data/raw](../data/raw/) | Original source captures; preserve every capture and provenance binding |
| [data/fixtures](../data/fixtures/), [local database](../data/saferev.db) | Controlled input and saved analysis history |
| `.venv/`, `.git/` | Required installed environment and version history; retained in place |
| [Code review guide](../CODE_REVIEW/START_HERE.md) | Links to current working code/tests; no duplicate source tree |

Run the application and checks from the project root using `.venv/bin/` tools.
The code-review links are a local navigation view, not a portable export.

## Reports and presentation bundle

| Deliverable | Status |
| --- | --- |
| [Original progress report](../outputs/SafeRev_Biweekly_Project_Progress_Update.docx) | Distinct historical report; retained |
| [Submitted Week 6 report](../outputs/SafeRev_W6_Biweekly_Project_Progress_Update.docx) | Submitted historical evidence; unchanged |
| [Demo 1 to current progress PDF](../output/pdf/SafeRev_Demo1_to_Current_Progress_2026-10-24.pdf) / [report source and evidence](../outputs/project_progress_2026-10-24/REPORT.md) | October 24 fixed snapshot: 26 features, chain/graph work, 14 resolved defects/limitations, 8 bottlenecks and proposed biweekly next actions; content shares are not completion percentages |
| [SC_CC_1 Demo 2 Markdown content base](../outputs/presentations/SC_CC_1_demo2_outline.md) | October 27 presentation: 24 main/12 backup slides, 25-minute preparation baseline, explicit 20-minute route, equal sequential speakers, 2:40 demo, sources and later visual placeholders; final deck not yet created |
| [Final presentation](../outputs/presentations/Language_Models_Understanding_Updates.pptx) | Canonical deck |
| [Speaker guide](../outputs/presentations/Language_Models_Updates_Speaker_Guide.md) / [slide plan](../outputs/presentations/Language_Models_Updates_Slide_Plan.md) | Final deck companions |
| [Presentation authoring ZIP](../outputs/presentations/presentation_authoring_sources.zip) | Nine rebuild inputs/assets; keep compressed and intact |

The ZIP contains no additional exported decks. Superseded presentation paths in
historical worklog entries may refer to drafts removed during prior authorized cleanup.

## Research evidence and definitions

| Group | Entry points |
| --- | --- |
| Historical Week 6 implementation | [Notes](../outputs/W6_implementation_notes.md), [source audit](../outputs/W6_source_audit.json), [artifact manifest](../outputs/W6_artifact_manifest.json) |
| CAP corpus and relationships | [Cancellation audit](../outputs/CAP_cancellation_notes.md), [source completeness](../outputs/CAP_source_completeness_notes.md), [saved-envelope recovery](../outputs/CAP_saved_envelope_recovery_notes.md), [archive probe](../outputs/CAP_official_archive_probe_notes.md) |
| Exploratory split and saved replay | [Split notes](../outputs/CAP_event_split_notes.md), [replay notes](../outputs/CAP_decision_replay_notes.md) |
| Annotation history | [Original silver runs and rubric](../outputs/agent_annotations/README.md) |
| Source-only pilot | [Development packet](../outputs/development_packet_notes.md), [structural checker](../outputs/proposal_dry_run_notes.md), [original procedure](../outputs/proposal_pilot_v1/README.md), [v2 delivery](../outputs/proposal_pilot_delivery_v2/README.md), [separate silver review](../outputs/proposal_semantic_review_v1/README.md) |
| Controlled execution | [Fixture adapter notes](../outputs/explicit_value_adapter_notes.md) |
| Additive contracts and frozen definitions | [Scoped claims](../outputs/claim_contract_v1/README.md), [four-source policies](../outputs/source_policies_v1/README.md), [evaluation protocol](../outputs/evaluation_protocol_v1/README.md) |
| Step 1 closure | [Gate, software, Word and preservation evidence](../outputs/step1_closure_v1/README.md) |
| Step 2 existing-capture audit | [Inventory, mechanical candidates and collection prerequisites](../outputs/existing_capture_audit_v1/README.md) |
| Step 2 capture worker | [Pinned definition, offline worker checks and schedule receipt](../outputs/capture_worker_v1/README.md) |
| Step 2 static context proposal | [Proposed/approved finite acquisition cards and scope](../outputs/collection_context_v1/README.md) |
| Step 2 verified source policy | [Offline gate and remaining live prerequisites](../outputs/source_decoding_v1/POLICY_GATE_README.md) |
| Step 2 source decoding | [Structural checkpoint](../outputs/source_decoding_v1/README.md), [carrier provenance](../outputs/source_decoding_v1/carrier_README.md), [CAP fields](../outputs/source_decoding_v1/cap_field_README.md); four-source gate open |

Companion JSON, raw responses, failed drafts and review receipts remain alongside
their evidence groups. They represent different milestones and are not disposable
copies. Existing captures and labels remain exposed development evidence; silver
agreement and exact quotations do not establish independent semantic accuracy.

## Transfers and maintenance

| Group | Entry points |
| --- | --- |
| Runtime-only GitHub transfer | [Historical receipt](../outputs/runtime_github_transfer_v1/README.md) |
| Research GitHub migration | [Transfer receipt](../outputs/cloud_migration_v1/transfer_receipt.json), [migration manifest](../outputs/cloud_migration_v1/MIGRATION_MANIFEST.json) |
| Private history backup | [Reviewed database](../outputs/cloud_migration_v1/private/cloud_history_backup.db); retained in the private GitHub repository under the October 14 checkpoint authorization |
| Maintenance guidance | [Cleanup procedure](maintenance/CLEANUP_PROMPT.md), [historical GitLab upload guide](maintenance/GITLAB_UPLOAD.md) |
| Organization accounting | [October 13 manifest](maintenance/ORGANIZATION_MANIFEST.json), [prior cleanup manifest](CLEANUP_MANIFEST.json) |

The upload guide is retained documentation; current commit/push/GitLab/deployment
deferrals still apply. Transfer receipts describe a separate reviewed GitHub export,
not newly verified cloud operation. Skills remain globally installed; their links
are listed in [project instructions](../AGENTS.md). No local skill copies are needed.

Step 2.4 partial registry evidence: [grouping and exposure checkpoint](../outputs/group_registry_v1/README.md).

Step 2.4 receipt bridge: [fresh structural intake checkpoint](../outputs/fresh_intake_v1/README.md).

Step 2.4 static context: [explicit GTFS context acceptance](../outputs/static_acceptance_v1/README.md).

Step 2.4 membership: [source acceptance and guarded transaction](../outputs/membership_v1/README.md).

Step 2.4 live boundary: [guarded capture receipts](../outputs/guarded_capture_v1/README.md).

Step 2.4 closure: [actual intake and reservation gate](../outputs/step2_4_closure_v1/README.md).

Step 2.5 proposed collection: [NWS CAP-body worker and approval card](../outputs/nws_body_capture_v1/README.md).

GitHub checkpoint procedure: [maintenance/GITHUB_SYNC.md](maintenance/GITHUB_SYNC.md).

Formal code quality review (October14): [Astra Medium report](../outputs/code_review_20261014/ASTRA_REVIEW.md), [checks and reproduced findings](../outputs/code_review_20261014/VERIFICATION.json). Three open defects; review-only, no implementation fixes.

Registry race correction: [amendment and verification](../outputs/registry_race_fix_v1/README.md). The original Astra report is historical; its registry race is corrected offline, with two compression findings still open.

Current bounded decoding correction: [v2 boundary and checks](../outputs/bounded_decode_fix_v1/README.md). Replacement approved NWS capture-only contract: [card and limits](../outputs/nws_body_capture_v2/README.md). Original v1 evidence remains historical.

Read-only NWS body receipt binder: [contract, limitations and checks](../outputs/nws_body_binding_v1/README.md). Current source/policy/grouping gates remain separate.

Read-only NWS attachment assessment: [provenance, limits and fixture checks](../outputs/nws_attachment_v1/README.md). Complete cohort metadata import is audited; source-policy eligibility remains pending.

Closed NWS conservative cohort import: [contract, current card and offline checks](../outputs/nws_cohort_v1/README.md). Actualv5 import and post-import audit completed; source readiness remains blocked.

NWS import verification: [read-only proof/index/event audit and checks](../outputs/nws_cohort_audit_v1/README.md). No automatic repair or eligibility grant.

Later bounded four-root intake: [cards and receipt audit](../outputs/collection_v2/seq3-intake-20261014T223936Z/transport_integrity.json). [General membership delta-link fix](../outputs/membership_delta_links_v1/README.md) preserves full screening without duplicate old ledger facts.

Oversized active registry: [lossless checkpoint, restore command and actual proof](../outputs/registry_snapshot_v1/README.md). Git stores all bytes as content-addressed gzip/sidecars; restore the original events.jsonl path before collection on a fresh checkout.

Real WZDx evidence: [bound pair inventory, exclusions and current contribution](../outputs/real_wzdx_pair_audit_v1/README.md). One group-bound pair/one reserved contributing group; all coverage targets remain unmet. Full source report is sealed.

NWS pending admission correction: [reason classification, protected failures and checks](../outputs/nws_pending_reason_fix_v1/README.md). Actual import usedv5; older cards remain historical.

Actual NWS import: [execution, fixed-code blockers and audit](../outputs/nws_cohort_execution_v1/README.md).
Structural sequences: [selector checks and actual one-edge projection](../outputs/sequence_paths_v1/README.md).
Typed NWS pending context: [classification fix and verification](../outputs/nws_context_gap_fix_v1/README.md).


Integrated delivery guide: [local workflow](INTEGRATED_WORKFLOW.md).
Historical handoff archive: [October 16 base state](maintenance/STATE_HISTORY_2026-10-16.md)
(byte-preserved dated history, not a live tracker). Current implementation/evidence:
`outputs/integrated_delivery_v1/`; additive terminal-batch intake: `outputs/collection_v7_intake_v2/`.

Independent design Draft Version2: [PDF](../output/pdf/Creative_Component_Design_Draft_V2.pdf),
[editable source and build/verification](../outputs/design_v2/). Describes implemented
local software and a planned server/GPU target with optional cloud; resource access
is not yet confirmed. Original Version1 remains unchanged.

## Active presentation boundary — October 17, 2026

Implementations: src/saferev/ui/pipeline.py and src/saferev/ui/research.py. Existing
pipeline_ui.py/research_ui.py imports and app.py launch remain compatible. The forward
requirements are docs/project/FORWARD_REQUIREMENTS_AND_DELIVERY_PLAN_2026-10-16.md;
exact moves/rollback are docs/maintenance/RESTRUCTURE_R1_MAP.md. Fresh milestone evidence:
outputs/restructure_r1_ui_v2/. Keep the worklog as the only execution tracker.

## R1 baseline and next feature — October 17, 2026

Ownership: [module map](maintenance/MODULE_OWNERSHIP.tsv); retained core constraints:
[boundary baseline](maintenance/BOUNDARY_BASELINE_R1.md). Full reproducible staged-source
verification: outputs/restructure_r1_baseline_v3/. R1 is complete with the documented
pinned-path exceptions; R2 source revision chains and prior/next change assessment
are next. The canonical worklog/state remain authoritative for execution status.

## R2 chain inspection and five-hour continuation — October 17

[Chain design](REVISION_CHAIN_DESIGN.md), src/saferev/revision/chains.py and
outputs/revision_chain_inspection_v1/ hold the first read-only supplied-context
inspection increment. Canonical [continuation prompt](STEP2_WORK_PROMPT.md) now
matches the active five-hour heartbeat in this chat; old hourly history is superseded.

R2 authored scoped-change view: Revision research → Scoped changes. Core comparison
and new examples live in src/saferev/revision/{comparison,demo}.py; presentation in
src/saferev/ui/change_inspection.py. Evidence: outputs/scoped_change_view_v1/;
design: docs/REVISION_CHAIN_DESIGN.md. Real-source adapters/admission remain pending.

- Week-one approved runtime amendment: project/WEEK_ONE_RUNTIME_RECOVERY_PROPOSAL_2026-10-18.md.
- Authored snapshot adapter evidence: ../outputs/authored_snapshot_chains_v1/.
- Revised runtime checks and retained prior implementation: ../outputs/week_one_runtime_recovery_v1/.

- Approved180second runtime experiment and evidence: project/WEEK_ONE_TIMEOUT_DECISION_2026-10-19.md; ../outputs/week_one_timeout_v1/.
- Authored WZDx one-feature projection evidence: ../outputs/wzdx_feature_view_v1/ (NOT_ADMITTED).

- Audited WZDx derivation evidence: ../outputs/wzdx_view_admission_v1/; AUTHORED_ONLY is synthetic.

- Four-predicate mapping, authored examples and UI checks: ../outputs/wzdx_domain_v1/.

- Offline bounded-response adapter/evidence: ../outputs/native_response_contract_v1/.
- Approved short-response protocol (terminal result in ../outputs/week_one_response_contract_v1/): project/WEEK_ONE_RESPONSE_CONTRACT_PROPOSAL_2026-10-19.md.

- Versioned WZDx packet preparation and retained checks: ../outputs/wzdx_domain_packet_v1/.

- Domain assessment admission, deterministic worker and verification: ../outputs/wzdx_domain_workflow_v1/.

- Read-only domain history evidence: ../outputs/wzdx_domain_history_ui_v1/.
- Local inspection and recovery commands: maintenance/LOCAL_INSPECTION_REPRODUCTION.md.

- Approved O1 assessment-only probe: project/WEEK_ONE_OPERATIONAL_QUALIFICATION_PROPOSAL_2026-10-20.md; evidence ../outputs/week_one_operational_o1/.
- Selected-view eligibility gap analysis: project/WZDX_PAIR_ELIGIBILITY_GAP_2026-10-20.md; diagnostics ../outputs/wzdx_pair_gap_v1/.

- Bounded development pair certificate and source-only checks: ../outputs/wzdx_pair_certificate_v1/.

- Pending measured study-input decision P1: project/WEEK_ONE_STUDY_INPUT_DECISION_2026-10-20.md.

- [Approved context experiment Q2](project/WEEK_ONE_CONTEXT_QUALIFICATION_PROPOSAL_2026-10-20.md)
- [Offline lossless study input evidence](../outputs/study_input_p1/README.md)

- [Unsent measured compute request](project/WEEK_ONE_COMPUTE_RESOURCE_REQUEST_2026-10-20.md)

- [Actual Q2 failure UI and preservation evidence](../outputs/q2_failure_inspection_v1/README.md)

- [Readable source change report and actual UI evidence](../outputs/readable_change_report_v1/README.md)


- [Dated whole-workflow blocker audit](project/READINESS_BLOCKER_AUDIT_2026-10-22.md)
- [Approved offline cloud preparation C1](project/OLLAMA_CLOUD_READINESS_DECISION_C1_2026-10-22.md)
- [C1 mock-only software evidence](../outputs/ollama_cloud_c1_preparation_v1/README.md)
- [Proposed authored-only cloud connection C2](project/OLLAMA_CLOUD_CONNECTIVITY_DECISION_C2_2026-10-22.md)

- [Actual C2 cloud authentication failure](../outputs/ollama_cloud_c2_connectivity_v1/README.md)
- [Proposed sign-in recovery C3](project/OLLAMA_CLOUD_AUTH_DECISION_C3_2026-10-22.md)

- [ISU Ollama staged setup and read-only resource checks](maintenance/ISU_OLLAMA_SETUP_2026-10-22.md)

- [Isolated ISU setup plan](project/ISU_ISOLATED_INFERENCE_PLAN_2026-10-22.md)
- [Isolated bundle transfer/runbook](maintenance/ISU_ISOLATED_INFERENCE_README.md)
- [Detailed ISU continuation prompt](maintenance/ISU_ISOLATED_INFERENCE_PROMPT.md)
- [Bundle source/export/check evidence](../outputs/isu_inference_bundle_v1/README.md)

- [Offline scoped outcome scorecard and independent feature plan](../outputs/scoped_outcome_scorecard_v1/README.md)

## November22 public-platform addition

- [Accepted public release contract](project/PUBLIC_RELEASE_PRD_2026-11-22.md)
- [Implementation, workflow and activation guide](../deploy/README.md)
- [Public platform verification evidence](../outputs/public_platform_v1/README.md)

Canonical status/worklog paths above remain authoritative; the deployment guide is
not a second tracker. Raw/research/frozen paths remain unchanged.

- [Nova purpose and readiness](../deploy/NOVA_READINESS.md): no jobs or setup required for local preview.
- [Current local runtime package](../outputs/local_release_v5/README.md)
- [Private intake preparation evidence](../outputs/hosted_intake_v1/README.md)
- [Finite root controller verification](../outputs/finite_controller_v1/README.md)
- [Collector preparation and private-batch verification](../outputs/operational_collection_v1/README.md)
- [Minimal public runtime](../outputs/public_runtime_v2/README.md)

## Standalone design Draft Version3

- [Requirements and design PDF](../output/pdf/Design_SC_CC_1_v2.pdf): Version3 content,
  user-requested v2 filename suffix; no timelines or external references.
- [Authoring and verification](../outputs/design_v3/): editable content, vector-diagram
  builder, final page renders and retained initial layout attempt.
