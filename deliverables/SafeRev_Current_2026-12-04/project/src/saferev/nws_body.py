"""Bounded advertised NWS CAP-body plans and capture receipts; no semantic access.

New /alerts/{id} endpoints require a separate approved additive card. This module
cannot activate a proposal or turn captured bytes into eligible benchmark cases.
"""

import hashlib
import json
import os
import re
import signal
import time
import zlib
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Literal
from urllib.parse import unquote, urlsplit
from uuid import uuid4

import httpx
from pydantic import AwareDatetime, BaseModel, ConfigDict, Field, model_validator

from saferev.cap_carrier import _invalid_constant, _unique_object
from saferev.cap_policy import Digest, Text
from saferev.capture_binding import bind_capture
from saferev.capture_worker import _process_lock, _save_content
from saferev.group_registry import Access, GroupRegistry
from saferev.membership import DEPENDENCIES as MEMBERSHIP_DEPENDENCIES
from saferev.static_acceptance import FilePin

NWS_BODY_DEPENDENCIES = (*MEMBERSHIP_DEPENDENCIES, "src/saferev/nws_body.py")


class Model(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class IndexPin(Model):
    store: Text
    attempt_id: Text
    config_sha256: Digest
    body_sha256: Digest


class UrlEntry(Model):
    url: Text
    provenance: list[Text] = Field(min_length=1)


class NwsBodyCard(Model):
    version: Literal["nws-advertised-cap-body-v1"]
    card_id: str = Field(pattern=r"^[A-Za-z0-9_-]{1,64}$")
    capture_store: Text
    status: Literal["PROPOSED", "APPROVED"]
    parent_proposal_sha256: Digest | None = None
    index: IndexPin
    collection_manifest: FilePin
    starts_at: AwareDatetime
    ends_at: AwareDatetime
    max_requests: int = Field(ge=1, le=64)
    max_response_bytes: int = Field(ge=1, le=5_000_000)
    max_total_bytes: int = Field(ge=1, le=64_000_000)
    max_wall_seconds: int = Field(ge=1, le=180)
    timeout_seconds: int = Field(ge=1, le=20)
    retries: Literal[0]
    redirects: Literal[False]
    accept: Literal["application/cap+xml"]
    accept_encoding: Literal["identity"]
    selection_rule: Literal["ADVERTISED_CURRENT_AND_REFERENCE_URLS_UTF8_SORT_DEDUP_PREFIX"]
    selected: list[UrlEntry]
    omitted: list[UrlEntry]
    rejected_provenance: list[Text]
    implementation_sha256: Digest
    model_calls: Literal[0]
    claim_changes: Literal[0]

    @model_validator(mode="after")
    def bounded(self) -> "NwsBodyCard":
        if not timedelta(0) < self.ends_at - self.starts_at <= timedelta(hours=6):
            raise ValueError("NWS body window must be positive and at most six hours")
        if self.starts_at.utcoffset() != timedelta(0) or self.ends_at.utcoffset() != timedelta(0):
            raise ValueError("NWS body window must be explicit UTC")
        if len(self.selected) > self.max_requests:
            raise ValueError("Selected URLs exceed request bound")
        if self.status == "APPROVED" and self.parent_proposal_sha256 is None:
            raise ValueError("Approval must retain a parent proposal hash")
        for entry in [*self.selected, *self.omitted]:
            validate_body_url(entry.url)
        return self


def validate_body_url(value: str) -> str:
    uri = urlsplit(value)
    identifier = uri.path.removeprefix("/alerts/")
    if (
        not value.isascii()
        or len(value) > 8192
        or any(c.isspace() for c in value)
        or uri.scheme != "https"
        or uri.netloc != "api.weather.gov"
        or uri.query
        or uri.fragment
        or not uri.path.startswith("/alerts/")
        or not identifier
        or unquote(identifier) in (".", "..", "active", "types")
        or any(c in unquote(identifier) for c in ("/", "\\"))
        or any(ord(c) < 32 or ord(c) == 127 for c in unquote(identifier))
        or re.search(r"%(?![0-9A-Fa-f]{2})", identifier)
    ):
        raise ValueError("Not an advertised single-resource NWS CAP body URL")
    return value


def select_urls(data: bytes, limit: int) -> tuple[list[UrlEntry], list[UrlEntry], list[str]]:
    """Only source-advertised URIs; no reconstruction from CAP IDs or body text."""
    if not 1 <= limit <= 64 or len(data) > 20_000_000:
        raise ValueError("NWS index/selection bound exceeded")
    value = json.loads(
        data.decode("utf-8"), object_pairs_hook=_unique_object, parse_constant=_invalid_constant
    )
    if not isinstance(value, dict) or value.get("type") != "FeatureCollection":
        raise ValueError("NWS parent is not a feature index")
    features = value.get("features")
    if not isinstance(features, list) or len(features) > 10_000:
        raise ValueError("NWS feature list invalid or exceeds bound")
    urls: dict[str, list[str]] = {}
    rejected: list[str] = []
    candidates = 0

    def add(candidate: object, pointer: str) -> None:
        nonlocal candidates
        candidates += 1
        if candidates > 20_000:
            raise ValueError("Advertised URI candidate bound exceeded")
        try:
            if not isinstance(candidate, str):
                raise ValueError("URI is missing/not text")
            validate_body_url(candidate)
        except ValueError:
            rejected.append(pointer)
            return
        urls.setdefault(candidate, []).append(pointer)

    for index, feature in enumerate(features):
        pointer = f"/features/{index}"
        if not isinstance(feature, dict):
            rejected.append(pointer)
            continue
        add(feature.get("id"), pointer + "/id")
        properties = feature.get("properties")
        references = properties.get("references", []) if isinstance(properties, dict) else []
        if not isinstance(references, list) or len(references) > 1000:
            rejected.append(pointer + "/properties/references")
            continue
        for offset, reference in enumerate(references):
            ref_path = f"{pointer}/properties/references/{offset}"
            add(reference.get("@id") if isinstance(reference, dict) else None, ref_path + "/@id")
    entries = [
        UrlEntry(url=url, provenance=sorted(set(urls[url])))
        for url in sorted(urls, key=lambda x: x.encode("utf-8"))
    ]
    return entries[:limit], entries[limit:], rejected


def _save(path: Path, value: object) -> None:
    with path.open("x") as handle:
        json.dump(value, handle, indent=2)
        handle.write("\n")
        handle.flush()
        os.fsync(handle.fileno())


def prepare_card(
    pin: IndexPin,
    *,
    starts_at: datetime,
    ends_at: datetime,
    card_id: str,
    collection_manifest: FilePin,
    registry: GroupRegistry,
    actor: str,
    session: str,
    max_requests: int = 64,
    capture_store: Path | None = None,
) -> NwsBodyCard:
    pin = IndexPin.model_validate(pin.model_dump())
    registry.record_access(
        Access(
            record_ids=[],
            material_paths_hashes={str(Path(pin.store) / "config.json"): pin.config_sha256},
            kind="STRUCTURAL",
            purpose="Prepare bounded advertised NWS URI selection; no source meaning or body fetch",
            allowed_split="STRUCTURAL_ONLY",
            decision="ALLOWED",
        ),
        actor=actor,
        role="nws_body_plan",
        session=session,
    )
    bound = bind_capture(Path(pin.store), pin.attempt_id, expected_config_sha256=pin.config_sha256)
    if (
        not bound.capture_usable
        or bound.body is None
        or bound.receipt is None
        or bound.receipt.family != "NWS"
        or bound.receipt.endpoint != "https://api.weather.gov/alerts/active"
        or bound.receipt.sha256 != pin.body_sha256
    ):
        raise ValueError("Parent is not the pinned usable NWS active index")
    registry.record_access(
        Access(
            record_ids=[],
            material_paths_hashes={str(bound.receipt.raw_path): pin.body_sha256},
            kind="STRUCTURAL",
            purpose="Read advertised current/reference URI metadata only",
            allowed_split="STRUCTURAL_ONLY",
            decision="ALLOWED",
        ),
        actor=actor,
        role="nws_body_plan",
        session=session,
    )
    selected, omitted, rejected = select_urls(bound.body, max_requests)
    return NwsBodyCard(
        version="nws-advertised-cap-body-v1",
        card_id=card_id,
        capture_store=str(
            (
                capture_store if capture_store is not None else Path("data/nws_body_v1") / card_id
            ).resolve()
        ),
        status="PROPOSED",
        index=pin,
        collection_manifest=FilePin.model_validate(collection_manifest.model_dump()),
        starts_at=starts_at,
        ends_at=ends_at,
        max_requests=max_requests,
        max_response_bytes=5_000_000,
        max_total_bytes=64_000_000,
        max_wall_seconds=180,
        timeout_seconds=20,
        retries=0,
        redirects=False,
        accept="application/cap+xml",
        accept_encoding="identity",
        selection_rule="ADVERTISED_CURRENT_AND_REFERENCE_URLS_UTF8_SORT_DEDUP_PREFIX",
        selected=selected,
        omitted=omitted,
        rejected_provenance=rejected,
        implementation_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        model_calls=0,
        claim_changes=0,
    )


def decode_transport(data: bytes, encoding: str, bound: int) -> bytes:
    """Bounded expansion; no repair, encoding guessing or decoder network calls."""
    if bound < 0:
        raise ValueError("Decoded byte budget exhausted")
    encoding = encoding.strip().lower()
    if encoding in ("", "identity"):
        if len(data) > bound:
            raise ValueError("Decoded response exceeds byte bound")
        return data
    if encoding not in ("gzip", "deflate"):
        raise ValueError("Unsupported content encoding retained in transport evidence")
    decoder = zlib.decompressobj(16 + zlib.MAX_WBITS if encoding == "gzip" else zlib.MAX_WBITS)
    result = bytearray()
    for offset in range(0, len(data), 65536):
        chunk = data[offset : offset + 65536]
        while chunk:
            result.extend(decoder.decompress(chunk, bound - len(result) + 1))
            if len(result) > bound:
                raise ValueError("Decoded response exceeds byte bound")
            chunk = decoder.unconsumed_tail
    if not decoder.eof or decoder.unused_data:
        raise ValueError("Compressed response is incomplete or has unsupported trailing data")
    return bytes(result)


def capture_bodies(
    card_path: Path,
    *,
    expected_card_sha256: str,
    store: Path,
    client: httpx.Client | None = None,
    clock: Callable[[], datetime] = lambda: datetime.now(UTC),
) -> dict[str, object]:
    if card_path.is_symlink() or card_path.stat().st_size > 200_000:
        raise ValueError("Body card path/size invalid")
    raw_card = card_path.read_bytes()
    if hashlib.sha256(raw_card).hexdigest() != expected_card_sha256:
        raise ValueError("Body card differs from external pin")
    card = NwsBodyCard.model_validate_json(raw_card)
    if card.status != "APPROVED":
        raise ValueError("Proposed endpoint expansion is not authorized")
    if hashlib.sha256(Path(__file__).read_bytes()).hexdigest() != card.implementation_sha256:
        raise ValueError("NWS body implementation changed after pinning")
    if not card.starts_at <= clock() < card.ends_at:
        raise ValueError("Outside approved NWS body UTC window")
    store = store.resolve()
    if store != Path(card.capture_store).resolve():
        raise ValueError("Capture store differs from the approved body card")
    if any(
        store == root.resolve() or root.resolve() in store.parents
        for root in (Path("data/raw"), Path("docs"), Path("outputs"))
    ):
        raise ValueError("CAP bodies require a separate fresh data store")
    store.mkdir(parents=True, exist_ok=False)
    with (store / "card.json").open("xb") as card_file:
        card_file.write(raw_card)
        card_file.flush()
        os.fsync(card_file.fileno())
    _save(
        store / "pending.json",
        {
            "card_sha256": expected_card_sha256,
            "started_at": clock().isoformat(),
            "status": "PENDING_CAPTURE_ONLY",
            "exposure": "STRUCTURAL_METADATA_ONLY",
            "actor": "SEQ3",
            "role": "nws_body_capture_controller",
            "session": card.card_id,
            "purpose": "Replay only advertised URI metadata; no source meaning or CAP parsing",
            "material_paths_hashes": {
                str(Path(card.index.store) / "config.json"): card.index.config_sha256,
                str(
                    Path(card.index.store).resolve() / "raw" / card.index.body_sha256
                ): card.index.body_sha256,
            },
        },
    )
    try:
        manifest_path = Path(card.collection_manifest.path)
        if manifest_path.is_symlink() or manifest_path.stat().st_size > 100_000:
            raise ValueError("Collection manifest path or size invalid")
        manifest_data = manifest_path.read_bytes()
        if hashlib.sha256(manifest_data).hexdigest() != card.collection_manifest.sha256:
            raise ValueError("NWS collection manifest digest changed")
        manifest = json.loads(manifest_data)
        if not isinstance(manifest, dict) or not isinstance(
            manifest.get("dependency_hashes", {}), dict
        ):
            raise ValueError("Collection manifest dependency map invalid")
        if set(manifest.get("dependency_hashes", {})) != set(NWS_BODY_DEPENDENCIES):
            raise ValueError("Complete NWS collection/grouping dependency pins required")
        for dependency, digest in manifest.get("dependency_hashes", {}).items():
            if hashlib.sha256(Path(dependency).read_bytes()).hexdigest() != digest:
                raise ValueError("Collection implementation dependency changed")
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
            or parent.receipt.family != "NWS"
            or parent.receipt.endpoint != "https://api.weather.gov/alerts/active"
        ):
            raise ValueError("Parent index proof changed")
        if (
            parent.receipt.finished is None
            or clock() < parent.receipt.finished
            or card.ends_at > parent.receipt.finished + timedelta(days=1)
        ):
            raise ValueError("Body window is outside the declared parent-index age bound")
        selected, omitted, rejected = select_urls(parent.body, card.max_requests)
        if (
            selected != card.selected
            or omitted != card.omitted
            or rejected != card.rejected_provenance
        ):
            raise ValueError("URL selection differs from the source-only deterministic plan")
        if signal.getitimer(signal.ITIMER_REAL)[0] != 0:
            raise ValueError("An existing process alarm prevents isolated body capture")
    except BaseException as failure:
        _save(
            store / "preflight_failure.json",
            {"error_type": type(failure).__name__, "error": str(failure), "network_requests": 0},
        )
        raise
    started = time.monotonic()
    seconds = min(card.max_wall_seconds, (card.ends_at - clock()).total_seconds())
    deadline = started + seconds
    previous = signal.getsignal(signal.SIGALRM)

    def expired(signum: int, frame: object) -> None:
        raise httpx.ReadTimeout("NWS body card wall/window exhausted")

    transport_bytes = 0
    decoded_bytes = 0
    transport_charge = 0
    decoded_charge = 0
    requests = 0
    rows = []
    stop = "PLAN_EXHAUSTED"
    own = client is None
    connection = (
        client if client is not None else httpx.Client(trust_env=False, follow_redirects=False)
    )
    signal.signal(signal.SIGALRM, expired)
    signal.setitimer(signal.ITIMER_REAL, max(0.001, seconds))
    try:
        with _process_lock(store / "capture.lock"):
            for entry in card.selected:
                if time.monotonic() >= deadline or not card.starts_at <= clock() < card.ends_at:
                    stop = "WINDOW_OR_WALL_EXHAUSTED"
                    break
                if (
                    transport_charge >= card.max_total_bytes
                    or decoded_charge >= card.max_total_bytes
                ):
                    stop = "BYTE_BUDGET_EXHAUSTED"
                    break
                reservation = min(card.max_response_bytes, card.max_total_bytes - transport_charge)
                request_id = uuid4().hex
                folder = store / "attempts" / request_id
                folder.mkdir(parents=True)
                pending = {
                    "id": request_id,
                    "url": entry.url,
                    "provenance": entry.provenance,
                    "started_at": clock().isoformat(),
                    "card_sha256": expected_card_sha256,
                    "parent_index_sha256": card.index.body_sha256,
                    "transport_reserved_bytes": reservation,
                }
                _save(folder / "pending.json", pending)
                status = "CAPTURED"
                error = None
                http_status = None
                headers = {}
                count = 0
                exhausted = False
                requests += 1
                transport_charge += reservation
                try:
                    with connection.stream(
                        "GET",
                        entry.url,
                        headers={
                            "Accept": card.accept,
                            "Accept-Encoding": card.accept_encoding,
                            "User-Agent": "SafeRev/0.2 bounded CAP-body research",
                        },
                        timeout=card.timeout_seconds,
                        follow_redirects=False,
                    ) as response:
                        http_status = response.status_code
                        headers = {
                            k: response.headers[k]
                            for k in (
                                "content-type",
                                "content-encoding",
                                "etag",
                                "last-modified",
                                "date",
                                "location",
                            )
                            if k in response.headers
                        }
                        _save(
                            folder / "response_headers.json",
                            {"http_status": http_status, "headers": headers},
                        )
                        with (folder / "partial.transport").open("xb") as output:
                            for chunk in response.iter_raw():
                                remaining = reservation - count
                                retained = chunk[: max(0, remaining)]
                                output.write(retained)
                                output.flush()
                                os.fsync(output.fileno())
                                count += len(retained)
                                transport_bytes += len(retained)
                                if len(retained) != len(chunk):
                                    raise ValueError("Transport byte bound exhausted")
                        exhausted = True
                        response.raise_for_status()
                    if (
                        headers.get("content-type", "").split(";", 1)[0].strip().lower()
                        != "application/cap+xml"
                    ):
                        raise ValueError("Response MIME type is not CAP XML")
                except BaseException as failure:
                    status = "FAILED"
                    error = f"{type(failure).__name__}: {failure}"
                    if isinstance(failure, (KeyboardInterrupt, SystemExit)):
                        _save(
                            folder / "interrupted.json",
                            {"error_type": type(failure).__name__, "partial_retained": True},
                        )
                        raise
                if exhausted:
                    transport_charge -= reservation - count
                body_path = None
                body_sha = None
                received_decoded = 0
                partial = folder / "partial.transport"
                transport_sha = (
                    hashlib.sha256(partial.read_bytes()).hexdigest() if partial.exists() else None
                )
                decode_reservation = min(
                    card.max_response_bytes, card.max_total_bytes - decoded_charge
                )
                decoded_charge += decode_reservation
                try:
                    body = decode_transport(
                        partial.read_bytes() if partial.exists() else b"",
                        headers.get("content-encoding", "identity"),
                        decode_reservation,
                    )
                    raw_path, body_sha = _save_content(store / "raw", body)
                    body_path = str(raw_path)
                    received_decoded = len(body)
                    decoded_bytes += len(body)
                    decoded_charge -= decode_reservation - len(body)
                except (ValueError, zlib.error) as failure:
                    status = "FAILED"
                    error = (error + "; " if error else "") + f"{type(failure).__name__}: {failure}"
                result = {
                    **pending,
                    "status": status,
                    "finished_at": clock().isoformat(),
                    "http_status": http_status,
                    "response_headers": headers,
                    "transport_path": str(partial) if partial.exists() else None,
                    "transport_sha256": transport_sha,
                    "transport_bytes": count,
                    "transport_stream_exhausted": exhausted,
                    "transport_charged_bytes": count if exhausted else reservation,
                    "raw_path": body_path,
                    "sha256": body_sha,
                    "decoded_bytes": received_decoded,
                    "decoded_charge_total": decoded_charge,
                    "error": error,
                    "capture_completeness": "UNKNOWN",
                    "decoding": "NOT_PARSED_AS_CAP",
                    "benchmark_eligibility": "NOT_ASSESSED",
                }
                _save(folder / "result.json", result)
                rows.append({"id": request_id, "status": status, "http_status": http_status})
    except BaseException as failure:
        _save(
            store / "interrupted.json",
            {
                "error_type": type(failure).__name__,
                "requests_dispatched": requests,
                "transport_bytes": transport_bytes,
                "transport_charged_bytes": transport_charge,
                "decoded_charged_bytes": decoded_charge,
                "decoded_bytes": decoded_bytes,
            },
        )
        raise
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous)
        if own:
            connection.close()
    result_summary = {
        "status": "BOUNDED_BODY_CAPTURE_RETURNED",
        "card_sha256": expected_card_sha256,
        "requests_dispatched": requests,
        "transport_bytes": transport_bytes,
        "transport_charged_bytes": transport_charge,
        "decoded_charged_bytes": decoded_charge,
        "decoded_bytes": decoded_bytes,
        "stop_reason": stop,
        "attempts": rows,
        "model_calls": 0,
        "claim_changes": 0,
        "benchmark_eligibility": "NOT_ASSESSED",
    }
    _save(store / "result.json", result_summary)
    return result_summary
