# Qwen36 Hermes Profile Template

This template is the public, secret-free identity contract for the isolated Qwen36 Hermes profile.

Runtime target:

- Model: pinned Qwen3.6-27B UD-IQ2_M GGUF
- Provider: local OpenAI-compatible llama-server
- Context: 8,192 tokens
- KV cache: Q4_0 K/V
- Metal: full offload, Flash Attention enabled
- Active tools: split `file` and `terminal` modes
- Installed custom skills: `qwen36-runtime` only
- Telegram: disabled until Rick supplies a dedicated bot token through a secure handoff

Do not commit profile `.env` files, Telegram tokens, local absolute credential paths, runtime sessions, or private memories.
