#!/usr/bin/env bash
set -euo pipefail

REPO=$(cd "$(dirname "$0")/.." && pwd)
ROOT="${QWEN36_ROOT:-$HOME/Models/Qwen-Compression-Lab}"
MODEL="$ROOT/candidates/unsloth-Qwen3.6-27B-GGUF-82d411ac/Qwen3.6-27B-UD-IQ2_M.gguf"
LLAMA_SERVER="$ROOT/tools/llama.cpp-0c4fa7a9/build/bin/llama-server"
EXPECTED_SHA="24dfb0786e3b6b32e16082816a8245f4cf2fbaea71345062943c4323763ce5c6"
PROFILE="$HOME/.hermes/profiles/qwen36"
HERMES="$HOME/.local/bin/hermes"
HERMES_PY="$HOME/.hermes/hermes-agent/venv/bin/python"
LABEL="ai.terrorbot.qwen36-server"
PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"
GATEWAY_LABEL="ai.hermes.gateway-qwen36"
GATEWAY_PLIST="$HOME/Library/LaunchAgents/$GATEWAY_LABEL.plist"
WORKSPACE="$HOME/Documents/Qwen36 Hermes Workspace"

[[ "$(uname -s)" == Darwin ]] || { echo "BLOCKED: macOS required" >&2; exit 1; }
[[ "$(uname -m)" == arm64 ]] || { echo "BLOCKED: Apple Silicon required" >&2; exit 1; }
[[ -x "$HERMES" && -x "$HERMES_PY" ]] || { echo "BLOCKED: Hermes Agent not found" >&2; exit 1; }
[[ -x "$LLAMA_SERVER" ]] || { echo "BLOCKED: pinned llama-server missing: $LLAMA_SERVER" >&2; exit 1; }
[[ -f "$MODEL" ]] || { echo "BLOCKED: IQ2_M model missing: $MODEL" >&2; exit 1; }

actual_sha=$(shasum -a 256 "$MODEL" | cut -d' ' -f1)
[[ "$actual_sha" == "$EXPECTED_SHA" ]] || {
  echo "BLOCKED: model checksum mismatch" >&2
  echo "expected=$EXPECTED_SHA actual=$actual_sha" >&2
  exit 1
}

mkdir -p "$ROOT/tools" "$ROOT/runtime" "$WORKSPACE" "$HOME/Library/LaunchAgents" "$HOME/.local/bin"
chmod 700 "$ROOT/runtime"

if [[ -d "$PROFILE" ]]; then
  backup="$HOME/.hermes/backups/qwen36-install-$(date +%Y%m%d-%H%M%S)"
  mkdir -p "$backup"
  cp -p "$PROFILE/config.yaml" "$PROFILE/SOUL.md" "$PROFILE/.env" "$backup/" 2>/dev/null || true
  [[ -f "$GATEWAY_PLIST" ]] && cp -p "$GATEWAY_PLIST" "$backup/"
  echo "BACKUP=$backup"
else
  "$HERMES" profile create qwen36 --no-skills \
    --description "Local Qwen3.6 27B consumer-Mac Hermes development agent; isolated benchmark and coding lane."
fi

install -m 755 "$REPO/scripts/qwen36_hermes.py" "$ROOT/tools/qwen36_hermes.py"
install -m 755 "$REPO/scripts/qwen36-server-control.sh" "$ROOT/tools/qwen36-server-control.sh"
install -m 755 "$REPO/scripts/qwen36-local" "$ROOT/tools/qwen36-local"
install -m 755 "$REPO/scripts/rollback-qwen36.sh" "$ROOT/tools/rollback-qwen36.sh"
install -m 600 "$REPO/templates/hermes-profile/SOUL.md" "$PROFILE/SOUL.md"
mkdir -p "$PROFILE/skills/qwen36-runtime"
install -m 600 "$REPO/templates/hermes-profile/skills/qwen36-runtime/SKILL.md" \
  "$PROFILE/skills/qwen36-runtime/SKILL.md"

