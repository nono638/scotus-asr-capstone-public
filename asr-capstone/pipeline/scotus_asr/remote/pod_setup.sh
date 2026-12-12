#!/usr/bin/env bash
# Runs on the rented RunPod pod. Sent in by pod.py (base64 in $SETUP_B64), never typed.
#
# 1. A watchdog, started first, that deletes this pod if it is left alone:
#      - the model server never came up within SETUP_TIMEOUT_S;
#      - the server is up but nothing has asked it anything for IDLE_S;
#      - the pod has lived longer than MAX_LIFETIME_S.
#    It uses the pod-scoped key RunPod gives every pod ($RUNPOD_API_KEY), not the
#    laptop's key, which never comes here.
# 2. A read-only web server on port 8001 over /workspace/logs, so the laptop can follow
#    setup and see what the watchdog sees.
# 3. NeMo Speech and vLLM, installed exactly as the model card says.
# 4. The weights, downloaded while the install runs.
# 5. vllm serve with the card's flags, on port 8000, behind a one-off token.
#
# Settings come from the environment (pod.py sets them):
#   MODE            "serve" (default) or "watchdog-only" (the lifecycle test)
#   PRECISION       "bf16" (default) or "fp8"
#   FP8_FALLBACK    "1": if BF16 will not start, try the FP8 checkpoint on this pod
#   VLLM_TOKEN      the token requests must carry
#   NEMO_COMMIT     NeMo Speech commit to check out (empty: main as it is today)
#   SETUP_TIMEOUT_S, IDLE_S, MAX_LIFETIME_S
#   GPU_MEM_UTIL, MAX_NUM_SEQS

set -uo pipefail

LOGS=/workspace/logs
mkdir -p "$LOGS"
exec > >(tee -a "$LOGS/setup.log") 2>&1

MODE=${MODE:-serve}
PRECISION=${PRECISION:-bf16}
FP8_FALLBACK=${FP8_FALLBACK:-1}
SETUP_TIMEOUT_S=${SETUP_TIMEOUT_S:-3600}
IDLE_S=${IDLE_S:-1200}
MAX_LIFETIME_S=${MAX_LIFETIME_S:-36000}
GPU_MEM_UTIL=${GPU_MEM_UTIL:-0.92}
MAX_NUM_SEQS=${MAX_NUM_SEQS:-64}
NEMO_COMMIT=${NEMO_COMMIT:-}
REPO_BF16=nvidia/NVIDIA-Nemotron-3.5-Transcribe-30B-A4B
REPO_FP8=nvidia/NVIDIA-Nemotron-3.5-Transcribe-30B-A4B-FP8
SERVED_NAME=nvidia/NVIDIA-Nemotron-3.5-Transcribe-30B-A4B

log() { echo "$(date -u +%H:%M:%S) [setup] $*"; }
state() {  # what the laptop reads to know where setup is
  printf '{"phase": "%s", "precision": "%s", "at": "%s", "note": "%s"}\n' \
    "$1" "$PRECISION" "$(date -u +%FT%TZ)" "${2:-}" > "$LOGS/state.json.tmp"
  mv "$LOGS/state.json.tmp" "$LOGS/state.json"
}

delete_self() {
  echo "$(date -u +%H:%M:%S) WATCHDOG: $1 - deleting this pod" | tee -a "$LOGS/watchdog.log"
  state "deleting" "$1"
  for attempt in 1 2 3 4 5; do
    code=$(curl -s -o /dev/null -w '%{http_code}' -X DELETE \
      "https://api.runpod.io/v2/pods/$RUNPOD_POD_ID" \
      -H "Authorization: Bearer $RUNPOD_API_KEY")
    echo "$(date -u +%H:%M:%S) WATCHDOG: delete attempt $attempt -> HTTP $code" >> "$LOGS/watchdog.log"
    [[ "$code" == 2* ]] && exit 0
    command -v runpodctl >/dev/null && runpodctl pod delete "$RUNPOD_POD_ID" >> "$LOGS/watchdog.log" 2>&1 && exit 0
    command -v runpodctl >/dev/null && runpodctl remove pod "$RUNPOD_POD_ID" >> "$LOGS/watchdog.log" 2>&1 && exit 0
    sleep 15
  done
  echo "$(date -u +%H:%M:%S) WATCHDOG: could not delete the pod" >> "$LOGS/watchdog.log"
}

