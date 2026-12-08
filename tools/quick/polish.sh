#!/usr/bin/env bash
# Review-and-polish passes on an existing quick level (no build stage):
#   tools/quick/polish.sh <slug> [passes=2] [builder=claude-sonnet-5-5] [reviewer=claude-opus-5-5]
# The idea is read from docs/fast-levels/runs/<slug>/idea.txt (write it first for an older level).
set -uo pipefail
root=$(cd "$(dirname "$0")/../.." && pwd); slug=$1
idea=$(cat "$root/docs/fast-levels/runs/$slug/idea.txt") || { echo "write docs/fast-levels/runs/$slug/idea.txt first" >&2; exit 2; }
mkdir -p "$root/docs/fast-levels/runs/$slug/build"; [ -f "$root/docs/fast-levels/runs/$slug/build/exit.txt" ] || echo 0 > "$root/docs/fast-levels/runs/$slug/build/exit.txt"
exec "$root/tools/quick/make.sh" "$slug" "$idea" --passes "${2:-2}" --builder "${3:-claude-sonnet-5-5}" --reviewer "${4:-claude-opus-5-5}" --no-final
