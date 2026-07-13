# Experiment Log

Every experiment appends one section using this schema. Failed experiments are retained.

## EXP-YYYYMMDD-NNN — short name

- **Status:** planned | running | passed | failed | rejected
- **Hypothesis:**
- **Parent artifact:** repository/revision/hash
- **Candidate ID:**
- **Configuration:** exact pruning, quantization, context, KV-cache, runtime, and flags
- **Calibration data:** paths and hashes
- **Command:** exact reproducible command
- **Machine:** model/chip/RAM/macOS/runtime revision
- **Start/end/runtime:**
- **Peak load RAM:**
- **Peak inference RAM:**
- **Swap delta:**
- **TTFT:**
- **Tokens/sec:**
- **Stable context:**
- **Quality results:**
- **Thermal result:**
- **Failures:**
- **Conclusion:**
- **Next action:**
- **Artifacts/logs:**

## EXP-20260712-001 — IQ3_XXS full-Metal cold smoke

- **Status:** failed and terminated
- **Hypothesis:** The 11.17GiB Qwen3.6 UD-IQ3_XXS file can run fully offloaded on the 16GB M4 at 2K context.
- **Parent artifact:** `unsloth/Qwen3.6-27B-GGUF@82d411acf4a06cfb8d9b073a5211bf410bfc29bf`; SHA-256 `5d591dd11918e196a7b7c9d2f02e4390e7264960eb354c72d65e81a9331978f5`.
- **Configuration:** llama.cpp `0c4fa7a98`; `-ngl 999 -c 2048 -np 1 -n 32`, temperature 0, seed 42, no vision.
- **Machine:** Mini 2, Apple M4, 16GB unified memory.
- **Runtime:** approximately 3 hours before Commander diagnosed and stopped the error loop.
- **Swap result:** remained near 60MiB; failure was Metal allocation, not sustained system swap.
- **Failures:** repeated `ggml_metal_synchronize: Insufficient Memory`; llama.cpp continued retrying and wrote 375,371,289,655 bytes to `stdout.txt`, filling the disk.
- **Corrective action performed:** terminated the process; removed only the generated runaway output; disk recovered to 350GiB free; immutable models untouched; created guarded runner with timeout, log, disk, and OOM limits.
- **Conclusion:** reject full-Metal IQ3_XXS configuration. Unbounded direct shell redirection is prohibited for all future model experiments.
- **Artifacts/logs:** `~/Models/Qwen-Compression-Lab/results/EXP-20260712-001-iq3xxs-cold-smoke/` (compact failure receipt; runaway output intentionally removed).

## EXP-20260712-002 — IQ3_XXS partial 48-layer Metal smoke

- **Status:** failed safely
- **Hypothesis:** Reducing Metal offload and batch size will leave sufficient graph-buffer headroom.
- **Parent artifact:** same pinned IQ3_XXS candidate.
- **Configuration:** `-ngl 48 -c 1024 -b 64 -ub 32 -np 1 -n 16`, temperature 0, seed 42.
- **Machine/runtime:** Mini 2 M4 16GB; llama.cpp `0c4fa7a98`; guarded runner.
- **Runtime:** 7.344 seconds.
- **Peak process RSS:** 11,851,392KiB (11.30GiB).
- **Swap delta:** 0MiB (60MiB before and after).
- **Failures:** first Metal graph compute returned `Insufficient Memory`; guard detected the pattern and terminated the process (`exit -9`).
- **Disk/log safety:** 350GiB remained free; stdout 0 bytes, stderr 3,136 bytes.
- **Conclusion:** reject 48-layer/1K/b64 configuration. Weight mapping plus Metal graph buffers still exceed safe allocation headroom.
- **Next action:** test 32 GPU layers, 512 context, batch 32, micro-batch 8; independently prepare IQ2_M fallback.
- **Artifacts/logs:** `~/Models/Qwen-Compression-Lab/results/EXP-20260712-002-iq3xxs-partial48/`.
