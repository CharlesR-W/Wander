#!/usr/bin/env bash
# One quick level, end to end: build, N review-and-polish passes, a final review, a summary.
#   tools/quick/make.sh <slug> "<idea>" [--passes 1] [--builder claude-sonnet-5-5]
#       [--reviewer claude-opus-5-5] [--vision surprise|pick] [--look source|ps1] [--notes "<the user's pick>"] [--no-final]
# Every stage is a fresh lean session (lib.sh); costs per stage come from cost.py. Output:
#   docs/fast-levels/runs/<slug>/<stage>/{cost.txt,sheet.png,walk_sheet.png,...}, log.txt, summary.md
# Re-running resumes: stages whose exit.txt is 0 are skipped. Before the final review a walk gate walks
# the level; a failure gets one `walkfix` builder stage, and a level still failing exits 3.
# vision pick: the first run makes three concepts and places/<slug>/PICK.md, then stops; run again
# with --notes "option 2, but ..." to build. vision directed is the full AGENTS.md workflow, not this.
# Reviewers see only the idea and the images, never the builder's notes.
set -uo pipefail
slug=${1:?slug}; idea=${2:?idea}; shift 2
passes=1; builder=claude-sonnet-5-5; reviewer=claude-opus-5-5; vision=surprise; look=source; notes=""; final=1
while [ $# -gt 0 ]; do case $1 in
  --passes) passes=$2; shift 2;; --builder) builder=$2; shift 2;; --reviewer) reviewer=$2; shift 2;;
  --vision) vision=$2; shift 2;; --look) look=$2; shift 2;; --notes) notes=$2; shift 2;; --no-final) final=0; shift;;
  *) echo "unknown option $1" >&2; exit 2;; esac; done
case $passes in ''|*[!0-9]*) echo "--passes takes a number" >&2; exit 2;; esac
case $look in source|ps1) ;; *) echo "--look source|ps1" >&2; exit 2;; esac
case $vision in surprise|pick) ;; directed) echo "directed: use the AGENTS.md workflow with the user" >&2; exit 2;;
  *) echo "--vision surprise|pick" >&2; exit 2;; esac
root=$(cd "$(dirname "$0")/../.." && pwd); cd "$root"; . tools/quick/lib.sh
runs=docs/fast-levels/runs/$slug; mkdir -p "$runs"
printf '%s\n' "$idea" > "$runs/idea.txt"
[ -f "$runs/settings.txt" ] || printf 'passes %s\nbuilder %s\nreviewer %s\nvision %s\nlook %s\nnotes %s\nkit_modules %s\n' "$passes" "$builder" "$reviewer" "$vision" "$look" "$notes" "$(ls assets/shared/modules/*/*.tscn | xargs -n1 basename | sed 's/.tscn//' | tr '\n' ' ')" > "$runs/settings.txt"
done_ok() { case "$(cat "$runs/$1/exit.txt" 2>/dev/null)" in 0|"exit 0") return 0;; esac; return 1; }
ran=0
run() { # run <stage> <model> <prompt> [deliverable...]: skip if done; stop the pipeline on failure
  done_ok "$1" && { echo "skip $1 (done)"; return 0; }
  ran=1
  stage "$@" || { echo "stage $1 failed; see $runs/$1/stderr.log" >&2; python3 tools/quick/summary.py "$slug" > /dev/null; exit 1; }
}
mkdir -p "places/$slug"

if [ "$vision" = pick ] && [ -z "$notes" ]; then
  run pick "$builder" "$(prompt_from pick.txt SLUG="$slug" IDEA="$idea") Look: $look." "places/$slug/PICK.md"
  echo "Choices in places/$slug/PICK.md. Build with: tools/quick/make.sh $slug \"<idea>\" --vision pick --notes \"<choice and notes>\""
  exit 0
fi
if [ "$vision" = pick ]; then
  vnote="The user chose from places/$slug/PICK.md (read it): $notes. Build that; no further check-ins."
else
  vnote="No check-ins: make your own choices."
fi
run build "$builder" "$(prompt_from build.txt SLUG="$slug" IDEA="$idea" VISION="$vision" VISION_NOTE="$vnote" LOOK="$look")" \
  "places/$slug/place.tscn" "places/$slug/_shots/shots/sheet.png"

S=places/$slug/_shots
for n in $(seq 1 "$passes"); do
  if ! done_ok "pass$n-review"; then
    run "pass$n-review" "$reviewer" "$(prompt_from review.txt IDEA="$idea" SHOTS="$S/shots" WALK="$S/walk" OUT="places/$slug/REVIEW.md")" "places/$slug/REVIEW.md"
    cp "places/$slug/REVIEW.md" "$runs/pass$n-review/REVIEW.md"
  fi
  # a polish stage re-reads REVIEW.md: restore this pass's review in case a resume left another one
  done_ok "pass$n-polish" || cp "$runs/pass$n-review/REVIEW.md" "places/$slug/REVIEW.md"
  run "pass$n-polish" "$builder" "$(prompt_from polish.txt SLUG="$slug" IDEA="$idea")" "places/$slug/_shots/shots/sheet.png"
done
# Walk gate: walk the finished level here (the builder's last walk may predate its last edit). A failed
# walk gets one extra builder stage whose prompt is the failure; if it still fails, say so and exit 3.
walk_gate() { # walk_gate <tag>: run the walk, keep its output in $runs/walk-<tag>.txt; 0 if all legs ok
  ./wander walk "$slug" > "$runs/walk-$1.txt" 2>&1
  local rc=$?
  grep -qE '^\s+->' "$runs/walk-$1.txt" || rc=1   # no legs: the place did not load
  return $rc
}
gate=ok
if ! walk_gate check; then
  printf 'failed; the walkfix stage did not finish\n' > "$runs/walk_gate.txt"
  if ! done_ok walkfix; then
    w=places/$slug/_shots/walk
    run walkfix "$builder" "$(prompt_from walkfix.txt SLUG="$slug" IDEA="$idea" WALK="$(grep -vE '^\[|^$' "$runs/walk-check.txt" | tail -40)" \
      SHEET="$w/walk_sheet.png" PLAN="$w/plan_route.png")" "places/$slug/_shots/walk/report.json"
  fi
  walk_gate recheck || gate=failed
  [ "$gate" = ok ] && gate="fixed by the walkfix stage"
fi
printf '%s\n' "$gate" > "$runs/walk_gate.txt"
if [ "$final" = 1 ]; then
  [ "$ran" = 1 ] && rm -f "$runs/final-review/exit.txt"   # the level changed since the last final review
  run final-review "$reviewer" "$(prompt_from review.txt IDEA="$idea" SHOTS="$S/shots" WALK="$S/walk" OUT="$runs/final-review/REVIEW.md")" "$runs/final-review/REVIEW.md"
fi
python3 tools/quick/summary.py "$slug"
if [ "$gate" = failed ]; then
  echo "WALK FAILED: places/$slug still fails \`wander walk\` after the walkfix stage; see $runs/walk-recheck.txt" >&2
  exit 3
fi
