"""Prepare saved selected views without parent reads, collection, model calls or enqueue."""

import json
import time
from pathlib import Path

from saferev.source_views import admission
from saferev.source_views.admission import AdmittedView
from saferev.source_views.packet import prepare_admitted_packet

OUT = Path(__file__).resolve().parent


def forbidden(*args, **kwargs):
    raise AssertionError('Original parent must never be reopened for packet preparation')


def main():
    if (OUT / 'prepared_real.json').exists():
        raise ValueError('Saved preparation exists; inspect before repeating verification')
    admission.bind_capture = forbidden
    inputs = [
        AdmittedView.model_validate_json(
            (OUT.parent / 'wzdx_real_views_v1' / f'view_{i}_admitted.json').read_bytes()
        )
        for i in (1, 2)
    ]
    started = time.monotonic()
    prepared = prepare_admitted_packet(*inputs)
    elapsed = time.monotonic() - started
    (OUT / 'prepared_real.json').write_text(prepared.model_dump_json(indent=2) + '\n')
    summary = {
        'elapsed_seconds': elapsed,
        'status': prepared.status,
        'pair_eligibility': prepared.draft.pair_eligibility,
        'annotation_input_status': prepared.draft.annotation_input_status,
        'compact_annotation_characters': prepared.draft.compact_annotation_characters,
        'prior_claims': len(prepared.draft.packet.prior_claims),
        'current_claims': len(prepared.draft.current_extraction.claims),
        'prior_deferred': prepared.draft.prior_deferred,
        'current_deferred': prepared.draft.current_deferred,
        'ancestry': prepared.draft.packet.context.older_context_status,
        'original_parent_reopens': 0,
        'model_calls': 0,
        'registry_writes': 0,
        'worker_enqueue': False,
        'model_dispatch_authorized': False,
        'execution_authorized': False,
    }
    (OUT / 'real_summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    print(json.dumps(summary), flush=True)


if __name__ == '__main__':
    main()
