# Installation and Reproduction

This is the reproducible engineering path for an Apple Silicon Mac with 16GB unified memory. The 8K Hermes compatibility mode is experimental and intentionally isolated.

## 1. Prerequisites

- Apple Silicon macOS
- Python 3.11+
- Git and CMake
- Hermes Agent v0.17.0 (the compatibility launcher fails closed if the upstream floor contract changes)
- At least 25GB free for the model, runtime, caches, and build products

Do not run another large local model during build or inference.

## 2. Download and verify the model

```bash
python3 -m pip install huggingface_hub
python3 scripts/download_iq2m.py
```

The script pins `unsloth/Qwen3.6-27B-GGUF` revision `82d411acf4a06cfb8d9b073a5211bf410bfc29bf` and refuses an artifact that does not match:

```text
bytes  10846136544
sha256 24dfb0786e3b6b32e16082816a8245f4cf2fbaea71345062943c4323763ce5c6
```

Model weights are external and are never added to Git.

## 3. Build the pinned runtime

```bash
bash scripts/build_llama_cpp.sh
```

This checks out llama.cpp commit `0c4fa7a989f94a9fef9e52a887e3376bb60d0848` and builds Metal/Accelerate release binaries.

## 4. Validate the repository

```bash
python3 -m unittest discover -s tests -v
bash -n scripts/*.sh scripts/qwen36-file scripts/qwen36-local scripts/qwen36-server scripts/qwen36-terminal
plutil -lint launchd/ai.terrorbot.qwen36-server.plist launchd/ai.hermes.gateway-qwen36.plist
```

## 5. Install the isolated runtime

Review the installer first. It changes only the `qwen36` profile and its two isolated LaunchAgents (`ai.terrorbot.qwen36-server` and, when Telegram was already enabled, `ai.hermes.gateway-qwen36`), backing up existing qwen36 state before edits.

```bash
bash scripts/install-qwen36.sh
```

The installer:

1. Verifies Apple Silicon, Hermes, llama-server, model size, and model hash.
2. Creates or backs up the isolated `qwen36` profile.
3. Installs the external SOUL and file-only safe default.
4. Keeps Telegram disabled on a fresh install. On reinstall, it preserves an existing qwen36 Telegram setting rather than silently resetting it.
5. Renders the portable launchd template with the local `$HOME`.
6. Starts and health-checks the loopback-only server on `127.0.0.1:8012`.
7. If qwen36 Telegram is already enabled and its profile secret exists, installs the fail-closed compatibility gateway and restricts Telegram to the qualified file-only tool catalog.

## 6. Use Qwen36

```bash
qwen36-server status
qwen36-file
qwen36-terminal
```

File and terminal tools are separate because the combined catalog exceeds the measured 8K runtime window by 32 tokens. The first turn after server start evaluates the roughly 3K-token Hermes prefix and may take about six minutes. Keep the conversation open; subsequent turns in the same live session reuse the prefix and are much faster.

Persisted llama.cpp slot restore was tested and rejected: restoring the 212MB file-mode KV state hung beyond 180 seconds.

## 7. Rollback

Preview:

```bash
~/Models/Qwen-Compression-Lab/tools/rollback-qwen36.sh
```

Apply:

```bash
~/Models/Qwen-Compression-Lab/tools/rollback-qwen36.sh --apply
```

Rollback stops and unloads only Qwen36, removes its convenience wrappers, and renames the isolated profile. It preserves model artifacts, checksums, experiment receipts, and caches.

## 8. Telegram handoff

Do not add a token to this repository. After creating a dedicated bot, supply its token directly through Hermes secret setup on the target Mac, restrict the allowlist to the owner, and enable Telegram only in the qwen36 profile. Re-run the installer to render the compatibility-based gateway and enforce file-only Telegram tools. Verify `getMe`, the live `qwen36_hermes.py` process command, startup logs, direct reply, and a native file action before calling Telegram verified.
