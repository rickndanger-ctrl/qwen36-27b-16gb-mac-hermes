# Memory-Budget Report — 16GB M4 Mac mini

**Status:** theoretical planning budget; measured runtime values will replace assumptions candidate by candidate.

## Physical envelope

- Physical unified memory: 16.0GiB
- Project operating ceiling: 13.5GiB active for the complete model route
- macOS safety headroom: 2.5GiB
- Initial Hermes process allowance: 0.35GiB
- Initial inference-runtime/Metal allowance: 0.85GiB
- Initial 4K–8K cache/recurrent-state allowance: 0.75GiB
- **Maximum planning weight budget: 11.55GiB**

The allowances are hypotheses, not measured facts. They intentionally force candidates to leave room for the runtime. A candidate is rejected if measured steady agent use exceeds 14GiB, creates sustained yellow/red memory pressure, or grows swap across repeated requests.

## Theoretical dense-weight sizes

Assuming approximately 26.9B parameters and no metadata/scales:

| Precision | Weight size |
|---|---:|
| BF16 / FP16 | 50.105GiB |
| FP8 / INT8 | 25.053GiB |
| INT6 | 18.789GiB |
| INT5 | 15.658GiB |
| INT4 | 12.526GiB |
| INT3 | 9.395GiB |
| INT2 | 6.263GiB |

Actual quantized files differ because embeddings, output tensors, scales, metadata, and selected tensors use different representations.

## Verified existing Qwen3.6 artifact sizes

| Artifact | File/repository size | Planning result |
|---|---:|---|
| Historical Hermes Q8_0 | 26.632GiB | No fit |
| Historical Hermes Q4_K_M | 15.411GiB | No fit |
| MLX 4-bit repository | 14.977GiB | No fit |
| Q3_K_M | 12.653GiB | No fit under conservative weight budget |
| Q3_K_S | 11.510GiB | Borderline fit; only 0.04GiB theoretical weight margin |
| **UD-IQ3_XXS** | **11.171GiB** | **First preferred fit candidate** |
| UD-IQ2_M | 10.101GiB | Safer fallback |
| UD-IQ2_XXS | 8.744GiB | Fit-first fallback with higher quality risk |

## Context and cache policy

The model advertises 262K native context, but production qualification starts at 4K and proceeds to 8K only after memory stability. Hermes should use retrieval, skill-on-demand injection, and summarization instead of defaulting to massive context.

Initial runtime matrix:

1. 4K context, one slot, no vision, conservative cache type
2. 8K context only if 4K passes memory and quality
3. Quantized KV/recurrent cache only after the baseline is numerically stable
4. One model instance; no speculative draft model during fit qualification
5. Full Metal offload where supported; inspect logs for CPU fallback

## Measurement protocol

For every candidate capture:

- System idle baseline
- Cold load peak
- Loaded-idle physical footprint
- 4K prefill peak
- 512-token decode peak
- Ten-turn Hermes tool-loop peak
- Swap used before and after
- Memory-pressure state
- Metal/CPU offload logs
- Prompt-processing and decode speed
- Thermal behavior

Both process RSS/physical footprint and system-wide pressure are required. Memory mapping must not be confused with resident memory.

## Current machine safety decision

- Mac mini 1: 193GiB free but approximately 29.2GiB swap already used at inspection. Not safe for baseline loading until pressure is normalized.
- Mac mini 2: 404GiB free, 90% memory free, and 67MiB swap used. Selected as artifact/download and initial benchmark host. Existing agent/model routes are not modified.

## Promotion gate

A model file that loads is not sufficient. A candidate advances only when it:

- stays near 13–14GiB in actual repeated Hermes use;
- avoids sustained memory pressure and accumulating swap;
- produces stable text without degeneration;
- passes coding, reasoning, instruction, and tool-format gates;
- provides a reproducible source revision, hash, runtime revision, and command.
