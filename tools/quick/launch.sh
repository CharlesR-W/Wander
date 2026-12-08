#!/usr/bin/env bash
# Build stage only (no review passes): tools/quick/launch.sh <slug> "<idea>" [model]
# Same as `make.sh <slug> "<idea>" --passes 0 --no-final --builder <model>`; exit status is the session's.
set -uo pipefail
root=$(cd "$(dirname "$0")/../.." && pwd)
exec "$root/tools/quick/make.sh" "$1" "$2" --passes 0 --no-final --builder "${3:-claude-sonnet-5-5}"