"$HERMES_PY" - "$PROFILE/config.yaml" "$WORKSPACE" <<'PY'
from pathlib import Path
import sys,yaml
p=Path(sys.argv[1]); workspace=sys.argv[2]
d=yaml.safe_load(p.read_text()) if p.exists() else {}
d=d or {}
d["model"]={
    "default":"qwen36-27b-iq2m", "provider":"custom",
    "base_url":"http://127.0.0.1:8012/v1", "api_key":"local-no-secret",
    "context_length":8192, "max_tokens":512, "temperature":0,
}
d["agent"]={
    "max_turns":20, "reasoning_effort":"none",
    "tool_use_enforcement":True,
}
d["compression"]={"enabled":True,"threshold":0.55,"target_ratio":0.25}
d["toolsets"]=["file"]
d["terminal"]={"backend":"local","cwd":workspace,"timeout":120}
telegram=d.setdefault("platforms",{}).setdefault("telegram",{})
telegram.setdefault("enabled",False)
p.write_text(yaml.safe_dump(d,sort_keys=False)); p.chmod(0o600)
PY

python3 - "$REPO/launchd/$LABEL.plist" "$PLIST" "$HOME" <<'PY'
from pathlib import Path
import sys
src,dst,home=map(Path,sys.argv[1:])
text=src.read_text().replace("__HOME__",str(home))
if "__HOME__" in text: raise SystemExit("unresolved plist placeholder")
dst.write_text(text); dst.chmod(0o600)
PY
plutil -lint "$PLIST" >/dev/null

install -m 755 "$REPO/scripts/qwen36-file" "$HOME/.local/bin/qwen36-file"
install -m 755 "$REPO/scripts/qwen36-terminal" "$HOME/.local/bin/qwen36-terminal"
install -m 755 "$REPO/scripts/qwen36-server" "$HOME/.local/bin/qwen36-server"
ln -sf "$ROOT/tools/qwen36-local" "$HOME/.local/bin/qwen36-local"
ln -sf "$HOME/.local/bin/qwen36-file" "$HOME/.local/bin/qwen36"

launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null || true
"$ROOT/tools/qwen36-server-control.sh" start
"$ROOT/tools/qwen36-server-control.sh" status

telegram_enabled=$("$HERMES_PY" - "$PROFILE/config.yaml" <<'PY'
from pathlib import Path
import sys,yaml
d=yaml.safe_load(Path(sys.argv[1]).read_text()) or {}
print(str(bool(d.get("platforms",{}).get("telegram",{}).get("enabled"))).lower())
PY
)

if [[ "$telegram_enabled" == true ]]; then
  grep -Eq '^TELEGRAM_BOT_TOKEN=.+$' "$PROFILE/.env" || {
    echo "BLOCKED: qwen36 Telegram is enabled but its profile token is missing" >&2
    exit 1
  }

  # The measured 8K runtime fits one split catalog, not Hermes's full
  # Telegram defaults. Keep the gateway on the qualified file-only lane.
  "$HERMES" --profile qwen36 tools disable --platform telegram \
    web browser terminal code_execution vision image_gen x_search tts skills \
    todo memory session_search clarify delegation cronjob computer_use >/dev/null

  python3 - "$REPO/launchd/$GATEWAY_LABEL.plist" "$GATEWAY_PLIST" "$HOME" <<'PY'
from pathlib import Path
import sys
src,dst,home=map(Path,sys.argv[1:])
text=src.read_text().replace("__HOME__",str(home))
if "__HOME__" in text: raise SystemExit("unresolved gateway plist placeholder")
dst.write_text(text); dst.chmod(0o644)
PY
  plutil -lint "$GATEWAY_PLIST" >/dev/null
  launchctl unload "$GATEWAY_PLIST" 2>/dev/null || true
  launchctl load -w "$GATEWAY_PLIST"
  echo "QWEN36_TELEGRAM_GATEWAY_OK"
fi

echo "QWEN36_INSTALL_OK"
echo "NOTE: the first turn after server start evaluates the full Hermes prefix and may take about six minutes. Keep the conversation open for fast subsequent turns."
