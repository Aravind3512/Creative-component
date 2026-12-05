# Lossless checkpoint storage for the oversized active ledger

The later four-root intake added50,736new link facts. Its active ledger exceeded
GitHub's100MiB per-file limit. No link/data loss or rewrite is permitted. The active
data/collection_registry_v1/events.jsonl remains at its original runtime path and
bytes; Git stores its complete content-addressed gzip representation, immutable
sidecar and REGISTRY_SNAPSHOT.json marker instead of an oversized active-file blob.
Previous commits still retain the earlier plaintext ledger. This is an explicit
storage representation change, not evidence removal or another tracker.

After every registry write and before saving a checkpoint:

```sh
.venv/bin/python -m saferev.registry_snapshot --snapshot data/collection_registry_v1/events.jsonl
```

On a fresh checkout, after environment setup and before any registry operation:

```sh
.venv/bin/python -m saferev.registry_snapshot --restore data/collection_registry_v1/REGISTRY_SNAPSHOT.json
```

The snapshot locks the existing ledger, streams compression/hashes, retains prior
archives/sidecars and atomically updates the current marker. Restore verifies archive
size/hash and bounded decoded size/hash, writes to a temporary file and publishes
only a missing target. Different/later active work is never overwritten. Registry
startup/read/append reject a missing or incompatible published prefix; legitimate
later appends remain allowed. Thus a fresh checkout cannot silently start an empty
registry, and an old runtime file cannot silently stand in for a newer snapshot.
No Git skip-worktree/assume-unchanged flags, new checkout or background service.

Actual snapshot preserves134,025,249bytes with SHA256
9dd876bb8bd0602cee84939759ea61d0953db7d01de180731eb931b91ed394e6; gzip23,825,285bytes.
An isolated temporary restore reproduced all bytes/hash, verified missing-ledger
blocking, and removed its disposable duplicate. The original active file was never
replaced. Original GroupRegistry and membership execution-source bytes are retained
here; constructor/read guard and transitive dependency pin were added after the
actual four-root import. Frozen assignment functions/salt remain unchanged.

Nine authored cases cover fresh restore, existing instance deletion, legitimate
append/prefix, retaining old snapshots, refusing overwrite, corrupt/truncated gzip,
decoded bound and escaped archive path. Full677tests/Ruff/strictMypy53files/frozen
pilot and in-memory reproduction pass; see verification.json. Existing AppTests
included; no new UI/server/browser/install/platform or independent Astra review claim.
