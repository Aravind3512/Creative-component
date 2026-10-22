# Isolated ISU inference bundle: implementation and test plan

User-approved task: build a separate-folder setup with separate persistent model
volume and outputs; plan first, then code/test and supply a detailed continuation
prompt. Target is the shown ISU AlmaLinux9.8/x86_64 server, Python3.9.25 and existing
/usr/bin/bwrap. Previous installer was NOT run. This is not a Windows IIS deployment.
Status remains only in STATE/worklog. No promise that shared-server risk can be zero.

## Outcome and directory contract

Deploy one archive, extracted once into `$HOME/saferev-inference`:

```text
saferev-inference/
  isu_bundle/             standalone Python3.9+ manager and offline self-tests
  config/server.json      nonsecret, validated fixed endpoint/runtime and limits
  runtime/downloads/      verified archive cache; partial downloads retained
  runtime/ollama-0.35.0/   bin/ + lib/, never merged with system files
  volume/models/          persistent local model files (initially empty)
  volume/identity/        Ollama local identity, private; never exported
  volume/cache/           cache storage
  volume/tmp/             temporary process files
  outputs/<run-id>/       immutable operation receipts, logs and failures
  run/                    lock and setup ownership marker; no global PID/service
  README.md PLAN.md PROMPT.md CODE_MANIFEST.json
```

No mount/format operation is performed on a disk. “Volume” means a dedicated private
directory. Existing Mac Ollama11434, home identity and system files stay untouched.
Persistent deployment writes stay beneath this root. Ephemeral kernel namespace/tmpfs
state is cleaned on exit. Reject symlinked/unsafe roots, unmanaged nonempty destinations,
changed cached binaries, archive traversal and concurrent managers. Preserve failures;
no bulk deletes, automatic repair or source/evidence migration.

## Isolation and lifecycle design

A native `ollama serve` creates home identity files, so model-directory configuration
alone cannot meet strict isolation. Use existing bubblewrap with a read-only host
filesystem, private home tmpfs overlay, owned bundle bind, and identity bind at the
unchanged home/.ollama path. HOME is not reassigned. Sandbox runtime writes only to
volume/outputs (code/config/runtime mounts read-only); /tmp and device/proc state
are private/ephemeral. Fail closed if user namespaces/mount rules cannot be established.
No fallback to unsandboxed serving or a privileged container.

Preflight actually probes the namespace and identity mapping before starting Ollama.
It creates no real model job. Linux namespace permissions are unknown until that probe
runs on ISU; binary presence alone is insufficient. No sudo/systemd/cron/driver changes.
Rootless setup does not defend against all kernel flaws or a malicious same-account
operator. Loopback TCP is reachable by other users on the shared host; record that
limitation and do not load protected material through an unapproved shared boundary.

Server binds ISU127.0.0.1:11435. Mac tunnel127.0.0.1:11436 forwards to it; existing11434
is separate. Server runs foreground under an owned process group for a bounded window,
with one model/request, cloud disabled, no automatic inference/pull, explicit resource
limits and log cap. Shutdown only signals that owned group; never kill by port/name/PID
from an old file. Port conflict and duplicate launch fail safely. No permanent service.
CPU affinity is bounded to a subset of the process's existing allowed CPU set; memory
limit is per-process virtual address space, not a claim of aggregate cgroup/RSS quota.
No model starts until permitted allocation and finite protocol are recorded.

## Delivery sequence and acceptance

1. **Offline bundle implementation.** Standard-library-only Python3.9 code, no import
   dependency on SafeRev/Pydantic/Streamlit. Build an archive plus SHA/file manifest,
   containing code/docs only, no runtime/models/keys/real research data. Preserve src
   ownership and frozen local/Q2/C2 gateway/ledger/replay code. Acceptance: portable
   import/CLI/self-tests and static Python3.9 grammar checks.
2. **Target preflight.** User transfers archive with existing SSH credentials, extracts
   into new root and runs self-tests/doctor. Validate Linux/x86_64/Python/tools,
   permissions, available space, unused port, bwrap namespace/identity mapping. Raw
   diagnostics stay in outputs. No model/download. Failure retains exact reason,
   never installs missing OS packages or repeats an unchanged diagnostic automatically.
