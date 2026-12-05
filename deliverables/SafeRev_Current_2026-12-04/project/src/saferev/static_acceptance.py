"""Pinned static acquisition and explicit fresh GTFS version acceptance; no network.

A publisher endpoint link alone does not resolve a versionless realtime feed here.
No grouping, assignment, reference production or real-pair credit is granted.
"""

import hashlib
import json
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Literal

from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, model_validator

from saferev.cap_policy import Digest, Text
from saferev.capture_binding import bind_capture
from saferev.capture_worker import CaptureConfig
from saferev.group_registry import Access, GroupRegistry
from saferev.gtfs_policy import GtfsContext, GtfsSource, StaticScope, decode_gtfs
from saferev.static_context import REALTIME_URL, STATIC_URL, StaticCard, _metadata


class Model(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class FilePin(Model):
    path: Text
    sha256: Digest


class StaticAcceptanceCard(Model):
    version: Literal["static-acceptance-v1"]
    acquisition_card: FilePin
    acquisition_result: FilePin
    static_zip: FilePin
    dataset_id: Text
    feed_version: Text
    realtime_endpoint: Literal["https://cdn.mbta.com/realtime/Alerts.pb"]
    valid_from: AwareDatetime
    valid_until: AwareDatetime
    rule: Literal["EXPLICIT_REALTIME_VERSION_MATCH_ONLY"]

    @model_validator(mode="after")
    def bounded(self) -> "StaticAcceptanceCard":
        if not timedelta(0) < self.valid_until - self.valid_from <= timedelta(days=7):
            raise ValueError("Static acceptance window must be positive and at most seven days")
        if self.valid_from.utcoffset() != timedelta(0) or self.valid_until.utcoffset() != timedelta(
            0
        ):
            raise ValueError("Static acceptance window must be explicit UTC")
        return self


class StaticAcceptance(Model):
    status: Literal["BLOCKED", "COMPATIBLE_EXPLICIT_VERSION"] = "BLOCKED"
    context_card_sha256: Digest
    material_hashes: dict[str, Digest]
    attempt_id: str
    issues: list[str] = Field(default_factory=list)
    scope: StaticScope | None = None
    metadata_members_verified: int = 0
    benchmark_eligibility: Literal["NOT_ASSESSED"] = "NOT_ASSESSED"
    automatic_assignment: Literal[False] = False


def _read(pin: FilePin, bound: int) -> bytes:
    path = Path(pin.path)
    if path.is_symlink():
        raise ValueError("Pinned context file cannot be a symlink")
    with path.open("rb") as handle:
        data = handle.read(bound + 1)
    if len(data) > bound or hashlib.sha256(data).hexdigest() != pin.sha256:
        raise ValueError("Pinned context file exceeds bound or digest mismatch")
    return data


def _log(registry: GroupRegistry, materials: dict[str, str], actor: str, session: str) -> None:
    registry.record_access(
        Access(
            record_ids=[],
            material_paths_hashes=materials,
            kind="STRUCTURAL",
            purpose="Static context receipt/ZIP metadata and explicit realtime-version acceptance",
            allowed_split="structural only; no assignment",
            decision="ALLOWED",
        ),
        actor=actor,
        role="static_context_acceptance",
        session=session,
    )


def assess_static_context(
    card_path: Path,
    *,
    expected_card_sha256: str,
    store: Path,
    attempt_id: str,
    expected_config_sha256: str,
    registry: GroupRegistry,
    actor: str,
    session: str,
) -> StaticAcceptance:
    """Verify original proof bytes and fresh header; leave source/pair gates separate.

    Invalid proof files fail explicitly after logging intent. Ordinary missing or
    incompatible realtime context returns BLOCKED with reasons. No raw text is
    returned or delivered to a person/model by this structural checker.
    """
    material = {
        str(card_path): expected_card_sha256,
        str(store / "config.json"): expected_config_sha256,
    }
    _log(registry, material, actor, session)
    card = StaticAcceptanceCard.model_validate_json(
        _read(FilePin(path=str(card_path), sha256=expected_card_sha256), 50_000)
    )
    material.update(
        {
            pin.path: pin.sha256
            for pin in (card.acquisition_card, card.acquisition_result, card.static_zip)
        }
    )
    _log(registry, material, actor, session)
    approved = StaticCard.model_validate_json(_read(card.acquisition_card, 50_000))
    result = json.loads(_read(card.acquisition_result, 2_000_000))
    if not isinstance(result, dict):
        raise ValueError("Acquisition result must be an object")
    if (
        result.get("status") != "CAPTURED_CONTEXT_PENDING"
        or result.get("endpoint") != STATIC_URL
        or result.get("http_status") != 200
        or result.get("card_sha256") != card.acquisition_card.sha256
        or type(result.get("requests_dispatched")) is not int
        or result["requests_dispatched"] != 1
        or result.get("model_calls") != 0
        or result.get("claim_changes") != 0
    ):
        raise ValueError("Acquisition receipt is not the approved successful static capture")
    # Reuse the typed aware-datetime parser without accepting naive timestamps.
    from pydantic import TypeAdapter

    instant = TypeAdapter(AwareDatetime)
    started = instant.validate_python(result.get("started_at"))
    finished = instant.validate_python(result.get("finished_at"))
    if (
        not approved.proposed_window_utc.starts_at
        <= started
        <= finished
        < approved.proposed_window_utc.ends_at
    ):
        raise ValueError("Acquisition result outside approved window")
    if card.valid_from < finished:
        raise ValueError("Static context cannot backfill a pre-acquisition window")
    raw_path = Path(card.static_zip.path).resolve()
    expected_raw = (
        Path(card.acquisition_result.path).resolve().parent / "raw" / card.static_zip.sha256
    )
    if (
        raw_path != expected_raw
        or result.get("raw_path") != str(raw_path)
        or result.get("raw_sha256") != card.static_zip.sha256
    ):
        raise ValueError("Static raw path/hash is not bound to acquisition receipt")
    raw = _read(card.static_zip, 128_000_000)
    if type(result.get("received_bytes")) is not int or result["received_bytes"] != len(raw):
        raise ValueError("Static capture byte count mismatch")
    deadline = time.monotonic() + 20

    def check_time() -> None:
        if time.monotonic() >= deadline:
            raise TimeoutError("Static metadata verification time bound exhausted")

    access: list[dict[str, object]] = []
    metadata = _metadata(raw, check_time=check_time, access_log=access)
    if metadata != result.get("metadata"):
        raise ValueError("Acquisition metadata differs from original ZIP bytes")
    identity = metadata["static_identity"]
    if (
        not isinstance(identity, dict)
        or identity.get("feed_id") != card.dataset_id
        or identity.get("feed_version") != card.feed_version
    ):
        raise ValueError("Static dataset/version does not match pinned card")
    # Keep one full civil-day margin at each declared date boundary rather than
    # inferring agency timezone from UTC or treating feed dates as UTC instants.
    first = datetime.strptime(str(identity["feed_start_date"]), "%Y%m%d").date()
    last = datetime.strptime(str(identity["feed_end_date"]), "%Y%m%d").date()
    if not (first < card.valid_from.date() and card.valid_until.date() < last):
        raise ValueError("Context UTC window lacks declared static-date boundary margin")
    binding = bind_capture(store, attempt_id, expected_config_sha256=expected_config_sha256)
    answer = StaticAcceptance(
        context_card_sha256=expected_card_sha256,
        material_hashes=material.copy(),
        attempt_id=attempt_id,
        metadata_members_verified=len(access),
    )
    if binding.body is not None and binding.receipt is not None:
        answer.material_hashes[str(binding.receipt.raw_path)] = hashlib.sha256(
            binding.body
        ).hexdigest()
        _log(registry, answer.material_hashes, actor, session)
    if not binding.capture_usable or binding.receipt is None or binding.body is None:
        answer.issues = [*binding.binding_issues, *binding.capture_issues]
        return answer
    receipt = binding.receipt
    if receipt.family != "GTFS_RT" or receipt.endpoint != REALTIME_URL:
        answer.issues = ["REALTIME_STREAM_NOT_GTFS_MBTA"]
        return answer
    if (
        receipt.finished is None
        or not card.valid_from <= receipt.started <= receipt.finished < card.valid_until
    ):
        answer.issues = ["REALTIME_CAPTURE_OUTSIDE_CONTEXT_WINDOW"]
        return answer
    config = CaptureConfig.model_validate_json(
        _read(FilePin(path=str(store / "config.json"), sha256=expected_config_sha256), 100_000)
    )
    feed = next(f for f in config.feeds if f.stream_id == receipt.stream)
    scope = StaticScope(
        dataset_id=card.dataset_id,
        feed_version=card.feed_version,
        zip_sha256=card.static_zip.sha256,
        context_receipt_sha256=card.acquisition_result.sha256,
        realtime_endpoint=card.realtime_endpoint,
        valid_from=card.valid_from,
        valid_until=card.valid_until,
        proof="REALTIME_VERSION_MATCH",
    )
    snapshot = decode_gtfs(
        GtfsSource(
            data=binding.body,
            context=GtfsContext(
                publisher=feed.publisher,
                stream_id=receipt.stream,
                endpoint=receipt.endpoint,
                raw_path=str(receipt.raw_path),
                raw_sha256=receipt.sha256 or "",
                capture_id=receipt.id,
                retrieved_at=receipt.finished,
                receipt_bound=True,
                truncated=bool(receipt.truncated),
                response_status=receipt.http_status,
                static=scope,
            ),
        )
    )
    answer.issues = [*snapshot.context_gaps, *snapshot.issues]
    if not answer.issues:
        answer.status = "COMPATIBLE_EXPLICIT_VERSION"
        answer.scope = scope
    return StaticAcceptance.model_validate(answer.model_dump())
