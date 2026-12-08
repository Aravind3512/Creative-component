# Implementation task specification: SafeRev monitoring reliability

Goal: restore a trustworthy visible monitoring workflow, independently of qualified AI research results. Start from actual workflow logs and retained observations, not synthetic success data.

Requirements:
1. Inspect latest GitHub branches, workflow job results, observation counts and timestamp. Confirm the exact deployment entrypoint; keep original four source families only.
2. Use a bounded, validated read of the observation branch. Separate remote, operator file and dated fallback origins. Fallback may contain only previously published sanitized public data and must not assert current activity. Do not silently replace failed reads with empty data.
3. Surface source monitoring on the homepage and System status even when research publication is empty or unavailable. Show source-specific retrieval status, checked timestamps, retained sample counts, coverage limitations and links to workflow and worklog. Preserve independent research qualification.
4. Keep stable selection during refresh. Distinguish current sample, earlier retained versions, archive, unknown/stale, cancellation, declared display periods and weather message expiration. No absence-based resolution. Treat source timing metadata according to its protocol.
5. Record bounded rejection categories without publishing raw error text, private records or credentials. Do not relax a safety bound to hide a parser failure. Do not overstate geographic coverage or infer status when source values are missing.
6. Regression: exact published bootstrap loads; mocked transport failure is labeled; populated Streamlit navigation, source and status filters, record selection, workflow summary; monitor classification and rejection tests. Run tests on the exact collector commit before publishing. Keep original operational and research safeguards.
7. Review against source docs, deployment logs, subsequent collection runs and actual hosted browser behavior. Report partial results and blockers. No additional cost, no GPU job, no model/API call. Keep one canonical repository. Do not alter research study results.
