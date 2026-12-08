"""Finite child acquisition and exact prepared bundles; never renews or infers."""

import hashlib
import json
import os
import signal
import threading
import time
from collections.abc import Callable, Iterator
from contextlib import suppress
from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Literal

import httpx
from pydantic import Field, StrictInt

from saferev.bounded_http import BLOCK, decode_chunks
from saferev.cap_carrier import _invalid_constant, _unique_object
from saferev.claim_contract import Checksum, ContractModel
from saferev.operations.campaign import CampaignApproval, campaign_sha
from saferev.operations.campaign_store import PostgresCampaignLedger
from saferev.operations.child_campaign import (
    ChildApproval,
    ChildLedger,
    ChildPolicy,
    child_implementation,
    child_policy_sha,
)
from saferev.operations.child_plan import ChildPlan, child_plan_sha, propose_children
from saferev.operations.collection import (
    NwsBody,
    PreparedBatch,
    prepare_batch,
    read_bundle,
    write_bundle,
)
from saferev.operations.root_context import RootContext, bind_root_context
from saferev.operations.vault import BlobRef


class RootPins(ContractModel):
    cycle_id: Checksum
    expected_campaign_sha256: Checksum
    expected_config_sha256: Checksum
    expected_carrier_sha256: Checksum


class ChildFetch(ContractModel):
    ordinal: StrictInt = Field(ge=0, le=19)
    url: str = Field(max_length=8192)
    status: Literal["CAPTURED", "FAILED", "NOT_DISPATCHED"]
    http_status: StrictInt | None = None
    transport_bytes: StrictInt = Field(ge=0, le=5_000_000, default=0)
    decoded_bytes: StrictInt = Field(ge=0, le=5_000_000, default=0)
    raw_sha256: Checksum | None = None
    error_type: str | None = Field(default=None, max_length=100)


class ChildReceipt(ContractModel):
    version: Literal["nws-child-receipt-v1"] = "nws-child-receipt-v1"
    mode: Literal["AUTHORED_OFFLINE", "EXPLICIT_FINITE_CHILD_CAPTURE"]
    policy_sha256: Checksum
    approval_sha256: Checksum
    root: RootPins
    root_proof_sha256: Checksum
    child_plan_sha256: Checksum
    status: Literal["CAPTURED", "PARTIAL", "FAILED"]
    requests: list[ChildFetch] = Field(max_length=20)
    bundle_manifest_sha256: Checksum
    artifacts: dict[str, BlobRef] = Field(max_length=100)
    model_calls: Literal[0] = 0
    storage_requests: Literal[0] = 0


@dataclass(frozen=True)
class ChildAcquisition:
    receipt: ChildReceipt
    receipt_sha256: str
    directory: Path
    batch: PreparedBatch


def _save(path: Path, raw: bytes) -> str:
    with path.open("xb") as handle:
        handle.write(raw)
        handle.flush()
        os.fsync(handle.fileno())
    return hashlib.sha256(raw).hexdigest()


def _json(raw: bytes) -> object:
    return json.loads(raw, object_pairs_hook=_unique_object, parse_constant=_invalid_constant)


def _bind(ledger: ChildLedger, root: Path, pins: RootPins) -> RootContext:
    pins = RootPins.model_validate_json(pins.model_dump_json())
    return bind_root_context(ledger.parent, root, **pins.model_dump())


def plan_for_root(policy: ChildPolicy, root: RootContext) -> ChildPlan:
    """The policy authorizes a rule; this pure plan binds its exact observed prefix."""
    return propose_children(
        root.carrier,
        expected_parent_sha256=root.carrier_sha256,
        cycle_id=root.cycle_id,
        starts_at=max(root.finished_at, policy.starts_at),
        ends_at=min(root.cycle_ends_at, policy.ends_at),
        selection_limit=policy.selection_limit,
        max_requests=min(policy.max_requests, policy.selection_limit),
        max_response_bytes=policy.max_decoded_response_bytes,
        max_total_bytes=min(20_000_000, policy.max_decoded_total_bytes),
    )