activity() {  # a number that rises whenever the server answers anything
  local served=0 running=0 posts=0
  if metrics=$(curl -s --max-time 5 localhost:8000/metrics); then
    served=$(awk '/^vllm:request_success_total/ {s+=$NF} END {printf "%d", s}' <<< "$metrics")
    running=$(awk '/^vllm:num_requests_running/ {s+=$NF} END {printf "%d", s}' <<< "$metrics")
  fi
  [[ -f "$LOGS/serve.log" ]] && posts=$(grep -c 'POST /v1/chat/completions' "$LOGS/serve.log" || true)
  echo "$((served + posts)) $running"
}

watchdog() {
  local started now healthy=0 last_total="" last_change
  started=$(date +%s); last_change=$started
  while true; do
    sleep 30
    now=$(date +%s)
    (( now - started > MAX_LIFETIME_S )) && { delete_self "lifetime cap of ${MAX_LIFETIME_S}s"; return; }
    if [[ "$MODE" != "watchdog-only" ]] && curl -sf --max-time 5 localhost:8000/health >/dev/null; then
      (( healthy == 0 )) && { healthy=1; last_change=$now; }
      read -r total running <<< "$(activity)"
      if [[ "$total" != "$last_total" || "$running" != "0" ]]; then last_total=$total; last_change=$now; fi
      echo "$(date -u +%H:%M:%S) up, activity=$total running=$running idle=$((now - last_change))s" >> "$LOGS/watchdog.log"
      (( now - last_change > IDLE_S )) && { delete_self "idle for $((now - last_change))s"; return; }
    else
      echo "$(date -u +%H:%M:%S) server not up, $((now - started))s since start" >> "$LOGS/watchdog.log"
      if (( healthy == 0 )); then
        (( now - started > SETUP_TIMEOUT_S )) && { delete_self "not serving after $((now - started))s"; return; }
      else
        (( now - last_change > IDLE_S )) && { delete_self "server went down and stayed down"; return; }
      fi
    fi
  done
}

log "pod $RUNPOD_POD_ID, mode $MODE, precision $PRECISION"
state "starting"
watchdog &
( cd "$LOGS" && python3 -m http.server 8001 --bind 0.0.0.0 > /dev/null 2>&1 ) &
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv > "$LOGS/gpu.txt" 2>&1
cat "$LOGS/gpu.txt"

if [[ "$MODE" == "watchdog-only" ]]; then
  state "watchdog-only"
  log "watchdog-only: waiting for the watchdog to delete this pod"
  sleep infinity
fi

# A failure leaves the logs up for five minutes, for the laptop to fetch, then the pod
# deletes itself rather than waiting out the setup timeout. The laptop terminates it
# sooner when it sees the "failed" state.
fail() { log "FAILED: $1"; state "failed" "$1"; sleep 300; delete_self "setup failed: $1"; sleep infinity; }

download() {  # $1 repo, $2 folder
  log "downloading $1"
  python3 - "$1" "$2" <<'PY' >> "$LOGS/download.log" 2>&1
import sys, time
from huggingface_hub import snapshot_download
t = time.time()
snapshot_download(sys.argv[1], local_dir=sys.argv[2], max_workers=16)
print(f"downloaded {sys.argv[1]} in {time.time() - t:.0f} s")
PY
}

# --- install and download, side by side --------------------------------------------
state "installing"
cd /workspace
command -v git >/dev/null || { apt-get update -qq && apt-get install -y -qq git; }
python3 -m pip install -q -U uv huggingface_hub \
  || python3 -m pip install -q -U --break-system-packages uv huggingface_hub \
  || fail "pip install uv"

REPO=$REPO_BF16; [[ "$PRECISION" == "fp8" ]] && REPO=$REPO_FP8
download "$REPO" "/workspace/model-$PRECISION" &
DOWNLOAD_PID=$!

