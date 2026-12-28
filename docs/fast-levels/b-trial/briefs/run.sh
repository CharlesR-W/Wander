#!/usr/bin/env bash
# run.sh <stage name> <model> <brief file> [deliverable...]  -- one lean logged session (tools/quick/lib.sh stage)
set -uo pipefail
root=$HOME/Programming/Wander; slug=b-trial
source "$root/tools/quick/lib.sh"
cd "$root"
name=$1; model=$2; brief=$3; shift 3
stage "$name" "$model" "$(cat "$brief")" "$@"
echo $? > /tmp/wander-b/$name.done
