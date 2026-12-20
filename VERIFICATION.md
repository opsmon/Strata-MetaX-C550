# Clean build verification

The source archive, CMake wheel and MetaX base image were cached and verified against the pins in [build-clean.sh](build-clean.sh). Strata source, compiler bridge, generated Makefiles, objects and executable were built in a fresh working directory. Compilation used an isolated Docker container with no external network or GPU devices. The host ran Ubuntu 24.04 on x86-64 with one MetaX C550 and driver 3.10.33.

| Input | Identifier |
|---|---|
| Strata | `eb6613fa60b2cf8ce565bd240950988ff67baf22` |
| Source archive SHA-256 | `f24f603368fe218bbf78b1c5e893aa6900817e2e1006e5b5e39c106878941c0e` |
| MACA image digest | `sha256:d4a480adb33ceb5bb7b4c67f0652724df51cc5eae8847456a7adc443f976f55b` |
| C550 patch SHA-256 | `ee2363a9b0a63cceb0b3f067cd390d3cfbe09897b6348f50061db1f137bed1a1` |

The synthetic S4_K, S8_K and BF16 conversion outputs matched the full-tensor reference byte for byte (3,342,336 bytes per file). The HTTP smoke test uses the built-in mock engine. The [historical generation tests](benchmarks/README.md) used an earlier incremental build and real weights. The clean build check does not rerun a full model conversion, model load, long-context inference or a performance benchmark. It does not validate all CUDA kernels or guarantee bit-reproducible builds.
