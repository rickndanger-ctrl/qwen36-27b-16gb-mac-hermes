#!/usr/bin/env bash
set -euo pipefail

LABEL="ai.terrorbot.qwen36-server"
DOMAIN="gui/$(id -u)"
PROFILE="$HOME/.hermes/profiles/qwen36"

if [[ "${1:-}" != "--apply" ]]; then
  echo "Dry run: would stop Qwen36, unload its LaunchAgent, and disable only its profile."
  echo "Model artifacts and experiment receipts are preserved."
  echo "Run: $0 --apply"
  exit 0
fi

"$HOME/Models/Qwen-Compression-Lab/tools/qwen36-server-control.sh" stop 2>/dev/null || true
launchctl bootout "$DOMAIN/$LABEL" 2>/dev/null || true
rm -f "$HOME/Library/LaunchAgents/$LABEL.plist"
rm -f "$HOME/.local/bin/qwen36" "$HOME/.local/bin/qwen36-local" "$HOME/.local/bin/qwen36-file" "$HOME/.local/bin/qwen36-terminal" "$HOME/.local/bin/qwen36-server"
if [[ -d "$PROFILE" ]]; then
  mv "$PROFILE" "$PROFILE.disabled-$(date +%Y%m%d-%H%M%S)"
fi
echo "QWEN36_ROLLBACK_OK model-and-results-preserved"
