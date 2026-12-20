# Strata on MetaX C550

An independent source port for running **Qwen4-35B-A3B Compact v3** on one 64 GiB MetaX C550. Includes a MACA compatibility patch, build scripts, a local Docker recipe and [benchmark data](benchmarks/). [Interactive report on Hugging Face](https://huggingface.co/spaces/opsmon/Strata-MetaX-C550).

The earlier two-slot server decoded **72.37 tokens/s** with one client. With two simultaneous clients we measured **84.16 tokens/s total** and **43.05 tokens/s per client** during decode. The request used 63 input tokens and 256 output tokens. See the [protocol and limitations](benchmarks/README.md) before comparing these results.

## Scope

- [Strata 0.1.84](https://github.com/Niko1221/Strata/tree/eb6613fa60b2cf8ce565bd240950988ff67baf22), Q4S and q4_lite only. The [22-file patch](c550-q4s.patch) adjusts intrinsics, kernel paths and graph calls for cu-bridge. The compiler targets XCORE1002. SM70 selects compatible code paths. Other cards, architectures, multimodal inputs and generic CUDA parity are outside the test scope.
- [Strata Compact v3 weights](https://huggingface.co/strata-engine/Qwen4-35B-A3B-Strata/tree/7075570aadec5c33168c9295521d032bc2b83c48) with PLE Q4 and MTP. The vLLM-MetaX image supplies MACA libraries and build tools. Strata performs inference. A W8A8 checkpoint for vLLM is incompatible with this recipe.
- **Verification** is split between the [clean build](VERIFICATION.md) and [historical inference runs](benchmarks/). This is experimental software. Use an idle test GPU and a fresh working directory.

## Build and test

Linux x86-64, Bash, Git, GNU coreutils, patch, tar, curl, Python 3 with pip, Docker and access to the MetaX registry are required. For GPU tests the MetaX kernel driver must expose /dev/mxcd and /dev/dri. The build container is limited to 4 CPUs and 6 GiB RAM. Reserve space for the Docker base, build outputs and at least 45 GiB extra for conversion. The serving container allows up to 68 GiB of host RAM.

```bash
git clone https://github.com/opsmon/Strata-MetaX-C550.git
cd Strata-MetaX-C550
set -eo pipefail
bash build-clean.sh
bash gpu-check.sh
bash build-image.sh
bash smoke.sh
```

[build-clean.sh](build-clean.sh) checks the manifest, the pinned upstream archive and the CMake 3.31.6 wheel. The pinned MetaX base is vLLM-MetaX 0.32.0 with MACA AI 3.10.1.10. The script rejects old build directories, applies the patch with zero fuzz and compiles offline in Docker. It also tests the streaming converter on synthetic tensors. To reuse verified downloads, place upstream.tar.gz and the exact wheel named in the script at the repository root before building.

[gpu-check.sh](gpu-check.sh) needs a C550 and runs synthetic kernel checks without model weights. [build-image.sh](build-image.sh) stages only runtime files into a temporary Docker context. [smoke.sh](smoke.sh) runs the binary version check and tests the upstream HTTP server with its built-in mock engine in a network-isolated container. Real generation requires the remaining steps.

## Prepare the model

Review the model terms before downloading. Keep the container paths unchanged because conversion writes absolute paths under /test/compact. Use Bash in the repository root, with Python assertions enabled. The download checks file sizes and content hashes. Conversion logs go to convert.log and pack.log.

```bash
set -eo pipefail
base=$(sed -n 's/^ARG BASE=//p' Dockerfile)
strata_tool() {
  docker run --rm --network none --cpus 4 --memory 6g --memory-swap 6g \
    --user "$(id -u):$(id -g)" -v "$PWD:/test" -w /test -e HOME=/test/home \
    --entrypoint /bin/bash "$base" -ec "source /test/env.sh; $1"
}
python3 -u fetch.py
strata_tool 'python tokens.py && TMPDIR=/test/home bash stream.sh'
mkdir -p compact/main compact/mtp
ln -s ../Compact.gguf compact/main/Compact.gguf
curl -fLsS --retry 2 'https://huggingface.co/strata-engine/Qwen4-35B-A3B-Strata/resolve/7075570aadec5c33168c9295521d032bc2b83c48/Qwen4-35B-A3B-MTP-ptq-e45bb9529f2e.strata' -o compact/Qwen4-35B-A3B-MTP.strata
echo '33251c4b0d37c7f1daae070c85d27636310a097a7353f5595f6e9114a4632248  compact/Qwen4-35B-A3B-MTP.strata' | sha256sum -c -
strata_tool 'python src/terminal/tools/qwen4_mtp_strata_rt.py --strata /test/compact/Qwen4-35B-A3B-MTP.strata --out /test/compact/mtp/rt'
```

## Serve on a free C550

The launch script binds the API to host loopback on port 18081. Model ID is qwen4. Use a new private key and a dedicated state directory. The optional metrics adapter listens on container port 8000 without authentication. Keep the container on a trusted Docker network and leave that port unpublished.

```bash
export COMPACT="$PWD/compact" STRATA_STATE="$HOME/.local/state/strata-c550"
export KEYFILE="$HOME/.config/strata-c550/key"
mkdir -p "$(dirname "$KEYFILE")"
if [ ! -e "$KEYFILE" ]; then (umask 077; openssl rand -hex 32 > "$KEYFILE"); fi
test -s "$KEYFILE"
bash launch-strata.sh
```

Once model loading finishes, check readiness, the model list and a short benchmark. The key is read locally. Keep shell tracing off.

```bash
for endpoint in health v1/models; do
  printf 'Authorization: Bearer %s\n' "$(cat "$KEYFILE")" | curl -fsS -H @- "http://127.0.0.1:${PORT:-18081}/$endpoint"
done
python3 benchmarks/run.py 1 2
```

The [profile](root/serve100/mtp100.json) has two slots, a 100,000-token context limit, FP16 KV and prefill 512. The launcher selects the older top-k path used for long prompts. MTP runs on individual requests and batched MTP stays disabled. To stop this test instance use `docker stop "${NAME:-strata-restore}"`.

## Attribution

See [NOTICE.md](NOTICE.md), [Strata MIT](STRATA-LICENSE) and [ggml MIT](GGML-LICENSE). Keep the original copyright and permission notices with copies. This repository does not include a model, proprietary SDK, container layers, executable or credentials. The upstream software, model files and vendor packages remain subject to their own terms.
