"""Build a source-only projection from the existing certified development pair.
No inference, live fetching, qualification override or operational state mutation.
Run with the original (V1 or V2) SafeRev environment, not the V3 patched model contract.
"""
import argparse
import hashlib
from datetime import UTC, datetime
from pathlib import Path

EXPECTED_CERT = '03e69083c283865048a3a757e1af8c06fd7ede699f3d59f6cb4d88538697855c'
EXPECTED_PACKET = '35fac266e33889d052df53b34024385c4bf3878e33d1ebe4c55c6f6f2be9929d'


def build(bundle: Path, destination: Path) -> None:
    from saferev.operations.finite_model import FiniteDemoPlan
    from saferev.operations.finite_demo import read_certified_pair
    from saferev.operations.contracts import PublicSnapshot, PublishedRecord
    from saferev.operations.publication import write_snapshot, read_snapshot
    from saferev.research_contract import digest
    # Plan is used ONLY for the existing source certificate binding; no admission,
    # model call, or expired execution authority is asserted.
    plan = FiniteDemoPlan.model_validate_json((bundle / 'plan.json').read_bytes())
    if plan.pair_certificate_sha256 != EXPECTED_CERT or plan.pair_packet_sha256 != EXPECTED_PACKET:
        raise ValueError('Wrong development pair pins')
    pair = read_certified_pair(plan, bundle / 'certificate.json', bundle / 'prepared_real.json')
    records = []
    for obs, raw in pair:
        if obs.material != 'OPERATIONAL_CAPTURE' or obs.family != 'WZDX' or obs.blockers:
            raise ValueError('Expected certified real unblocked WZDx pair')
        records.append(PublishedRecord(
            job_id=digest(['SOURCE_ONLY_DEVELOPMENT', obs.raw_sha256, obs.native_key, obs.source_time.isoformat()]),
            entity_key=obs.native_key, family=obs.family, native_id=obs.native_id,
            lifecycle=obs.lifecycle, headline=obs.headline, source_url=obs.source_url,
            source_time=obs.source_time, collected_at=obs.collected_at, analyzed_at=None,
            archived=obs.archived, material=obs.material, status='PENDING', scope=obs.scope,
            source_fields=obs.fields, prior={}, recorded={}, changed=[], preserved=[], deferred=[],
            reason='Certified historical development capture; no model or guarded state decision.',
            verification=None, verification_reason=None))
    if len(records) != 2 or len({r.job_id for r in records}) != 2:
        raise ValueError('Expected two distinct source versions')
    snapshot = PublicSnapshot(generated_at=datetime.now(UTC), records=records,
                              total_records=2, qualification='NOT_QUALIFIED', study_status='NOT_RUN')
    write_snapshot(snapshot, destination)
    if read_snapshot(destination) != snapshot:
        raise ValueError('Readback mismatch')
    print('SOURCE ONLY — NOT QUALIFIED; two certified historical WZDx versions')
    print('File:', destination, 'SHA256:', hashlib.sha256(destination.read_bytes()).hexdigest())
    print('Review the public fields and disclosure permission before publishing; no raw files or private evidence.')

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bundle', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    build(args.bundle.resolve(strict=True), args.output.resolve())
