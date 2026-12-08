#!/usr/bin/env bash
#SBATCH --job-name=saferev-real-pair
#SBATCH --account=f2026.coms.5990.01
#SBATCH --partition=instruction
#SBATCH --qos=instruction
#SBATCH --gres=gpu:a100-pcie:1
#SBATCH --time=00:30:00
#SBATCH --cpus-per-task=4
#SBATCH --mem=24G
#SBATCH --no-requeue
#SBATCH --output=logs/real-%j.log

set -euo pipefail
module load ollama/0.7.0 python/3.11.9
demo_dir="${SLURM_SUBMIT_DIR:?}"
export OLLAMA_HOST=127.0.0.1:11435
export OLLAMA_MODELS="$demo_dir/models"
export APPTAINERENV_OLLAMA_HOST="$OLLAMA_HOST"
export APPTAINERENV_OLLAMA_MODELS="$OLLAMA_MODELS"
ollama serve > "$demo_dir/logs/ollama-real-${SLURM_JOB_ID}.log" 2>&1 &
server_pid=$!
trap 'kill "$server_pid" 2>/dev/null || true' EXIT
for _ in $(seq 1 30); do
    if curl --silent --fail --max-time 2 "http://$OLLAMA_HOST/api/tags" >/dev/null; then
        break
    fi
    sleep 1
done
curl --silent --fail --max-time 2 "http://$OLLAMA_HOST/api/tags" >/dev/null
runtime_binary="$(readlink -f "$(command -v ollama)")"
timeout 28m "$demo_dir/.venv/bin/python" "$demo_dir/run_finite_presentation.py" real \
    --plan "$demo_dir/plan.json" --approval "$demo_dir/approval.json" \
    --runtime-binary "$runtime_binary" --ledger "$demo_dir/finite_calls.sqlite" \
    --receipt "$demo_dir/qualification_receipt.json" \
    --certificate "$demo_dir/certificate.json" --packet "$demo_dir/prepared_real.json" \
    --database "$demo_dir/operational.sqlite" --public "$demo_dir/public.json"
