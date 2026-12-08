"""Compose terminal four-source evidence with prepared intake, without I/O authority."""

import hashlib
import json
from pathlib import Path

from saferev.cap_carrier import _invalid_constant, _unique_object
from saferev.operations.campaign import CampaignApproval, campaign_sha
from saferev.operations.campaign_store import CampaignLedger
from saferev.operations.child_campaign import ChildLedger, child_policy_sha
from saferev.operations.child_capture import RootPins, read_child_acquisition
from saferev.operations.collection import PreparedBatch, prepare_batch
from saferev.operations.contracts import Family
from saferev.operations.root_context import bind_root_family_context


def prepare_root_family(
    parent: CampaignLedger,
    capture_root: Path,
    pins: RootPins,
    family: Family,
    *,
    limit: int = 20,
    child_ledger: ChildLedger | None = None,
    child_directory: Path | None = None,
    expected_child_receipt_sha256: str | None = None,
) -> PreparedBatch:
    """Rebind exact terminal evidence and material mode; never fetch missing context.

    NWS without a child receipt stays CONTEXT_REQUIRED. A supplied child bundle must
    match its independently retained terminal ledger receipt and the same root pins.
    Other families remain processable when NWS was not captured in a partial cycle.
    """
    pins = RootPins.model_validate_json(pins.model_dump_json())
    context = bind_root_family_context(parent, capture_root, family=family, **pins.model_dump())
    with parent._db() as db:
        row = db.execute(
            "SELECT approval_sha FROM op_collection_campaign WHERE id=?", (parent.identifier,)
        ).fetchone()
    approval_path = capture_root / pins.cycle_id / "approval.json"
    if approval_path.is_symlink() or approval_path.stat().st_size > 10_000:
        raise ValueError("Bounded retained root approval required")
    raw = approval_path.read_bytes()
    if row is None or hashlib.sha256(raw).hexdigest() != row[0]:
        raise ValueError("Root approval differs from retained ledger")
    approval = CampaignApproval.model_validate(
        json.loads(raw, object_pairs_hook=_unique_object, parse_constant=_invalid_constant)
    )
    if approval.campaign_sha256 != campaign_sha(parent.plan):
        raise ValueError("Root approval campaign changed")
    supplied = (
        child_ledger is not None,
        child_directory is not None,
        expected_child_receipt_sha256 is not None,
    )
    if any(supplied):
        if family != "NWS" or not all(supplied):
            raise ValueError("Complete NWS child receipt/ledger binding required")
        assert child_ledger is not None and child_directory is not None
        assert expected_child_receipt_sha256 is not None
        policy = child_ledger.policy
        if (
            child_ledger.parent is not parent
            or policy.root_campaign_sha256 != pins.expected_campaign_sha256
        ):
            raise ValueError("Child ledger belongs to another parent")
        saved = child_ledger.inspect_cycle(pins.cycle_id)
        if (
            saved is None
            or saved["status"] not in {"CAPTURED", "PARTIAL", "FAILED"}
            or saved["receipt_sha256"] != expected_child_receipt_sha256
        ):
            raise ValueError("Terminal child ledger receipt required")
        acquired = read_child_acquisition(
            child_directory, expected_receipt_sha256=expected_child_receipt_sha256
        )
        receipt = acquired.receipt
        if (
            receipt.root != pins
            or receipt.policy_sha256 != child_policy_sha(policy)
            or receipt.root_proof_sha256 != context.proof_sha256
            or receipt.child_plan_sha256 != saved["plan_sha256"]
            or receipt.status != saved["status"]
            or (receipt.mode == "AUTHORED_OFFLINE") != (approval.mode == "AUTHORED_OFFLINE")
            or acquired.batch.manifest.selection_limit != limit
        ):
            raise ValueError("Child receipt differs from root/policy/selection")
        return acquired.batch
    return prepare_batch(
        family,
        context.carrier,
        context.finished_at,
        limit=limit,
        authored=approval.mode == "AUTHORED_OFFLINE",
    )
