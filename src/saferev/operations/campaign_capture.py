"""One due root-capture cycle; live mode needs exact external finite approval.

Four-root calls use the frozen v2 entry point. Fast three-root calls reuse its
pinned pre-decoding transport/decoder with an explicit allowlist and skip state.
No CAP-body requests, parsing, storage transfer, models or scheduler installation.
"""

import hashlib
import json
import os
import signal
import sqlite3
import threading
import time
from collections.abc import Callable
from contextlib import closing, suppress
from datetime import UTC, datetime
from pathlib import Path

import httpx

from saferev import capture_guard
from saferev.cap_carrier import _invalid_constant, _unique_object
from saferev.capture_worker import CaptureConfig, CaptureWorker, FeedConfig, _process_lock
from saferev.operations.campaign import (
    CampaignApproval,
    CampaignPlan,
    Cycle,
    campaign_sha,
    implementation_pins,
)
from saferev.operations.campaign_store import (
    CampaignLedger,
    CycleCompletion,
    PostgresCampaignLedger,
)
from saferev.static_acceptance import FilePin


def _pin(path: Path) -> FilePin:
    return FilePin(path=str(path.resolve()), sha256=hashlib.sha256(path.read_bytes()).hexdigest())


def _save(path: Path, value: object) -> None:
    # Small owned control metadata; the shared guard flushes/fsyncs create-only files.
    capture_guard._save(path, value)


def _config(plan: CampaignPlan, cycle: Cycle) -> CaptureConfig:
    return CaptureConfig(
        cohort_id=cycle.id,
        starts_at=cycle.due_at,
        ends_at=cycle.ends_at,
        feeds=[
            FeedConfig(
                family="GTFS_RT" if feed.family == "GTFS" else feed.family,
                publisher=feed.family,
                stream_id=feed.family,
                endpoint=feed.endpoint,
                params=feed.params,
                raw_format="pb" if feed.family == "GTFS" else "json",
                spec_context="operational root only; source completeness unknown",
            )
            for feed in plan.feeds
        ],
        poll_seconds=900,
        max_backoff_seconds=900,
        timeout_seconds=plan.timeout_seconds,
        max_response_bytes=plan.max_decoded_response_bytes,
        max_total_bytes=len(cycle.families) * plan.max_decoded_response_bytes,
        max_requests=len(cycle.families),
        live_enabled=True,
    )


class _OnlyDue(httpx.BaseTransport):
    def __init__(
        self, inner: httpx.BaseTransport, config: CaptureConfig, families: list[str]
    ) -> None:
        self.inner = inner
        self.allowed = {
            str(httpx.URL(feed.endpoint, params=feed.params))
            for feed in config.feeds
            if feed.stream_id in families
        }
        self.seen: set[str] = set()

    def handle_request(self, request: httpx.Request) -> httpx.Response:
        url = str(request.url)
        if request.method != "GET" or url not in self.allowed or url in self.seen:
            raise httpx.ReadError("Request outside this finite due-root set")
        self.seen.add(url)
        return self.inner.handle_request(request)

    def close(self) -> None:
        self.inner.close()


def _fast_cycle(
    config: CaptureConfig,
    card: capture_guard.GuardCard,
    store: Path,
    transport: httpx.BaseTransport | None,
    clock: Callable[[], datetime],
    families: list[str],
) -> dict[str, object]:
    if store.exists() or not config.starts_at <= clock() < config.ends_at:
        raise ValueError("New capture store and current cycle window required")
    seconds = min(card.max_wall_seconds, (config.ends_at - clock()).total_seconds())
    if seconds <= 0:
        raise ValueError("Cycle expired before dispatch")
    worker = CaptureWorker(config, store)
    # The four-feed worker/receipt format stays unchanged; non-due archive cannot dispatch.
    with closing(worker._connect()) as db:
        db.execute("INSERT INTO scheduling VALUES(?,?,?)", ("IPAWS", config.ends_at.isoformat(), 0))
        db.commit()
    inner = transport if transport is not None else httpx.HTTPTransport(retries=0, trust_env=False)
    guarded = capture_guard._Transport(
        _OnlyDue(inner, config, families), worker, card, time.monotonic() + seconds
    )
    previous = signal.getsignal(signal.SIGALRM)

    def expired(signum: int, frame: object) -> None:
        raise httpx.ReadTimeout("Finite fast-cycle wall deadline exhausted")

    _save(
        store / "guard_pending.json",
        {
            "mode": "FAST_ROOT_SUBSET_V1_USING_V2_TRANSPORT",
            "families": families,
            "started_at": clock().isoformat(),
            "max_elapsed_seconds": seconds,
        },
    )
    signal.signal(signal.SIGALRM, expired)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        with httpx.Client(
            transport=guarded,
            trust_env=False,
            follow_redirects=False,
            headers={"Accept-Encoding": "gzip, deflate, identity"},
        ) as client:
            outcomes = worker.cycle(client, clock=clock)
        result: dict[str, object] = {
            "status": "BOUNDED_FAST_ROOT_CYCLE_RETURNED",
            "outcomes": outcomes,
            "dispatch_attempts": guarded.dispatched,
            "transport_bytes_retained": guarded.received,
            "model_calls": 0,
            "transport_decoding": "BOUNDED_V2",
            "decoding": "SOURCE_NOT_PARSED",
        }
        _save(store / "guard_result.json", result)
        return result
    except BaseException as error:
        _save(
            store / "guard_failure.json",
            {
                "error_type": type(error).__name__,
                "dispatch_attempts": guarded.dispatched,
                "transport_bytes_retained": guarded.received,
            },
        )
        raise
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous)
        with _process_lock(worker.folder / "worker.lock"), closing(worker._connect()) as db:
            db.execute(
                "UPDATE attempts SET status='INTERRUPTED',finished=?,error=? WHERE "
                "status='PENDING'",
                (
                    clock().isoformat(),
                    "Fast cycle interrupted; partials retained",
                ),
            )
            db.commit()