git clone -q https://github.com/NVIDIA-NeMo/Speech.git nemo-speech || fail "git clone"
cd nemo-speech
[[ -n "$NEMO_COMMIT" ]] && { git checkout -q "$NEMO_COMMIT" || fail "checkout $NEMO_COMMIT"; }
uv venv --python 3.13 .venv || fail "uv venv"
UV_PROJECT_ENVIRONMENT=$PWD/.venv uv sync --extra asr --extra vllm --locked --no-install-project \
  || fail "uv sync"
uv pip install --python .venv/bin/python --no-deps -e . || fail "nemo install"
uv pip install --python .venv/bin/python --no-deps av==19.0.2 opencv-python-headless==5.0.0.93 \
  || fail "av/opencv"
source .venv/bin/activate
{
  echo "nemo_commit=$(git rev-parse HEAD)"
  echo "vllm=$(python -c 'import vllm; print(vllm.__version__)' 2>/dev/null)"
  echo "torch=$(python -c 'import torch; print(torch.__version__, torch.version.cuda)' 2>/dev/null)"
  echo "nvcc=$(nvcc --version 2>/dev/null | tail -1)"
} > "$LOGS/versions.txt"
cat "$LOGS/versions.txt"
log "install done; waiting for the download"
state "downloading"
wait $DOWNLOAD_PID || fail "download $REPO"
log "download done"

# --- serve -------------------------------------------------------------------------
serve() {  # $1 precision; returns when the server exits
  local model_dir="/workspace/model-$1" extra=()
  export VLLM_PLUGINS=nemo_speechlm
  export VLLM_MAX_AUDIO_DECODE_DURATION_S=3600
  export VLLM_MAX_AUDIO_CLIP_FILESIZE_MB=180
  export VLLM_USE_V2_MODEL_RUNNER=0           # word timestamps need the V1 runner
  if [[ "$1" == "fp8" ]]; then
    export VLLM_DISABLED_KERNELS=FlashInferFP8ScaledMMLinearKernel
    extra=(--kv-cache-dtype auto)
  fi
  log "starting vllm serve ($1)"
  state "loading"
  vllm serve "$model_dir" \
    --served-model-name "$SERVED_NAME" \
    --host 0.0.0.0 --port 8000 --api-key "$VLLM_TOKEN" \
    --trust-remote-code --dtype bfloat16 --gpu-memory-utilization "$GPU_MEM_UTIL" \
    --max-model-len 65536 --max-num-batched-tokens 4096 --max-num-seqs "$MAX_NUM_SEQS" \
    --enable-chunked-prefill --no-enable-prefix-caching \
    --use-replayssm --mamba-backend flashinfer --mamba-cache-mode none \
    --mm-processor-cache-gb 0 --no-async-scheduling \
    --limit-mm-per-prompt '{"audio":{"count":1,"length":57600000}}' \
    --speculative-config '{"method":"mtp","num_speculative_tokens":8}' \
    --reasoning-parser nemotron_v3 \
    --trust-request-mm-kwargs \
    --middleware nemo.collections.speechlm2.vllm.salm.ctc_serving.ctc_timestamp_middleware \
    "${extra[@]}" >> "$LOGS/serve.log" 2>&1 &
  SERVE_PID=$!
  # Tell the laptop when it is answering.
  until curl -sf --max-time 5 localhost:8000/health >/dev/null; do
    kill -0 $SERVE_PID 2>/dev/null || return 1
    sleep 10
  done
  state "serving"
  log "serving ($1)"
  wait $SERVE_PID
  return 0
}

if ! serve "$PRECISION"; then
  log "vllm serve ($PRECISION) exited before it was ready; last lines:"
  tail -40 "$LOGS/serve.log"
  if [[ "$PRECISION" == "bf16" && "$FP8_FALLBACK" == "1" ]]; then
    PRECISION=fp8
    state "fallback" "BF16 would not start; trying FP8"
    download "$REPO_FP8" /workspace/model-fp8 || fail "download FP8"
    rm -rf /workspace/model-bf16
    serve fp8 || fail "vllm serve fp8 would not start"
  else
    fail "vllm serve would not start"
  fi
fi
log "vllm serve exited"
state "stopped" "the server exited"
sleep infinity
