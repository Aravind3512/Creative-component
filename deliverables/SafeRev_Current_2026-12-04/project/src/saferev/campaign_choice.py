"""Validate a finite campaign and durably reserve its one-of-many body slot."""

import hashlib
import json
from collections.abc import Mapping
from datetime import datetime
from pathlib import Path

from saferev.capture_guard import GuardCard
from saferev.capture_worker import CaptureConfig, _process_lock
from saferev.fresh_intake import ENDPOINTS
from saferev.nws_body import NwsBodyCard
from saferev.static_acceptance import FilePin


def read_pin(pin: FilePin) -> bytes:
    pin = FilePin.model_validate(pin)
    path = Path(pin.path)
    if path.is_symlink() or path.stat().st_size > 200_000:
        raise ValueError("Campaign proof path/size invalid")
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != pin.sha256:
        raise ValueError("Campaign proof differs from external pin")
    return data


def mapping(value: object) -> Mapping[str, object]:
    if not isinstance(value, dict) or any(not isinstance(k, str) for k in value):
        raise ValueError("Campaign object required")
    return value


def sequence(value: object) -> list[object]:
    if not isinstance(value, list):
        raise ValueError("Campaign list required")
    return value


def validate_campaign(pin: FilePin) -> list[tuple[FilePin, NwsBodyCard]]:
    campaign = mapping(json.loads(read_pin(pin)))
    if campaign.get("version") != "finite-collection-campaign-v1":
        raise ValueError("Unsupported finite campaign")
    limits = {
        "max_requests": 28,
        "max_wall_seconds": 450,
        "max_transport_bytes": 256_000_000,
        "max_decoded_bytes": 256_000_000,
    }
    if any(type(campaign.get(k)) is not int or campaign[k] != v for k, v in limits.items()):
        raise ValueError("Campaign aggregate bounds differ")
    roots = 0
    options: list[tuple[FilePin, NwsBodyCard]] = []
    for item in sequence(campaign.get("children")):
        child = mapping(item)
        if child.get("kind") == "FOUR_ROOT_SINGLE_USE":
            roots += 1
            guard = GuardCard.model_validate_json(read_pin(FilePin.model_validate(child["card"])))
            config = CaptureConfig.model_validate_json(read_pin(guard.capture_config))
            if (
                config.max_requests != 4
                or config.max_total_bytes > 80_000_000
                or config.max_response_bytes > 20_000_000
                or config.timeout_seconds > 20
                or any(f.endpoint != ENDPOINTS[f.family] for f in config.feeds)
            ):
                raise ValueError("Root campaign child exceeds approved scope/bounds")
        elif child.get("kind") == "CHOOSE_EXACTLY_ONE_BODY_SLOT_AT_MOST":
            if (
                options
                or child.get("choice_receipt_required_before_approval_and_dispatch") is not True
            ):
                raise ValueError("Exactly one body-choice group with receipt required")
            for value in sequence(child.get("options")):
                option = mapping(value)
                body_pin = FilePin.model_validate(option["card"])
                body = NwsBodyCard.model_validate_json(read_pin(body_pin))
                if (
                    body.max_requests > 16
                    or body.max_wall_seconds > 90
                    or body.max_total_bytes > 16_000_000
                    or body.status != "PROPOSED"
                ):
                    raise ValueError("Body child exceeds proposed scope/bounds")
                options.append((body_pin, body))
        else:
            raise ValueError("Unknown campaign child")
    if roots != 3 or len(options) != 8:
        raise ValueError("Campaign requires three roots and eight mutually exclusive body slots")
    for index, (_, body) in enumerate(options):
        if body.selected != options[0][1].selected:
            raise ValueError("Body-slot endpoint/provenance set changed")
        if index and body.starts_at != options[index - 1][1].ends_at:
            raise ValueError("Body-slot windows are not the predefined contiguous sequence")
    if campaign.get("extra_cap_endpoints") != [u.url for u in options[0][1].selected]:
        raise ValueError("Aggregate endpoint list differs from child cards")
    return options


def reserve_body_slot(
    campaign: FilePin, approval: FilePin, state: Path, *, now: datetime
) -> FilePin:
    """This does not approve/execute a child; human approval must already be recorded.

    The selected proposal is the only body card that may be activated. Keep its
    receipt after failures/expiry: remaining slots are never replacement attempts.
    """
    if now.tzinfo is None or now.utcoffset() is None:
        raise ValueError("Campaign clock must be aware")
    approved = mapping(json.loads(read_pin(approval)))
    if approved.get("approved") is not True or approved.get("campaign_sha256") != campaign.sha256:
        raise PermissionError("Explicit approval for this exact aggregate campaign is required")
    options = validate_campaign(campaign)
    current = [(pin, body) for pin, body in options if body.starts_at <= now < body.ends_at]
    if len(current) != 1:
        raise ValueError("Outside the finite body-choice windows")
    if state.is_symlink():
        raise ValueError("Campaign state cannot be a symlink")
    state.mkdir(parents=True, exist_ok=True)
    if (state / "campaign.lock").is_symlink():
        raise ValueError("Campaign lock cannot be a symlink")
    with _process_lock(state / "campaign.lock"):
        if (state / "body_choice.json").exists() or any(
            Path(b.capture_store).exists() for _, b in options
        ):
            raise ValueError("Body campaign already reserved/consumed; never select a replacement")
        pin, body = current[0]
        with (state / "body_choice.json").open("x") as handle:
            json.dump(
                {
                    "campaign": campaign.model_dump(),
                    "approval": approval.model_dump(),
                    "selected_proposal": pin.model_dump(),
                    "capture_store": body.capture_store,
                    "selected_at": now.isoformat(),
                    "charged_max_requests": body.max_requests,
                    "charged_max_wall_seconds": body.max_wall_seconds,
                    "charged_max_bytes_per_layer": body.max_total_bytes,
                },
                handle,
                indent=2,
            )
            handle.flush()
            import os

            os.fsync(handle.fileno())
        return pin
