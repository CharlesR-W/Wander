# Shared by make.sh, launch.sh, polish.sh, rate.sh. Source it; needs $root (repo) and $slug.
# stage <name> <model> <prompt> [deliverable...]: one fresh lean session (no MCP servers, no user
#   settings, six tools) logged to docs/fast-levels/runs/<slug>/<name>/ (stream.jsonl, stderr.log,
#   exit.txt, cost.txt via cost.py, snapshot of the place's sheets). A previous attempt of the same
#   stage is kept as <name>.try<N> (its cost still counts in summary.md). Success = the session
#   exited 0 AND every deliverable file exists and is newer than the stage's start.
# prompt_from <file> [KEY=value ...]: a template from tools/quick/prompts/ with {KEY} filled in.

lean_claude() { # lean_claude <model> <prompt>
  BASH_DEFAULT_TIMEOUT_MS=600000 BASH_MAX_TIMEOUT_MS=900000 \
  claude -p "$2" --model "$1" --strict-mcp-config --setting-sources "" \
    --tools Bash,Read,Edit,Write,Glob,Grep --allowedTools Bash,Read,Edit,Write,Glob,Grep \
    --output-format stream-json --verbose
}

snapshot() { # snapshot <dir>: copy the place's current sheets next to the stage's costs
  local p=$root/places/$slug/_shots
  for f in "$p/shots/sheet.png" "$p/walk/walk_sheet.png" "$p/shots/plan_annotated.png"; do
    [ -f "$f" ] && cp -L "$f" "$1/"
  done
  [ -f "$p/walk/report.json" ] && cp -L "$p/walk/report.json" "$1/walk_report.json"
  [ -e "$p/shots" ] && readlink -f "$p/shots" > "$1/shots_dir.txt"
  return 0
}

stage() { # stage <name> <model> <prompt> [deliverable...]
  local runs=$root/docs/fast-levels/runs/$slug name=$1 model=$2 prompt=$3; shift 3
  local out=$runs/$name t0 rc k=1 f
  [ -n "$prompt" ] || { echo "stage $name: empty prompt" >&2; return 90; }
  if [ -d "$out" ]; then
    while [ -e "$out.try$k" ]; do k=$((k + 1)); done
    mv "$out" "$out.try$k"; echo "$name.try$k" >> "$runs/stages.txt"
  fi
  mkdir -p "$out"; t0=$(date +%s); touch -d "@$t0" "$out/.start"
  echo "$(date '+%F %T') stage $name ($model) start" >> "$runs/log.txt"
  lean_claude "$model" "$prompt" > "$out/stream.jsonl" 2> "$out/stderr.log"; rc=$?
  echo "$model" > "$out/model.txt"
  python3 "$root/tools/quick/cost.py" "$out" "$(( $(date +%s) - t0 ))" > /dev/null || true
  snapshot "$out"
  if [ "$rc" = 0 ]; then
    for f in "$@"; do
      [ "$f" -nt "$out/.start" ] || { echo "missing or stale deliverable: $f" >> "$out/stderr.log"; rc=91; }
    done
  fi
  echo "$rc" > "$out/exit.txt"
  echo "$name" >> "$runs/stages.txt"
  echo "$(date '+%F %T') stage $name exit $rc, $(grep -E '^(wall_clock_s|reported_cost_usd|render_commands)' "$out/cost.txt" | tr '\n' ' ')" \
    | tee -a "$runs/log.txt"
  return "$rc"
}

prompt_from() { # prompt_from <template> KEY=value ...
  python3 - "$root/tools/quick/prompts/$1" "${@:2}" <<'PY'
import sys
t = open(sys.argv[1]).read()
for kv in sys.argv[2:]:
    k, v = kv.split("=", 1)
    t = t.replace("{" + k + "}", v)
print(t, end="")
PY
}
