# Qwen4 on one C550

These are historical measurements from the working incremental Strata build. The clean build check is a separate experiment. Timings describe the HTTP client on the same machine as the server. They include streaming overhead.

| Slots | Clients | Total tok/s | Decode tok/s per client | Batch time, s | Last first text, s |
|---:|---:|---:|---:|---:|---:|
| 1 | 1 | 69.84 | 71.36 | 3.665 | 0.091 |
| 1 | 2 | 72.21 | 73.61 | 7.091 | 3.551 |
| 2 | 1 | 71.14 | 72.37 | 3.598 | 0.074 |
| 2 | 2 | 84.16 | 43.05 | 6.084 | 0.210 |
| 4 | 4 | 119.71 | 31.14 | 8.554 | 0.474 |

With two clients, moving from one to two slots increased total throughput by 16.6%. The last client started receiving text about 3.34 seconds sooner. Each active stream decoded more slowly. The four-client experiment lacks a matched one-slot control.

## Protocol

- One 64 GiB MetaX C550. Strata 0.1.84 with Q4S, Qwen4-35B-A3B Compact v3, PLE Q4, MTP for single requests. Earlier executable SHA-256 `a05d62b28c7532e2d27509fd3e2c7c5412804659b5f304fcaf446e3712dd603e`. The default [two-slot profile](../root/serve100/mtp100.json) uses FP16 KV, 512-token prefill and a 100,000-token limit. Batched MTP is off. We excluded an experimental batched MTP setup after a startup timeout.
- Each client sends the [same Russian prompt](run.py) over loopback. The server reports 63 input tokens and 256 output tokens. Sampling uses temperature 0, seed 42 and thinking off. A barrier releases clients together. One warmup and three timed batches per configuration, one second between batches. All 40 replies shared a 12-character SHA-256 prefix. This checks consistency on one prompt only.
- Total throughput divides all output tokens by time from the earliest client start to the last response end. Decode divides 255 by seconds from the first nonempty text delta to stream closure for each client, then takes the median across clients. The last column takes the maximum wait for a first text delta across the clients in each batch. Each column shows its own median across the three timed batches.
- Repetition can benefit from prefix reuse. These short-prompt timings do not estimate cold-start latency, long-context throughput or agent task completion time. A separate two-slot run processed one uncached input of 99,606 tokens and 128 output tokens in 157.052 seconds. Two concurrent near-limit contexts were never tested.

## Reproduce

Use Python 3.10 or newer. From the repository root, recompute the table from [20 rows of timings](results.csv). Repetition zero is the warmup.

```bash
python3 benchmarks/summary.py
```

After following the [launch recipe](../README.md), keep KEYFILE exported. The client prints rows in the same metric order with output hash prefixes. It never logs response bodies. The default server has two slots.

```bash
python3 benchmarks/run.py 1 2
```

For the queue and four-slot comparisons use separate disposable servers, one at a time. In a fresh working copy change only the `--parallel 2` argument in `root/serve100/resident.sh` to 1 or 4, refresh that file’s checksum in SHA256SUMS after reviewing the change, then rebuild the local image with a separate IMAGE tag. Set a distinct NAME, PORT and STRATA_STATE for each run. Run the client with `1 2` for one slot and `4` for four slots. Record the slot count alongside each result.

## What occupied VRAM?

During the earlier long-context runs, mx-smi reported 18,411 MiB board-wide with one Strata slot and 62,064 MiB with the W8A8 vLLM profile. These are snapshots of all GPU allocations, including reservations and background usage. They are not minimum requirements. Separate snapshots of just the Strata process after the chat and tool checks showed 17,544 MiB with one slot, 24,214 MiB with two and 28,558 MiB with four.

- The Q4S expert cache held all 10,240 experts in 11.34 GiB. The launch profile reads the 10.73 GiB PLE-Q4 file on demand and maps input embeddings in host memory. Some storage and memory costs therefore fall on the host. The expert cache is only one component of the model.
- A later inspection of the running vLLM-MetaX profile showed a 0.90 GPU memory target, eight sequences and a 100,000-token limit per request. The server reported 41.09 GiB during model loading and 13.99 GiB for KV cache with 542,342 tokens of capacity across requests. Its Engram CPU offload was also enabled. The board showed 60,772 MiB in this later snapshot.
- Comparing a single slot with a server reserving cache for multiple clients changes the workload. Q4S and W8A8 also use different weight formats. These observations cannot isolate the effect of the engine or establish equal output quality.
