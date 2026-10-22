> Superseded for execution: use [the isolated bundle runbook](ISU_ISOLATED_INFERENCE_README.md)
> and [implementation plan](../project/ISU_ISOLATED_INFERENCE_PLAN_2026-10-22.md).
> The user has not run the old installer. Do not execute the loose blocks below;
> they do not provide the new private-identity/filesystem isolation contract.
> Historical diagnostic guidance is retained for context.

# ISU Ollama setup: resource checks before a temporary local runtime

User-requested guidance, October22,2026 America/Chicago. Existing project remains in
series; the user explicitly requested a subagent for this setup review. This guide
is a setup proposal, not a running server, allocation or inference approval. Current
status and decisions stay in STATE/worklog. No SSH login, install, download, inference,
credential/account change or remote service was performed by Codex.

## 1. What the supplied output establishes

The user successfully logged into research-linux1.ece.iastate.edu as arvind. Their
output reports AlmaLinux9.8/x86_64,40logical CPUs, IntelXeonE5-2660v3,251GiB total RAM
and171GiB available at observation. Home is an NFS filesystem with4.9T free overall;
this is not the user's quota. python3/gcc/git exist; tmux and nvidia-smi were not found.
The observation timestamp, GPU hardware/drivers, per-user allocation, local scratch,
installed Ollama/models and inference performance remain unknown.

Extra memory can fit larger models/context; it does not prove faster generation.
CPU-only inference on this older Xeon may be slower than the Mac's accelerated runtime.
Missing nvidia-smi proves only that the command was unavailable, not that no GPU exists.
Start assessment with the existing small local qwen3:4b model, subject to permission
and digest checks. Do not jump to31B because it fits RAM. A cloud model does not use
ISU RAM for local inference; cloud credentials and operation are a different route.

