#!/usr/bin/env bash
# Test the packaged binary and HTTP layer without loading model weights.
set -euo pipefail
docker run -i --rm --network none --cpus 2 --memory 3g --memory-swap 3g \
  --user "$(id -u):$(id -g)" --cap-drop ALL --security-opt no-new-privileges \
  -e HOME=/tmp -e HF_HUB_OFFLINE=1 --entrypoint /bin/bash \
  "${IMAGE:-local/strata-c550:0.1.84-q4s-2slot}" -e <<'END'
source /test/env.sh
sha256sum /test/build6/strata
/test/build6/strata --version
cd /test/src/terminal
python -u -m serve.server --engine mock --host 127.0.0.1 --port 8001 --offline >/tmp/server.log 2>&1 &
pid=$!
trap 'kill "$pid" 2>/dev/null || true' EXIT
python - <<'PY' || { tail -30 /tmp/server.log; exit 1; }
import json, time, urllib.request

def call(path, data=None):
    req = urllib.request.Request('http://127.0.0.1:8001' + path,
        json.dumps(data).encode() if data else None, {'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=5) as r:
        print(path, r.status)
        return json.load(r)

for attempt in range(40):
    try:
        call('/health')
        break
    except OSError:
        if attempt == 39:
            raise
        time.sleep(.5)
model = call('/v1/models')['data'][0]['id']
result = call('/v1/chat/completions', {'model': model, 'messages': [{'role': 'user', 'content': 'hello'}]})
assert result['choices'][0]['message']['content']
print('HTTP mock OK')
PY
END
