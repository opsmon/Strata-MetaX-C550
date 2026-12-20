#!/usr/bin/env bash
# Synthetic tests. Run after build-clean.sh on a C550 with the MetaX driver.
set -euo pipefail
cd "$(dirname "$0")"
base=cr.metax-tech.com/public-ai-release/maca/vllm-metax@sha256:d4a480adb33ceb5bb7b4c67f0652724df51cc5eae8847456a7adc443f976f55b
docker run --rm --network none --cpus 3 --memory 3g --memory-swap 3g \
  --user "$(id -u):$(id -g)" --group-add video --device=/dev/mxcd --device=/dev/dri \
  -v "$PWD:/test:ro" -w /test -e HOME=/tmp -e MACA_VISIBLE_DEVICES=0 \
  --entrypoint /bin/bash "$base" -ec '
    source /test/env.sh
    export STRATA_Q4S_EXACT=1 STRATA_EMULATE_CC=70 STRATA_PROMPT_ATTN_OLD=1
    export STRATA_PF_FUSED=0 STRATA_PF_F16=1 OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
    ./build6/strata --version
    ./build6/ple_iq4nl_dequant_test
    ./build6/native_moe_gated_test
    ./build6/q4s_parity_mc
  '
