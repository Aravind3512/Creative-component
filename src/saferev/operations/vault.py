"""Content-addressed private raw bytes; no collector, bucket creation or public URLs.

Callers must admit a finite approved transfer campaign before invoking these APIs.
One new object uses at most one POST and two GETs; no write is retried automatically.
"""

import hashlib
from typing import Final, Literal

import httpx
from pydantic import Field, StrictInt

from saferev.bounded_http import response_chunks
from saferev.claim_contract import Checksum, ContractModel
from saferev.operations.operator import operator_headers
from saferev.research_model import parse_json

MAX_RAW_BYTES = 20_000_000
BUCKET: Final = "saferev-raw-v1"


class BlobRef(ContractModel):
    bucket: Literal["saferev-raw-v1"] = BUCKET
    sha256: Checksum
    size: StrictInt = Field(ge=0, le=MAX_RAW_BYTES)

    def object_path(self) -> str:
        return f"{self.bucket}/sha256/{self.sha256[:2]}/{self.sha256}"


class VaultReceipt(ContractModel):
    blob: BlobRef
    outcome: Literal["CREATED_AND_VERIFIED", "EXISTING_VERIFIED", "CONFLICT_VERIFIED"]
    upload_status: StrictInt | None


def _read(
    client: httpx.Client, url: str, headers: dict[str, str], ref: BlobRef, *, missing_ok: bool
) -> bytes | None:
    with client.stream(
        "GET",
        url + "/storage/v1/object/" + ref.object_path(),
        headers=headers,
        timeout=30,
        follow_redirects=False,
    ) as response:
        if response.status_code == 404 and missing_ok:
            # A hidden/missing bucket is not provisioned here; any following POST
            # still requires the existing bucket and actual operator authorization.
            return None
        response.raise_for_status()
        raw = b"".join(response_chunks(response, ref.size))
    if len(raw) != ref.size or hashlib.sha256(raw).hexdigest() != ref.sha256:
        raise ValueError("Private raw object differs from its exact content binding")
    return raw


def read_raw(
    ref: BlobRef, url: str, service_key: str, *, client: httpx.Client | None = None
) -> bytes:
    ref = BlobRef.model_validate(ref)
    headers = operator_headers(url, service_key)
    owned = client is None
    active = client or httpx.Client(trust_env=False, follow_redirects=False, timeout=30)
    try:
        raw = _read(active, url, headers, ref, missing_ok=False)
        if raw is None:
            raise ValueError("Required raw object is missing")
        return raw
    finally:
        if owned:
            active.close()


def put_raw(
    raw: bytes, url: str, service_key: str, *, client: httpx.Client | None = None
) -> VaultReceipt:
    if len(raw) > MAX_RAW_BYTES:
        raise ValueError("Raw object exceeds per-object byte limit")
    ref = BlobRef(sha256=hashlib.sha256(raw).hexdigest(), size=len(raw))
    headers = operator_headers(url, service_key)
    owned = client is None
    active = client or httpx.Client(trust_env=False, follow_redirects=False, timeout=30)
    try:
        if _read(active, url, headers, ref, missing_ok=True) is not None:
            return VaultReceipt(blob=ref, outcome="EXISTING_VERIFIED", upload_status=None)
        with active.stream(
            "POST",
            url + "/storage/v1/object/" + ref.object_path(),
            content=raw,
            headers={**headers, "Content-Type": "application/octet-stream", "x-upsert": "false"},
            timeout=30,
            follow_redirects=False,
        ) as response:
            status = response.status_code
            body = b"".join(response_chunks(response, 10_000))
            conflict = status == 409
            if status == 400:
                value = parse_json(body.decode())
                conflict = isinstance(value, dict) and (
                    value.get("code")
                    in {"ResourceAlreadyExists", "KeyAlreadyExists", "already_exists"}
                    or value.get("error") == "Duplicate"
                )
            if not conflict:
                response.raise_for_status()
        # Do not trust upload prose or key fields: read back and verify exact bytes.
        # A connection failure or lost acknowledgment propagates, with no new POST.
        _read(active, url, headers, ref, missing_ok=False)
        return VaultReceipt(
            blob=ref,
            outcome="CONFLICT_VERIFIED" if conflict else "CREATED_AND_VERIFIED",
            upload_status=status,
        )
    finally:
        if owned:
            active.close()
