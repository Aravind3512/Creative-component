"""Read-only, offline binding of a terminal root cycle to its exact source carrier.

This is a proposal input, not child acquisition approval or dispatch authority.
Use only quiescent private capture stores under the existing exposure policy.
"""

import hashlib
import json
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from saferev.capture_binding import bind_capture
from saferev.capture_worker import CaptureConfig
from saferev.operations.campaign import campaign_sha
from saferev.operations.campaign_store import CampaignLedger, CycleCompletion
from saferev.operations.contracts import FAMILIES, Family
from saferev.sources import SOURCES


@dataclass(frozen=True)
class RootContext:
    cycle_id: str
    attempt_id: str
    config_sha256: str
    proof_sha256: str
    carrier_sha256: str
    finished_at: datetime
    cycle_ends_at: datetime
    carrier: bytes


def _read_pinned(path: Path, expected: str) -> bytes:
    if path.is_symlink() or not path.is_file():
        raise ValueError("Missing or unsafe root metadata")
    with path.open("rb") as handle:
        raw = handle.read(100_001)
    if len(raw) > 100_000 or hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError("Root metadata differs from its pin")
    return raw


def _unique(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate root metadata key")
        result[key] = value
    return result


def bind_root_family_context(
    ledger: CampaignLedger,
    capture_root: Path,
    *,
    family: Family,
    cycle_id: str,
    expected_campaign_sha256: str,
    expected_config_sha256: str,
    expected_carrier_sha256: str,
) -> RootContext:
    """Rebind one family from a terminal root cycle without requiring NWS success."""
    if family not in FAMILIES:
        raise ValueError("Unknown root source family")
    with ledger._db() as db:
        plan = ledger._bound(db)
        if campaign_sha(plan) != expected_campaign_sha256:
            raise ValueError("Root campaign differs from external pin")
        row = db.execute(
            "SELECT * FROM op_collection_cycle WHERE id=? AND campaign=?",
            (cycle_id, ledger.identifier),
        ).fetchone()
        if row is None or row["status"] not in {"CAPTURED", "PARTIAL"}:
            raise ValueError("Completed root cycle required")
        cycle = ledger._cycle(row, plan)
        completion = CycleCompletion.model_validate_json(row["completion"])
        if completion.status != row["status"] or completion.proof_sha256 is None:
            raise ValueError("Terminal root completion proof required")
    folder = capture_root / cycle.id / "capture"
    if any(path.is_symlink() for path in (capture_root, folder.parent, folder)):
        raise ValueError("Root capture directories must not be symlinks")
    if (
        plan.capture_root is not None
        and capture_root.resolve() != Path(plan.capture_root).resolve()
    ):
        raise ValueError("Capture destination differs from campaign")
    if (folder / "guard_failure.json").exists():
        raise ValueError("Retained root guard failure")
    raw = _read_pinned(folder / "guard_result.json", completion.proof_sha256)
    proof = json.loads(raw, object_pairs_hook=_unique)
    if (
        not isinstance(proof, dict)
        or proof.get("status")
        not in {"BOUNDED_CAPTURE_CYCLE_RETURNED", "BOUNDED_FAST_ROOT_CYCLE_RETURNED"}
        or proof.get("transport_decoding") != "BOUNDED_V2"
        or proof.get("model_calls") != 0
        or proof.get("dispatch_attempts") != completion.dispatch_attempts
        or proof.get("transport_bytes_retained") != completion.transport_bytes
        or not isinstance(proof.get("outcomes"), list)
    ):
        raise ValueError("Invalid retained root guard proof")
    config = CaptureConfig.model_validate_json(
        _read_pinned(folder / "config.json", expected_config_sha256)
    )
    if (config.cohort_id, config.starts_at, config.ends_at) != (
        cycle.id,
        cycle.due_at,
        cycle.ends_at,
    ):
        raise ValueError("Root config differs from retained cycle")
    outcomes = [r for r in proof["outcomes"] if isinstance(r, dict) and r.get("stream") == family]
    if len(outcomes) != 1 or outcomes[0].get("status") != "CAPTURED":
        raise ValueError(f"Exactly one captured {family} root required")
    attempt = outcomes[0].get("attempt")
    if not isinstance(attempt, str) or not attempt:
        raise ValueError("Root attempt identity required")
    binding = bind_capture(folder, attempt, expected_config_sha256=expected_config_sha256)
    receipt = binding.receipt
    if (
        not binding.capture_usable
        or binding.body is None
        or receipt is None
        or receipt.family != ("GTFS_RT" if family == "GTFS" else family)
        or receipt.stream != family
        or receipt.endpoint != next(source.endpoint for source in SOURCES if source.key == family)
        or json.loads(receipt.params, object_pairs_hook=_unique)
        != next(feed.params for feed in plan.feeds if feed.family == family)
        or receipt.finished is None
        or not cycle.due_at <= receipt.finished < cycle.ends_at
        or receipt.sha256 != expected_carrier_sha256
        or receipt.received != outcomes[0].get("received_bytes")
        or receipt.http_status != outcomes[0].get("http_status")
    ):
        raise ValueError(f"{family} root receipt or exact carrier binding failed")
    return RootContext(
        cycle.id,
        attempt,
        expected_config_sha256,
        completion.proof_sha256,
        expected_carrier_sha256,
        receipt.finished,
        cycle.ends_at,
        binding.body,
    )


def bind_root_context(
    ledger: CampaignLedger,
    capture_root: Path,
    *,
    cycle_id: str,
    expected_campaign_sha256: str,
    expected_config_sha256: str,
    expected_carrier_sha256: str,
) -> RootContext:
    """Compatible NWS-specific entry point for child proposal/acquisition."""
    return bind_root_family_context(
        ledger,
        capture_root,
        family="NWS",
        cycle_id=cycle_id,
        expected_campaign_sha256=expected_campaign_sha256,
        expected_config_sha256=expected_config_sha256,
        expected_carrier_sha256=expected_carrier_sha256,
    )
