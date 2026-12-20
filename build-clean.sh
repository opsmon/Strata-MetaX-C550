#!/usr/bin/env bash
# Linux x86_64. All outputs stay in this checkout. No GPU needed for compilation.
set -euo pipefail
cd "$(dirname "$0")"
for path in build6 pkg home src bridge6; do
  if [[ -e "$path" || -L "$path" ]]; then
    echo "Use a fresh checkout. Found existing $path." >&2
    exit 1
  fi
done
sha256sum --quiet -c SHA256SUMS
base=cr.metax-tech.com/public-ai-release/maca/vllm-metax@sha256:d4a480adb33ceb5bb7b4c67f0652724df51cc5eae8847456a7adc443f976f55b
docker image inspect "$base" >/dev/null 2>&1 || docker pull "$base"
rev=eb6613fa60b2cf8ce565bd240950988ff67baf22
if [[ ! -f upstream.tar.gz ]]; then
  curl -fLsS --retry 2 "https://codeload.github.com/Niko1221/Strata/tar.gz/$rev" -o upstream.tar.gz.part
  mv upstream.tar.gz.part upstream.tar.gz
fi
echo 'f24f603368fe218bbf78b1c5e893aa6900817e2e1006e5b5e39c106878941c0e  upstream.tar.gz' | sha256sum -c -
wheel=cmake-3.31.6-py3-none-manylinux_2_17_x86_64.manylinux2014_x86_64.whl
if [[ ! -f "$wheel" ]]; then
  python3 -m pip download --only-binary=:all: --no-deps cmake==3.31.6
fi
echo "1c8b05df0602365da91ee6a3336fe57525b137706c4ab5675498f662ae1dbcec  $wheel" | sha256sum -c -
mkdir src home
tar -xzf upstream.tar.gz -C src --strip-components=1 "Strata-$rev/engine" "Strata-$rev/terminal" "Strata-$rev/LICENSE"
cmp src/LICENSE STRATA-LICENSE
patch --batch --fuzz=0 -p1 -d src < c550-q4s.patch
docker run --rm --network none --cpus 4 --memory 6g --memory-swap 6g \
  --user "$(id -u):$(id -g)" -v "$PWD:/test" -w /test -e HOME=/test/home \
  -e CUBRIDGE_HOME=/test/bridge6 -e CUCC_PATH=/opt/maca/tools/cu-bridge \
  -e MACA_PATH=/opt/maca --entrypoint /bin/bash "$base" -ec '
    source /test/env.sh
    python -m pip install --no-index --no-deps -t /test/pkg /test/cmake-3.31.6-*.whl
    bash build6.sh
    bash parity.sh
    python streaming.py
    python convert_test.py
    ./build6/strata --version
  '
sha256sum build6/strata
