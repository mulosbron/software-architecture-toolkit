#!/usr/bin/env bash
# Desktop notification for when an agent loop pauses for permission or finishes a long run.
# Usage: bash scripts/permission_notify_hook.sh "Title" "Message"
set -euo pipefail
TITLE="${1:-Agent harness}"
MESSAGE="${2:-The agent loop is waiting for your permission or input.}"
if [[ "${OSTYPE:-}" == darwin* ]] && command -v osascript >/dev/null 2>&1; then
  # Pass the text as arguments so quotes in it cannot break or inject AppleScript.
  osascript -e 'on run argv' -e 'display notification (item 2 of argv) with title (item 1 of argv) sound name "Glass"' -e 'end run' "$TITLE" "$MESSAGE"
elif command -v notify-send >/dev/null 2>&1; then
  notify-send "$TITLE" "$MESSAGE"
else
  printf '\a[%s] %s\n' "$TITLE" "$MESSAGE"
fi
