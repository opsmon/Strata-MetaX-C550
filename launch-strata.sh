#!/usr/bin/env bash
set -eu
test -d "${COMPACT:?set COMPACT}" && test -s "${KEYFILE:?set KEYFILE}"
test -f "$COMPACT/main/Compact.gguf" && test -f "$COMPACT/mtp/rt/dense.bin"
state="${STRATA_STATE:?set STRATA_STATE}"; mkdir -p "$state"
exec docker run -d --name "${NAME:-strata-restore}" --cpus 10 --memory 68g --memory-swap 68g --ulimit memlock=-1 --pids-limit 512 --user "$(id -u):$(id -g)" --security-opt no-new-privileges --cap-drop ALL -v "$COMPACT:/test/compact:ro" -v "$state:/home/strata" -v "$KEYFILE:/run/secrets/qwen-local:ro" --device=/dev/mxcd --device=/dev/dri --group-add video -p "127.0.0.1:${PORT:-18081}:8001" --log-opt max-size=10m --log-opt max-file=3 "${IMAGE:-local/strata-c550:0.1.84-q4s-2slot}"