def run_due(
    ledger: CampaignLedger,
    approval_path: Path,
    *,
    expected_approval_sha256: str,
    capture_root: Path,
    allow_live: bool = False,
    transport: httpx.BaseTransport | None = None,
    clock: Callable[[], datetime] | None = None,
) -> CycleCompletion | None:
    """Reserve once, capture at most one current window, retain outcome; never retry.

    AUTHORED_OFFLINE requires exact MockTransport. Actual capture additionally needs
    explicit live opt-in, centrally durable PostgreSQL, project binding and a reviewed
    external approval pin. Merely writing an approval JSON is not user authorization.
    """
    if approval_path.is_symlink():
        raise ValueError("Approval cannot be a symlink")
    with approval_path.open("rb") as handle:
        raw = handle.read(10_001)
    if len(raw) > 10_000 or hashlib.sha256(raw).hexdigest() != expected_approval_sha256:
        raise ValueError("Exact external finite approval pin required")
    approval = CampaignApproval.model_validate(
        json.loads(raw.decode(), object_pairs_hook=_unique_object, parse_constant=_invalid_constant)
    )
    plan = ledger.plan  # Independently rebuilt from durable binding, not caller-owned state.
    if (
        approval.campaign_sha256 != campaign_sha(plan)
        or plan.implementation != implementation_pins()
    ):
        raise ValueError("Campaign/implementation differs from approved pins")
    if approval.mode == "AUTHORED_OFFLINE":
        if type(transport) is not httpx.MockTransport or allow_live is not False:
            raise PermissionError("Authored campaign requires exact offline MockTransport")
    elif (
        allow_live is not True
        or transport is not None
        or clock is not None
        or not isinstance(ledger, PostgresCampaignLedger)
        or plan.project_url is None
        or ledger.project_url != plan.project_url
        or plan.capture_root is None
        or capture_root.is_symlink()
        or capture_root.resolve() != Path(plan.capture_root).resolve()
    ):
        raise PermissionError(
            "Actual capture needs live opt-in, project-bound PostgreSQL and system clock"
        )
    if (
        threading.current_thread() is not threading.main_thread()
        or signal.getitimer(signal.ITIMER_REAL)[0] != 0
    ):
        raise RuntimeError("Capture must run alone in the main thread without an existing alarm")
    active_clock = clock or (lambda: datetime.now(UTC))
    item = ledger.claim(active_clock(), approval_sha256=expected_approval_sha256)
    if item is None:
        return None
    try:
        cycle_dir = capture_root / item.cycle.id
        cycle_dir.mkdir(parents=True, exist_ok=False)
        _save(
            cycle_dir / "controller.json",
            {
                "mode": approval.mode,
                "campaign_sha256": campaign_sha(plan),
                "approval_sha256": expected_approval_sha256,
                "lease": item.model_dump(mode="json"),
            },
        )
        approval_copy = cycle_dir / "approval.json"
        with approval_copy.open("xb") as handle:
            handle.write(raw)
            handle.flush()
            os.fsync(handle.fileno())
        config = _config(plan, item.cycle)
        config_path = cycle_dir / "config.json"
        with config_path.open("xb") as handle:
            handle.write(config.model_dump_json(indent=2).encode())
        card = capture_guard.GuardCard(
            version="guarded-four-source-cycle-v2",
            capture_config=_pin(config_path),
            collection_manifest=_pin(approval_copy),
            implementation_sha256=plan.implementation["capture_guard.py"],
            decoder_sha256=plan.implementation["bounded_http.py"],
            max_wall_seconds=plan.max_wall_seconds,
            max_transport_response_bytes=plan.max_transport_response_bytes,
            max_transport_total_bytes=len(item.cycle.families) * plan.max_transport_response_bytes,
            max_dispatch_attempts=4,
            retries=0,
            redirects=False,
            model_calls=0,
        )
        card_path, store = cycle_dir / "transport_card.json", cycle_dir / "capture"
        _save(card_path, card.model_dump(mode="json"))
        if len(item.cycle.families) == 4:
            answer = capture_guard.guarded_capture(
                card_path,
                expected_card_sha256=_pin(card_path).sha256,
                store=store,
                transport=transport,
                clock=active_clock,
            )
        else:
            answer = _fast_cycle(
                config, card, store, transport, active_clock, list(item.cycle.families)
            )
        with closing(
            sqlite3.connect((store / "captures.sqlite").resolve().as_uri() + "?mode=ro", uri=True)
        ) as db:
            rows = db.execute("SELECT id,status,received FROM attempts").fetchall()
        successes = sum(row[1] == "CAPTURED" for row in rows)
        decoded_bytes = 0
        for identifier, outcome, _received in rows:
            path = store / "transport" / identifier / "decode_result.json"
            if not path.exists():
                if outcome == "CAPTURED":
                    raise ValueError("Captured response lacks retained decoder accounting")
                continue
            with path.open("rb") as handle:
                metadata = handle.read(10_001)
            if len(metadata) > 10_000:
                raise ValueError("Decoder accounting exceeds metadata bound")
            value = json.loads(
                metadata, object_pairs_hook=_unique_object, parse_constant=_invalid_constant
            )
            count = value.get("decoded_bytes") if isinstance(value, dict) else None
            if type(count) is not int or not 0 <= count <= plan.max_decoded_response_bytes:
                raise ValueError("Invalid retained decoder byte count")
            decoded_bytes += count
        status = (
            "CAPTURED"
            if successes == len(item.cycle.families)
            else "PARTIAL"
            if successes
            else "FAILED"
        )
        completion = CycleCompletion.model_validate(
            {
                "status": status,
                "dispatch_attempts": answer["dispatch_attempts"],
                "transport_bytes": answer["transport_bytes_retained"],
                "decoded_bytes": decoded_bytes,
                "proof_sha256": _pin(store / "guard_result.json").sha256,
            }
        )
        return ledger.finish(item, completion, active_clock())
    except BaseException as error:
        with suppress(Exception):
            ledger.finish(
                item,
                CycleCompletion(
                    status="INTERRUPTED",
                    dispatch_attempts=0,
                    transport_bytes=0,
                    decoded_bytes=0,
                    error_type=type(error).__name__,
                ),
                active_clock(),
            )
        raise


