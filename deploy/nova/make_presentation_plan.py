"""Prepare a reviewable finite plan after model staging; never approves or runs it."""

import argparse
import hashlib
import json
from datetime import UTC, datetime, timedelta
from pathlib import Path

from saferev.operations.finite_model import FiniteDemoPlan, RuntimeOptions
from saferev.research_contract import digest


def _sha(path: Path) -> str:
    if path.is_symlink() or not path.is_file():
        raise ValueError("Regular pinned source file required")
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", required=True, type=Path)
    args = parser.parse_args()
    root = args.directory.resolve(strict=True)
    pins = json.loads((root / "runtime_pins.json").read_bytes())
    if pins.get("model") != "qwen3:4b" or not 0 < pins.get("model_size", 0) <= 3_000_000_000:
        raise ValueError("Only the bounded staged qwen3:4b model is allowed")
    start = datetime.now(UTC)
    plan = FiniteDemoPlan(
        starts_at=start,
        ends_at=start + timedelta(hours=2),
        runtime_binary_sha256=pins["runtime_binary_sha256"],
        model_digest=pins["model_digest"],
        options=RuntimeOptions(model="qwen3:4b", num_ctx=4096, num_predict=512),
        pair_certificate_sha256=_sha(root / "certificate.json"),
        pair_packet_sha256=_sha(root / "prepared_real.json"),
        slurm_account="f2026.coms.5990.01",
        slurm_partition="instruction",
        slurm_qos="instruction",
        gpu_type="a100-pcie",
        max_job_minutes=30,
        max_call_seconds=120,
    )
    data = plan.model_dump(mode="json")
    with (root / "plan.json").open("x") as handle:
        json.dump(data, handle, indent=2)
        handle.write("\n")
    print(json.dumps({"plan_sha256": digest(data), "plan": data}, indent=2))


if __name__ == "__main__":
    main()
