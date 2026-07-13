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

## EXP-20260712-003 through 004 — IQ3_XXS fallback attempts

- **Status:** rejected.
- **EXP-003:** 32 Metal layers, 512 context; stopped safely on Metal memory error after 9.375s; peak RSS 11,512,384KiB; no swap growth.
- **EXP-004:** CPU-only integrity probe loaded and generated `Here`, but prompt processing was approximately 0.3 tok/s; stopped at the 5MiB log guard after 76.49s; peak RSS 10,322,352KiB.
- **Conclusion:** IQ3_XXS is either Metal-infeasible or CPU-impractical on the target 16GB M4.

## EXP-20260712-005 through 010 — IQ2_M fast tier

- **Status:** promoted with limitations.
- **Artifact:** Qwen3.6-27B `UD-IQ2_M`; SHA-256 `24dfb0786e3b6b32e16082816a8245f4cf2fbaea71345062943c4323763ce5c6`.
- **Runtime:** pinned llama.cpp build 9978 (`0c4fa7a98`), full Metal.
- **EXP-005:** first full-Metal pass; 6.32s; peak RSS 11,276,032KiB; no measured swap growth; approximately 9.0 prompt tok/s and 7.5 generation tok/s.
- **EXP-006:** no-reasoning exact instruction pass: `QWEN36_IQ2_INSTRUCTION_OK`; 5.821s.
- **EXP-007:** deterministic reasoning pass (`10:15`); 8.145s.
- **EXP-008:** executable `clamp` code passed semantic tests but added forbidden Markdown fences; semantic pass, strict-format fail; 12.759s.
- **EXP-009:** strict tool JSON pass; 8.226s.
- **EXP-010:** executable repository-style bug fix passed normal and empty-input tests and strict no-Markdown grading; 32.306s. System swap increased 1,874.62MiB during this run, so it is not evidence of a no-swap runtime.
- **Conclusion:** semantic quality is promising at IQ2_M, but strict formatting and memory behavior vary by runtime configuration.

## EXP-20260713-011 through 014 — extended quality and schema

- **Status:** mixed; tool schema promoted, transit factual answer rejected.
- **EXP-011:** Station persona followed, but falsely stated that MAX Blue Line serves Portland International Airport; the airport service is MAX Red Line. The run increased system swap by 3,746.06MiB. Factual and memory-safety fail.
- **EXP-012:** exactly five unique M-states, one per line; pass.
- **EXP-013:** valid three-object transit-agency JSON array; pass.
- **EXP-014:** exact compact Hermes-style terminal schema pass: `{"tool":"terminal","input":{"command":"ls -la ~/Documents"}}`; 8.713s.
- **Conclusion:** do not use the base model as an ungrounded transit authority. Factual transit work requires retrieved official data and post-action verification.

## EXP-20260713-015 through 017 — tuned context qualification

- **Status:** 8K runtime promoted.
- **Configuration:** full Metal, Q4_0 K/V cache, Flash Attention on, `--mlock`, one slot, batch 8–16, micro-batch 4, reasoning disabled.
- **EXP-015 / 2K:** exact pass; 15.229s; peak RSS 8,754,192KiB; new swap 427MiB.
- **EXP-016 / 4K:** exact pass; 9.39s; peak RSS 9,875,840KiB; new swap 129.25MiB; 8.9 prompt tok/s / 7.5 generation tok/s.
- **EXP-017 / 8K:** exact pass; 6.858s; peak RSS 10,792,704KiB (10.29GiB); no positive swap delta; memory-pressure floor 14%, recovery 76%; 8.9 prompt tok/s / 7.5 generation tok/s.
- **Conclusion:** 8K Q4 KV is the selected target configuration. It is tight and must not run alongside other large local models.

## HERMES-20260713 — isolated profile and native tool proof