def acquire_children(
    ledger: ChildLedger,
    capture_root: Path,
    pins: RootPins,
    approval_path: Path,
    *,
    expected_approval_sha256: str,
    destination: Path,
    allow_live: bool = False,
    transport: httpx.BaseTransport | None = None,
    clock: Callable[[], datetime] | None = None,
) -> ChildAcquisition | None:
    """Reserve all worst-case capacity before I/O; terminal/unknown work never retries.

    No actual transport can be constructed with authored approval or local SQLite.
    Actual use needs separately approved child policy and project-bound PostgreSQL.
    Merely creating this JSON is not human approval. No live caller is run by tests.
    """
    pins = RootPins.model_validate_json(pins.model_dump_json())
    if approval_path.is_symlink() or approval_path.stat().st_size > 10_000:
        raise ValueError("Bounded regular child approval required")
    raw = approval_path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected_approval_sha256:
        raise ValueError("Exact external child approval pin required")
    approval = ChildApproval.model_validate(_json(raw))
    policy = ledger.policy
    if (
        child_policy_sha(policy) != approval.policy_sha256
        or policy.implementation != child_implementation()
    ):
        raise ValueError("Child policy/implementation differs from reviewed pins")
    if approval.mode == "AUTHORED_OFFLINE":
        if type(transport) is not httpx.MockTransport or allow_live is not False:
            raise PermissionError("Authored child capture requires exact offline MockTransport")
    elif (
        allow_live is not True
        or transport is not None
        or clock is not None
        or not isinstance(ledger.parent, PostgresCampaignLedger)
        or policy.project_url is None
        or policy.project_url != ledger.parent.project_url
        or policy.destination is None
        or Path(policy.destination).resolve() != destination.resolve()
    ):
        raise PermissionError(
            "Actual child capture requires approved PostgreSQL/project/destination"
        )
    if (
        threading.current_thread() is not threading.main_thread()
        or signal.getitimer(signal.ITIMER_REAL)[0] != 0
    ):
        raise RuntimeError("Child capture needs the main thread without an existing timer")
    if any(p.is_symlink() for p in (destination, *destination.parents)):
        raise ValueError("Child destination cannot traverse a symlink")
    root = _bind(ledger, capture_root, pins)
    if campaign_sha(ledger.parent.plan) != policy.root_campaign_sha256:
        raise ValueError("Child parent campaign changed")
    with ledger.parent._db() as db:
        parent_row = db.execute(
            "SELECT approval_sha FROM op_collection_campaign WHERE id=?",
            (ledger.parent.identifier,),
        ).fetchone()
    parent_approval_path = capture_root / root.cycle_id / "approval.json"
    if (
        parent_row is None
        or parent_approval_path.is_symlink()
        or parent_approval_path.stat().st_size > 10_000
    ):
        raise ValueError("Retained parent approval required")
    parent_approval_raw = parent_approval_path.read_bytes()
    if hashlib.sha256(parent_approval_raw).hexdigest() != parent_row[0]:
        raise ValueError("Retained parent approval differs from ledger")
    parent_approval = CampaignApproval.model_validate(_json(parent_approval_raw))
    if parent_approval.campaign_sha256 != policy.root_campaign_sha256 or (
        parent_approval.mode == "AUTHORED_OFFLINE"
    ) != (approval.mode == "AUTHORED_OFFLINE"):
        raise PermissionError("Parent/child material modes differ")
    plan = plan_for_root(policy, root)
    active_clock = clock or (lambda: datetime.now(UTC))
    reservation_started = time.monotonic()
    item = ledger.reserve(plan, active_clock(), approval_sha256=expected_approval_sha256)
    if item is None:
        return None
    folder = destination / root.cycle_id
    previous = signal.getsignal(signal.SIGALRM)

    def expire(signum: int, frame: object) -> None:
        raise httpx.ReadTimeout("Finite child wall deadline exhausted")

    try:
        folder.mkdir(parents=True, mode=0o700, exist_ok=False)
        _save(folder / "approval.json", raw)
        _save(folder / "policy.json", policy.model_dump_json(indent=2).encode())
        _save(folder / "plan.json", json.dumps(asdict(plan), sort_keys=True).encode())
        _save(folder / "root.json", root.carrier)
        seconds = min(policy.max_wall_seconds, (item.ends_at - item.reserved_at).total_seconds())
        # SQL and evidence writes consume the window too. Starting before the SQL
        # clock read is conservative even when reservation acknowledgment is slow.
        deadline = reservation_started + seconds
        remaining_wall = deadline - time.monotonic()
        if remaining_wall <= 0:
            raise httpx.ReadTimeout("Child admission exhausted its finite window")
        signal.signal(signal.SIGALRM, expire)
        signal.setitimer(signal.ITIMER_REAL, remaining_wall)
        bodies: list[NwsBody] = []
        outcomes: list[ChildFetch] = []
        stopped = False
        inner = (
            transport if transport is not None else httpx.HTTPTransport(retries=0, trust_env=False)
        )
        with httpx.Client(transport=inner, trust_env=False, follow_redirects=False) as client:
            for ordinal, request in enumerate(plan.requests):
                if stopped:
                    outcomes.append(
                        ChildFetch(ordinal=ordinal, url=request.url, status="NOT_DISPATCHED")
                    )
                    continue
                part = folder / f"body-{ordinal:02d}"
                part.mkdir(mode=0o700)
                _save(part / "pending.json", json.dumps({"url": request.url}).encode())
                outcome = ChildFetch(ordinal=ordinal, url=request.url, status="FAILED")
                try:
                    if time.monotonic() >= deadline:
                        raise httpx.ReadTimeout("Child window exhausted before request")
                    with client.stream(
                        "GET",
                        request.url,
                        headers={
                            "Accept": "application/cap+xml",
                            "Accept-Encoding": "gzip, deflate, identity",
                        },
                        timeout=min(
                            policy.timeout_seconds, max(0.001, deadline - time.monotonic())
                        ),
                        follow_redirects=False,
                    ) as response:
                        outcome.http_status = response.status_code
                        with (
                            (part / "transport.body").open("xb") as wire,
                            (part / "decoded.body").open("xb") as decoded,
                        ):

                            def chunks(current_outcome: ChildFetch = outcome) -> Iterator[bytes]:
                                encoding = response.headers.get("content-encoding", "identity")
                                if response.is_stream_consumed:
                                    if encoding.lower().strip() not in {"", "identity"}:
                                        raise httpx.DecodingError(
                                            "Predecoded child response refused"
                                        )
                                    source = iter((response.content,))
                                else:
                                    source = response.iter_raw(chunk_size=BLOCK)
                                for block in source:
                                    if time.monotonic() >= deadline:
                                        raise httpx.ReadTimeout("Child wall limit exhausted")
                                    remaining = (
                                        policy.max_transport_response_bytes
                                        - current_outcome.transport_bytes
                                    )
                                    prefix = block[:remaining]
                                    wire.write(prefix)
                                    wire.flush()
                                    os.fsync(wire.fileno())
                                    current_outcome.transport_bytes += len(prefix)
                                    if len(block) > remaining:
                                        raise httpx.ReadError("Child transport byte bound exceeded")
                                    yield block

                            for chunk in decode_chunks(
                                chunks(),
                                response.headers.get("content-encoding", "identity"),
                                policy.max_decoded_response_bytes,
                            ):
                                decoded.write(chunk)
                                decoded.flush()
                                os.fsync(decoded.fileno())
                                outcome.decoded_bytes += len(chunk)
                        response.raise_for_status()
                    body = (part / "decoded.body").read_bytes()
                    body_at = active_clock()
                    if not root.finished_at <= body_at < item.ends_at:
                        raise ValueError("Child body clock outside its source window")
                    bodies.append(NwsBody(url=request.url, raw=body, collected_at=body_at))
                    outcome.raw_sha256 = hashlib.sha256(body).hexdigest()
                    outcome.status = "CAPTURED"
                except (httpx.HTTPError, OSError, ValueError) as error:
                    outcome.error_type = type(error).__name__
                    stopped = True
                outcomes.append(outcome)
                _save(part / "result.json", outcome.model_dump_json(indent=2).encode())
        batch = prepare_batch(
            "NWS",
            root.carrier,
            root.finished_at,
            limit=policy.selection_limit,
            nws_bodies=tuple(bodies),
            authored=approval.mode == "AUTHORED_OFFLINE",
        )
        manifest = write_bundle(batch, folder / "prepared")
        status: Literal["CAPTURED", "PARTIAL", "FAILED"] = (
            "CAPTURED" if len(bodies) == len(plan.requests) else "PARTIAL" if bodies else "FAILED"
        )
        receipt = ChildReceipt(
            mode=approval.mode,
            policy_sha256=child_policy_sha(policy),
            approval_sha256=expected_approval_sha256,
            root=pins,
            root_proof_sha256=root.proof_sha256,
            child_plan_sha256=child_plan_sha(plan),
            status=status,
            requests=outcomes,
            bundle_manifest_sha256=hashlib.sha256(manifest.read_bytes()).hexdigest(),
            artifacts={
                str(path.relative_to(folder)): BlobRef(
                    sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                    size=path.stat().st_size,
                )
                for path in folder.rglob("*")
                if path.is_file() and not path.is_relative_to(folder / "prepared")
            },
        )
        receipt_sha = _save(folder / "receipt.json", receipt.model_dump_json(indent=2).encode())
        ledger.finish(item, status, receipt_sha)
        return ChildAcquisition(receipt, receipt_sha, folder, batch)
    except BaseException:
        with suppress(Exception):
            ledger.finish(item, "INTERRUPTED", None)
        raise
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous)


