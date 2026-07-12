# Qwen 3.6 27B Architecture Report

**Status:** pre-transformation inspection, verified 2026-07-12 from pinned Hugging Face metadata and configuration.

## Model identities

| Role | Repository | Immutable revision | Format |
|---|---|---|---|
| Official structural source | `Qwen/Qwen3.6-27B` | `6a9e13bd6fc8f0983b9b99948120bc37f49c13e9` | BF16 safetensors, 15 shards |
| Exact historical Hermes baseline | `mkadrlik/hermes-Qwen3.6-27B-FT-Q8_0` | `521a4a166a6905678b5590b41160615fb2652fb1` | GGUF Q8_0 and Q4_K_M only |
| Apple BF16 reference | `mlx-community/Qwen3.6-27B-bf16` | `e3d7ee20c3abdb072783ea696b2fe044aa85bf89` | MLX safetensors, 11 shards |
| MLX 4-bit baseline | `mlx-community/Qwen3.6-27B-4bit` | `c000ac2c2057d94be3fa931000c31723aac53282` | MLX 4-bit, 3 shards |

All four identify Apache-2.0 licensing. Redistribution of modified outputs must retain the license and required notices.

## Core structure

- Architecture: `Qwen3_5ForConditionalGeneration`; text submodel `Qwen3_5ForCausalLM`.
- Parameter class: approximately 26.9B; **dense, not mixture-of-experts**.
- Transformer blocks: **64**.
- Hidden size: **5,120**.
- MLP/intermediate size: **17,408**.
- Full-attention heads: **24**.
- KV heads: **4** (grouped-query attention).
- Attention head dimension: **256**.
- Vocabulary: **248,320**.
- Configured maximum position embeddings: **262,144**.
- Native dtype: **bfloat16**.
- Tied embeddings: **false**.
- Vision tower: 27 layers, 1,152 hidden width; historical Hermes GGUF is text-only and omits the vision projector.
- MTP: one auxiliary hidden layer in the official conditional-generation checkpoint.

## Hybrid block pattern

The text stack repeats:

`linear_attention, linear_attention, linear_attention, full_attention`

sixteen times across 64 blocks. Linear-attention parameters include 16 key heads, 48 value heads, 128-dimensional key/value heads, and convolution kernel width 4. Full attention appears every fourth block.

### Consequences for pruning

1. Expert pruning is inapplicable because the model is dense.
2. Naive removal of isolated full-attention layers can disproportionately damage global retrieval and long-context behavior.
3. Naive removal of linear-attention layers can break the learned three-to-one recurrence rhythm.
4. Initial structured branches should remove or compress whole four-block groups, or rank candidates within block-type cohorts and preserve the 3:1 ratio.
5. Head pruning applies only to full-attention blocks and must respect grouped-query dimensions.
6. MLP/channel pruning and width reduction require shape-consistent surgery in gate/up/down projections plus repair tuning.
7. Vocabulary reduction offers limited value unless the deployment language/domain is intentionally narrowed; it also risks tokenizer and embedding/output incompatibility.
8. Vision removal is a credible text-agent optimization because Hermes tool use does not require the language model’s internal vision tower. It must be benchmarked separately from text-layer pruning.

## Source limitation

The historical Hermes fine-tuned repository exposes only quantized GGUF files and no adapter, FP16/BF16 fine-tuned tensors, training recipe, or recoverable delta. Structural surgery therefore cannot start from a mathematically lossless Hermes FT checkpoint. The controlled strategy is:

1. preserve and benchmark the pinned Q8_0 Hermes GGUF as the behavioral teacher/reference;
2. perform structural work from pinned official BF16 weights;
3. recover Hermes behavior through system/skill retrieval first, then an external adapter or repair dataset if benchmarks show degradation;
4. never bake mutable `SOUL.md`, skills, routes, or memory into base weights.

## Runtime compatibility questions to prove experimentally

- `llama.cpp` already lists Qwen3.6 GGUF artifacts, but exact hybrid linear-attention, MTP, KV-cache quantization, and Metal behavior must be verified from the built revision used in this project.
- MLX has official-community conversions and is the preferred Apple-native quantization/surgery lane, but the current machine lacks an installed MLX-LM toolchain.
- Ollama can host the resulting GGUF after conversion, but it cannot create lower-bit quantization from an already quantized Q4 source.
- AWQ/GPTQ are primarily CUDA-oriented serving formats; they may be useful calibration references but are not the preferred final Apple runtime.

## No-transform gate

No pruning, quantization, or download of large weights begins until:

- the pinned source policy is accepted as the exact checkpoint interpretation;
- the memory budget is generated;
- source artifact location and available disk are verified;
- benchmark and hash scripts pass tests;
- the target Mac is returned to a safe low-swap baseline.
