#!/usr/bin/env bash
set -euo pipefail

LABEL="ai.terrorbot.qwen36-server"
DOMAIN="gui/$(id -u)"
PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"
HEALTH="http://127.0.0.1:8012/health"

healthy() { curl -fsS --max-time 2 "$HEALTH" >/dev/null 2>&1; }
loaded() { launchctl print "$DOMAIN/$LABEL" >/dev/null 2>&1; }

case "${1:-status}" in
  start)
    if healthy; then echo "QWEN36_SERVER_OK already-running"; exit 0; fi
    freshly_bootstrapped=false
    if ! loaded; then
      bootstrapped=false
      for _ in 1 2 3 4 5; do
        if launchctl bootstrap "$DOMAIN" "$PLIST" 2>/dev/null; then
          bootstrapped=true
          break
        fi
        loaded && { bootstrapped=true; break; }
        sleep 2
      done
      if [[ "$bootstrapped" != true ]]; then
        echo "QWEN36_SERVER_BLOCKED launchd-bootstrap" >&2
        exit 1
      fi
      freshly_bootstrapped=true
    fi
    if [[ "$freshly_bootstrapped" != true ]]; then
      launchctl kickstart -k "$DOMAIN/$LABEL"
    fi
    for _ in $(seq 1 120); do
      if healthy; then echo "QWEN36_SERVER_OK started"; exit 0; fi
      sleep 1
    done
    echo "QWEN36_SERVER_BLOCKED health-timeout" >&2; exit 1
    ;;
  stop)
    if loaded; then launchctl kill SIGTERM "$DOMAIN/$LABEL" 2>/dev/null || true; fi
    for _ in $(seq 1 30); do healthy || { echo "QWEN36_SERVER_STOPPED"; exit 0; }; sleep 1; done
    echo "QWEN36_SERVER_BLOCKED stop-timeout" >&2; exit 1
    ;;
  status)
    if healthy; then
      pid=$(lsof -nP -iTCP:8012 -sTCP:LISTEN -t 2>/dev/null | head -1 || true)
      echo "QWEN36_SERVER_OK pid=${pid:-unknown} endpoint=127.0.0.1:8012"
    else
      echo "QWEN36_SERVER_STOPPED"; exit 1
    fi
    ;;
  *) echo "usage: $0 {start|stop|status}" >&2; exit 2 ;;
esac
