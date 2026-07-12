# Research Report — Qwen 3.6 Compression and GLM Reference

**Date verified:** 2026-07-12  
**Status:** primary-source review complete; runtime experiments pending.

## Executive findings

1. `Qwen/Qwen3.6-27B` is an official, public, ungated Qwen checkpoint—not a community rename. Its backend architecture identifier remains `qwen3_5`, but the checkpoint and weights are Qwen3.6.
2. The exact historical Hermes baseline is `mkadrlik/hermes-Qwen3.6-27B-FT-Q8_0`; it contains only Q8_0 and Q4_K_M GGUF files.
3. Qwen3.6-27B is dense. MoE expert removal does not apply.
4. The alleged Deviad GLM project is real: `Deviad/GLM-5.2-shortgpt-pruned-IQ2S-experts-IQ4NL-rest`, revision `93375209ccdc189fa3b83156dd168619214c0b5e`.
5. Deviad removed whole Transformer blocks using ShortGPT-style block influence and then applied mixed IQ2_S/IQ4_NL quantization. The repository does **not** publish a reproducible pruning implementation, removed-layer list, calibration corpus, or benchmark suite.
6. For the correct Qwen3.6 checkpoint, the first plausible existing quantization-only candidate is `UD-IQ3_XXS` at 11.17GiB, followed by Q3_K_S at 11.51GiB and UD-IQ2_M at 10.10GiB. Actual runtime fit remains unproven.

## Primary sources

### Qwen

- Official checkpoint: https://huggingface.co/Qwen/Qwen3.6-27B
- Revision: `6a9e13bd6fc8f0983b9b99948120bc37f49c13e9`
- Official model card: https://huggingface.co/Qwen/Qwen3.6-27B/raw/main/README.md
- Configuration: https://huggingface.co/Qwen/Qwen3.6-27B/raw/main/config.json
- Weight index: https://huggingface.co/Qwen/Qwen3.6-27B/raw/main/model.safetensors.index.json
- License: Apache-2.0, copyright Alibaba Cloud 2026
- Historical Hermes GGUF: https://huggingface.co/mkadrlik/hermes-Qwen3.6-27B-FT-Q8_0
- Existing Qwen3.6 GGUF reference: https://huggingface.co/unsloth/Qwen3.6-27B-GGUF
- MLX BF16 reference: https://huggingface.co/mlx-community/Qwen3.6-27B-bf16
- MLX 4-bit reference: https://huggingface.co/mlx-community/Qwen3.6-27B-4bit

### GLM reference

- Deviad pruned model: https://huggingface.co/Deviad/GLM-5.2-shortgpt-pruned-IQ2S-experts-IQ4NL-rest
- Pinned revision: `93375209ccdc189fa3b83156dd168619214c0b5e`
- Unpruned mixed-precision control: https://huggingface.co/Deviad/GLM-5.2-mixed-IQ2S-experts-IQ4NL-rest
- Official GLM source: https://huggingface.co/zai-org/GLM-5.2
- ShortGPT paper: https://arxiv.org/abs/2403.03853
- llama.cpp: https://github.com/ggml-org/llama.cpp
- MLX-LM: https://github.com/ml-explore/mlx-lm

## Verified Deviad method

The model card reports:

1. Begin from Unsloth’s GLM-5.2 IQ4_NL GGUF.
2. Rank decoder blocks by cosine similarity between block inputs and outputs—the ShortGPT block-influence idea.
3. Remove 12 blocks, reducing reported GGUF block count from 79 to 67.
4. Requantize with `llama-quantize`, an Unsloth importance matrix, `allow-requantize`, and `keep-split`.
5. Quantize most MoE expert gate/up/down tensors to IQ2_S.
6. Keep attention, norms, embeddings, shared components, indexer, and the last MoE block’s expert tensors at IQ4_NL.
7. Result: 204,930,002,601 bytes across nine GGUF shards plus metadata—about 191GiB and reportedly 18% smaller than the unpruned control.

### What is not published

- Exact removed block indices
- Calibration prompts, datasets, and sample count
- Block-scoring source code
- Pruning script or llama.cpp fork
- Complete quantizer command/tensor override syntax
- Perplexity, coding, reasoning, tool-use, or memory benchmarks
- Repair/distillation method

The model card therefore demonstrates a credible artifact and general method, but not an independently reproducible engineering pipeline.

## Transferability to Qwen3.6

### Transferable

