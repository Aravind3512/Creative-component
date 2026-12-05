# Four-predicate WZDx mapping and read-only UI

source_views/domain.py maps only vehicle_impact, event_status, scheduled_start and
scheduled_end from one selected feature per observation. Enum definitions come from
the pinned local4.0schema. Schedule values include explicit accuracy and normalized
UTC instant; source strings/quotes remain retained. Geography uses exact GeoJSON
identity, affected scope uses declared roads/direction. Claim.active means asserted
claim presence, not an active road event. Applicability stays UNKNOWN: schedule dates
are values, never guessed assertion validity, reopening or deactivation.

Source documents bind DERIVED byte hashes; original parent hashes are retained
separately. Full selected evidence and indexed quotation fields are available; every
claim quote is validated. Missing/unknown/unsupported fields defer rather than infer
from text/schedule. Mapping/schema/policy/contract hashes bind the implementation.

Observation inputs are sorted by pinned original capture finish times. The existing
WZDx policy then assesses source clocks/content/context. These policy inputs are
SELECTED_FEATURE_DERIVATIONS bound through parent-receipt/derivation custody, not new
full-feed captures. Endpoint/stream/origin changes, scope drift, tied/regressed clocks
and missing observation order defer correspondence. Ancestry/intermediate versions
remain UNKNOWN. Candidate field preservation/change is mechanical, not entailment
or model accuracy, and adds zero eligible-pair quota. Historical authored comparison
API remains authored-only; ResearchPacket and guarded replay are unchanged.

UI Development fields loads only after an explicit click. Current admitted provenance
and exact capture receipts are checked, parent raw bodies are not reopened. Session
reuse is invalidated by registry/input/receipt/source/schema byte changes. Errors
show type only, withholding untrusted error/source text. No LLM call/execution.

Eight authored reports here are development examples, NOT the frozen study cases.
Latest focused23tests/4.38s including Streamlit; full1033passed/30.06s; Ruff and strict
Mypy92files pass. Prior failed lint/type-check logs retained; final *_complete logs
are authoritative. Real saved-view UI inspection follows checkpointing.
