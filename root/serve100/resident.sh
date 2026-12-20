set -eu
source /test/env.sh
export STRATA_TOPK_OLD=1 STRATA_TOPK_STREAM=0
export STRATA_Q4S_EXACT=1 STRATA_EMULATE_CC=70 STRATA_PROMPT_ATTN_OLD=1 STRATA_PF_FUSED=0 STRATA_PF_F16=1 OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
export STRATA_API_KEY="$(cat /run/secrets/qwen-local)"
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
python /test/serve100/metrics.py &
cd /test/src/terminal
exec python -u -m serve.server --engine strata --config /test/serve100/${STRATA_PROFILE:-mtp100}.json --host 0.0.0.0 --port 8001 --parallel 2 --max-queue 6 --strict-model --offline "$@"
