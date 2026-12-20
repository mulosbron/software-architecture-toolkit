#!/usr/bin/env bash
# Run one self-contained task in a headless Claude Code session and keep its output as a log.
# Usage: bash scripts/delegate_claude_cli.sh "Write tests for src/parser.py and run them"
set -euo pipefail
if [ "$#" -lt 1 ]; then
  echo "Usage: $0 '<task prompt>'" >&2
  exit 1
fi
if ! command -v claude >/dev/null 2>&1; then
  echo "[ERR] 'claude' not found in PATH. Install Claude Code first." >&2
  exit 127
fi
LOG_DIR="${HARNESS_LOG_DIR:-.hermes/logs}"
mkdir -p "$LOG_DIR"
OUT_LOG="$LOG_DIR/subagent_claude_$(date +%Y%m%d_%H%M%S).log"
echo "[INFO] Output log: $OUT_LOG"
claude -p "$1" --output-format text | tee "$OUT_LOG"
echo "[OK] Sub-agent finished. Run and check its output before treating the task as done."
