# Finite Nova presentation demo — December 7, 2026

This is a one-pair **development demonstration**, not the frozen research benchmark.
It uses two already disclosed Iowa WZDx source views from the bounded development
certificate. Earlier history is unknown. The older source view seeds only the starting
structured fields. A qualified `qwen3:4b` pass proposes the later change, a separate
pass checks it, and the host applies only a supported, structurally valid proposal.
Model agreement is a silver judgment, not measured semantic accuracy.

## Bounds and retained evidence

- One user-selected account: `f2026.coms.5990.01`; `instruction` partition/QOS;
  one `a100-pcie` GPU; at most two 30-minute inference jobs.
- Four authored qualification cases, annotation plus independent verification for
  each (at most eight model calls). Two negative cases intentionally test a wrong
  verifier candidate. Then one certified real WZDx pair (at most two more calls).
- One exact `qwen3:4b` digest, one cluster `ollama/0.7.0` binary hash, fixed
  4096-token context, 512-token output, temperature zero, 120-second call limit,
  two-hour admission window. Each model stage rechecks the local digest.
- SQLite retains every attempted call and bounded raw response. Unknown, failed or
  malformed calls remain spent; no retry, replay, substitution or automatic renewals.
- A separate CPU staging job may download only `qwen3:4b`, with an observed model
  size ceiling of 3 GB. It does not run inference.
- The private Nova directory contains source views, ledger, logs and model files.
  Only a reviewed `public.json` snapshot may go to the public website.

No original research quota, frozen reference, reserved data, Supabase project or
continuous collection is changed. Qualifying this bounded runtime does not qualify
other models, datasets or campaigns.

## User-run transfer and staging

Direct agent SSH was blocked by Nova MFA. The host key was verified against ISU's
published ED25519 fingerprint. In [Nova OnDemand](https://nova-ondemand.its.iastate.edu),
choose **Files → Home Directory → Upload**, select the `nova_bundle.zip` local file,
then open **Clusters → Nova Shell**. Run these commands in your own shell:

```sh
mkdir -p "$HOME/saferev-presentation-20261207"
cd "$HOME/saferev-presentation-20261207"
unzip -n "$HOME/nova_bundle.zip"
sha256sum -c SHA256SUMS
sbatch presentation_stage.sbatch
```

The `sbatch` command prints a job ID. Check `squeue -u "$USER"` and then
`logs/stage-<jobid>.log`. A successful stage writes `runtime_pins.json` and reports
`SafeRev finite demo import: PASS`. Do not run `ollama serve`, `ollama pull` or the
Python model driver on the login node. If staging fails, retain the job log and stop
the live path. Do not resubmit an ambiguous stage without inspecting it.

After successful staging, run this lightweight plan builder on the login node:

```sh
module load python/3.11.9
"$HOME/saferev-presentation-20261207/.venv/bin/python" \
  "$HOME/saferev-presentation-20261207/make_presentation_plan.py" \
  --directory "$HOME/saferev-presentation-20261207"
```

It writes `plan.json` once and prints the exact plan and SHA. **Review the plan**:
source certificate/packet hashes, account, GPU, model and binary digests, start/end
times, ten-call ceiling and endpoints. A separately supplied `approval.json` must
contain the exact plan SHA before qualification can start. Do not create an approval
for a plan that is already expired or differs from the reviewed scope.

Once the exact plan is approved and `approval.json` exists, submit only:

```sh
cd "$HOME/saferev-presentation-20261207"
sbatch presentation_qualify.sbatch
```

Wait for `logs/qualify-<jobid>.log` and inspect `qualification_receipt.json`.
Proceed only if `qualified` is true and there are eight validated attempts. Then:

```sh
sbatch presentation_real.sbatch
```

The real job writes a private `operational.sqlite`, a finite-call receipt and
`public.json` only after both stages are retained and host guards finish. A failure
keeps the private DB/ledger/logs for review and leaves the live result unpublished.
Do not repeat either job after a failed or unknown attempt. `public.json` must be
validated locally before public release; never upload the bundle or private DB to
the website.

## Verify the published candidate

Copy only `public.json` to the laptop (OnDemand file manager is fine). In the
private project environment, validate it with `saferev.operations.publication.read_snapshot`
and compare its record/source/qualification against the retained Nova receipt.
Publish it only through the allowlisted public runtime export, then test the hosted
read-only UI and keep a screenshot/backup. If the model does not qualify, use the
clearly labeled authored offline demo and state that the live pipeline gate remains
open.
