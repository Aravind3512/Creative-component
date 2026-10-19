"""Fixed authored wire cases; packaged resources keep the inspector offline/portable."""

import base64
import hashlib
import json
from importlib.resources import files

from saferev.cap_policy import CapSource
from saferev.claim_contract import Family
from saferev.gtfs_policy import GtfsSource
from saferev.revision.cap_adapter import AuthoredCapChain, inspect_authored_cap
from saferev.revision.snapshot_adapters import (
    AuthoredSnapshotChain,
    inspect_authored_gtfs,
    inspect_authored_wzdx,
)
from saferev.wzdx_policy import WzdxSource

CAP_CASES = {
    "Declared update and cancellation": "declared_update_cancel",
    "Missing declared parent": "missing_parent",
    "Conflicting parent versions": "conflicting_parent",
}
SNAPSHOT_CASES = {
    "GTFS_RT": {
        "Changed observation": "gtfs-change",
        "Repeated observation": "gtfs-repeat",
        "Missing static context": "gtfs-missing-context",
    },
    "WZDX": {
        "Changed observation": "wzdx-change",
        "Clock-only change": "wzdx-clock-only",
        "Missing publisher context": "wzdx-missing-context",
    },
}


def protocol_cases(family: Family) -> tuple[str, ...]:
    return tuple(CAP_CASES if family in {"NWS", "IPAWS"} else SNAPSHOT_CASES[family])


def inspect_protocol_example(family: Family, case: str) -> AuthoredCapChain | AuthoredSnapshotChain:
    """Read only allowlisted packaged authored inputs and apply actual policy adapters."""
    if case not in protocol_cases(family):
        raise ValueError("Unknown authored protocol case")
    name = (
        f"{family.lower()}_{CAP_CASES[case]}_inputs.json"
        if family in {"NWS", "IPAWS"}
        else f"{SNAPSHOT_CASES[family][case]}-input.json"
    )
    root = files("saferev.revision").joinpath("examples")
    raw = root.joinpath(name).read_bytes()
    manifest = json.loads(root.joinpath("manifest.json").read_bytes())
    if hashlib.sha256(raw).hexdigest() != manifest[name]["sha256"]:
        raise ValueError("Authored protocol resource checksum mismatch")
    rows = json.loads(raw)
    if family in {"NWS", "IPAWS"}:
        return inspect_authored_cap(
            [CapSource(data=r["data"].encode(), context=r["context"]) for r in rows]
        )
    sources = [
        {"data": base64.b64decode(r["data_base64"], validate=True), "context": r["context"]}
        for r in rows
    ]
    if family == "GTFS_RT":
        return inspect_authored_gtfs([GtfsSource.model_validate(s) for s in sources])
    return inspect_authored_wzdx([WzdxSource.model_validate(s) for s in sources])