ISU identifies research-linux* as shared research machines, asks users to limit
activity to one server, and requires campus networking or ISU VPN. It does not give
personal resource limits on that page. Do not use class-linux1 for research.
[ISU departmental guidance](https://etg.ece.iastate.edu/remote/).

## 2. Run these read-only checks in the existing ISU shell

```bash
hostname -f
uptime
command -v ollama curl tar zstd timeout taskset lspci nvidia-smi srun sbatch qsub qstat screen
lscpu | grep -E 'Socket|Core|Thread|avx'
if command -v lspci >/dev/null; then
    lspci -nn | grep -Ei 'VGA|3D|Display|NVIDIA|AMD/ATI'
fi
ls /dev/nvidia* /dev/dri/renderD* 2>/dev/null
quota -s 2>/dev/null
ulimit -a
type module 2>/dev/null
```

Missing tools/empty quota or device output remain unknown; they are not evidence of
unlimited resources or definitive GPU absence. Do not install drivers or tools to
make these commands pass. Scheduler commands indicate possible availability only;
no particular scheduler/partition/account is assumed for this departmental host.
Paste the output in this chat, excluding any credentials. No model is loaded by it.

## 3. Confirm the allocation with your lab or ECpE support

Unsent message for the user to send themselves:

> May I run temporary Ollama inference on research-linux1 for my SafeRev research?
> I would begin with one4B local model and one request at a time, then measure whether
> full8192-context requests complete within180seconds. What CPU/RAM limits and runtime
> window apply? Must I use a scheduler or another compute/GPU node? Which storage path
> and quota should hold runtime/model files? Are user-space software/model installation,
> outbound model downloads and SSH port forwarding permitted? May a temporary listener
> bound to127.0.0.1 be used on this shared host, and how should jobs survive disconnects?

No message is sent automatically. A suggested initial request could be4–8CPU threads,
16GiB RAM,10GiB storage and a short qualification window; these are planning requests,
not measured requirements or an allocation. Confirm actual limits before use. A GPU
allocation would be worth investigating; no available/authorized GPU is established.

## 4. Exact user-local runtime installation — current requested step

The user now asks to proceed with Ollama setup after `/usr/bin/quota -s` produced no
output/error. This does not establish unlimited storage or an inference allocation.
Proceed with user-local runtime preparation; model staging/inference remain separate.
Codex's one noninteractive SSH check reached the host but existing authentication
was refused. Run the following yourself in the already-open ISU Bash shell; no
account sign-in or credential values are requested. No sudo, system installer or startup service.

Official v0.35.0 x86_64 Linux archive metadata was verified from the GitHub release API:
**1427765407bytes**, SHA256
`1c114a6b220c5efca2ef2b1e5f01d1e535e26f6cd6d1678c8489325d2835e525`.
The archive is about1.43GB and extraction needs additional space. The exact expanded
footprint/personal quota are unmeasured. This version matches the last observed Mac
Ollama server version; Linux compatibility remains to be exercised, not assumed.
[Official pinned release](https://github.com/ollama/ollama/releases/tag/v0.35.0).

Copy this entire block into the ISU terminal. It uses a fresh private directory,
one bounded download without retries, exact byte/hash checks and manual extraction.
If it fails, keep the files/error output and return here; do not repeat or remove
partial evidence automatically. A pre-existing destination makes it stop safely.

```bash
(
set -euo pipefail
umask 077
for ISU_TOOL in curl tar zstd sha256sum timeout wc ss grep tee; do
    command -v "$ISU_TOOL" >/dev/null || { printf 'Missing tool: %s\n' "$ISU_TOOL"; exit 1; }
done
ISU_OLLAMA_ROOT="$HOME/saferev-ollama-0.35.0"
if [ -e "$ISU_OLLAMA_ROOT" ]; then
    printf 'Directory already exists; stop and inspect: %s\n' "$ISU_OLLAMA_ROOT"
    exit 1
fi
mkdir -m 700 "$ISU_OLLAMA_ROOT"
ISU_OLLAMA_ARCHIVE="$ISU_OLLAMA_ROOT/ollama-linux-amd64.tar.zst"
curl --fail --location --proto '=https' --proto-redir '=https' \
  --connect-timeout 10 --max-time 600 --max-filesize 1427765407 \
  --output "$ISU_OLLAMA_ARCHIVE" \
  https://github.com/ollama/ollama/releases/download/v0.35.0/ollama-linux-amd64.tar.zst
[ "$(wc -c < "$ISU_OLLAMA_ARCHIVE")" -eq 1427765407 ]
printf '%s  %s\n' \
  1c114a6b220c5efca2ef2b1e5f01d1e535e26f6cd6d1678c8489325d2835e525 \
  "$ISU_OLLAMA_ARCHIVE" | sha256sum -c -
tar --zstd --no-same-owner -xf "$ISU_OLLAMA_ARCHIVE" -C "$ISU_OLLAMA_ROOT"
[ -x "$ISU_OLLAMA_ROOT/bin/ollama" ]
mkdir -m 700 "$ISU_OLLAMA_ROOT/models"
OLLAMA_HOST=127.0.0.1:11435 "$ISU_OLLAMA_ROOT/bin/ollama" --version
)
```

A warning that no server is running during the version check is expected; inspect
its reported client version. The curl time/size options are client guards; older curl
versions may rely on Content-Length for the size limit. Exact size/hash are verified
after download; do not claim a universal transport-byte bound. Stop on missing runtime libraries, hash/size mismatch,
quota/disk error or network/download failure. Do not substitute another release or
run a system installer. This is a user-prefix adaptation of the official manual
archive method, preserving bin/lib layout. [Manual installation](https://docs.ollama.com/linux).

## 5. Start a temporary empty localhost server

After successful installation, in the ISU shell run:

```bash
(
set -euo pipefail
ISU_OLLAMA_ROOT="$HOME/saferev-ollama-0.35.0"
[ -x "$ISU_OLLAMA_ROOT/bin/ollama" ]
if ss -H -ltn 'sport = :11435' | grep -q .; then
    printf 'Port 11435 is already occupied; stop and inspect.\n'
    exit 1
fi
OLLAMA_HOST=127.0.0.1:11435 \
OLLAMA_MODELS="$ISU_OLLAMA_ROOT/models" \
OLLAMA_NO_CLOUD=1 \
OLLAMA_NUM_PARALLEL=1 \
OLLAMA_MAX_LOADED_MODELS=1 \
OLLAMA_MAX_QUEUE=1 \
OLLAMA_CONTEXT_LENGTH=8192 \
OLLAMA_KEEP_ALIVE=0 \
timeout --signal=TERM --kill-after=15s 15m \
  "$ISU_OLLAMA_ROOT/bin/ollama" serve 2>&1 | tee "$ISU_OLLAMA_ROOT/server.log"
)
```

Ollama v0.35.0 may create its local `$HOME/.ollama/id_ed25519` and public-key file
on startup if absent; an existing key is preserved. This is local identity setup,
not a cloud account sign-in. Never display/share/copy the private key.
[Pinned startup implementation](https://raw.githubusercontent.com/ollama/ollama/v0.35.0/cmd/cmd.go).

Leave this terminal open. This starts an empty server for at most15minutes; it does
not pull a model or generate text. Timeout exit124 is expected when the window ends.
Ctrl-C stops the foreground session. Do not kill another listener. Confirm the port
and owned processes close before claiming shutdown or restarting. With no model
loaded this is a connectivity/setup step, not a performance test.

Concurrency/context/residency controls are not CPU/RAM hard caps. Before loading a
model or running inference, confirm permitted thread/RAM/runtime/storage limits and
pin the finite test. Do not infer that all40threads or171GiB belong to this project.
Use an assigned scheduler/cgroup if required. This guide does not install screen/tmux,
create a permanent service or assume a background process survives disconnects.
Loopback is private to this host's network interface, but other accounts on the
shared server may reach its TCP port. [Configuration reference](https://docs.ollama.com/faq).

## 6. Mac-to-server tunnel, in a new Mac terminal

Connect to ISU VPN/campus network first. After the remote listener exists:

```bash
ssh -N -T \
  -o ExitOnForwardFailure=yes \
  -o ServerAliveInterval=30 \
  -o ServerAliveCountMax=3 \
  -L 127.0.0.1:11436:127.0.0.1:11435 \
  arvind@research-linux1.ece.iastate.edu
```

This maps Mac127.0.0.1:11436 to ISU127.0.0.1:11435. Existing Mac Ollama11434 remains
separate. Keep the tunnel terminal open; stop it with Ctrl-C. Do not disable host-key
checking, forward your SSH agent or bind publicly. If11436 is busy, choose and record
another unused local port. Tunnel connectivity depends on both machines/network and
can disappear on sleep; it is not an always-on deployment.
[OpenSSH forwarding](https://man.openbsd.org/ssh).

In another Mac terminal, metadata only (no inference/model loading):

```bash
curl --noproxy '*' --fail --max-time 5 http://127.0.0.1:11436/api/version
curl --noproxy '*' --fail --max-time 5 http://127.0.0.1:11436/api/tags
```

The original DNS failure followed by a successful login is consistent with transient
DNS/network/VPN conditions, but the exact cause was not established. The post-quantum
warning did not prevent login; report it to the server administrators rather than
changing their server or suppressing security checks. [OpenSSH explanation](https://www.openssh.org/pq.html).

## 7. Model staging and qualification are separate from server startup

Inventory existing approved models first. If qwen3:4b is absent, choose a finite
explicitly approved model transfer/download with exact destination, version/digest,
byte/time allowance and allowed retention. No automated model pull, arbitrary model
choice, cloud sign-in or private-account token transfer is part of these instructions.
If available, compare its actual digest with the historical qwen3:4b digest:
359d7dd4bcdab3d86b87d73ac27966f4dbb9f5efdfcc75d34a8764a09474fae7.
A matching tag alone is insufficient. Do not copy the Mac's entire .ollama directory:
it may include identity material and unrelated models. No model command is run here.

Once metadata/model/configuration/allocation are verified, prepare a new finite
ISU qualification proposal. It must pin the tunnel endpoint/runtime/model/input,
thread/GPU use, one request at a time, explicit output/time/cumulative-attempt bounds,
raw retention, backend completion and failure accounting. Start with authored evidence;
real selected-view delivery requires its applicable approval/bindings. No aggregate
parents, protected siblings or reserved material. Record prompt/generation throughput,
wall time, memory and actual accelerator use when observable; do not assume improvement.
Cloud tag Gemma and local qwen are different models and are never silently substituted.

SafeRev currently does not automatically follow this tunnel: its maintained gateway
endpoint/provider configuration is pinned. A separately versioned integration is needed;
do not replace existing Mac daemon settings or edit frozen Q2/C2 manifests. Original
14qualification/0study, caps16/88/104 and terminal failures remain. C3 cloud sign-in
proposal is pending; the ISU route is a new resource option, not its approval or resume.
The C2 auth rejection completion flag still needs explicit supported resolution before
later dispatch. No study/semantic/application gate advances just because a server starts.

## Next immediate action

Run section4 in the existing ISU session and return the client version or exact
error. Then section5 starts the temporary empty server; sections6metadata/tunnel
confirm Mac connectivity. No further identical hardware/quota scan is needed.
User installation is now requested; actual remote setup success is not yet observed.
Model staging/resource allocation and finite qualification remain subsequent gates.
