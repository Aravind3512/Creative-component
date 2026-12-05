"""Pure proposal for a bounded, separately approved NWS child acquisition.

No transport, storage, dispatch, or approval authority is provided here.
"""

import hashlib
import json
import re
from collections import Counter
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta


@dataclass(frozen=True)
class ChildRequest:
    selector: str
    url: str


@dataclass(frozen=True)
class ChildPlan:
    parent_sha256: str
    cycle_id: str
    starts_at: str
    ends_at: str
    selection_limit: int
    max_requests: int
    max_response_bytes: int
    max_total_bytes: int
    requests: tuple[ChildRequest, ...]
    rejected: tuple[str, ...]
    omitted: tuple[str, ...]
    version: str = "nws-child-proposal-v1"
    scope: str = "PROPOSAL_ONLY_NO_DISPATCH"


def _unique(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON key")
        result[key] = value
    return result


def _invalid_constant(value: str) -> object:
    raise ValueError(f"Invalid JSON constant: {value}")


def _url(value: object) -> bool:
    # Intentionally narrower than the historical URL validator: encoded or unusual
    # identifiers are deferred for review, not normalized into a new request URL.
    return (
        isinstance(value, str)
        and len(value) <= 8192
        and re.fullmatch(r"https://api\.weather\.gov/alerts/[A-Za-z0-9_.:-]+", value)
        is not None
        and value.rsplit("/", 1)[-1] not in {".", "..", "active", "types"}
    )


def propose_children(
    carrier: bytes,
    *,
    expected_parent_sha256: str,
    cycle_id: str,
    starts_at: datetime,
    ends_at: datetime,
    selection_limit: int,
    max_requests: int,
    max_response_bytes: int,
    max_total_bytes: int,
) -> ChildPlan:
    """Bind an exact index and source-order prefix; charge worst-case byte capacity."""
    if (
        not isinstance(carrier, bytes)
        or len(carrier) > 20_000_000
        or hashlib.sha256(carrier).hexdigest() != expected_parent_sha256
        or not re.fullmatch(r"[0-9a-f]{64}", cycle_id)
    ):
        raise ValueError("Exact bounded parent and cycle binding required")
    if (
        starts_at.utcoffset() != timedelta(0)
        or ends_at.utcoffset() != timedelta(0)
        or not timedelta(0) < ends_at - starts_at <= timedelta(minutes=15)
    ):
        raise ValueError("Explicit finite UTC child window required")
    bounds = (selection_limit, max_requests, max_response_bytes, max_total_bytes)
    if (
        any(type(value) is not int for value in bounds)
        or not 1 <= max_requests <= selection_limit <= 20
        or not 1 <= max_response_bytes <= 5_000_000
        or not 1 <= max_total_bytes <= 20_000_000
        or max_response_bytes > max_total_bytes
    ):
        raise ValueError("Invalid finite child request/byte bounds")
    envelope = json.loads(
        carrier.decode("utf-8"), object_pairs_hook=_unique, parse_constant=_invalid_constant
    )
    if not isinstance(envelope, dict) or envelope.get("type") != "FeatureCollection":
        raise ValueError("NWS FeatureCollection required")
    features = envelope.get("features")
    if not isinstance(features, list) or len(features) > 1000:
        raise ValueError("Invalid or oversized NWS feature list")
    urls = [row.get("id") if isinstance(row, dict) else None for row in features]
    identities = Counter(url for url in urls if isinstance(url, str))
    requests: list[ChildRequest] = []
    rejected: list[str] = []
    omitted: list[str] = []
    capacity = min(max_requests, max_total_bytes // max_response_bytes)
    for index, url in enumerate(urls):
        selector = f"/features/{index}/id"
        if index >= selection_limit:
            omitted.append(selector)
        elif not isinstance(url, str) or not _url(url) or identities[url] != 1:
            rejected.append(selector)
        elif len(requests) >= capacity:
            omitted.append(selector)
        else:
            requests.append(ChildRequest(selector, url))
    return ChildPlan(
        parent_sha256=expected_parent_sha256,
        cycle_id=cycle_id,
        starts_at=starts_at.isoformat(),
        ends_at=ends_at.isoformat(),
        selection_limit=selection_limit,
        max_requests=max_requests,
        max_response_bytes=max_response_bytes,
        max_total_bytes=max_total_bytes,
        requests=tuple(requests),
        rejected=tuple(rejected),
        omitted=tuple(omitted),
    )


def child_plan_sha(plan: ChildPlan) -> str:
    """Canonical proposal digest, not an authorization or a reservation."""
    raw = json.dumps(asdict(plan), sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(raw.encode()).hexdigest()


def verify_child_plan(
    carrier: bytes,
    plan: ChildPlan,
    *,
    expected_parent_sha256: str,
    expected_plan_sha256: str,
) -> ChildPlan:
    """Rebuild selection from exact bytes; a digest alone cannot prove provenance."""
    if child_plan_sha(plan) != expected_plan_sha256:
        raise ValueError("Child proposal differs from external pin")
    rebuilt = propose_children(
        carrier,
        expected_parent_sha256=expected_parent_sha256,
        cycle_id=plan.cycle_id,
        starts_at=datetime.fromisoformat(plan.starts_at),
        ends_at=datetime.fromisoformat(plan.ends_at),
        selection_limit=plan.selection_limit,
        max_requests=plan.max_requests,
        max_response_bytes=plan.max_response_bytes,
        max_total_bytes=plan.max_total_bytes,
    )
    if rebuilt != plan:
        raise ValueError("Child proposal differs from exact parent selection")
    return rebuilt
