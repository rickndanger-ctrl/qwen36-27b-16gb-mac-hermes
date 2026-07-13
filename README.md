# Qwen Compression Lab

Version-controlled engineering pipeline for compressing the pinned Qwen 3.6 27B checkpoint into a measured local Hermes runtime for a 16GB M4 Mac mini.

## Safety rules

- Original checkpoints are immutable and live outside this Git repository.
- Every source is pinned by repository revision and verified by hash.
- No candidate is called usable until peak RAM, swap, speed, stability, and quality are measured.
- Failed experiments remain in `docs/EXPERIMENT_LOG.md`.
- Hermes configuration remains separate from model weights.
- Large artifacts, caches, datasets, and generated checkpoints are excluded from Git.

## Initial commands

```bash
python3 scripts/memory_budget.py --output results/memory-budget.json
python3 -m unittest discover -s tests -v
```

## Layout

- `manifests/` — pinned source identities and hashes
- `docs/reports/` — architecture, research, memory, benchmark, and final reports
- `docs/plans/` — executable implementation plan
- `scripts/` — reproducible model and benchmark tools
- `tests/` — deterministic pipeline tests
- `configs/` — candidate/runtime configuration
- `results/` — small structured outputs only
- `logs/` — command receipts; no secrets

Large artifacts target `~/Models/Qwen-Compression-Lab` and are never committed.

## Current qualified candidate

- Qwen3.6-27B `UD-IQ2_M`, pinned SHA-256 `24dfb0786e3b6b32e16082816a8245f4cf2fbaea71345062943c4323763ce5c6`
- llama.cpp build 9978 at commit `0c4fa7a989f94a9fef9e52a887e3376bb60d0848`
- Full Metal, 8K context, Q4_0 K/V cache, Flash Attention, locked model memory
- Measured tuned peak RSS: 10.29GiB; approximately 8.9 prompt tok/s and 7.5 generation tok/s
- Isolated Hermes profile: `qwen36`, with external SOUL and one compact `qwen36-runtime` skill

## Mini 2 launch commands

```bash
qwen36-server status
qwen36-file                    # file-tool lane
qwen36-terminal                # terminal/process lane
```

The server remains resident for prompt caching inside a live conversation. The first turn after server start evaluates the full Hermes prefix; keep the interactive or gateway conversation open so subsequent turns reuse it.

## Important limitations

- Upstream Hermes v0.17 requires 64K context. This project uses a fail-closed, profile-local 8K compatibility launcher and does not modify shared Hermes core.
- File and terminal tools are separate modes. Their combined fixed catalog exceeds the 8K server window by 32 tokens.
- Cold evaluation of Hermes's roughly 3K-token prefix takes approximately six minutes. A second turn in the same warm live conversation measured 13 seconds; saved-slot restoration was tested and rejected because restoring a 212MB KV state hung beyond 180 seconds.
- The model produced an incorrect Portland-airport transit fact without retrieval. Treat external facts as untrusted until grounded in official data.
- Telegram source is credential-free. The qualified runtime path uses a dedicated profile-local token, the fail-closed `qwen36_hermes.py` gateway entry point, and file-only Telegram tools. A verified cold direct reply took 393.7 seconds; never place credentials in this repository.