- Block-influence scoring
- Incremental whole-block ablation
- Importance-matrix quantization
- Per-tensor mixed precision
- Keeping embeddings, output, norms, and attention-sensitive tensors at higher precision
- Comparing against an unpruned candidate at identical quantization
- Preserving failures and exact lineage

### Not directly transferable

- Expert pruning or expert-only IQ2 mapping: Qwen3.6-27B is dense.
- Removing 12 blocks as a fixed target: Qwen has 64 hybrid blocks, not GLM’s MoE stack.
- Requantizing an existing low-bit GGUF as the preferred pipeline: quality is better preserved by quantizing once from pinned BF16.
- Sparse retained layer indices without testing runtime metadata and recurrent-state indexing.

## Technique compatibility matrix

| Technique | Compatibility | Initial disposition |
|---|---|---|
| GGUF K-quants / IQ quants | High | Primary deployment baseline |
| Imatrix-assisted quantization | High | Required for serious IQ3/IQ2 candidates |
| MLX 4-bit | High runtime compatibility, poor fit | Benchmark only; 14.98GiB weights are over budget |
| MLX learned 2–3 bit quantization | Plausible | Research challenger; conversion requires larger-memory host or disk-streaming work |
| ShortGPT block influence | Conceptually compatible | Score block-type cohorts and four-block groups |
| Whole-layer dropping | Risky but testable | Incremental research branch with hybrid cadence preserved |
| Attention-head pruning | Structurally difficult | Later branch; full-attention blocks only, grouped-query-safe surgery |
| MLP/channel pruning | Structurally difficult | Requires consistent tensor surgery and repair tuning |
| Wanda/SparseGPT | Possible for linear weights | Calibration and architecture adapters required; not first deployment route |
| AWQ/GPTQ | Useful quantization references | CUDA-centric; not preferred final Apple format |
| Vocabulary reduction | Low expected benefit/risk ratio | Defer unless domain is intentionally narrowed |
| MoE expert pruning | Incompatible | Reject: model is dense |
| LoRA/QLoRA repair | Compatible | Failure-focused repair after pruning |
| Distillation/logit matching | Compatible but resource-heavy | Use only if quant/pruning branches lose key capabilities |
| Speculative decoding/MTP | Runtime optimization, not compression | Test only after stable single-model route |

## Candidate order for the correct Qwen3.6 weights

| Candidate | Verified file size | Role |
|---|---:|---|
| UD-IQ3_XXS | 11,994,777,824 bytes / 11.17GiB | First fit-quality candidate |
| Q3_K_S | 12,358,727,904 bytes / 11.51GiB | Alternate 3-bit baseline with minimal theoretical headroom |
| UD-IQ2_M | 10,846,136,544 bytes / 10.10GiB | Safer fit fallback |
| UD-IQ2_XXS | 9,388,779,744 bytes / 8.74GiB | Emergency fit baseline |
| Q3_K_M | 13,586,217,184 bytes / 12.65GiB | Expected to exceed active ceiling after runtime overhead |
| Q4_K_M | 16,817,244,384 bytes / 15.66GiB | Cannot meet target without structural reduction |
| MLX 4-bit repo | 16,081,490,064 bytes / 14.98GiB | Cannot meet target as-is |

File size is not resident memory. Every candidate still requires cold/warm runtime measurement with context, recurrent state, Metal buffers, Hermes, and swap deltas.

## Recommended controlled program

1. Benchmark the pinned historical Hermes Q8_0 and Q4_K_M as quality references where safely loadable.
2. Benchmark Qwen3.6 UD-IQ3_XXS, Q3_K_S, and UD-IQ2_M under the same text-only llama.cpp/Metal configuration.
3. If IQ3_XXS fits and retains tool/coding quality, it becomes the quantization-only control to beat.
4. If quality is inadequate, produce a fresh Qwen3.6 imatrix from Hermes calibration traffic and quantize once from BF16.
5. Only then run block-influence scoring.
6. Preserve the 3-linear/1-full hybrid cadence by scoring four-block groups and block-type cohorts.
7. Prune in small increments and repair only observed failures.
8. Keep mutable Hermes identity, skills, memory, and safety policy external to weights.

## Licensing

- Qwen3.6: Apache-2.0. Modified redistributions must carry the license, retain notices, and mark modifications.
- GLM-5.2: MIT. Deviad metadata declares MIT but the repository lacks a standalone license file; any derivative use should retain the upstream Zhipu AI MIT notice.
- No GLM weights or paid GLM API calls are required for this Qwen project.
