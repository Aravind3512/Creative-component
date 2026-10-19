# Approved short-response experiment — terminal result

**FAILED_STOPPED. Do not resume or reuse unused slots.** The direct user approval
and exact proposal hash are in approval.json. The frozen runner/configuration,
packets and original database backup were checkpointed at commit 119ad3d before
applying the additive ledger amendment or dispatching inference.

One new annotation call ran. It returned complete JSON in 82.33 seconds at the
gateway (82.89 seconds for the case), using 1,924 observed prompt tokens and 96
observed generated tokens. The response respected the short schema and ended with
`done:true` / `done_reason:stop`; this call did not exhaust its output limit.

The model selected APPLY/REPLACE for identical structural claim content. The unchanged
host contract rejected it: “REPLACE requires changed content; use CONFIRM for new
support.” No rewriting, repair, retry or verification call occurred. Case 2 was not
dispatched. Both isolated catalogs and every prior table/row were preserved.
`summary.json` distinguishes schema validity from a valid scoped assessment.

This is one controlled no-change failure under this exact input/runtime. It is not
an independent accuracy estimate or a general conclusion about the model. The
required two-case/two-stage qualification gate did not pass; the study remains
blocked. Cumulative reservations: 8 qualification, 0 study; approved ceilings remain
11 qualification / 93 study / 104 total. Remaining capacity grants no new experiment.

Raw envelope retained before parsing in the existing SQLite store and copied exactly
to case_1_raw_response.json. Backend done:true and idle-slot log establish completion;
the temporary owned server and its model process were stopped. Loaded-model metadata
reported context 4,096 and 3,175,339,786 bytes of model memory; this is not whole-process
peak RAM. `summarize.py` reproduces the host rejection and preservation checks offline
without inference. Original and prior failed protocols are unchanged.

Software checks before dispatch: 23 focused tests / 3.10s, full 1,043 / 30.59s,
Ruff no-cache and strict Mypy (93 files) pass. Four new deterministic tests cover
immutable amendments, original rows, fixed ordering, failure stop, no resampling,
configuration restrictions and unresolved-backend rejection. They establish software
controls, not model accuracy. Exact runtime source is available at the frozen commit;
no shared parser/native/worker changes invalidated the real-view custody pins.

Next authorized work: versioned domain packet/workflow integration, retaining real
admission, applicability, ancestry and replay guards. No additional inference is
authorized by this result. Original research targets and week-one gates stay open.
