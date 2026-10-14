"""Read-only binding of sealed NWS body receipts; no policy/assignment/semantic delivery."""

import fcntl
import hashlib
import json
import re
import zlib
from datetime import timedelta
from itertools import islice
from pathlib import Path
from typing import Literal

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, StrictInt

from saferev.cap_carrier import _invalid_constant, _unique_object
from saferev.cap_policy import Digest, Text
from saferev.capture_binding import bind_capture
from saferev.group_registry import Access, GroupRegistry
from saferev.nws_body import NwsBodyCard, decode_transport, select_urls


class BodyPending(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    id: str = Field(pattern=r"^[0-9a-f]{32}$")
    url: Text
    provenance: list[Text]
    started_at: AwareDatetime
    card_sha256: Digest
    parent_index_sha256: Digest
    transport_reserved_bytes: StrictInt = Field(ge=1, le=5_000_000)


class BodyReceipt(BodyPending):
    status: Literal["CAPTURED", "FAILED"]
    finished_at: AwareDatetime
    http_status: StrictInt | None = Field(ge=100, le=599)
    response_headers: dict[str, str]
    transport_path: str | None
    transport_sha256: Digest | None
    transport_bytes: StrictInt = Field(ge=0, le=5_000_000)
    transport_stream_exhausted: bool
    transport_charged_bytes: StrictInt = Field(ge=0, le=5_000_000)
    raw_path: str | None
    sha256: Digest | None
    decoded_bytes: StrictInt = Field(ge=0, le=5_000_000)
    decoded_charge_total: StrictInt = Field(ge=0, le=64_000_000)
    error: str | None
    capture_completeness: Literal["UNKNOWN"]
    decoding: Literal["NOT_PARSED_AS_CAP"]
    benchmark_eligibility: Literal["NOT_ASSESSED"]


class BodyBinding(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    receipt: BodyReceipt
    body: bytes | None = Field(default=None, exclude=True)
    binding_issues: list[str] = Field(default_factory=list)
    capture_issues: list[str] = Field(default_factory=list)
    proof_paths_hashes: dict[str, Digest] = Field(default_factory=dict)
    benchmark_eligibility: Literal["NOT_ASSESSED"] = "NOT_ASSESSED"
    grouping: Literal["ATTACHMENT_SCREENING_REQUIRED"] = "ATTACHMENT_SCREENING_REQUIRED"

    @property
    def capture_usable(self) -> bool:
        return self.body is not None and not self.binding_issues and not self.capture_issues


def _read(path: Path, root: Path, bound: int) -> bytes:
    if not path.is_relative_to(root):
        raise ValueError("Body proof path escaped store")
    for member in [path, *path.parents]:
        if member == root.parent:
            break
        if member.is_symlink():
            raise ValueError("Body proof path contains a symlink")
    with path.open("rb") as handle:
        data = handle.read(bound + 1)
    if len(data) > bound:
        raise ValueError("Body proof exceeds bound")
    return data


def _object(data: bytes) -> dict[str, object]:
    value = json.loads(data, object_pairs_hook=_unique_object, parse_constant=_invalid_constant)
    if not isinstance(value, dict):
        raise ValueError("Body receipt must be an object")
    return value


def bind_nws_body(
    store: Path,
    attempt_id: str,
    *,
    expected_card_sha256: str,
    registry: GroupRegistry,
    actor: str,
    session: str,
) -> BodyBinding:
    """Verify one retained result after a completed, exclusively finished capture.

    Callers receive sealed bytes for later programmatic policy work, never automatic
    reference/model delivery. Body bytes are excluded from model serialization.
    Invalid controller/receipt metadata fails explicitly; ordinary capture failures
    retain their typed receipt and diagnostics. Nothing in the store is written.
    """
    if not re.fullmatch(r"[0-9a-f]{32}", attempt_id) or store.is_symlink():
        raise ValueError("Invalid body attempt/store")
    root = store.resolve()
    registry.record_access(
        Access(
            record_ids=[],
            material_paths_hashes={str(root / "card.json"): expected_card_sha256},
            kind="STRUCTURAL",
            purpose="Read-only NWS receipt/hash/encoding binding; no source meaning",
            allowed_split="structural only",
            decision="ALLOWED",
        ),
        actor=actor,
        role="nws_body_binding",
        session=session,
    )
    lock_path = root / "capture.lock"
    if lock_path.is_symlink():
        raise ValueError("Body capture lock cannot be a symlink")
    with lock_path.open("rb") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_SH | fcntl.LOCK_NB)
        except BlockingIOError as error:
            raise RuntimeError("Body capture is active") from error
        proofs: dict[str, str] = {}

        def read(path: Path, bound: int) -> bytes:
            data = _read(path, root, bound)
            proofs[str(path)] = hashlib.sha256(data).hexdigest()
            return data

        card_data = read(root / "card.json", 200_000)
        _object(card_data)
        if hashlib.sha256(card_data).hexdigest() != expected_card_sha256:
            raise ValueError("Body card differs from external pin")
        card = NwsBodyCard.model_validate_json(card_data)
        if card.status != "APPROVED" or Path(card.capture_store).resolve() != root:
            raise ValueError("Body store is not the approved capture store")
        manifest_path = Path(card.collection_manifest.path)
        if manifest_path.is_symlink():
            raise ValueError("Body manifest cannot be a symlink")
        with manifest_path.open("rb") as handle:
            manifest = handle.read(100_001)
        if len(manifest) > 100_000 or hashlib.sha256(manifest).hexdigest() != (
            card.collection_manifest.sha256
        ):
            raise ValueError("Body collection manifest changed")
        _object(manifest)
        proofs[str(manifest_path)] = card.collection_manifest.sha256
        pending = _object(read(root / "pending.json", 100_000))
        if pending.get("card_sha256") != expected_card_sha256 or pending.get("status") != (
            "PENDING_CAPTURE_ONLY"
        ):
            raise ValueError("Body controller pending receipt changed")
        summary = _object(read(root / "result.json", 100_000))
        rows = summary.get("attempts")
        if (
            summary.get("status") != "BOUNDED_BODY_CAPTURE_RETURNED"
            or summary.get("card_sha256") != expected_card_sha256
            or type(summary.get("requests_dispatched")) is not int
            or not isinstance(rows, list)
            or len(rows) != summary["requests_dispatched"]
            or not 0 <= len(rows) <= card.max_requests
            or summary.get("model_calls") != 0
            or summary.get("claim_changes") != 0
            or type(summary.get("model_calls")) is not int
            or type(summary.get("claim_changes")) is not int
        ):
            raise ValueError("Body controller summary is inconsistent")
        receipts = []
        ids: set[str] = set()
        urls: set[str] = set()
        plan = {entry.url: entry.provenance for entry in card.selected}
        decoded_charge = 0
        for row in rows:
            if not isinstance(row, dict) or set(row) != {"id", "status", "http_status"}:
                raise ValueError("Invalid body summary row")
            identifier = row["id"]
            if not isinstance(identifier, str) or not re.fullmatch(r"[0-9a-f]{32}", identifier):
                raise ValueError("Invalid body summary ID")
            receipt_data = read(root / "attempts" / identifier / "result.json", 100_000)
            _object(receipt_data)
            receipt = BodyReceipt.model_validate_json(receipt_data)
            pending_data = read(root / "attempts" / identifier / "pending.json", 100_000)
            _object(pending_data)
            started = BodyPending.model_validate_json(pending_data)
            if started.model_dump() != receipt.model_dump(include=set(BodyPending.model_fields)):
                raise ValueError("Body request differs from durable pending receipt")
            if (
                receipt.id != identifier
                or identifier in ids
                or receipt.url in urls
                or receipt.status != row["status"]
                or receipt.http_status != row["http_status"]
                or receipt.card_sha256 != expected_card_sha256
                or receipt.parent_index_sha256 != card.index.body_sha256
                or receipt.url not in plan
                or receipt.provenance != plan[receipt.url]
            ):
                raise ValueError("Body attempt differs from approved plan or summary")
            if (
                not receipt.transport_bytes
                <= receipt.transport_charged_bytes
                <= receipt.transport_reserved_bytes
                <= card.max_response_bytes
                or not receipt.decoded_bytes
                <= receipt.decoded_charge_total - decoded_charge
                <= card.max_response_bytes
            ):
                raise ValueError("Body attempt byte reservations are inconsistent")
            decoded_charge = receipt.decoded_charge_total
            ids.add(identifier)
            urls.add(receipt.url)
            receipts.append(receipt)
        folders = list(islice((root / "attempts").iterdir(), card.max_requests + 1))
        if (
            len(folders) != len(ids)
            or any(p.is_symlink() or not p.is_dir() for p in folders)
            or {p.name for p in folders} != ids
            or [r.url for r in receipts] != list(plan)[: len(receipts)]
        ):
            raise ValueError("Body controller attempt inventory is incomplete or reordered")
        if attempt_id not in ids:
            raise ValueError("Body attempt missing from controller result")
        totals = {
            "transport_bytes": sum(r.transport_bytes for r in receipts),
            "transport_charged_bytes": sum(r.transport_charged_bytes for r in receipts),
            "decoded_bytes": sum(r.decoded_bytes for r in receipts),
            "decoded_charged_bytes": receipts[-1].decoded_charge_total if receipts else 0,
        }
        for key, value in totals.items():
            if (
                type(summary.get(key)) is not int
                or summary[key] != value
                or value > card.max_total_bytes
            ):
                raise ValueError("Body byte accounting differs from controller result")
        parent_material = {
            str(Path(card.index.store) / "config.json"): card.index.config_sha256,
            str(
                Path(card.index.store).resolve() / "raw" / card.index.body_sha256
            ): card.index.body_sha256,
        }
        registry.record_access(
            Access(
                record_ids=[],
                material_paths_hashes=parent_material,
                kind="STRUCTURAL",
                purpose="Replay pinned parent URI metadata only; no CAP meaning",
                allowed_split="structural only",
                decision="ALLOWED",
            ),
            actor=actor,
            role="nws_body_binding",
            session=session,
        )
        parent = bind_capture(
            Path(card.index.store),
            card.index.attempt_id,
            expected_config_sha256=card.index.config_sha256,
        )
        if (
            not parent.capture_usable
            or parent.body is None
            or parent.receipt is None
            or parent.receipt.sha256 != card.index.body_sha256
            or parent.receipt.endpoint != "https://api.weather.gov/alerts/active"
            or parent.receipt.family != "NWS"
            or parent.receipt.finished is None
            or card.ends_at > parent.receipt.finished + timedelta(days=1)
        ):
            raise ValueError("Body parent index binding changed")
        proofs.update(parent_material)
        selected, omitted, rejected = select_urls(parent.body, card.max_requests)
        if (
            selected != card.selected
            or omitted != card.omitted
            or rejected != card.rejected_provenance
        ):
            raise ValueError("Body URI plan no longer matches pinned parent")
        receipt = next(r for r in receipts if r.id == attempt_id)
        registry.record_access(
            Access(
                record_ids=[],
                material_paths_hashes={
                    **proofs,
                    str(Path(card.index.store) / "config.json"): card.index.config_sha256,
                    str(
                        Path(card.index.store).resolve() / "raw" / card.index.body_sha256
                    ): card.index.body_sha256,
                    **(
                        {str(root / "raw" / receipt.sha256): receipt.sha256}
                        if receipt.sha256 is not None
                        else {}
                    ),
                    **(
                        {
                            str(
                                root / "attempts" / attempt_id / "partial.transport"
                            ): receipt.transport_sha256
                        }
                        if receipt.transport_sha256 is not None
                        else {}
                    ),
                },
                kind="STRUCTURAL",
                purpose="NWS body/transport byte hashes and encoding only; no CAP meaning",
                allowed_split="structural only",
                decision="ALLOWED",
            ),
            actor=actor,
            role="nws_body_binding",
            session=session,
        )
        result = BodyBinding(receipt=receipt, proof_paths_hashes=proofs)
        if receipt.status != "CAPTURED" or receipt.error is not None:
            result.capture_issues.append("FAILED_CAPTURE_RETAINED")
        if receipt.http_status is None or not 200 <= receipt.http_status < 300:
            result.capture_issues.append("NON_SUCCESS_HTTP")
        if not receipt.transport_stream_exhausted:
            result.capture_issues.append("TRANSPORT_INCOMPLETE")
        if (
            not card.starts_at <= receipt.started_at < card.ends_at
            or not receipt.started_at <= receipt.finished_at <= card.ends_at
            or receipt.started_at < parent.receipt.finished
        ):
            result.capture_issues.append("RECEIPT_CLOCK_OUTSIDE_WINDOW")
        if receipt.response_headers.get("content-type", "").split(";", 1)[0].strip().lower() != (
            "application/cap+xml"
        ):
            result.capture_issues.append("NON_CAP_MIME")
        try:
            if receipt.raw_path is None or receipt.sha256 is None:
                raise ValueError("Missing decoded content binding")
            expected = root / "raw" / receipt.sha256
            if Path(receipt.raw_path) != expected:
                raise ValueError("Body content path differs from store")
            body = read(expected, card.max_response_bytes)
            if (
                len(body) != receipt.decoded_bytes
                or hashlib.sha256(body).hexdigest() != receipt.sha256
            ):
                raise ValueError("Body hash or size changed")
            wire_path = root / "attempts" / attempt_id / "partial.transport"
            if receipt.transport_path is None or Path(receipt.transport_path) != wire_path:
                raise ValueError("Body transport path differs from attempt")
            wire = read(wire_path, card.max_response_bytes)
            if (
                len(wire) != receipt.transport_bytes
                or hashlib.sha256(wire).hexdigest() != receipt.transport_sha256
                or receipt.transport_charged_bytes < len(wire)
                or receipt.transport_reserved_bytes > card.max_response_bytes
            ):
                raise ValueError("Body transport hash/size/charge changed")
            if (
                decode_transport(
                    wire,
                    receipt.response_headers.get("content-encoding", "identity"),
                    card.max_response_bytes,
                )
                != body
            ):
                raise ValueError("Body does not match encoded transport")
            result.body = body
        except (ValueError, OSError, zlib.error) as error:
            result.binding_issues.append(f"CONTENT_BINDING_FAILED:{type(error).__name__}")
        result.proof_paths_hashes.update(proofs)
        return result
