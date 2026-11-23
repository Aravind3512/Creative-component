"""Private raw/intake/ledger handoff; no collection, inference, retry or deployment.

Callers must first admit their finite source/transfer campaign. These operations do
not create a scheduler, claim a batch, apply a model result or grant research access.
"""

import httpx

from saferev.claim_contract import ContractModel
from saferev.operations.contracts import Observation
from saferev.operations.domain import verify_raw_observation
from saferev.operations.intake import HostedIntake, IntakeLease, IntakeReceipt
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
