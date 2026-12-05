# SafeRev isolated ISU Ollama setup

This code-only bundle targets the user-reported AlmaLinux9.8/x86_64 server with
Python3.9.25, `/usr/bin/bwrap` and `zstd`. It installs no service, runs no inference
and downloads no model. Use this route instead of earlier loose installer blocks.

All persistent setup/runtime writes belong under one new canonical private folder:

```text
$HOME/saferev-inference/
  isu_bundle/           standalone code, no pip/environment installation
  config/               validated endpoint and bounds
  runtime/              pinned Ollama executable/libraries and archive cache
  volume/models/        model storage, initially empty
  volume/identity/      private Ollama identity; never upload or commit
  volume/cache/         caches
  volume/tmp/           temporary files
  outputs/              per-operation logs/results/failures
  run/                  ownership, installation receipt and operation lock
```

“Volume” is an ordinary directory; no disk is formatted or globally mounted.
The bundle preserves HOME and uses a bubblewrap namespace to map identity into the
private volume. Code/config/runtime and host filesystem are read-only for Ollama;
private temporary mounts disappear on exit. No unsandboxed fallback exists.
A shared Linux kernel is not a VM security guarantee. Other host users can reach
loopback TCP, and the host network remains shared while serving. Do not load
protected data. Personal allocation/quota and model permissions remain unconfirmed.

## 1. Transfer and verify the code bundle

On your **Mac**, replace LOCAL_BUNDLE with the delivered absolute ZIP path:

```sh
scp LOCAL_BUNDLE arvind@research-linux1.ece.iastate.edu:~/saferev-inference.zip
```

Use your normal interactive SSH authentication; share no passwords or identity keys.
Connect on campus/VPN if required. In your **ISU terminal**, paste this complete block.
It refuses an existing destination and extracts only the known code/docs members.
Replace `PASTE_FULL_SHA256_HERE` with the delivered 64-character ZIP SHA256.
The command verifies it before creating any destination files; it needs no interactive input.

```sh
python3 -B - "PASTE_FULL_SHA256_HERE" "$HOME/saferev-inference.zip" "$HOME/saferev-inference" <<'PY'
import hashlib, pathlib, re, stat, sys, zipfile
expected_sha, archive_arg, root_arg = sys.argv[1:]
archive = pathlib.Path(archive_arg)
if not re.fullmatch(r'[0-9a-f]{64}', expected_sha):
    raise SystemExit('Expected SHA256 must be exactly 64 lowercase hexadecimal characters')
if archive.stat().st_size > 2_000_000:
    raise SystemExit('Code ZIP exceeds bound')
if hashlib.sha256(archive.read_bytes()).hexdigest() != expected_sha:
    raise SystemExit('ZIP SHA256 differs; no extraction')
root = pathlib.Path(root_arg).absolute()
if root != root.resolve():
    raise SystemExit('Destination must be canonical, without symlinked parents')
if root.exists() or root.is_symlink():
    raise SystemExit('Destination exists; preserve it, do not overwrite')
expected = {'isu_bundle/__init__.py', 'isu_bundle/server.py', 'isu_bundle/selftest.py',
            'README.md', 'PLAN.md', 'PROMPT.md', 'CODE_MANIFEST.json'}
with zipfile.ZipFile(archive) as bundle:
    names = bundle.namelist()
    if set(names) != expected or len(names) != len(expected):
        raise SystemExit('Unexpected/duplicate archive members')
    if sum(i.file_size for i in bundle.infolist()) > 2_000_000:
        raise SystemExit('Code bundle size exceeds bound')
    root.mkdir(mode=0o700)
    (root / 'isu_bundle').mkdir(mode=0o700)
    for name in names:
        target = root / name
        with target.open('xb') as handle:
            handle.write(bundle.read(name))
        target.chmod(stat.S_IRUSR | stat.S_IWUSR)
print('Extracted:', root)
PY
```

The ZIP contains only those seven files. No models, credentials, registry or captured
research data are included. Keep the ZIP outside the managed root. Do not extract a
second copy over an initialized folder. The downloaded runtime is cached and verified;
rerunning successful install reuses it, while partial/bad artifacts stop for diagnosis.

## 2. Offline self-tests and actual Linux namespace preflight

Run on **ISU**, in order. Stop at any nonzero exit and return the printed error and
operation's `result.json`/`selftest.txt`; do not repeatedly rerun or bypass it.

```sh
cd "$HOME/saferev-inference"
python3 -B -m isu_bundle.server init --root "$PWD" &&
python3 -B -m isu_bundle.selftest --root "$PWD" &&
python3 -B -m isu_bundle.server doctor --root "$PWD"
```

