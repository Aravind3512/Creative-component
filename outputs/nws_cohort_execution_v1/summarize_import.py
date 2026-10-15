"""Fixed-code structural counts from audited attempt reports; no source text output."""
import hashlib
import json
import re
from collections import Counter
from pathlib import Path

from saferev.group_registry import Access, GroupRegistry

RUN = Path('outputs/nws_cohort_runs/seq3-nws-conservative-import-20261015-v1')
OUT = Path('outputs/nws_cohort_execution_v1')

if __name__ == '__main__':
    paths = sorted(RUN.glob('attempt_*.json'))
    pins = {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    registry = GroupRegistry(Path('data/collection_registry_v1/events.jsonl'))
    head = registry.record_access(
        Access(record_ids=[], material_paths_hashes=pins, kind='STRUCTURAL',
               purpose='Aggregate fixed source/context codes from audited NWS reports only',
               allowed_split='structural only', decision='ALLOWED'),
        actor='SEQ3', role='nws_import_summary', session='seq3-nws-summary-20261015-v1',
    )
    issues: Counter[str] = Counter()
    gaps: Counter[str] = Counter()
    ready = 0
    nodes = 0
    for path in paths:
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != pins[str(path)]:
            raise ValueError('Attempt report changed during summary')
        report = json.loads(raw)
        for field, counts in [('issues', issues), ('context_gaps', gaps)]:
            for code in report[field]:
                key = code if re.fullmatch(r'[A-Z][A-Z_0-9]*', code) else 'PATH_OR_DETAIL_OMITTED'
                counts[key] += 1
        if report['node'] is not None:
            nodes += 1
            ready += int(report['node']['version']['source_policy_ready'])
    if hashlib.sha256(registry.path.read_bytes()).hexdigest() != head:
        raise ValueError('Registry changed during metadata summary')
    summary = dict(status='AUDITED_NWS_IMPORT_FIXED_CODE_SUMMARY', attempts=len(paths),
                   nodes=nodes, source_policy_ready_nodes=ready,
                   hard_issue_counts=dict(sorted(issues.items())),
                   context_gap_counts=dict(sorted(gaps.items())),
                   registry_snapshot_sha256=head, new_real_pair_credit=0,
                   source_meaning_inspected=False, new_network_model_claim_calls=0)
    with (OUT / 'summary.json').open('x') as handle:
        json.dump(summary, handle, indent=2)
        handle.write('\n')
    print(json.dumps(summary))
