#!/bin/bash
# Run dataset-build stages with a larger open-weights generator on a Slurm GPU node.
#
#   sbatch slurm/build_dataset.sbatch                         # default model, stage "candidates"
#   sbatch slurm/build_dataset.sbatch Qwen/Qwen3-32B-AWQ candidates generate
#
# Adjust the #SBATCH lines (partition / account / qos / GPU type) for your cluster.
# The LLM cache is keyed by model, so results from different generators never mix;
# copy data/cache/llm back to share them (reruns are then free).
#SBATCH --job-name=ds-build
#SBATCH --gres=gpu:1
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=06:00:00
#SBATCH --output=slurm/logs/%x-%j.out

set -euo pipefail
MODEL=${1:-Qwen/Qwen3-32B-AWQ}
shift || true
STAGES=${@:-candidates}
PORT=${PORT:-$((8000 + RANDOM % 1000))}
VLLM_ENV=${VLLM_ENV:-vllm}        # conda env with vllm
BUILD_ENV=${BUILD_ENV:-cmsc723}   # conda env with requirements.txt
MAX_LEN=${MAX_LEN:-8192}

cd "${SLURM_SUBMIT_DIR:-$(pwd)}"
mkdir -p slurm/logs
source "$(conda info --base)/etc/profile.d/conda.sh"

conda activate "$VLLM_ENV"
# FlashInfer's sampler JIT needs nvcc; the built-in sampler avoids that dependency.
VLLM_USE_FLASHINFER_SAMPLER=0 vllm serve "$MODEL" --host 127.0.0.1 --port "$PORT" \
  --max-model-len "$MAX_LEN" --gpu-memory-utilization 0.90 --served-model-name "$MODEL" \
  --structured-outputs-config '{"backend": "xgrammar", "disable_any_whitespace": true}' \
  > "slurm/logs/vllm-${SLURM_JOB_ID:-local}.log" 2>&1 &
SERVER=$!
trap 'kill $SERVER 2>/dev/null || true' EXIT

for _ in $(seq 1 900); do
  curl -sf "http://127.0.0.1:$PORT/v1/models" >/dev/null && break
  kill -0 $SERVER 2>/dev/null || { echo "vLLM exited; see slurm/logs/vllm-*.log"; exit 1; }
  sleep 2
done
echo "vLLM ready: $MODEL on port $PORT"

conda activate "$BUILD_ENV"
export GENERATOR_MODEL="$MODEL" GENERATOR_BASE_URL="http://127.0.0.1:$PORT/v1"
for stage in $STAGES; do
  echo "=== run_all.py $stage"
  python -I run_all.py "$stage"
done
