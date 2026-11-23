"""Finite Nova scheduling plan, never job submission or implicit inference approval."""

import re
from datetime import UTC, date, datetime, timedelta
from zoneinfo import ZoneInfo


def plan_slurm(start: date, *, days: int, account: str, partition: str) -> dict[str, object]:
    if not 1 <= days <= 7:
        raise ValueError("Operational pilot requires one to seven days")
    if not all(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}", v) for v in (account, partition)):
        raise ValueError("Explicit safe account and partition names required")
    zone = ZoneInfo("America/Chicago")
    windows = []
    for day in range(days):
        current = start + timedelta(days=day)
        for hour in (6, 14, 22):
            begin = datetime(current.year, current.month, current.day, hour, tzinfo=zone)
            deadline = begin + timedelta(hours=2)
            windows.append(
                {
                    "local_begin": begin.isoformat(),
                    "begin_utc": begin.astimezone(UTC).isoformat(),
                    "deadline_utc": deadline.astimezone(UTC).isoformat(),
                    "sbatch_options": [
                        "--job-name=saferev-operational",
                        "--dependency=singleton",
                        "--no-requeue",
                        "--nodes=1",
                        "--ntasks=1",
                        "--gres=gpu:1",
                        "--time=00:30:00",
                        "--account=" + account,
                        "--partition=" + partition,
                        "--begin=" + begin.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%S"),
                        "--deadline=" + deadline.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%S"),
                    ],
                    "slurm_timestamp_timezone": "UTC; require TZ=UTC for submission",
                }
            )
    return {
        "version": "nova-operational-plan-v1",
        "submission_authorized": False,
        "qualification_required": True,
        "max_versions_per_job": 20,
        "max_model_calls_per_job": 40,
        "max_model_calls": len(windows) * 40,
        "windows": windows,
    }
