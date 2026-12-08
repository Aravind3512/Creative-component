"""Explicit finite presentation entry; run only inside a reviewed Slurm allocation."""

import argparse
import json
from pathlib import Path

from saferev.operations.finite_demo import admitted_plan, qualify, run_real_pair
from saferev.operations.finite_model import FiniteCallLedger


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("qualify", "real"))
    parser.add_argument("--plan", required=True, type=Path)
    parser.add_argument("--approval", required=True, type=Path)
    parser.add_argument("--runtime-binary", required=True, type=Path)
    parser.add_argument("--ledger", required=True, type=Path)
    parser.add_argument("--receipt", required=True, type=Path)
    parser.add_argument("--certificate", type=Path)
    parser.add_argument("--packet", type=Path)
    parser.add_argument("--database", type=Path)
    parser.add_argument("--public", type=Path)
    args = parser.parse_args()
    plan = admitted_plan(args.plan, args.approval)
    if args.phase == "qualify":
        if args.receipt.exists():
            raise FileExistsError("Qualification receipt already exists")
        ledger = FiniteCallLedger.create(args.ledger, plan)
        result = qualify(plan, args.runtime_binary, ledger)
    else:
        if not all((args.certificate, args.packet, args.database, args.public)):
            parser.error("Real phase requires certificate, packet, database and public paths")
        if not args.receipt.exists():
            raise FileNotFoundError("Retained qualification receipt required")
        ledger = FiniteCallLedger(args.ledger, plan)
        retained = json.loads(args.receipt.read_bytes())
        if retained != ledger.receipt() or not ledger.qualified():
            raise ValueError("Qualification receipt differs from durable ledger")
        snapshot = run_real_pair(
            plan,
            args.runtime_binary,
            ledger,
            args.certificate,
            args.packet,
            args.database,
            args.public,
        )
        result = {
            "qualification": snapshot.qualification,
            "records": len(snapshot.records),
            "statuses": [record.status for record in snapshot.records],
            "ledger": ledger.receipt(),
        }
    with (
        args.receipt.open("xb")
        if args.phase == "qualify"
        else args.receipt.with_suffix(".result.json").open("xb") as handle
    ):
        handle.write((json.dumps(result, indent=2) + "\n").encode())


if __name__ == "__main__":
    main()