- **Status:** file and terminal split modes passed; combined mode rejected.
- **Profile:** `~/.hermes/profiles/qwen36`; no bundled skills; Telegram disabled; local loopback provider only.
- **Compatibility:** Hermes v0.17 hard-rejects contexts below 64K. A profile-local fail-closed launcher lowers the in-process floor to the measured 8K only for `--profile qwen36`; shared Hermes source and other profiles are untouched. Launcher tests: 4/4; full lab tests: 14/14.
- **Tool-catalog limit:** file+terminal together exceed the 8K server window by 32 tokens. File and terminal are therefore separate explicit launch modes.
- **Identity:** native Hermes identity pass with exact `QWEN36_HERMES_IDENTITY_OK`.
- **File tool:** native `write_file` call created exact 27-byte proof; SHA-256 `0cfd0f9ce9c3b8a111e953820f63e2ec611a2732b105b366de70fba0d92edaeb`; 46.87s warm end-to-end.
- **Terminal tool failures retained:** first command wrote to the wrong directory and mishandled a newline; second attempt claimed `DONE` without calling a tool.
- **Terminal correction:** enabling `agent.tool_use_enforcement: true` produced a native terminal call, exit 0, and an independently verified zero-byte artifact; 24.83s warm end-to-end.
- **Latency:** first cold file-mode prefix evaluation took 361.89s for approximately 3,047 fixed prompt tokens; a second turn against the same live prefix took 13.07s.
- **Rejected persistence experiment:** file and terminal slots saved successfully (3,015/3,169 tokens; 212,539,608/215,381,832 bytes), but restoring the file slot hung beyond 180 seconds. A new-session request after restore still approached full prefix re-evaluation. Slot persistence and cache-reuse flags were removed from the production launcher; generated slot binaries were not promoted.
- **Known limitations:** 8K compatibility is outside upstream Hermes's supported 64K minimum; combined tool catalogs do not fit; cold first-turn evaluation is slow; local transit facts can be wrong without retrieval; Telegram remains blocked on a dedicated token.

## RECOVERY-20260713 — isolated rollback and reinstall

- **Status:** passed after one installer correction.
- **Rollback proof:** Qwen36 server stopped; port 8012 closed; only the `qwen36` profile was renamed/disabled; model and result directories remained present.
- **Initial reinstall failure retained:** Hermes `profile create --no-skills` did not create `config.yaml`; the installer incorrectly assumed it existed and raised `FileNotFoundError`.
- **Fix:** initialize an empty mapping when a new profile has no config file.
- **Reinstall proof:** installer backup emitted; fresh service PID `30571`; loopback health passed; plain `qwen36` alias points to the compatibility launcher; model `qwen36-27b-iq2m`; context 8192; safe default toolset `[file]`; tool enforcement true; Telegram false; SOUL SHA-256 `84ced835ca27a1457666cb65f908fc1ab5e1059734b970b828a591c3f2c71892`.
- **Conclusion:** rollback and recovery are operational and preserve model/results. The initial failure remains documented as regression evidence.

## HERMES-LONG-20260713 — repository repair through native tools

- **Status:** passed.
- **Task:** inspect a two-file Python fixture, fix `mean([])` without editing tests, and run the suite until both tests pass.
- **Runtime:** terminal mode, cold server prefix; 465.18s wall time.
- **Trajectory:** 4 native terminal calls across 4 API calls; 3,515 input tokens and 293 output tokens.
- **Actions:** read `stats.py`; read `test_stats.py`; patched only `stats.py`; ran `python3 -m unittest -v`.
- **Independent proof:** `test_empty` and `test_nonempty` both pass; `test_stats.py` SHA-256 remained `e24beaed97fbbaf88334dc506c39951cb10772cd3432c1e280b769174813e5f0`; corrected `stats.py` SHA-256 `5d2856e47d35b17240f77fc28e792bc9356a9b4a74c02983eb1ad350093ebf95`.
- **Conclusion:** the isolated Qwen36 profile can complete a bounded multi-step inspect/edit/test loop through native Hermes tools. Cold latency remains high.

## FINAL-IDENTITY-20260713 — post-reinstall profile smoke

- **Status:** passed.
- **Session:** `20260713_094858_14978e`.
- **Output:** identified itself as Qwen36, a local Qwen3.6-27B IQ2_M Hermes development worker; described its workspace-development role and conservative safety posture; correctly reported Telegram disabled.
- **Cold wall time:** 364.34s.
- **Conclusion:** the final installed profile, SOUL, compact runtime skill, local model route, and safety state load successfully after rollback/reinstall.

## TELEGRAM-20260713 — compatibility gateway and direct reply

- **Status:** direct Telegram model reply passed; native Telegram file-action proof remains a separate gate.
- **Initial failure retained:** `hermes gateway install` launched standard `hermes_cli.main`, so each inbound message hit Hermes's 64K minimum before Qwen. Switching to the compatibility launcher removed that error but exposed a second failure: Hermes's full default Telegram tool catalog exhausted the measured 8K context during compression.
- **Fix:** dedicated `ai.hermes.gateway-qwen36` LaunchAgent now starts `qwen36_hermes.py --profile qwen36 gateway run --replace`; Telegram is restricted to the qualified file-only catalog. No shared Hermes source or unrelated profile was changed.
- **Live proof:** post-fix inbound received; zero context-floor errors, compression exhaustion, agent errors, or tracebacks; model response completed in 393.7s and gateway confirmed streamed delivery. The current cold prompt used approximately 3,384 tokens and 402.73s of prompt evaluation.
- **Durability:** installer preserves existing qwen36 Telegram enablement, fails closed if enabled without a profile token, renders the compatibility gateway template, and reapplies file-only Telegram tools. Public source remains credential-free.
