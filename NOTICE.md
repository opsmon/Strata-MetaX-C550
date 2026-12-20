# Attribution and scope

This is an independent community compatibility patch by opsmon. It is not an official build of Strata, MetaX or Qwen. Product names identify the upstream software, hardware and model tested.

- [Niko1221/Strata](https://github.com/Niko1221/Strata/tree/eb6613fa60b2cf8ce565bd240950988ff67baf22), Copyright (c) 2026 Niko1221 and the Strata contributors. MIT terms in [STRATA-LICENSE](STRATA-LICENSE). The upstream header on `moe_sh9_q4.cuh` also credits Copyright (c) 2026 Strata contributors.
- Parts of `native_mmvq.cu`, `native_rope.cu` and `iq_kernels.cu` come from [llama.cpp / ggml](https://github.com/ggml-org/llama.cpp). Copyright (c) 2023-2026 The ggml authors. MIT terms in [GGML-LICENSE](GGML-LICENSE).
- The patch changes kernel selection, graph API calls, device intrinsics and memory access paths for MACA. The scripts build a limited Q4S configuration and adapt upstream conversion and launch steps. This repository contains our changes and the context required to apply them. Keep both license notices with copies.
- The MetaX toolchain and base image, model weights, tokenizer, upstream terminal assets and external dependencies are obtained separately under their respective terms. This source release grants no rights to redistribute them. Check the [upstream notices](https://github.com/Niko1221/Strata/blob/eb6613fa60b2cf8ce565bd240950988ff67baf22/docs/DETAILS.md#credits-and-licenses) before sharing any local build.
