# Qwen 3.6 27B Compression Implementation Plan

> **For Hermes:** Execute through bounded research, compression, benchmark, repair, and independent Commander review lanes. No worker self-approves a result.

**Goal:** Produce the strongest measured, locally usable Qwen 3.6 27B-derived Hermes instance that stays near a 13–14GB active-memory ceiling on a 16GB M4 Mac mini.

**Plain English:** We will preserve the original model, compare progressively smaller versions, and keep only candidates that both fit and remain useful. The final result will have a one-command launcher, but Hermes identity and mutable skills will remain outside the weights so they can be upgraded safely.

**Architecture:** Pinned BF16 source and pinned historical Hermes GGUF are immutable inputs. Quantization-only candidates establish the quality ceiling; hybrid-pattern-aware structural pruning follows only if low-bit variants cannot meet both memory and quality targets. Repair is failure-driven, and every candidate is compared under the same harness.

**Tech Stack:** Hugging Face, safetensors, Transformers, MLX/MLX-LM, llama.cpp/GGUF, Ollama, Python, psutil/memory-pressure sampling, pytest, Git.

---

## Phase 0 — Safety and identity

1. Record pinned repository revisions and expected file sizes.
2. Create external artifact root and immutable `source/` layout.
3. Add hash manifest and read-only protection after download.
4. Measure live RAM, swap, disk, and competing model processes.
5. Stop before load tests if swap or memory pressure exceeds the documented safety threshold.

## Phase 1 — Research and architecture

1. Verify GLM compression attribution and source code.
2. Map ShortGPT, Wanda, SparseGPT, AWQ/GPTQ, MLX, GGUF K-quants, imatrix, and repair methods to Qwen3.6’s hybrid dense architecture.
3. Identify unsupported assumptions, especially MoE-only methods and CUDA-only pipelines.
4. Freeze the architecture and memory-budget reports before weight mutation.

## Phase 2 — Reproducible harness

1. Test model-size and memory-budget calculators.
2. Build a candidate registry with immutable IDs and parent lineage.
3. Build process-level peak RSS, system memory-pressure, swap, TTFT, and tokens/sec collection.
4. Create deterministic prompt suites for coding, reasoning, instructions, tool calls, long retrieval, agent recovery, and repetition.
5. Add hard pass/fail gates for crashes, invalid tool syntax, sustained swap growth, and memory ceiling.

## Phase 3 — Baselines

1. Reacquire the pinned historical Hermes Q8_0 and Q4_K_M artifacts without modifying them.
2. Benchmark quality on a machine/runtime that can load each candidate safely.
3. Test readily available quantization-only variants first: Q4_K_M, Q3_K_M, Q3_K_S, IQ3, and MLX 4-bit/mixed precision.
4. Establish exact additional weight/runtime reduction required.

## Phase 4 — Importance analysis

1. Build a multi-domain calibration set.
2. Score full-attention and linear-attention blocks separately.
3. Score four-block groups to preserve the 3:1 hybrid rhythm.
4. Measure attention-head and MLP-channel importance only with shape-safe code.
5. Save importance maps with dataset hashes and source revision.

## Phase 5 — Controlled pruning branches

1. Branch A: quantization only.
2. Branch B: remove one low-influence four-block group, then Q4.
3. Branch C: remove two groups, then mixed Q3/Q4.
4. Branch D: MLP-width pruning with repair.
5. Branch E: selective head pruning in full-attention blocks.
6. Branch F: aggressive group pruning plus failure-focused repair.
7. Branch G: independently distilled student only if structural candidates fail.

Each branch runs the fast benchmark tier before promotion. No branch overwrites another.

## Phase 6 — Repair

1. Build failure-focused examples from benchmark deltas.
2. Prefer LoRA/QLoRA repair and tool-format tuning over permanent mutable Hermes instructions.
3. Compare supervised repair, logit matching, and hidden-state matching based on available hardware.
4. Merge only into a new candidate; preserve adapter separately.

## Phase 7 — Hermes and production

1. Create a new isolated Hermes profile only after Rick’s protected model-route approval.
2. Keep `SOUL.md`, skills, memory, and safety rules external and versioned independently.
3. Set conservative context, KV-cache quantization, batch, Metal, and process-isolation defaults.
4. Provide one-command start, stop, health, and rollback scripts.
5. Run full real-development and long-agent benchmarks.

## Acceptance gates

- Actual peak active memory near 13–14GB with macOS headroom.
- No sustained memory-pressure failure or uncontrolled swap growth.
- Stable text generation and no severe repetition.
- Measured coding, reasoning, instruction, and tool-call retention.
- Hermes identity and safety smoke tests.
- Rebuild from pinned sources using recorded commands.
- Independent Commander verification of every “done” claim.

## Public release and dedicated Hermes identity

Rick approved publication after the engineering gates pass. Final delivery must include:

1. A public repository containing reproducible scripts, pinned revisions, configuration, benchmark prompts/graders, failed-experiment records, license notices, and redacted proof.
2. No model weights committed to Git. Publish large artifacts separately only where licensing, hosting limits, provenance, and checksums are satisfied.
3. A clean isolated Hermes profile for the winning model. Do not replace Commander, Mechanic, Ornith, Wiki Honu, or any existing route.
4. External Hermes `SOUL.md`, safety rules, skills, memory, and tool policy so mutable operating behavior is not frozen into model weights.
5. A dedicated Telegram bot identity. Rick will provide its token later through a secure handoff; never place the token in Git, Obsidian, benchmark logs, documentation, or chat.
6. Before enabling that profile: exact configuration backup, rollback command, one-token/one-identity verification, Telegram `getMe` proof, gateway PID/startup proof, direct-reply smoke, tool-call smoke, and current-vs-stale inventory.
7. A public benchmark table that distinguishes semantic pass, strict-format pass, runtime fit, swap, speed, context, and known limitations. Do not market the candidate as complete before long-task and Hermes integration gates pass.
8. A YouTube-friendly demonstration script that uses only reproducible public inputs and contains no credentials, private files, personal identifiers, or misleading performance claims.
