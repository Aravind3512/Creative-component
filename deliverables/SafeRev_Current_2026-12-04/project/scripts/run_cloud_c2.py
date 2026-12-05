"""Run/resume an already approved and pinned C2; never initialize or extend a protocol."""

import argparse
from pathlib import Path

from saferev.model_runtime.cloud_probe import CloudLedger, run_case
from saferev.research_contract import canonical


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", required=True, type=Path)
    parser.add_argument("--manifest-sha256", required=True)
    parser.add_argument("--result", required=True, type=Path)
    args = parser.parse_args()
    ledger = CloudLedger(args.database, args.manifest_sha256)
    # A terminal run returns its retained result without HTTP or ledger mutation.
    result = run_case(ledger)
    encoded = canonical(result)
    if args.result.exists() and args.result.read_bytes() != encoded:
        raise ValueError("Existing result differs; preserve it instead of overwriting")
    if not args.result.exists():
        with args.result.open("xb") as handle:
            handle.write(encoded)
    print(encoded.decode())


if __name__ == "__main__":
    main()
