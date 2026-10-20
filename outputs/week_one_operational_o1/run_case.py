"""Run one approved O1 case exactly once; no automatic repetition after failure."""

import argparse
import hashlib
import json
from pathlib import Path

from saferev.model_runtime.operational_probe import OperationalLedger, ProbeManifest, run_case
from saferev.model_runtime.response_contract import BoundedResponseGateway
from saferev.research_model import LocalOllama, ModelConfig

OUT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", type=int, choices=[1, 2])
    args = parser.parse_args()
    raw = (OUT / "manifest.json").read_bytes()
    if hashlib.sha256(raw).hexdigest() != (OUT / "manifest.sha256").read_text().strip():
        raise ValueError("Frozen execution manifest changed")
    saved = json.loads(raw)
    if hashlib.sha256(Path(__file__).read_bytes()).hexdigest() != saved["runner_sha256"]:
        raise ValueError("Frozen runner changed")
    plan = ProbeManifest.model_validate(saved["plan"])
    ledger = OperationalLedger(
        OUT.parent / "week_one_qualification_v1/research.sqlite", saved["plan_sha256"]
    )
    if ledger.manifest() != plan:
        raise ValueError("External manifest and ledger differ")
    result_path = OUT / f"case_{args.case}_result.json"
    if result_path.exists():
        raise ValueError("Result retained; never resample")
    if args.case == 2:
        previous = json.loads((OUT / "case_1_result.json").read_bytes())
        if previous.get("operational_pass") is not True:
            raise ValueError("O1 stopped after case1 operational failure")
    gateway = BoundedResponseGateway(LocalOllama(ModelConfig.model_validate(saved["model_config"])))
    result = run_case(ledger, gateway, args.case - 1)
    with result_path.open("x") as handle:
        json.dump(result, handle, indent=2)
    print(
        json.dumps(
            {
                "case": args.case,
                "operational_pass": result["operational_pass"],
                "host_binding": result.get("host_binding"),
                "failure": result.get("failure"),
                "cumulative_reservations": len(ledger.attempts()),
            }
        ),
        flush=True,
    )


if __name__ == "__main__":
    main()
