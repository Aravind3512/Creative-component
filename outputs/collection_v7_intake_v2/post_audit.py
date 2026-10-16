"""Reuse the corrected independent audit for a new v7 sealed transaction only."""

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
from typing import Protocol, cast

from saferev.checkpoint_registry import CheckpointRegistry
from saferev.group_registry import GroupRegistry

OUT = Path("outputs/collection_v7_intake_v2/post_audit")
PARENT = Path("outputs/collection_v6_execution_v1/post_intake_audit_v2/audit_intake.py")


class RetainedAuditor(Protocol):
    OUT: Path
    RUN: Path
    CARD: Path
    CARD_SHA: str
    INTAKE_SESSION: str
    SESSION: str
    GroupRegistry: type[GroupRegistry]

    def audit(self, result_sha: str) -> None: ...
    def save(self, name: str, value: object) -> None: ...


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--result-sha256", required=True)
    args = parser.parse_args()
    OUT.mkdir(exist_ok=False)
    spec = importlib.util.spec_from_file_location("retained_corrected_intake_auditor", PARENT)
    if spec is None or spec.loader is None:
        raise ValueError("Retained auditor cannot be loaded")
    loaded = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(loaded)
    audit = cast(RetainedAuditor, loaded)
    audit.OUT = OUT
    audit.RUN = Path("outputs/membership_runs/seq3-intake-v7-sealed-v2")
    audit.CARD = Path("outputs/collection_v7_intake_v2/membership_card.json")
    audit.CARD_SHA = hashlib.sha256(audit.CARD.read_bytes()).hexdigest()
    audit.INTAKE_SESSION = "current-chat-v7-sealed-cohort-intake-20261016-v2"
    audit.SESSION = "current-chat-v7-sealed-post-audit-20261016-v1"
    audit.GroupRegistry = CheckpointRegistry
    (OUT / "auditor_derivation.json").write_text(
        json.dumps(
            {
                "parent_path": str(PARENT),
                "parent_sha256": hashlib.sha256(PARENT.read_bytes()).hexdigest(),
                "wrapper_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                "result_sha256": args.result_sha256,
                "card_sha256": audit.CARD_SHA,
                "changes": "New transaction paths/sessions; unchanged corrected count logic; "
                "snapshot after each access write. No reuse of the consumed earlier audit.",
            },
            indent=2,
        )
        + "\n"
    )
    try:
        audit.audit(args.result_sha256)
    except Exception as error:
        audit.save(
            "intake_audit_failure.json", {"type": type(error).__name__, "detail": str(error)}
        )
        raise


if __name__ == "__main__":
    main()
