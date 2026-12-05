"""One externally approved Q2 case; do not dispatch case2 after a failure."""

import argparse
import hashlib
import json
from pathlib import Path

from native_tokenizer import InstalledTokenizer

from saferev.model_runtime.context_probe import ContextLedger, ContextManifest, run_case

OUT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--case", type=int, choices=(1, 2), required=True)
    args = parser.parse_args()
    raw = (OUT / "manifest.json").read_bytes()
    if hashlib.sha256(raw).hexdigest() != (OUT / "manifest.sha256").read_text().strip():
        raise ValueError("Frozen Q2 envelope differs from pin")
    saved = json.loads(raw)
    manifest = ContextManifest.model_validate(saved["plan"])
    ledger = ContextLedger(
        OUT.parent / "week_one_qualification_v1/research.sqlite", saved["plan_sha256"]
    )
    if ledger.manifest() != manifest:
        raise ValueError("External Q2 manifest differs from ledger")
    path = OUT / f"case_{args.case}_result.json"
    if path.exists():
        raise ValueError("Saved case result exists; no repeated dispatch")
    if args.case == 2:
        first = json.loads((OUT / "case_1_result.json").read_bytes())
        if first.get("operational_pass") is not True:
            raise RuntimeError("Q2 stopped after first case failure")
    result = run_case(ledger, args.case - 1, InstalledTokenizer(OUT / "token_preflight"))
    with path.open("x") as handle:
        json.dump(result, handle, indent=2)
        handle.write("\n")
    print(json.dumps(result), flush=True)


if __name__ == "__main__":
    main()
