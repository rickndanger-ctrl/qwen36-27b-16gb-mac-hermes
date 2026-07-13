# Reproducible Demo Script

Purpose: demonstrate the qualified Qwen3.6-27B local Hermes runtime honestly on a 16GB Apple M4 Mac without credentials or private data.

## Recording safety

- Use a clean local workspace containing only public fixture files.
- Hide notifications and unrelated windows.
- Never display `.env`, bot tokens, home contact data, private repositories, or session databases.
- State that IQ2_M is an existing pinned Unsloth-distributed quantization; this project contributes qualification, safety, integration, and reproducibility—not new trained weights.

## Shot list

1. **Hardware and process proof**
   - Show macOS hardware summary: Apple M4 and 16GB memory.
   - Run `qwen36-server status`.
   - Show that port 8012 binds only to `127.0.0.1`.
   - Show no competing large local model process.

2. **Artifact proof**
   - Run `python3 scripts/download_iq2m.py --verify-only`.
   - Display the exact SHA-256 and byte count.
   - Show the pinned llama.cpp commit/build receipt.

3. **Memory and speed proof**
   - Display the saved EXP-017 receipt.
   - State: 8K context, Q4 K/V, full Metal, 10.29GiB peak RSS, 8.9 prompt tok/s, 7.5 generation tok/s, no positive swap delta in that tuned run.
   - Explicitly state that untuned earlier runs did create 1.87GB and 3.75GB swap and were rejected.

4. **Reasoning and code proof**
   - Replay the deterministic reasoning prompt.
   - Run the public executable bug-fix grader.
   - Show tests rather than reading a model-generated claim.

5. **Hermes identity**
   - Launch `qwen36-file`.
   - Ask for identity and require `QWEN36_HERMES_IDENTITY_OK`.
   - Explain the profile-local 8K compatibility launcher and upstream Hermes 64K limitation.

6. **Native file tool**
   - Ask Qwen36 to create a public fixture file with exact content.
   - Read it independently and show its checksum.

7. **Native terminal tool**
   - Launch `qwen36-terminal`.
   - Ask for a simple command that creates a fixture artifact.
   - Independently verify the artifact and session tool-call count.

8. **Known limitations**
   - File and terminal catalogs must run as separate modes.
   - Cold prefix evaluation takes roughly six minutes after server start; a second turn in the same live conversation measured 13 seconds.
   - Persisted slot restore was tested and rejected after a 212MB state hung beyond 180 seconds.
   - The model made an incorrect Portland airport transit statement without retrieval.
   - Telegram is not demonstrated until a dedicated token is configured and verified.

9. **Reproduction**
   - Show `docs/INSTALL.md`, `docs/reports/BENCHMARKS.md`, `docs/EXPERIMENT_LOG.md`, and the Apache-2.0 license/notice.
   - End with the public repository URL and exact release tag/commit.

## Claims permitted by current evidence

- A pinned Qwen3.6-27B IQ2_M GGUF runs locally with full Metal at measured 8K context on the tested 16GB M4 Mac.
- The isolated profile completed native Hermes file and terminal tool calls with independent artifact proof.
- Warm prefix-cached Hermes responses are practical, while cold prefix evaluation is slow.

## Claims not permitted

- “We created/trained a new Qwen model.”
- “Zero swap under all workloads.”
- “Full upstream-supported Hermes compatibility.”
- “All Hermes tools fit simultaneously.”
- “Transit facts are reliable without retrieval.”
- “Telegram is working” before dedicated-token verification.
