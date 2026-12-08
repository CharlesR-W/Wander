#!/usr/bin/env bash
# Fresh-reviewer rating of any shots/walk run (for comparisons; same prompt as make.sh's reviews):
#   tools/quick/rate.sh <slug> <shots run dir> <walk run dir> <label> [reviewer]
# Writes docs/fast-levels/runs/compare/ratings/<slug>-<label>/{REVIEW.md,cost.txt}.
set -uo pipefail
root=$(cd "$(dirname "$0")/../.." && pwd); cd "$root"; . tools/quick/lib.sh
slug=$1; shots=$2; walk=$3; label=$4; reviewer=${5:-claude-opus-5-5}
idea=$(cat "docs/fast-levels/runs/$slug/idea.txt")
out=docs/fast-levels/runs/compare/ratings/$slug-$label; mkdir -p "$out"
t0=$(date +%s)
lean_claude "$reviewer" "$(prompt_from review.txt IDEA="$idea" SHOTS="$shots" WALK="$walk" OUT="$out/REVIEW.md")" > "$out/stream.jsonl" 2> "$out/stderr.log"
echo $? > "$out/exit.txt"
python3 tools/quick/cost.py "$out" "$(( $(date +%s) - t0 ))" > /dev/null
rg -i '^\**(verdict|score)' "$out/REVIEW.md"
