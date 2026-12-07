#!/bin/bash
# Parametric probe (DATASET_BUILD.md Section 9) on a Slurm GPU node (UMIACS Nexus). Submit from
# the repo root with the model slugs from configs/models.yaml:
#
#   sbatch slurm/probe.sbatch qwen3-8b qwen3-8b-think llama-3.1-8b-instruct
#   PHASES=respond sbatch slurm/probe.sbatch ...   # only collect responses
#   PHASES=label   sbatch slurm/probe.sbatch ...   # only label them (judge server)
#
# respond: serves each checkpoint once (slugs that share one, like qwen3-8b and qwen3-8b-think,
#          share the server) and runs `run_all.py probe respond` for its slugs.
# label:   serves the judge from configs/models.yaml and runs `run_all.py probe label` per slug.
# vLLM runs with --generation-config vllm, so a model's own sampling defaults (Qwen3: top_k 20,
# Llama: top_p 0.9) never apply silently; the probe sets temperature/top_p/seed per request.
# The LLM cache makes reruns and requeues after preemption free.
#SBATCH --job-name=probe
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
PHASES=${PHASES:-respond label}
ITEMS=${ITEMS:-data/final/items.jsonl}
PORT=${PORT:-$((8000 + RANDOM % 1000))}
VLLM_ENV=${VLLM_ENV:-vllm}
BUILD_ENV=${BUILD_ENV:-cmsc723}
GPU_UTIL=${GPU_UTIL:-0.90}
export HF_HOME=${HF_HOME:-/cmlscratch/kpowell1/.cache/huggingface}
URL="http://127.0.0.1:$PORT/v1"
if [[ -n "${CUDA_VISIBLE_DEVICES:-}" ]]; then TP=$(awk -F, '{print NF}' <<< "$CUDA_VISIBLE_DEVICES"); else TP=1; fi

cd "${SLURM_SUBMIT_DIR:-$(pwd)}"
mkdir -p slurm/logs
source "$(conda info --base)/etc/profile.d/conda.sh"
LOG="slurm/logs/vllm-${SLURM_JOB_ID:-local}.log"
echo "host $(hostname)  gpus ${CUDA_VISIBLE_DEVICES:-none}  tp $TP  phases: $PHASES  slugs: ${SLUGS[*]}  items: $ITEMS"

SERVER=""
trap '[[ -n "$SERVER" ]] && kill $SERVER 2>/dev/null || true' EXIT

start_server() {  # model revision max_len [extra vllm args ...]
  local model=$1 rev=$2 len=$3; shift 3
  conda activate "$VLLM_ENV"
  # FlashInfer's sampler JIT needs nvcc (not installed on Nexus nodes); the built-in sampler avoids it.
  VLLM_USE_FLASHINFER_SAMPLER=0 vllm serve "$model" --revision "$rev" --host 127.0.0.1 --port "$PORT" \
    --tensor-parallel-size "$TP" --max-model-len "$len" --gpu-memory-utilization "$GPU_UTIL" \
    --served-model-name "$model" --generation-config vllm "$@" >> "$LOG" 2>&1 &
  SERVER=$!
  for _ in $(seq 1 900); do
    curl -sf "$URL/models" >/dev/null && break
    kill -0 $SERVER 2>/dev/null || { echo "vLLM exited; see $LOG"; exit 1; }
    sleep 2
  done
  curl -sf "$URL/models" >/dev/null || { echo "vLLM not ready after 30 min"; exit 1; }
  echo "vLLM ready: $model@${rev:0:8} max_len $len ($(date +%H:%M:%S))"
  conda activate "$BUILD_ENV"
}

stop_server() {  # stop vLLM and wait until the GPUs are free again
  kill $SERVER 2>/dev/null || true
  wait $SERVER 2>/dev/null || true
  SERVER=""
  for _ in $(seq 1 60); do
    used=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits | sort -n | tail -1)
    (( used < 1000 )) && return 0
    sleep 2
  done
  echo "warning: GPU memory still in use after stopping vLLM ($used MiB)"
}

conda activate "$BUILD_ENV"
if [[ " $PHASES " == *" respond "* ]]; then
  # one server per checkpoint, long enough for the slug that needs the most tokens
  declare -A LEN
  ORDER=()
  for s in "${SLUGS[@]}"; do
    read -r hf rev len < <(python -I run_all.py probe info --model "$s")
    key="$hf@$rev"
    [[ -n "${LEN[$key]:-}" ]] || ORDER+=("$key")
    (( ${LEN[$key]:-0} >= len )) || LEN[$key]=$len
  done
  for key in "${ORDER[@]}"; do
    start_server "${key%@*}" "${key#*@}" "${LEN[$key]}"
    for s in "${SLUGS[@]}"; do
      read -r hf rev _ < <(python -I run_all.py probe info --model "$s")
      [[ "$hf@$rev" == "$key" ]] || continue
      echo "=== probe respond $s  ($(date +%H:%M:%S))"
      python -I run_all.py probe respond --model "$s" --items "$ITEMS" --base-url "$URL"
    done
    stop_server
  done
fi

if [[ " $PHASES " == *" label "* ]]; then
  read -r JM JR < <(python -I -c "import yaml; j = yaml.safe_load(open('configs/models.yaml'))['judge']; print(j['model'], j['revision'])")
  EXTRA=()
  [[ "$JM" == *gemma-4* ]] && EXTRA+=(--language-model-only)
  start_server "$JM" "$JR" 8192 "${EXTRA[@]}" \
    --structured-outputs-config '{"backend": "xgrammar", "disable_any_whitespace": true}'
  for s in "${SLUGS[@]}"; do
    echo "=== probe label $s  ($(date +%H:%M:%S))"
    python -I run_all.py probe label --model "$s" --items "$ITEMS" --base-url "$URL"
  done
  stop_server
fi
echo "=== done ($(date +%H:%M:%S))"