3. **Pinned runtime installation.** Explicit install command obtains only v0.35.0
   archive1427765407bytes/SHA1c114a6b220c5efca2ef2b1e5f01d1e535e26f6cd6d1678c8489325d2835e525,
   with one600second download and byte cap. Cache verified bytes; no automatic retries.
   Safely extract within a new staging directory with member/expanded-byte limits;
   atomic publish after verification. Complete-tree hashes detect later mutation.
   Existing verified install returns without redownload; interrupted or bad artifacts
   remain and stop, no silent partial resume. Never touch earlier installer directories.
4. **Temporary empty server and tunnel.** Run under sandbox/lifecycle guards, capture
   logs, probe only GET/version/tags/ps. Verify returned runtime0.35.0 and empty/new
   model store. Timeout/interruption closes owned group; no repeated model dispatch.
   Tunnel failure/disconnect is explicit; script does not store SSH credentials.
5. **Separate model staging decision.** Inspect any existing approved model without
   semantic/reference exposure. If missing, prepare exact permitted model manifest,
   blob hashes/destination/byte/time limits before transfer. No automatic `ollama run`
   or pull. Start with small local qwen3:4b (historical digest359d7dd4...); cloud model
   tags would not use ISU CPU/RAM. Full digest/config must be verified on target.
6. **Finite actual qualification proposal.** After target readiness and permitted
   resource window, pin authored inputs, runtime/model/endpoint/thread/context/output
   settings, raw-before-parse, exact reservations, timeout/backend resolution and stop
   rules. A proposed two-call authored annotation/separate verification could fit
   remaining14→16qualification, caps16/88/104; NOT authorized by this software plan.
   Resolve retained C2 HTTP401 completion accounting first. Do not resume old protocols.
   Two valid stages establish only that authored operational case, not real readiness
   or independent semantic accuracy. No Codex account-usage polling or invented tokens.
7. **Real domain integration, study and reporting.** Build the versioned real-domain
   worker bridge preserving source certificate/scoped deferrals/nonapply permit. Any
   transfer of selected real views and additional qualification gets concrete approval.
   Freeze methods/cases/runtime and isolated LLM annotation + separate verification
   references before study. Current study cap88 cannot fit90calls: reforecast explicit
   case/allocation proposal rather than silently exceed limits/change acceptance.
   Recovery, guarded replay eligibility, final report and original four-source quotas
   remain actual gates; setup and negative findings cannot be called full closure.

## Verification matrix (code first, then target)

| Area | Required evidence |
| --- | --- |
| Layout/ownership | init twice preserves data; foreign/symlink/root paths rejected; no outside persistent writes |
| Install | exact size/hash, cached reuse, interrupted/bad downloads retained; traversal/link/device/size attacks rejected; no overwrite |
| Configuration | reject public binding, arbitrary URLs/versions, excessive limits, missing/unknown keys and unchecked file changes |
| Sandbox | unchanged HOME, isolated identity, read-only runtime/config/rootfs; missing bwrap/userns fails before serving |
| Process | port conflict/concurrent lock, launch failure, bounded log/timeout, Ctrl-C and owned process-group cleanup |
| Metadata | exact loopback/version, response byte/time bounds, empty models, malformed/error retained; generation endpoints absent |
| Mock integration | fake server startup/shutdown and no real model/network-provider requests; label simulations |
| Compatibility | Python3.9 syntax/stdlib target, local test platform disclosed; ISU self-tests and bwrap probe required |
| Project regression | focused/full pytest, Ruff no-cache, strict Mypy, maintained diff; unchanged UI covered by existing suite |
| Research | no new model attempts or counter reset; tests/quotes/agreement are not semantic accuracy |

Run all offline checks before delivery. This Mac has no Linux VM/container engine
available and noninteractive SSH authentication was refused; therefore actual ISU
namespace/runtime execution cannot truthfully be marked passed here. Package target
self-tests and fail-closed checks; report exact results and unknowns. If Linux proof
fails, fix that concrete defect before downloading/starting models. No blanket
“cannot corrupt the server” guarantee: enforce specific verified boundaries.

## Two-pass critique and completion for this increment

Check at most two critique/revision passes for consequential defects. Likely weaknesses:
identity writes outside models, hidden redownloads, false RAM/CPU allocation claims,
unsafe process cleanup and untested target assumptions. Fix these with executable
checks, not assurances. Increment complete when source/export/self-tests/checks/guide/
prompt and private checkpoint are verified. Target readiness remains incomplete until
user returns VM results. FixedOct25deadline/24hour plan/20hour cutoff and historical
active timeUNKNOWN remain; record this unit prospectively without resetting totals.