def run_approved_file(
    plan_path: Path,
    approval_path: Path,
    *,
    expected_plan_sha256: str,
    expected_approval_sha256: str,
    allow_live: bool = False,
) -> CycleCompletion | None:
    """Explicit operator entry: inspect both pins before any database connection.

    This is not an approval creator. Only invoke after the exact finite campaign and
    resource/destination have been authorized; no permanent trigger is installed.
    """
    if allow_live is not True:
        raise PermissionError("Explicit live opt-in required")
    if plan_path.is_symlink() or approval_path.is_symlink():
        raise ValueError("Plan/approval cannot be symlinks")
    with plan_path.open("rb") as handle:
        raw = handle.read(100_001)
    if len(raw) > 100_000 or hashlib.sha256(raw).hexdigest() != expected_plan_sha256:
        raise ValueError("Exact finite plan pin required")
    plan = CampaignPlan.model_validate(
        json.loads(raw.decode(), object_pairs_hook=_unique_object, parse_constant=_invalid_constant)
    )
    if (
        raw != plan.model_dump_json(indent=2).encode()
        or plan.implementation != implementation_pins()
    ):
        raise ValueError("Canonical current implementation-bound plan required")
    with approval_path.open("rb") as handle:
        approval_raw = handle.read(10_001)
    if (
        len(approval_raw) > 10_000
        or hashlib.sha256(approval_raw).hexdigest() != expected_approval_sha256
    ):
        raise ValueError("Exact finite approval pin required")
    approval = CampaignApproval.model_validate(
        json.loads(
            approval_raw.decode(),
            object_pairs_hook=_unique_object,
            parse_constant=_invalid_constant,
        )
    )
    if (
        approval.mode != "USER_APPROVED_FINITE_CAPTURE"
        or approval.campaign_sha256 != campaign_sha(plan)
        or plan.project_url is None
        or plan.capture_root is None
    ):
        raise PermissionError("Project/destination-bound approved root campaign required")
    ledger = PostgresCampaignLedger.from_environment(plan)
    return run_due(
        ledger,
        approval_path,
        expected_approval_sha256=expected_approval_sha256,
        capture_root=Path(plan.capture_root),
        allow_live=True,
    )
