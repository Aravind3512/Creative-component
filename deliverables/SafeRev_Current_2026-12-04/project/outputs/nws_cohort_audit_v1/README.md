# Step2.5 read-only verification after conservative NWS import

`audit_nws_import` in src/saferev/nws_cohort_audit.py takes external card/result
pins, a completed run folder and the registry. It logs structural access before
reading metadata or hashing source material. No source text is interpreted, no
index repaired and no record reimported. No eligibility or semantic access granted.

The auditor finds the exact retained registry prefix digest of the saved commit,
validates the chain, and allows only structural ACCESS events after that snapshot.
Later VERSION/LINK/CONTEXT/ASSIGNMENT or nonstructural access events require a new
current-state audit. A unique precommit cohort proof audit must bind the same card
and required controller/index/dependency pins. Every retained proof is hashed.
Published index hash and exact registry coverage, every attempt report and imported
version, delta link/assignment counts and all zero-eligibility counters are checked.
Final audit CAS rejects concurrent writers. Returned registry digest is that audit
snapshot; it does not promise that later files/state remain unchanged.

Missing result/index/report, changed raw proof, mismatched external pin or counter,
stale membership and concurrent writers fail explicitly. The auditor never treats
missing publication as proof that no ledger commit occurred. Inspect partial receipts
and ledger before recovery; no automatic repair/reimport is implemented. Repeated
structural audits are supported without changing source records or run contents.

Eight authored integration cases cover success/repeated audit, raw/attempt/index/
result damage, later version events, saved false counters even with an updated
file pin, and a writer during proof hashing. Final667tests/8focused, Ruff, strict
Mypy52files, frozen pilot and saved in-memory reproduction pass; see verification.json.
Existing AppTests included. No UI change/new server/browser/platform/install or
independent Astra review claim. Actual cohort import/audit remains unexecuted until
its window closes. Existing v2 import-card/dependency pins remain unchanged.
