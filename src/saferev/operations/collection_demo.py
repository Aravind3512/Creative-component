"""Authored carrier-to-catalog walkthrough; never actual collection or inference."""

import json
from datetime import UTC, datetime
from pathlib import Path

from saferev.operations.collection import NwsBody, PreparedBatch, prepare_batch, write_bundle
from saferev.operations.contracts import FAMILIES, Family
from saferev.operations.demo import authored_source
from saferev.operations.publication import write_snapshot
from saferev.operations.store import OperationalStore
from saferev.operations.worker import AuthoredControl, process_item


def authored_batch(family: Family, version: int) -> PreparedBatch:
    observation, raw = authored_source(family, version)
    bodies: tuple[NwsBody, ...] = ()
    if family == "NWS":
        url = "https://api.weather.gov/alerts/" + observation.native_id
        raw_index = json.dumps(
            {
                "type": "FeatureCollection",
                "features": [
                    {
                        "id": url,
                        "properties": {
                            "id": observation.native_id,
                            "sender": observation.provider,
                            "sent": observation.source_time.isoformat(),
                        },
                    }
                ],
            }
        ).encode()
        bodies = (NwsBody(url=url, raw=raw, collected_at=observation.collected_at),)
        raw = raw_index
    elif family == "IPAWS":
        raw = json.dumps({"IpawsArchivedAlerts": [{"originalMessage": raw.decode()}]}).encode()
    return prepare_batch(family, raw, observation.collected_at, nws_bodies=bodies, authored=True)


def run_collection_demo(destination: Path) -> dict[str, object]:
    destination.mkdir(parents=True, exist_ok=False)
    store = OperationalStore.create(destination / "operational.sqlite")
    manifests: list[str] = []
    for version in (1, 2):
        for family in FAMILIES:
            batch = authored_batch(family, version)
            manifest = write_bundle(batch, destination / f"{family.lower()}-{version}")
            manifests.append(str(manifest.relative_to(destination)))
            for row in batch.manifest.rows:
                if row.status != "PREPARED" or row.observation is None:
                    raise ValueError("Authored collection example did not prepare")
                store.ingest(row.observation)
        while item := store.claim(datetime.now(UTC)):
            process_item(store, item, AuthoredControl(), allow_apply=True)
    snapshot = store.snapshot(datetime.now(UTC))
    write_snapshot(snapshot, destination / "public.json")
    report: dict[str, object] = {
        "status": "AUTHORED_SOFTWARE_CONTROL",
        "bundles": manifests,
        "versions": len(snapshot.records),
        "actual_collection_requests": 0,
        "actual_model_calls": 0,
        "deployment": "NOT_ACTIVATED",
        "public_projection": "public.json",
    }
    with (destination / "report.json").open("x") as handle:
        json.dump(report, handle, indent=2)
        handle.write("\n")
    return report
