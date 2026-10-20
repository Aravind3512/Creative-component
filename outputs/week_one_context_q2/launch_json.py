"""JSON-mode launch adapter; preserves the frozen Q2 runner and experiment bytes."""

import argparse
import hashlib
import json
from pathlib import Path

from native_tokenizer import InstalledTokenizer

from saferev.model_runtime.context_probe import ContextLedger, ContextManifest, run_case
from saferev.research_contract import canonical

OUT = Path(__file__).resolve().parent


def load_plan(value):
    # Strict embedded bytes have JSON representations; Python-mode validation rejects them.
    return ContextManifest.model_validate_json(canonical(value))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--case", type=int, choices=(1, 2), required=True)
    args = parser.parse_args()
    adapter = json.loads((OUT / "launcher_adapter.json").read_bytes())
    assert adapter["adapter_sha256"] == hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    raw = (OUT / "manifest.json").read_bytes()
    assert hashlib.sha256(raw).hexdigest() == adapter["original_manifest_sha256"]
    saved = json.loads(raw)
    manifest = load_plan(saved["plan"])
    ledger = ContextLedger(
        OUT.parent / "week_one_qualification_v1/research.sqlite", saved["plan_sha256"]
    )
    if ledger.manifest() != manifest:
        raise ValueError("External original Q2 manifest differs from ledger")
    path = OUT / f"case_{args.case}_result.json"
    if path.exists():
        raise ValueError("Saved case exists; never repeat a model stage")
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
