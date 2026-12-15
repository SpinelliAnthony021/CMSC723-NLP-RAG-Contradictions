#!/bin/bash
# Judge grid responses (README task 4) with the judge model from configs/models.yaml.
# Arguments are names of response files in data/responses/ (without .jsonl):
#
#   sbatch --test-only slurm/judge.sbatch qwen3-8b
#   sbatch slurm/judge.sbatch qwen3-8b qwen3-8b-think llama-3.1-8b-instruct
#   PROMPTS=data/final/v1/prompts_assumption_check.jsonl sbatch slurm/judge.sbatch qwen3-8b.v1-assumption-check
#
# The LLM cache makes reruns and requeues after preemption free.
#SBATCH --job-name=judge
#SBATCH --partition=cml-scavenger
#SBATCH --account=cml-scavenger
#SBATCH --qos=cml-scavenger
#SBATCH --gres=gpu:rtxa4000:4
#SBATCH --cpus-per-task=8
#SBATCH --mem=64G
#SBATCH --time=12:00:00
#SBATCH --requeue
#SBATCH --output=slurm/logs/%x-%j.out

set -euo pipefail
NAMES=("$@")
[[ ${#NAMES[@]} -gt 0 ]] || NAMES=(qwen3-8b qwen3-8b-think llama-3.1-8b-instruct)
PROMPTS=${PROMPTS:-data/final/v1/prompts.jsonl}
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
LOG="slurm/logs/vllm-judge-${SLURM_JOB_ID:-local}.log"
echo "host $(hostname)  gpus ${CUDA_VISIBLE_DEVICES:-none}  tp $TP  files: ${NAMES[*]}  prompts: $PROMPTS"
SERVER=""
trap '[[ -n "$SERVER" ]] && kill "$SERVER" 2>/dev/null || true' EXIT

conda activate "$BUILD_ENV"
read -r JM JR < <(python -I -c "import yaml; j = yaml.safe_load(open('configs/models.yaml'))['judge']; print(j['model'], j['revision'])")
EXTRA=()
[[ "$JM" == *gemma-4* ]] && EXTRA+=(--language-model-only)

conda activate "$VLLM_ENV"
# FlashInfer's sampler JIT needs nvcc (not installed on Nexus nodes); the built-in sampler avoids it.
VLLM_USE_FLASHINFER_SAMPLER=0 vllm serve "$JM" --revision "$JR" --host 127.0.0.1 --port "$PORT" \
  --tensor-parallel-size "$TP" --max-model-len 8192 --gpu-memory-utilization "$GPU_UTIL" \
  --served-model-name "$JM" --generation-config vllm "${EXTRA[@]}" \
  --structured-outputs-config '{"backend": "xgrammar", "disable_any_whitespace": true}' >> "$LOG" 2>&1 &
SERVER=$!
for _ in $(seq 1 900); do
  curl -sf "$URL/models" >/dev/null && break
  kill -0 "$SERVER" 2>/dev/null || { echo "vLLM exited; see $LOG"; exit 1; }
  sleep 2
done
curl -sf "$URL/models" >/dev/null || { echo "vLLM not ready after 30 min"; exit 1; }
echo "vLLM ready: $JM@${JR:0:8} ($(date +%H:%M:%S))"
conda activate "$BUILD_ENV"

for name in "${NAMES[@]}"; do
  echo "=== judge $name  ($(date +%H:%M:%S))"
  python -I run_all.py judge run --responses "data/responses/$name.jsonl" --prompts "$PROMPTS" --base-url "$URL"
done
echo "=== done ($(date +%H:%M:%S))"
