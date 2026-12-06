#!/usr/bin/env bash
# Save the clipboard contents as VAR in .env.local (gitignored, mode 600) without printing it.
# Usage: bash tools/save-key.sh VAR_NAME
set -euo pipefail
var="${1:?usage: save-key.sh VAR_NAME}"
root="$(cd "$(dirname "$0")/.." && pwd)"
env="$root/.env.local"
val="$(wl-paste --no-newline | tr -d '[:space:]')"
[ -n "$val" ] || { echo "clipboard is empty" >&2; exit 1; }
touch "$env" && chmod 600 "$env"
grep -v "^${var}=" "$env" > "$env.tmp" || true
printf '%s=%s\n' "$var" "$val" >> "$env.tmp"
mv "$env.tmp" "$env" && chmod 600 "$env"
echo "saved $var (${#val} chars) to $env"
