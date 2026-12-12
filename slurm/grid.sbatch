#!/bin/bash
# Factorial conflict grid on UMIACS Nexus.
#
#   SMOKE_ITEMS=30 PROMPTS=data/final/prompts.jsonl sbatch --test-only slurm/grid.sbatch qwen3-8b
#   SMOKE_ITEMS=30 PROMPTS=data/final/prompts.jsonl sbatch slurm/grid.sbatch qwen3-8b
#   sbatch slurm/grid.sbatch qwen3-8b qwen3-8b-think llama-3.1-8b-instruct
#SBATCH --job-name=grid
#SBATCH --partition=cml-scavenger
#SBATCH --account=cml-scavenger
#SBATCH --qos=cml-scavenger
#SBATCH --gres=gpu:rtxa4000:4
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=08:00:00
#SBATCH --requeue
#SBATCH --output=slurm/logs/%x-%j.out

set -euo pipefail
SLUGS=("$@")
[[ ${#SLUGS[@]} -gt 0 ]] || SLUGS=(qwen3-8b qwen3-8b-think llama-3.1-8b-instruct)
PROMPTS=${PROMPTS:-data/final/v1/prompts.jsonl}
SMOKE_ITEMS=${SMOKE_ITEMS:-}
PORT=${PORT:-$((8000 + RANDOM % 1000))}
VLLM_ENV=${VLLM_ENV:-vllm}
BUILD_ENV=${BUILD_ENV:-cmsc723}
GPU_UTIL=${GPU_UTIL:-0.90}
export HF_HOME=${HF_HOME:-/cmlscratch/kpowell1/.cache/huggingface}
URL="http://127.0.0.1:$PORT/v1"
if [[ -n "${CUDA_VISIBLE_DEVICES:-}" ]]; then
  TP=$(awk -F, '{print NF}' <<< "$CUDA_VISIBLE_DEVICES")
else
  TP=1
fi

cd "${SLURM_SUBMIT_DIR:-$(pwd)}"
mkdir -p slurm/logs
source "$(conda info --base)/etc/profile.d/conda.sh"
LOG="slurm/logs/vllm-grid-${SLURM_JOB_ID:-local}.log"
SERVER=""
trap '[[ -n "$SERVER" ]] && kill "$SERVER" 2>/dev/null || true' EXIT

start_server() {
  local model=$1 revision=$2 max_len=$3
  conda activate "$VLLM_ENV"
  VLLM_USE_FLASHINFER_SAMPLER=0 vllm serve "$model" --revision "$revision" \
    --host 127.0.0.1 --port "$PORT" --tensor-parallel-size "$TP" \
    --max-model-len "$max_len" --gpu-memory-utilization "$GPU_UTIL" \
    --served-model-name "$model" --generation-config vllm >> "$LOG" 2>&1 &
  SERVER=$!
  for _ in $(seq 1 900); do
    curl -sf "$URL/models" >/dev/null && break
    kill -0 "$SERVER" 2>/dev/null || { echo "vLLM exited; see $LOG"; exit 1; }
    sleep 2
  done
  curl -sf "$URL/models" >/dev/null || { echo "vLLM not ready after 30 min"; exit 1; }
  conda activate "$BUILD_ENV"
}

stop_server() {
  kill "$SERVER" 2>/dev/null || true
  wait "$SERVER" 2>/dev/null || true
  SERVER=""
  for _ in $(seq 1 60); do
    used=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits | sort -n | tail -1)
    (( used < 1000 )) && return 0
    sleep 2
  done
}

conda activate "$BUILD_ENV"
declare -A MAX_LEN
ORDER=()
for slug in "${SLUGS[@]}"; do
  read -r hf revision length < <(python -I run_all.py probe info --model "$slug")
  key="$hf@$revision"
  [[ -n "${MAX_LEN[$key]:-}" ]] || ORDER+=("$key")
  (( ${MAX_LEN[$key]:-0} >= length )) || MAX_LEN[$key]=$length
done

for key in "${ORDER[@]}"; do
  start_server "${key%@*}" "${key#*@}" "${MAX_LEN[$key]}"
  for slug in "${SLUGS[@]}"; do
    read -r hf revision _ < <(python -I run_all.py probe info --model "$slug")
    [[ "$hf@$revision" == "$key" ]] || continue
    args=(--model "$slug" --prompts "$PROMPTS" --base-url "$URL")
    [[ -z "$SMOKE_ITEMS" ]] || args+=(--smoke-items "$SMOKE_ITEMS")
    python -I run_all.py grid "${args[@]}"
  done
  stop_server
done
