#!/usr/bin/env bash
#SBATCH --job-name=saferev-stage
#SBATCH --account=f2026.coms.5990.01
#SBATCH --partition=instruction
#SBATCH --qos=instruction
#SBATCH --time=00:30:00
#SBATCH --cpus-per-task=2
#SBATCH --mem=8G
#SBATCH --output=logs/stage-%j.log

set -euo pipefail
module load ollama/0.7.0 python/3.11.9
demo_dir="${SLURM_SUBMIT_DIR:?}"
export OLLAMA_HOST=127.0.0.1:11435
export OLLAMA_MODELS="$demo_dir/models"
export APPTAINERENV_OLLAMA_HOST="$OLLAMA_HOST"
export APPTAINERENV_OLLAMA_MODELS="$OLLAMA_MODELS"
mkdir -p "$OLLAMA_MODELS" "$demo_dir/logs"
ollama serve > "$demo_dir/logs/ollama-stage-${SLURM_JOB_ID}.log" 2>&1 &
server_pid=$!
trap 'kill "$server_pid" 2>/dev/null || true' EXIT
for _ in $(seq 1 30); do
    if curl --silent --fail --max-time 2 "http://$OLLAMA_HOST/api/tags" >/dev/null; then
        break
    fi
    sleep 1
done
curl --silent --fail --max-time 2 "http://$OLLAMA_HOST/api/tags" >/dev/null
timeout 20m ollama pull qwen3:4b
python - <<'PY'
import hashlib
import json
import os
import shutil
from pathlib import Path
from urllib.request import urlopen

root = Path(os.environ["SLURM_SUBMIT_DIR"])
binary = Path(shutil.which("ollama") or "").resolve(strict=True)
with binary.open("rb") as handle:
    binary_sha = hashlib.file_digest(handle, "sha256").hexdigest()
with urlopen("http://127.0.0.1:11435/api/tags", timeout=10) as response:
    data = response.read(128_001)
if len(data) > 128_000:
    raise ValueError("Model catalogue exceeds stage bound")
models = json.loads(data)["models"]
matches = [item for item in models if item.get("name") == "qwen3:4b"]
if len(matches) != 1 or not isinstance(matches[0].get("size"), int):
    raise ValueError("One exact qwen3:4b model required")
if matches[0]["size"] > 3_000_000_000:
    raise ValueError("Staged model exceeds approved three-gigabyte bound")
pins = {
    "model": "qwen3:4b",
    "model_digest": matches[0]["digest"],
    "model_size": matches[0]["size"],
    "runtime_binary": str(binary),
    "runtime_binary_sha256": binary_sha,
    "staging_job_id": os.environ["SLURM_JOB_ID"],
}
with (root / "runtime_pins.json").open("x") as handle:
    json.dump(pins, handle, indent=2)
    handle.write("\n")
print(json.dumps(pins, indent=2))
PY
python -m venv "$demo_dir/.venv"
"$demo_dir/.venv/bin/pip" install --no-input --no-cache-dir --disable-pip-version-check \
    "$demo_dir/saferev-0.2.0-py3-none-any.whl"
"$demo_dir/.venv/bin/python" -c 'import saferev.operations.finite_demo; print("SafeRev finite demo import: PASS")'
