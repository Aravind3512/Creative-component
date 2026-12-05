"""Single-use pinned offline NWS import; never retries a retained run folder."""
import hashlib
import json
from pathlib import Path

from saferev.group_registry import GroupRegistry
from saferev.nws_cohort import ingest_nws_cohort

CARD = Path('outputs/nws_cohort_v1/actual_cohort_card_v5.json')
PIN = 'ad280cdd02acfba7a057c298409ee5ea405730e063af0375978dcaa4df2fa3c3'
RUN = Path('outputs/nws_cohort_runs/seq3-nws-conservative-import-20261015-v1')

if __name__ == '__main__':
    if RUN.exists():
        raise SystemExit('Retained run exists: inspect ledger and receipts; no automatic retry')
    assert hashlib.sha256(CARD.read_bytes()).hexdigest() == PIN
    card = json.loads(CARD.read_bytes())
    for name, digest in card['dependency_hashes'].items():
        assert hashlib.sha256(Path(name).read_bytes()).hexdigest() == digest, name
    print('Starting single-use offline conservative import; no source text emitted', flush=True)
    result = ingest_nws_cohort(
        CARD, expected_card_sha256=PIN,
        registry=GroupRegistry(Path('data/collection_registry_v1/events.jsonl')),
        run_folder=RUN, actor='SEQ3', session='seq3-nws-conservative-import-20261015-v1',
    )
    print(json.dumps({key: result[key] for key in
        ('status', 'attempts', 'new_link_events') if key in result}), flush=True)
