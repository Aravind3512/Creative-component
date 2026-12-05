# Step 2.4 — Recomputed source acceptance and closed-cohort membership

Implemented production boundaries; only temporary synthetic transactions were run.
Step 2.4 remains open for the pinned live collection contract and actual intake gate.
No live capture, real reservation, eligible pair, model call or reference was made.

source_acceptance.py rebinds original capture bytes and recomputes CAP schema/fields/
IPAWS context, GTFS explicit static compatibility/policy, and WZDx schema/policy.
A source check passing does not grant membership, semantic access or quota credit.
NWS index-only records, unknown IPAWS context, invalid clocks/schema and unresolved
WZDx related-event membership remain excluded. Caller-supplied success reports or
edited node flags are not accepted as source proof.

membership.py requires a hashed card with all implementation/protocol dependencies,
complete attempt IDs, capture config/database pins and the complete prior metadata
index. It holds the capture lock shared, requires the capture window to have ended,
retains every attempt's policy report, screens old and new metadata, and commits
through the original v1 assignment algorithm under a registry digest guard. It
writes a new complete metadata index, pending/result/failure receipts and screening
evidence without overwriting a prior run. An interrupted post-commit index write
requires explicit recovery; old logs/assignments remain and an incomplete index
cannot be used for another transaction.

Before first GTFS assignment, source identity is enriched to the pinned tuple
(dataset_id, ZIP SHA256, entity_id, content SHA256); the separate static version
field preserves the declared feed_version. Seven-field v1 encoding, component
bytes and salt/parity are unchanged. Existing registered identities are never
rewritten. Redundant ID/scope suspicion between two policy-accepted versions of a
bound series can be resolved mechanically; native clock conflicts are never erased.
Existing old/old link decisions remain retained. Missing CAP references quarantine.

One existing working module, group_registry.py, changed intentionally: optional
expected-registry digest checked inside its write lock, indexed component links,
and fewer unnecessary component builds for structural access. Its exact parent and
new hashes plus a reversible patch are retained. No frozen assignment encoding,
source-policy/evaluation protocol, worker, pilot, source data or saved report changed.
The legacy 864-component accounting reproduces unchanged (609 quarantined, 255 dev).

Eight source-policy and seven transaction tests cover the new integration risks;
existing decoder and registry tests supply detailed boundaries. Full suite: 595 pass
in 15.71s; Ruff no-cache and strict Mypy (48 files) pass. 497 baseline files unchanged,
with the single intentional working-module edit recorded. Saved reports and frozen
pilot reproduce. Existing Streamlit AppTests are included; no UI changed.

Next pin the bounded live cohort and verify interruption/partial-response retention
before any actual intake. Capture remains structural-only; unknown static context,
WZDx tied clocks, incomplete membership and exposure overlap cannot become reserved
coverage. Reserved references retain the future method/input-transform freeze gate.
