# Qwen3.6-27B IQ2_M Benchmark Summary

Target: 16GB Apple M4 Mac mini (Mini 2). All times and memory claims below come from saved experiment receipts; failures are included.

## Candidate/runtime

| Item | Value |
|---|---|
| Model | Qwen3.6-27B `UD-IQ2_M` |
| Model SHA-256 | `24dfb0786e3b6b32e16082816a8245f4cf2fbaea71345062943c4323763ce5c6` |
| Model bytes | 10,846,136,544 |
| Runtime | llama.cpp build 9978 |
| Runtime commit | `0c4fa7a989f94a9fef9e52a887e3376bb60d0848` |
| Selected context | 8,192 |
| Selected KV cache | Q4_0 K and V |
| GPU | Full Metal offload |
| Reasoning | Disabled for deterministic tool/runtime tests |

## Tuned context tests

| Context | Duration | Peak RSS | Swap delta | Prompt speed | Generation speed | Result |
|---:|---:|---:|---:|---:|---:|---|
| 2K | 15.229s | 8.35GiB | +427MiB | — | — | Exact response; conditional |
| 4K | 9.39s | 9.42GiB | +129.25MiB | 8.9 tok/s | 7.5 tok/s | Pass |
| 8K | 6.858s | 10.29GiB | -0.19MiB | 8.9 tok/s | 7.5 tok/s | Selected |

The 8K run reached 14% system free memory during load and recovered to 76% after exit. Do not run this route concurrently with another large local model.

## Quality and agent tests

| Test | Semantic | Strict format | Notes |
|---|---|---|---|
| Exact instruction | Pass | Pass | Exact marker |
| Deterministic time reasoning | Pass | Pass | Returned `10:15` |
| Python `clamp` implementation | Pass | Fail | Added Markdown fences despite prohibition |
| Tool JSON | Pass | Pass | Exact valid compact JSON |
| Repository-style bug fix | Pass | Pass | Executable normal and empty-input tests passed |
| Five M-states | Pass | Pass | Five unique valid states, one per line |
| Three-agency JSON | Pass | Pass | Valid schema and regions |
| Portland airport transit fact | Fail | N/A | Named MAX Blue; correct airport service is MAX Red |
| Hermes identity | Pass | Pass | Exact `QWEN36_HERMES_IDENTITY_OK` |
| Hermes file tool | Pass | Pass | Exact file independently hashed |
| Hermes terminal tool, initial | Fail | Fail | Wrong cwd/escaping, then unsupported `DONE` claim |
| Hermes terminal tool, enforced | Pass | Pass | Native tool call, exit 0, artifact verified |
| Hermes multi-step repository repair | Pass | Pass | 4 terminal calls; tests unchanged; 2/2 pass independently |

## Hermes latency

| Path | Wall time | Explanation |
|---|---:|---|
| Direct streaming API | 2.57s | 17-token prompt, 3-token answer |
| Hermes file mode, cold | 361.89s | Approximately 3,047-token stable prefix evaluated at ~8.58 tok/s |
| Hermes identity, warm | 13.07s | llama.cpp prefix cache reused |
| Hermes file action, warm | 46.87s | Two model turns plus native file tool |
| Hermes terminal action, warm/enforced | 24.83s | Native terminal tool plus verification turn |
| Hermes multi-step repository repair, cold | 465.18s | 4 native calls; inspect, edit, and 2/2 tests pass |

Prompt caching is practical only inside the same live conversation. A persisted 212MB file-mode slot was saved successfully, but restore hung beyond 180 seconds and was rejected from the production launcher.

## Rejected paths

- IQ3_XXS full Metal: repeated Metal insufficient-memory failures and one 375GB runaway error log before the guarded runner existed.
- IQ3_XXS partial Metal: failed at both 48 and 32 GPU layers.
- IQ3_XXS CPU-only: approximately 0.3 prompt tok/s; impractical.
- Untuned IQ2_M runs showed variable system swapping, including +1.87GB and +3.75GB. Only tuned Q4-KV/locked receipts should support runtime-fit claims.
- Combined file+terminal Hermes catalog: exceeds 8K server context by 32 tokens.

## Release language

This project does not claim to have trained or invented the IQ2_M quantization. The engineering contribution is pinned provenance, consumer-Mac qualification, safety guards, reproducible measurements, Hermes compatibility, external identity/tool policy, launch/health/rollback controls, and honest failure documentation.
