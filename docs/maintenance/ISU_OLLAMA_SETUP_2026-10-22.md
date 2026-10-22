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

## 4. After confirmation: choose an installation and resource boundary

Prefer an existing approved Ollama/module. Otherwise use a dedicated user-space
prefix, preserving archive bin/ and lib/ layout, within permitted storage. Pin a
specific official runtime release and record exact archive SHA/size. v0.35.0 is a
candidate matching the last observed Mac server version, not a qualified Linux choice.
[Official release](https://github.com/ollama/ollama/releases/tag/v0.35.0).

The official manual Linux distribution is tar.zst. Adapting its extraction destination
to a user prefix avoids changing system directories. Confirm zstd/tar support first.
Record an official expected checksum if supplied; a locally calculated hash alone
records bytes but does not independently authenticate the archive. Never silently
switch archive/version if unavailable. We will specify the exact download/extraction
commands after allocation, permitted storage and existing software are known.
[Manual package instructions](https://docs.ollama.com/linux).

Do not use sudo, a system-wide installer, driver installation or systemd/boot services
for this plan. The existing project forbids permanent services. Use an approved
scheduler/cgroup allocation if supplied. Thread/concurrency limits, nice and free-memory
readings do not enforce a hard RAM allocation. Do not assume all40logical CPUs are yours.

## 5. Temporary localhost-only server after those prerequisites

This is a template, not a command to run before allocation/storage/software approval.
Set these to the **confirmed** values in the ISU shell first:

```bash
# Example syntax only; replace paths/window with the confirmed values.
ISU_OLLAMA_BIN=/approved/runtime/prefix/bin/ollama
ISU_MODEL_DIR=/approved/model/storage/saferev-models
ISU_RUN_WINDOW=15m
```

Then, inside the approved allocation (not a login node if policy forbids compute):

```bash
OLLAMA_HOST=127.0.0.1:11435 \
OLLAMA_MODELS="$ISU_MODEL_DIR" \
OLLAMA_NO_CLOUD=1 \
OLLAMA_NUM_PARALLEL=1 \
OLLAMA_MAX_LOADED_MODELS=1 \
OLLAMA_MAX_QUEUE=1 \
OLLAMA_CONTEXT_LENGTH=8192 \
OLLAMA_KEEP_ALIVE=0 \
timeout --signal=TERM --kill-after=15s "$ISU_RUN_WINDOW" "$ISU_OLLAMA_BIN" serve
```

Check port11435 is unused first (`ss -ltn`); never stop someone else's listener.
The server is initially foreground and bounded. Keep that terminal open; Ctrl-C
stops your foreground server. A timeout does not prove every backend child exited:
verify owned processes/listener are gone before reporting shutdown/restarting.
One-request/context/residency settings are not CPU/RAM hard caps. Configure approved
thread limits in the later pinned inference request/allocation, not invented env vars.
[Ollama configuration reference](https://docs.ollama.com/faq).

If disconnect survival is required, use the lab-approved scheduler or existing screen.
Do not install tmux or create a permanent daemon. A background/nohup process is not
assumed permitted, reliably persistent or sufficient for interrupted-call recovery.
Loopback prevents remote-network exposure but other users on the same host may reach
its TCP port; confirm this boundary is acceptable for eligible research inputs.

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

Section2 output has now been supplied:20physical cores/40threads andAVX2, only Matrox
display hardware visible, no Ollama/scheduler/screen on PATH, quota still unknown because
errors were suppressed. Plan CPU-only; no further identical hardware scan is needed.
Obtain section3 allocation/storage guidance. A concrete initial request is8CPUthreads,
16GiB RAM,10GiB storage and a30minute temporary window; it is not an allocation or
performance promise. If quota needs clarification, run `command -v quota` then
`quota -s` without suppressing stderr and return the output. Then
select the exact existing/runtime/model staging path and prepare only the confirmed
setup commands. No actual remote readiness/speed is claimed by this guide.
