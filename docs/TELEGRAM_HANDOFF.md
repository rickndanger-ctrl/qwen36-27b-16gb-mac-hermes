# Dedicated Telegram Handoff

Status: **credential-free source**. Runtime deployment state is local to the target Mac and must never be inferred from this repository.

## Required inputs

- A new BotFather-created token used only by Qwen36
- Rick's Telegram numeric user ID for the allowlist
- Confirmation that Qwen36 should run as a file-mode gateway by default

Never paste the token into Git, Obsidian, documentation, model files, benchmark output, terminal history, or chat transcripts.

## Commander execution checklist

1. Verify the live target is Mini 2 and profile `~/.hermes/profiles/qwen36`.
2. Back up `config.yaml`, `.env`, SOUL, and current launchd/gateway state.
3. Store the token through Hermes's supported secret setup for the qwen36 profile; do not write it to the public source tree.
4. Configure only Rick's user ID in the Telegram allowlist.
5. Keep `platforms.telegram.enabled: false` until secret and allowlist read-back checks pass.
6. Enable Telegram only in the qwen36 profile.
7. Start only qwen36's gateway through `qwen36_hermes.py`; a standard `hermes gateway install` entry point will reject the measured 8K model at message time.
8. Configure Telegram with the qualified file-only tool catalog. Hermes's full Telegram defaults overflow this 8K lane before generation.
9. Verify:
   - Telegram `getMe` identity matches the dedicated bot.
   - Gateway PID, profile path, model route, and startup command are current.
   - Startup logs report Telegram connected without exposing the token.
   - A direct identity request returns Qwen36, not another agent.
   - A file-mode native Hermes tool action creates an independently verified fixture.
   - First-turn cold latency is reported honestly; the same live conversation's second turn is measured.
10. Record rollback:
   - Stop only qwen36 gateway.
   - Disable Telegram in only qwen36 config.
   - Remove the qwen36 secret through Hermes secret management.
   - Restore the timestamped profile backup if required.
11. Update the public status only with redacted evidence. Never commit runtime `.env` or gateway logs containing private identifiers.

## Acceptance proof table

| Gate | Required proof |
|---|---|
| Dedicated identity | `getMe` bot username/ID, token redacted |
| Access restriction | Rick is the only allowed user |
| Correct machine/profile | Mini 2, `qwen36`, current PID/path |
| Correct model | Local `qwen36-27b-iq2m` on `127.0.0.1:8012` |
| Direct reply | Exact Qwen36 identity marker |
| Native action | Tool trajectory plus independent artifact read-back |
| Rollback | Stop/disable/read-back without affecting other agents |

Until every gate passes, public documentation must say **Telegram-ready, not Telegram-verified**.
