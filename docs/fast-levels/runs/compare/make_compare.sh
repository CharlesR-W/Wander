#!/usr/bin/env bash
# Regenerates the comparison sheets in this folder (figures from runs/*/cost.txt, summary.md and ratings/).
set -e; cd "$(dirname "$0")/../../../.."
C=docs/fast-levels/runs/compare; R=docs/fast-levels/runs; Q=tools/quick/compare.py
python3 $Q $C/motel.png \
 "Baseline: v0 build|places/q-motel/_shots/pass0/sheet.png|Sonnet, no modules, v0 guide; 7.3 min, \$0.48, 6 renders; score 4/10" \
 "Baseline + 2 polish passes|places/q-motel/_shots/pass2/sheet.png|+2 Opus reviews, 2 Sonnet polishes; 25 min, \$2.26, 19 renders; score 5/10" \
 "Round 2: v1 build|$R/q2-motel/build/sheet.png|modules + v1 guide + night_rain; 9.6 min, \$0.40, 9 renders; score 6/10" \
 "Round 2 + 2 polish passes|$R/q2-motel/pass2-polish/sheet.png|30.5 min, \$2.08 incl. final review, 19 renders; score 6/10"
python3 $Q $C/island.png \
 "Baseline: v0 build|places/q-island/_shots/pass0/sheet.png|Sonnet, no modules, v0 guide; 9.6 min, \$0.75, 7 renders; score 5/10" \
 "Baseline + 2 polish passes|places/q-island/_shots/pass2/sheet.png|+2 Opus reviews, 2 Sonnet polishes; ~30 min, \$2.00, 17 renders; score 5/10" \
 "Round 2: v1 build|$R/q2-island/build/sheet.png|modules + outdoor kit + foggy_island; 24 min, \$1.13, 16 renders; score 6/10" \
 "Round 2 + 2 polish passes|$R/q2-island/pass2-polish/sheet.png|35.6 min, \$2.89 incl. final review, 25 renders; score 6/10"
python3 $Q $C/house.png \
 "Source look: v1 build|$R/q2-house/build/sheet.png|dusk preset; 18.9 min, \$1.27, 16 renders; score 6/10" \
 "Source + 2 polish passes|$R/q2-house/pass2-polish/sheet.png|50.5 min, \$3.43, 33 renders; score 6/10; walk FAILS (porch, stair, attic)" \
 "PS1 look: v1 build|$R/q2-house-ps1/build/sheet.png|ps1_dusk_meadow; 14.1 min, \$0.65, 9 renders; score 6/10" \
 "PS1 + 2 polish passes|$R/q2-house-ps1/pass2-polish/sheet.png|39.5 min, \$2.77, 25 renders; score 5/10; walk ok"