def read_child_acquisition(folder: Path, *, expected_receipt_sha256: str) -> ChildAcquisition:
    """Read exact private evidence; this does not renew collection/model authority."""
    if folder.is_symlink() or any(p.is_symlink() for p in folder.parents):
        raise ValueError("Child bundle cannot traverse a symlink")
    path = folder / "receipt.json"
    if path.is_symlink() or path.stat().st_size > 500_000:
        raise ValueError("Bounded regular child receipt required")
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected_receipt_sha256:
        raise ValueError("Child receipt differs from external pin")
    receipt = ChildReceipt.model_validate(_json(raw))
    if any(p.is_symlink() for p in folder.rglob("*")):
        raise ValueError("Child artifact tree contains a symlink")
    expected = set(receipt.artifacts) | {"receipt.json"}
    actual = {
        str(p.relative_to(folder))
        for p in folder.rglob("*")
        if not p.is_relative_to(folder / "prepared") and p.is_file()
    }
    if actual != expected:
        raise ValueError("Child artifact inventory changed")
    for name, pin in receipt.artifacts.items():
        relative = Path(name)
        path = folder / relative
        if (
            relative.is_absolute()
            or ".." in relative.parts
            or path.is_symlink()
            or any(p.is_symlink() for p in path.parents)
            or path.stat().st_size != pin.size
            or path.stat().st_size > 20_000_000
            or hashlib.sha256(path.read_bytes()).hexdigest() != pin.sha256
        ):
            raise ValueError("Child artifact bytes/path changed")
    batch = read_bundle(
        folder / "prepared", expected_manifest_sha256=receipt.bundle_manifest_sha256
    )
    if (
        batch.manifest.family != "NWS"
        or batch.manifest.carrier.sha256 != receipt.root.expected_carrier_sha256
        or (batch.manifest.material == "AUTHORED") != (receipt.mode == "AUTHORED_OFFLINE")
    ):
        raise ValueError("Child bundle differs from retained root/material")
    return ChildAcquisition(receipt, expected_receipt_sha256, folder, batch)
