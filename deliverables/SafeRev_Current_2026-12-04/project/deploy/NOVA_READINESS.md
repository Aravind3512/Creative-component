# What Nova would do, and what we need first

Nova is the proposed GPU worker. It does not need to host the webpage. A small web
host would serve the latest saved results, while collection and GPU analysis run
independently. There is no Nova connection or job running in this implementation.

## The bigger picture

1. Collect the four sources at their approved intervals and keep exact source bytes.
2. Put new versions into a durable private queue. Repeated content should not repeat
   LLM work; missing context should remain visibly deferred.
3. At a planned window, Slurm asks Nova for one approved GPU for a short bounded job.
4. If allocated, the existing model annotates the change and a separate model pass
   verifies it. The host checks values, scope, ordering and prior state before recording.
5. Publish a sanitized result for the read-only website. If no GPU is allocated in
   time, keep work waiting; the website can still show the last published results.

The proposed windows are 06:00, 14:00 and 22:00 America/Chicago. They are a plan,
not active jobs. The planner converts them to UTC. Scheduler availability decides
whether a job can start; missing access never authorizes another account or purchase.

## SSH and Slurm are different

SSH is the secure terminal connection to Nova's login host. Slurm is the scheduler
that grants compute resources. Being able to log in does not imply a GPU is available,
a model is installed, or an allocation may be charged. The first step is read-only
readiness, not running the LLM on a login node.

We need the login hostname and your normal account, then the approved scheduler
account, GPU partition and existing model/runtime location. Keep passwords, SSH keys,
one-time codes and other credentials in the normal login/credential flow, never Git
or chat. The user has asked us to continue locally while these details are unknown.
No setup action is required to review the local preview/package.

## Optional read-only readiness, when the login details are known

In your own Terminal, replace the two placeholders:

```sh
ssh YOUR_NETID@NOVA_LOGIN_HOST
```

After normal login, these inspect scheduler configuration without submitting a job:

```sh
hostname
command -v sbatch
sinfo -h -o "%P %a %l %G"
sacctmgr -n show assoc user="$USER" format=Account,Partition,QOS
command -v ollama
```

Some clusters restrict accounting queries or expose runtimes through modules/containers;
a denied/missing command is a readiness observation, not a reason to change privileges.
Do not conclude that missing GPU tools on the login host mean Nova has no GPUs.
Existing standalone preparation tooling is in src/saferev/model_runtime/isu_bundle/;
its selftest success is not LLM qualification. Do not download a model automatically.

## What happens after readiness

Prepare an exact finite qualification/operating manifest: resources, model/runtime
pins, source endpoints, time windows, memory/context/output bounds, call/request/byte
ceilings, stage retention, abort behavior and expected-state safeguards. Review that
concrete plan before actual job dispatch. An intake lease only assigns data-handling
work; it is never a model permit.

The original research accounting remains 14 qualification / 0 study calls with
16/88/104 ceilings. The proposed operational capacity of up to 840 calls is separate,
unapproved capacity; it is not usable research credit. Existing C2/Q2 failures stay
stopped. There is no automatic retry, model substitution, permanent service or schedule
renewal. Actual backend qualification precedes real annotation/verification.

## What is available locally now

The public interface, isolated authored pipeline, raw-vault adapter and private intake
preparation can be developed and tested offline. See deploy/README.md for the preview,
runtime export and exact implemented/planned boundaries. The local UI uses visibly
AUTHORED controls; no live source or real LLM result is implied by its screenshots.
