#!/usr/bin/env bash
set -euo pipefail

COMMIT="0c4fa7a989f94a9fef9e52a887e3376bb60d0848"
ROOT="${QWEN36_ROOT:-$HOME/Models/Qwen-Compression-Lab}"
DEST="$ROOT/tools/llama.cpp-${COMMIT:0:8}"

[[ "$(uname -s)" == Darwin && "$(uname -m)" == arm64 ]] || {
  echo "BLOCKED: this qualified build targets Apple Silicon macOS" >&2; exit 1;
}
command -v git >/dev/null || { echo "BLOCKED: git missing" >&2; exit 1; }
command -v cmake >/dev/null || { echo "BLOCKED: cmake missing" >&2; exit 1; }

if [[ ! -d "$DEST/.git" ]]; then
  git clone https://github.com/ggml-org/llama.cpp.git "$DEST"
fi
git -C "$DEST" fetch --depth 1 origin "$COMMIT"
git -C "$DEST" checkout --detach "$COMMIT"

cmake -S "$DEST" -B "$DEST/build" \
  -DCMAKE_BUILD_TYPE=Release \
  -DGGML_METAL=ON \
  -DGGML_ACCELERATE=ON
cmake --build "$DEST/build" --config Release -j "$(sysctl -n hw.logicalcpu)"

SERVER="$DEST/build/bin/llama-server"
[[ -x "$SERVER" ]] || { echo "BLOCKED: llama-server build missing" >&2; exit 1; }
actual=$(git -C "$DEST" rev-parse HEAD)
[[ "$actual" == "$COMMIT" ]] || { echo "BLOCKED: commit mismatch $actual" >&2; exit 1; }
"$SERVER" --version
echo "QWEN36_LLAMA_CPP_OK commit=$actual server=$SERVER"
