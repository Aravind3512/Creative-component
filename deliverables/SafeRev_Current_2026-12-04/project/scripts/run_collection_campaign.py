"""One explicitly approved CPU collection window; no model, Nova or scheduler setup."""

import argparse
import json
from pathlib import Path

from saferev.operations.campaign_capture import run_approved_file


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", required=True, type=Path)
    parser.add_argument("--plan-sha256", required=True)
    parser.add_argument("--approval", required=True, type=Path)
    parser.add_argument("--approval-sha256", required=True)
    parser.add_argument("--live", action="store_true")
    args = parser.parse_args()
    if not args.live:
        parser.error("Explicit --live and externally pinned finite approval required")
    result = run_approved_file(
        args.plan,
        args.approval,
        expected_plan_sha256=args.plan_sha256,
        expected_approval_sha256=args.approval_sha256,
        allow_live=True,
    )
    print(
        json.dumps(
            result.model_dump(mode="json") if result else {"status": "NO_DUE_DISPATCH"}, indent=2
        )
    )


if __name__ == "__main__":
    main()
