# R1 source and dependency baseline

October 17, 2026. Profile: **feature-oriented ownership within the existing PyPA src
package**, with presentation physically grouped and pinned research code retained at
its established import/resource paths. This is a layout decision and inventory;
execution status remains in the canonical worklog.

## Ownership and move decisions

Every current Python package file is assigned in [MODULE_OWNERSHIP.tsv](MODULE_OWNERSHIP.tsv).
The machine-readable source hashes, AST imports and directly importing tests are in
outputs/restructure_r1_baseline_v3/module_map.json. These are static observations,
not exhaustive runtime call coverage or an assertion that every module has direct tests.

| Responsibility | Actual location / owner | Decision |
| --- | --- | --- |
| Presentation | saferev/ui/pipeline.py, ui/research.py; app.py composition; legacy export modules | Grouped; keep supported app/CLI/import entry points |
| Source ingestion and source policy | sources, cap/transit, cap/GTFS/WZDx policies and source acceptance/schema | Retain established paths; source_schema loads sibling specs; historical inputs bind existing modules |
| Collection and context | capture guard/worker/binding, fresh intake, NWS context, static context, campaign draft | Retain paths and hashed implementations; no card activation or new collection |
| Registry and membership | group/checkpoint registry, snapshots, metadata/grouping/membership | Retain paths, runtime ledger and exact archives; do not change evidence identities |
| Contracts and change assessment | schemas, claim_contract, state, chains, annotations, benchmark, proposal adapter, sequence paths | Retain shared contracts and historical pilot paths; new R2 functionality gets feature-owned modules |
| Input transformation | scoped_packet and authored_* derivation modules | Retain self-hash-bound methods; version future method changes additively |
| Model integration | ollama_client, research_model, research_native | Retain API and file identity; configuration/gateway pins and model lock are path-sensitive |
| Research workflow | research_contract/store/worker/admission/demo | Retain sibling layout required by implementation_pin; no unrelated executor refactor |
| Persistence / HTTP | storage; bounded_http and frozen historical http | Keep explicit adapters; new live paths use bounded_http, not historical transport APIs |
| Historical research | pilot/proposal/annotation/audit/reproduction modules | Preserve experiment boundaries; frozen reproduction uses declared original inputs |

These retain-in-place decisions are deliberate exceptions to physical feature packages.
No folder move is worth rewriting a frozen method, invalidating permits or changing a
submitted result. No new facade packages merely disguise existing dependencies.
Revisit a boundary only when a feature requires a concrete change, with an exact move
map, compatibility and source-identity accounting. Keep .venv, .git, data, databases,
schema assets, original reports and existing evidence directories in place.

## Verified constraints and limitations

- research_contract.implementation_pin hashes named sibling modules, including
  research_native. research_worker checks that permit pin before work.
- research_model hashes its own gateway bytes and derives the model lock from its
  file-relative checkout root. Moving it can affect coordination as well as identity.
- capture_guard verifies its own bytes and bounded_http decoder; sealed_membership
  verifies sealing implementation bytes. Historical workers are not new live APIs.
- source_schema resolves specs next to the module; package-data declarations must
  continue to include those original XSD/JSON resources.
- pilot_protocol declares sixteen source files and original packet/prompt/schema
  identities; prepare_frozen_workspace reproduces only those declared source inputs.
- Current whole-package AST inspection finds no non-presentation module importing UI.
  Graph coverage matches all 75 source paths at generation 2026-10-17T05:02:41Z.
- Existing coupling is recorded, not hidden: chains imports storage's fingerprint;
  worker imports research_demo inside its fixture CLI path, and model imports the
  native transform lazily. A graph with no call cycles does not prove no module cycles.

## Baseline adoption and research limits

The existing compact transform, worker/store/model changes, frozen-reproduction helper
and tests were inspected as retained development work for this baseline. Checkpoint
them with their original attempts and failure evidence, not as newly successful model
experiments. The active compact configuration is a development setting, not a final
runtime choice. Real-source literal extraction remains unimplemented; retained model
review timeouts are unresolved.

The campaign-choice module and V8/V9 cards remain draft/unqualified. There are no
dedicated campaign-choice regression tests in this baseline; broad passing checks do
not certify aggregate authorization correctness. Never use the drafts as approval or
dispatch authority. Do not execute their builders, replay expired windows or infer
new collection permission from retention in Git.

New R2 feature direction: source revision chains and previous/next scoped change
assessment, preserving missing/ambiguous ancestry and unaffected claims. Keep the
four-source coverage/reference gates and reserved-access prerequisites unchanged.
