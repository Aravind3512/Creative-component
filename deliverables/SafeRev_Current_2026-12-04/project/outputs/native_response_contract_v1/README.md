# Offline short native response contract

model_runtime/response_contract.py adds a wrapper over the unchanged provider/worker
interface. Reason and review limitations max80characters; at most4supplied claims/
references and160characters per supplied ID. Target/candidate enums come only from
input IDs, never reference answers; all decisions/verdicts remain available.
Send constrained schema to the provider, then independently validate returned JSON.
No repair, trimming, retries, source truncation or hidden calls. Raw bytes are
retained by the existing gateway/store before parse/post-validation.

Offline tests use mock transports/deterministic gateways, including oversized
returned explanation rejection and old-worker two-stage integration. These are not
qwen qualification. Live decoder enforcement and fit under256tokens remain unknown.
Shared research_model/native/worker files are unchanged; admitted-view custody pins
remain valid. New wrapper configuration explicitly pins response contract/code.

protocol_proposal.json contains exact two prior packets and narrowed schemas. It is
PROPOSED, not dispatch authority or a budget amendment. Seven real qualification
reservations remain, study0. Proposed11/93/104requires explicit approval and a tested
additive ledger amendment, followed by final configuration re-pin before calls.
No server started or model call dispatched.

Initial 21 focused / 1.69s, 1038 full / 29.15s, Ruff and strict Mypy93files pass. Initial
Mypy schema-object indexing error was resolved by copying the known typed native
schema; failed initial log retained. Five new tests are offline software evidence.

Final review corrected the operation bound to the sum of input inventories, so
disjoint removal and addition remain expressible. Six offline tests; final 22 focused
/ 1.78s, 1039 full / 28.68s, Ruff and strict Mypy (93 files) pass. Initial evidence
and a pre-collection command filename error remain retained. No model calls.
