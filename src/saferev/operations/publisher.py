"""Operator-only hosted publication, excluded from the public UI import path."""

import re

import httpx

from saferev.bounded_http import response_chunks
from saferev.operations.contracts import PublicSnapshot
from saferev.operations.operator import operator_headers
from saferev.operations.publication import MAX_PUBLIC_BYTES
from saferev.research_contract import canonical, digest
from saferev.research_model import parse_json


def publish_supabase(
    snapshot: PublicSnapshot,
    url: str,
    service_key: str,
    *,
    expected_revision: str | None,
    allow_authored_preview: bool = False,
    client: httpx.Client | None = None,
) -> str:
    snapshot = PublicSnapshot.model_validate(snapshot)
    if len(canonical(snapshot.model_dump(mode="json"))) > MAX_PUBLIC_BYTES:
        raise ValueError("Public projection exceeds bound")
    headers = operator_headers(url, service_key)
    if expected_revision is not None and not re.fullmatch(r"[0-9a-f]{64}", expected_revision):
        raise ValueError("Expected prior publication SHA256 or explicit initial None")
    if any(r.material == "AUTHORED" for r in snapshot.records) and not allow_authored_preview:
        raise PermissionError("Authored preview cannot be published as live evidence")
    if snapshot.qualification != "QUALIFIED" and any(
        r.material == "OPERATIONAL_CAPTURE" and r.analyzed_at is not None for r in snapshot.records
    ):
        raise PermissionError("Actual analyzed records require qualified runtime publication")
    revision = digest(snapshot.model_dump(mode="json"))
    owned = client is None
    active = client or httpx.Client(trust_env=False, follow_redirects=False, timeout=10)
    try:
        headers = {**headers, "Content-Type": "application/json"}
        with active.stream(
            "POST",
            url + "/rest/v1/rpc/saferev_publish_projection",
            content=canonical(
                {
                    "p_payload": snapshot.model_dump(mode="json"),
                    "p_revision": revision,
                    "p_expected_revision": expected_revision,
                }
            ),
            headers=headers,
            timeout=10,
            follow_redirects=False,
        ) as response:
            raw = b"".join(response_chunks(response, 10_000))
            response.raise_for_status()
        value = parse_json(raw.decode())
        if not isinstance(value, dict) or value.get("revision") != revision:
            raise ValueError("Publication response does not acknowledge exact projection")
        return revision
    finally:
        if owned:
            active.close()
