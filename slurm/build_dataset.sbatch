#!/bin/bash
# Run dataset-build stages with a larger open-weights generator on a Slurm GPU node
# (UMIACS Nexus). Submit from the repo root:
#
#   sbatch slurm/build_dataset.sbatch                                   # default model, stage "candidates"
#   sbatch slurm/build_dataset.sbatch google/gemma-4-31B-it-qat-w4a16-ct candidates generate validate assemble
#
# Default resources: 2x RTX A5000 (24 GB each) on `tron`, QOS `medium` (max 2 GPUs, 8 CPUs,
# 64 GB, 2 days). vLLM uses tensor parallelism over however many GPUs the job gets, so you can
# switch hardware on the command line without editing this file, for example:
#   sbatch --qos=default --gres=gpu:rtxa6000:1 --cpus-per-task=4 --mem=32G slurm/build_dataset.sbatch ...
#   sbatch --partition=cml-scavenger --account=cml-scavenger --qos=cml-scavenger \
#          --gres=gpu:a100:1 slurm/build_dataset.sbatch ...      # preemptible; reruns are cached
#
# The LLM cache is keyed by model, so results from different generators never mix;
# reruns of finished calls are free.
#SBATCH --job-name=ds-build
#SBATCH --partition=tron
#SBATCH --account=nexus
#SBATCH --qos=medium
#SBATCH --gres=gpu:rtxa5000:2
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=08:00:00
#SBATCH --output=slurm/logs/%x-%j.out

set -euo pipefail
MODEL=${1:-google/gemma-4-31B-it-qat-w4a16-ct}
shift || true
STAGES=${@:-candidates}
PORT=${PORT:-$((8000 + RANDOM % 1000))}
VLLM_ENV=${VLLM_ENV:-vllm}        # conda env with vllm
BUILD_ENV=${BUILD_ENV:-cmsc723}   # conda env with requirements.txt
MAX_LEN=${MAX_LEN:-8192}
GPU_UTIL=${GPU_UTIL:-0.90}
export HF_HOME=${HF_HOME:-/cmlscratch/kpowell1/.cache/huggingface}

# Tensor-parallel size = number of GPUs visible to the job.
if [[ -n "${CUDA_VISIBLE_DEVICES:-}" ]]; then
  TP=$(awk -F, '{print NF}' <<< "$CUDA_VISIBLE_DEVICES")
else
  TP=1
fi
# Multimodal checkpoints (Gemma 4): skip the vision/audio towers; the build is text only.
EXTRA_ARGS=${VLLM_EXTRA_ARGS:-}
if [[ "$MODEL" == *gemma-4* && "$EXTRA_ARGS" != *language-model-only* ]]; then
  EXTRA_ARGS="$EXTRA_ARGS --language-model-only"
fi

cd "${SLURM_SUBMIT_DIR:-$(pwd)}"
mkdir -p slurm/logs
source "$(conda info --base)/etc/profile.d/conda.sh"
echo "host $(hostname)  gpus ${CUDA_VISIBLE_DEVICES:-none}  tp $TP  model $MODEL  stages: $STAGES"
nvidia-smi --query-gpu=name,memory.total,memory.used --format=csv || true

conda activate "$VLLM_ENV"
# FlashInfer's sampler JIT needs nvcc (not installed on Nexus nodes); the built-in sampler avoids it.
VLLM_USE_FLASHINFER_SAMPLER=0 vllm serve "$MODEL" --host 127.0.0.1 --port "$PORT" \
  --tensor-parallel-size "$TP" --max-model-len "$MAX_LEN" --gpu-memory-utilization "$GPU_UTIL" \
  --served-model-name "$MODEL" \
  --structured-outputs-config '{"backend": "xgrammar", "disable_any_whitespace": true}' \
  $EXTRA_ARGS \
  > "slurm/logs/vllm-${SLURM_JOB_ID:-local}.log" 2>&1 &
SERVER=$!
trap 'kill $SERVER 2>/dev/null || true' EXIT

for _ in $(seq 1 900); do
  curl -sf "http://127.0.0.1:$PORT/v1/models" >/dev/null && break
  kill -0 $SERVER 2>/dev/null || { echo "vLLM exited; see slurm/logs/vllm-${SLURM_JOB_ID:-local}.log"; exit 1; }
  sleep 2
done
curl -sf "http://127.0.0.1:$PORT/v1/models" >/dev/null || { echo "vLLM not ready after 30 min"; exit 1; }
echo "vLLM ready: $MODEL on port $PORT"

conda activate "$BUILD_ENV"
export GENERATOR_MODEL="$MODEL" GENERATOR_BASE_URL="http://127.0.0.1:$PORT/v1"
for stage in $STAGES; do
  echo "=== run_all.py $stage  ($(date +%H:%M:%S))"
  if [[ "$stage" == smoke ]]; then
    python -I slurm/smoke.py   # one structured-output call, uncached
  else
    python -I run_all.py "$stage"
  fi
done
echo "=== done ($(date +%H:%M:%S))"
