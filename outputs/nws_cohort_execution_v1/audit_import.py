"""Audit a retained single-use import without reparsing source meaning or retrying it."""
import hashlib
import json
from pathlib import Path

from saferev.group_registry import GroupRegistry
from saferev.nws_cohort_audit import audit_nws_import

CARD = Path('outputs/nws_cohort_v1/actual_cohort_card_v5.json')
CARD_PIN = 'ad280cdd02acfba7a057c298409ee5ea405730e063af0375978dcaa4df2fa3c3'
RUN = Path('outputs/nws_cohort_runs/seq3-nws-conservative-import-20261015-v1')
OUT = Path('outputs/nws_cohort_execution_v1')

if __name__ == '__main__':
    result_pin = hashlib.sha256((RUN / 'result.json').read_bytes()).hexdigest()
    with (OUT / 'result_pin.json').open('x') as handle:
        json.dump({'card_sha256': CARD_PIN, 'result_sha256': result_pin}, handle, indent=2)
        handle.write('\n')
    audit = audit_nws_import(
        RUN, card_path=CARD, expected_card_sha256=CARD_PIN,
        expected_result_sha256=result_pin,
        registry=GroupRegistry(Path('data/collection_registry_v1/events.jsonl')),
        actor='SEQ3', session='seq3-nws-conservative-import-audit-20261015-v1',
    )
    with (OUT / 'audit.json').open('x') as handle:
        handle.write(audit.model_dump_json(indent=2) + '\n')
    print(audit.model_dump_json(), flush=True)
