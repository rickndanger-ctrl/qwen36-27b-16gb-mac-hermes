---
name: qwen36-runtime
description: Operate the measured local Qwen36 Hermes runtime safely on a 16GB Apple Silicon Mac.
---

# Qwen36 Runtime

Use this skill when operating or explaining the local Qwen36 profile.

- Use file mode for read/write/patch tasks and terminal mode for commands/tests; do not combine catalogs at 8K.
- Expect the first turn after server start to be slow; keep the live conversation open for prompt-cache reuse.
- Never run another large local model concurrently.
- Ground external facts in retrieved official sources; the base model can hallucinate transit details.
- Require real tool output and independent artifact/test read-back before `DONE`.
- Keep Telegram disabled until a dedicated token and owner allowlist are verified.
- Roll back only with the supplied Qwen36 rollback script; preserve model and experiment receipts.