Self-tests use fake subprocesses, temporary test directories, mock HTTPS and one
short loopback port-conflict test. No Ollama/model/external requests occur. On Linux,
they also check affinity/address-space limits on a fake Python process. Doctor proves
that the actual bwrap namespace is permitted, root/code/runtime are read-only, all
persistent writable mounts stay in allowed directories, and home identity maps into
the volume. It checks port11435 without killing any listener. If user namespaces are
denied, stop and ask the lab for an approved execution method; never use sudo fallback.

Python3.9 syntax and the exported code are checked on the development Mac. Actual
AlmaLinux/Python3.9/bwrap and the real archive install are NOT yet verified there.
The target checks above are required before claiming target readiness.

## 3. Install the pinned runtime once

Only after both target checks pass, run:

```sh
python3 -B -m isu_bundle.server install --root "$PWD"
```

This explicitly downloads Ollama0.35.0, Linuxamd64 archive1427765407bytes, SHA256
`1c114a6b220c5efca2ef2b1e5f01d1e535e26f6cd6d1678c8489325d2835e525`.
Download has a600second wall bound, exact byte/hash check and at most3HTTPS requests
for official redirects, zero retries. Extraction is bounded by600seconds/8GiB/50000
members; traversal, devices, escaping links and duplicates fail. At least10GiB free
filesystem headroom is required; that is not proof of your quota. Bad/partial files
and staging remain for diagnosis. No auto-repair, package manager, model pull or sudo.

## 4. Temporary empty server, metadata and SSH tunnel

In **ISU terminal A**:

```sh
cd "$HOME/saferev-inference"
python3 -B -m isu_bundle.server serve --root "$PWD"
```

It stays foreground for at most15minutes, binds **ISU127.0.0.1:11435**, disables cloud,
and allows one model/request with an8MiB log cap. Initial CPU affinity uses at most4
allowed logical CPUs, low priority;16GiB per-process virtual-address-space cap is
not an aggregate/RSS/cgroup allocation. These bounds are for empty-server setup;
model inference still needs confirmed permitted limits. Ctrl-C cleans up only its
owned process group. No `pkill`, kill-by-port, daemon or stale PID-file shutdown.
Receipts distinguish wrapper exit from directly observed backend completion.

In **ISU terminal B** while A is running:

```sh
cd "$HOME/saferev-inference"
python3 -B -m isu_bundle.server health --root "$PWD"
```

Expect exact version0.35.0 and empty `models` arrays for tags/ps. These are GET-only
metadata checks; raw bounded responses are saved before parsing. Stop if the model
store is unexpectedly nonempty. A healthy metadata response is not model qualification.

In a separate **Mac terminal**, keep this foreground:

```sh
ssh -N -T -o ExitOnForwardFailure=yes -o ServerAliveInterval=30 -o ServerAliveCountMax=2 \
  -L 127.0.0.1:11436:127.0.0.1:11435 arvind@research-linux1.ece.iastate.edu
```

In another **Mac terminal**, check once:

```sh
curl --fail --max-time 5 http://127.0.0.1:11436/api/version
```

Use Mac11436 for this tunnel; existing Mac Ollama11434 stays separate. The tunnel
works only while both SSH and the temporary ISU server are alive. Close tunnel with
Ctrl-C; stop the server independently. No public bind, firewall or credential changes.

## 5. Model and research tests are a separate bounded stage

Return the self-test result, doctor result, install result and metadata results only.
Never send `volume/identity/`, full volume, keys or personal files. Then establish lab
CPU/RAM/window/storage permission and a pinned local model-transfer manifest. No
`ollama pull`, `run`, `generate` or `chat` is part of this tool. Cloud tags do not use
ISU CPU/RAM. More RAM or CPU threads alone does not establish faster inference.

Next proposal pins exact model digest, permitted resources, endpoint, inputs and
attempts; resolves C2 HTTP401 accounting; runs finite authored LLM annotation plus
separate LLM verification; then separately admits a real-domain experiment. Existing
14qualification/0study and16/88/104 ceilings are unchanged. No stopped experiment
resumes or unused slots are automatically reused. Real study, guarded replay and
original research acceptance remain open. See PLAN.md and PROMPT.md.

Sources: [Ollama Linux install](https://docs.ollama.com/linux),
[Ollama configuration](https://docs.ollama.com/faq),
[exact release](https://github.com/ollama/ollama/releases/tag/v0.35.0),
[bubblewrap](https://github.com/containers/bubblewrap/blob/main/README.md),
[ISU remote access](https://etg.ece.iastate.edu/remote/),
[SSH forwarding](https://man.openbsd.org/ssh).
