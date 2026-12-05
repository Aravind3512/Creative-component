"""Private raw/intake/ledger handoff; no collection, inference, retry or deployment.

Callers must first admit their finite source/transfer campaign. These operations do
not create a scheduler, claim a batch, apply a model result or grant research access.
"""

import hashlib
import json
import os
from contextlib import suppress
from pathlib import Path

import httpx

from saferev.claim_contract import ContractModel
from saferev.operations.collection import MAX_MANIFEST_BYTES, PreparedBatch, validate_batch
from saferev.operations.contracts import Observation
from saferev.operations.domain import verify_raw_observation
from saferev.operations.intake import HostedIntake, IntakeLease, IntakeReceipt, binding_digest
from saferev.operations.operator import operator_headers
from saferev.operations.postgres import PostgresStore, TransferReceipt
from saferev.operations.vault import VaultReceipt, put_raw, read_raw


class RetainedSource(ContractModel):
    vault: VaultReceipt
    intake: IntakeReceipt


def retain_source(
    observation: Observation,
    raw: bytes,
    url: str,
    service_key: str,
    *,
    client: httpx.Client | None = None,
) -> RetainedSource:
    """Reparse before any write; verify private bytes before enqueueing one version.

    A failure after upload leaves its immutable private object available for operator
    inspection; never delete it, fabricate a receipt or retry a lost acknowledgment.
    The caller retains returned receipts in its admitted campaign evidence.
    """
    observation = verify_raw_observation(observation, raw)
    vault = put_raw(raw, url, service_key, client=client)
    intake = HostedIntake(url, service_key, client=client).enqueue(observation, vault.blob)
    return RetainedSource(vault=vault, intake=intake)


def transfer_source(
    item: IntakeLease,
    store: PostgresStore,
    url: str,
    service_key: str,
    *,
    client: httpx.Client | None = None,
) -> TransferReceipt:
    """Read-verify one leased object, then atomically transfer its retained source.

    Failure leaves the source/intake row retained. No automatic release, new claim,
    model call or retry occurs; database lease/receipt guards decide ownership.
    """
    item = IntakeLease.model_validate(item)
    raw = read_raw(item.blob, url, service_key, client=client)
    return store.ingest_intake(item, raw)


class PreparedIntake(ContractModel):
    selector: str
    receipt: IntakeReceipt


class RetainedBatch(ContractModel):
    manifest: VaultReceipt
    objects: list[VaultReceipt]
    intakes: list[PreparedIntake]


def retain_prepared_batch(
    batch: PreparedBatch,
    url: str,
    service_key: str,
    *,
    journal: Path,
    client: httpx.Client | None = None,
) -> RetainedBatch:
    """Retain a bounded carrier/provenance bundle before enqueueing selected versions.

    The exclusive, fsynced private journal preserves partial progress and uncertain
    acknowledgments. No replay/cleanup is automatic. This never authorizes a source
    campaign; its caller must account for all Storage and RPC requests first.
    """
    batch = validate_batch(batch)
    data = batch.manifest.model_dump_json(indent=2).encode()
    if len(data) > MAX_MANIFEST_BYTES:
        raise ValueError("Prepared manifest byte bound exceeded")
    # Validate operator destination before creating even a local transfer journal.
    operator_headers(url, service_key)
    with journal.open("x") as handle:

        def event(value: dict[str, object]) -> None:
            handle.write(json.dumps(value, sort_keys=True) + "\n")
            handle.flush()
            os.fsync(handle.fileno())

        event(
            {
                "event": "STARTED",
                "manifest_sha256": hashlib.sha256(data).hexdigest(),
                "object_count": len(batch.objects),
                "source_count": len(batch.manifest.rows),
            }
        )
        objects: list[VaultReceipt] = []
        intakes: list[PreparedIntake] = []
        try:
            for sha, raw in sorted(batch.objects.items()):
                event({"event": "OBJECT_PENDING", "sha256": sha})
                receipt = put_raw(raw, url, service_key, client=client)
                objects.append(receipt)
                event({"event": "OBJECT_RETAINED", "receipt": receipt.model_dump(mode="json")})
            event({"event": "MANIFEST_PENDING", "sha256": hashlib.sha256(data).hexdigest()})
            manifest = put_raw(data, url, service_key, client=client)
            event({"event": "MANIFEST_RETAINED", "receipt": manifest.model_dump(mode="json")})
            intake = HostedIntake(url, service_key, client=client)
            for row in batch.manifest.rows:
                if row.status != "PREPARED":
                    continue
                if row.observation is None or row.raw is None:
                    raise ValueError("Prepared version lacks exact source binding")
                event(
                    {
                        "event": "INTAKE_PENDING",
                        "selector": row.selector,
                        "binding_sha256": binding_digest(row.observation, row.raw),
                    }
                )
                retained = PreparedIntake(
                    selector=row.selector, receipt=intake.enqueue(row.observation, row.raw)
                )
                intakes.append(retained)
                event({"event": "INTAKE_RETAINED", "receipt": retained.model_dump(mode="json")})
            result = RetainedBatch(manifest=manifest, objects=objects, intakes=intakes)
            event({"event": "COMPLETE", "receipt": result.model_dump(mode="json")})
            return result
        except BaseException as error:
            # Do not replace an original/uncertain network failure if its final
            # bookkeeping also fails. No exception prose/credentials enter the log.
            with suppress(Exception):
                event({"event": "INTERRUPTED", "error_type": type(error).__name__})
            raise
