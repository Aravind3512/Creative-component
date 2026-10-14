# NWS pending admission marker correction

The separate attachment assessment formerly added COMPLETE_COHORT_ACCEPTANCE_REQUIRED
as a blocking reason. The existing context-resolution rules only allow named pending
context prefixes to be removed; this bare marker was unintentionally permanent.
No actual NWS body import had occurred, so no saved real record is rewritten.

Use the existing MEMBERSHIP_CHECK_PENDING: prefix for this pending-admission reason.
The node remains source-policy-unready and unresolved; no automatic readiness,
assignment or quota credit. Actual CAP identity/clock/schema failures remain separate
protected reasons. No context-rule allowlist, frozen assignment bytes or source data
change. Authored regressions prove that pending context can be cleared under the
existing resolution contract while a URI/CAP identity failure cannot be erased.

Final12focusedtests/679fulltests, Ruff, strictMypy53files, frozenpilot and saved
in-memory packet/replay/CAP reproduction pass. Existing AppTests included. No new
UI/server/browser/install/platform/independent Astra review claim. Original source
bytes and patch retained. Current import card is outputs/nws_cohort_v1/
actual_cohort_card_v4.json with its separate pin; older v1–v3 cards remain stale and
unexecuted. V4 still waits for00:00UTC October15(7pmChicago October14). No new GET.

Updated user instructions require the installed codebase-memory skill for structural
exploration. Skill read; graph MCP tools were not exposed in this chat. This bounded
fix uses the already-established exact source paths and tests, with no graph claim.
