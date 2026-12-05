"""Explicit operational commands. No live collection, inference or Slurm submission."""

import argparse
import json
from datetime import UTC, date, datetime
from pathlib import Path

from saferev.operations.campaign import proposed_plan
from saferev.operations.campaign_demo import run_demo as run_campaign_demo
from saferev.operations.campaign_demo import write_proposal
from saferev.operations.collection_demo import run_collection_demo
from saferev.operations.demo import run_demo
from saferev.operations.export import export_public
from saferev.operations.pipeline_demo import run_pipeline_demo
from saferev.operations.publication import write_snapshot
from saferev.operations.schedule import plan_slurm
from saferev.operations.store import OperationalStore


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    init = sub.add_parser("init")
    init.add_argument("--database", required=True, type=Path)
    demo = sub.add_parser("authored-demo")
    demo.add_argument("--database", required=True, type=Path)
    demo.add_argument("--output", required=True, type=Path)
    publish = sub.add_parser("publish")
    publish.add_argument("--database", required=True, type=Path)
    publish.add_argument("--output", required=True, type=Path)
    schedule = sub.add_parser("plan-slurm")
    schedule.add_argument("--start", type=date.fromisoformat, required=True)
    schedule.add_argument("--days", type=int, default=7)
    schedule.add_argument("--account", required=True)
    schedule.add_argument("--partition", required=True)
    export = sub.add_parser("export-public")
    export.add_argument("--output", type=Path, required=True)
    collection = sub.add_parser("collection-demo")
    collection.add_argument("--output", type=Path, required=True)
    campaign = sub.add_parser("propose-campaign")
    campaign.add_argument("--id", required=True)
    campaign.add_argument("--start", required=True, type=datetime.fromisoformat)
    campaign.add_argument("--hours", type=int, default=24)
    campaign.add_argument("--response-bytes", required=True, type=int)
    campaign.add_argument("--transport-total", required=True, type=int)
    campaign.add_argument("--decoded-total", required=True, type=int)
    campaign.add_argument("--project-url")
    campaign.add_argument("--area")
    campaign.add_argument("--capture-root", type=Path)
    campaign.add_argument("--output", required=True, type=Path)
    campaign_demo = sub.add_parser("campaign-demo")
    campaign_demo.add_argument("--output", required=True, type=Path)
    pipeline_demo = sub.add_parser("pipeline-demo")
    pipeline_demo.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    if args.command == "init":
        OperationalStore.create(args.database)
        print("Initialized isolated operational ledger")
    elif args.command in {"authored-demo", "publish"}:
        if args.output.exists():
            raise FileExistsError("Refusing to replace retained public output")
        store = (
            run_demo(args.database)
            if args.command == "authored-demo"
            else OperationalStore(args.database)
        )
        write_snapshot(store.snapshot(datetime.now(UTC)), args.output)
        print(str(args.output))
    elif args.command == "propose-campaign":
        plan = proposed_plan(
            args.id,
            args.start,
            hours=args.hours,
            response_bytes=args.response_bytes,
            transport_total=args.transport_total,
            decoded_total=args.decoded_total,
            project_url=args.project_url,
            area=args.area,
            capture_root=args.capture_root,
        )
        print(json.dumps(write_proposal(plan, args.output), indent=2))
    elif args.command == "campaign-demo":
        print(json.dumps(run_campaign_demo(args.output), indent=2))
    elif args.command == "pipeline-demo":
        print(json.dumps(run_pipeline_demo(args.output), indent=2))
    elif args.command == "collection-demo":
        print(json.dumps(run_collection_demo(args.output), indent=2))
    elif args.command == "export-public":
        manifest = export_public(args.output)
        print(f"Exported {len(manifest)} allowlisted runtime files; not deployed")
    else:
        print(
            json.dumps(
                plan_slurm(
                    args.start, days=args.days, account=args.account, partition=args.partition
                ),
                indent=2,
            )
        )


if __name__ == "__main__":
    main()
