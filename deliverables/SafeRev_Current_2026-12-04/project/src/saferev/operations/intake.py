"""Private hosted intake queue adapter; leases never authorize model execution.

No cloud calls occur on import or construction. Migration/activation and finite
transfer/source admission remain external operator responsibilities.
"""

from typing import Literal, Self

import httpx
from pydantic import UUID4, AwareDatetime, Field, StrictBool, StrictInt, model_validator

from saferev.bounded_http import response_chunks
from saferev.claim_contract import Checksum, ContractModel
from saferev.operations.contracts import Observation
from saferev.operations.operator import operator_headers
from saferev.operations.vault import BlobRef
from saferev.research_contract import canonical, digest
from saferev.research_model import parse_json


def binding_digest(observation: Observation, blob: BlobRef) -> str:
    observation = Observation.model_validate(observation)
    blob = BlobRef.model_validate(blob)
    if observation.raw_sha256 != blob.sha256:
        raise ValueError("Intake source does not bind the retained raw object")
    return digest(
        {
            "observation": observation.model_dump(mode="json", exclude={"collected_at"}),
            "blob": blob.model_dump(mode="json"),
        }
    )


class IntakeReceipt(ContractModel):
    id: Checksum
    binding_sha256: Checksum
    duplicate: StrictBool
    status: Literal["PENDING", "LEASED", "TRANSFERRED"]
    seen_count: StrictInt = Field(ge=1)
    last_collected_at: AwareDatetime


class IntakeLease(ContractModel):
    id: Checksum
    observation: Observation
    blob: BlobRef
    binding_sha256: Checksum
    lease: UUID4
    expires_at: AwareDatetime
    execution_authorized: Literal[False] = False

    @model_validator(mode="after")
    def exact_binding(self) -> Self:
        if self.binding_sha256 != binding_digest(self.observation, self.blob):
            raise ValueError("Claimed source differs from retained binding")
        return self


class IntakeStatus(ContractModel):
    id: Checksum
    status: Literal["PENDING", "LEASED", "TRANSFERRED"]
    seen_count: StrictInt = Field(ge=1)
    last_collected_at: AwareDatetime
    expires_at: AwareDatetime | None


class HostedIntake:
    """Service-only transport for retained observations, not the execution ledger."""

    def __init__(self, url: str, service_key: str, *, client: httpx.Client | None = None) -> None:
        self._headers = operator_headers(url, service_key)
        self._url = url
        self._client = client

    def _rpc(self, name: str, payload: dict[str, object], limit: int = 10_000) -> object:
        body = canonical(payload)
        if len(body) > 500_000:
            raise ValueError("Intake request exceeds byte bound")
        owned = self._client is None
        active = self._client or httpx.Client(trust_env=False, follow_redirects=False, timeout=10)
        try:
            with active.stream(
                "POST",
                self._url + "/rest/v1/rpc/saferev_" + name + "_intake_v1",
                headers={**self._headers, "Content-Type": "application/json"},
                content=body,
                timeout=10,
                follow_redirects=False,
            ) as response:
                raw = b"".join(response_chunks(response, limit))
                response.raise_for_status()
            return parse_json(raw.decode())
        finally:
            if owned:
                active.close()

    def enqueue(self, observation: Observation, blob: BlobRef) -> IntakeReceipt:
        observation = Observation.model_validate(observation)
        blob = BlobRef.model_validate(blob)
        binding = binding_digest(observation, blob)
        receipt = IntakeReceipt.model_validate(
            self._rpc(
                "enqueue",
                {
                    "p_observation": observation.model_dump(mode="json"),
                    "p_blob": blob.model_dump(mode="json"),
                    "p_binding": binding,
                },
            )
        )
        if receipt.binding_sha256 != binding:
            raise ValueError("Intake receipt does not acknowledge the exact source binding")
        return receipt

    def claim(self, *, limit: int = 20) -> list[IntakeLease]:
        if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 20:
            raise ValueError("Intake claim requires one to twenty versions")
        value = self._rpc("claim", {"p_limit": limit}, 10_000_000)
        if not isinstance(value, list) or len(value) > limit:
            raise ValueError("Invalid or oversized intake claim")
        leases = [IntakeLease.model_validate(item) for item in value]
        if len({item.id for item in leases}) != len(leases):
            raise ValueError("Duplicate intake leases in response")
        return leases

    def release(self, item: IntakeLease) -> None:
        item = IntakeLease.model_validate(item)
        value = self._rpc("release", {"p_id": item.id, "p_lease": str(item.lease)})
        if not isinstance(value, dict) or value != {"released": item.id}:
            raise ValueError("Release did not acknowledge the exact intake record")

    def inspect(self, identifier: str) -> IntakeStatus:
        # UUID leases and SHA256 identifiers are separate concepts.
        if len(identifier) != 64 or any(c not in "0123456789abcdef" for c in identifier):
            raise ValueError("Expected an intake SHA256 identifier")
        value = IntakeStatus.model_validate(self._rpc("inspect", {"p_id": identifier}))
        if value.id != identifier:
            raise ValueError("Inspection returned a different intake record")
        return value
