#!/bin/bash
# Regenerates places/arctic-station/wings/observatory.tscn (v5: mezzanine terrace, maze wrapping it) from these
# parts. Run from the repo root. File names keep their v2/v4 prefixes; the content is current.
# maze.py + render.py (+ geo.py) draw the maze layout as a plan PNG: python3 render.py plan.png (needs ImageMagick).
set -e
D=$(dirname "$0")
T=$(mktemp --suffix=.py)
cat $D/v2_pre.py $D/v2_body.py $D/v4_head.py $D/v4_dome.py $D/v4_geo.py $D/v4_terrace.py $D/v4_dress.py $D/v4_maze.py $D/v2_switches.py $D/v4_tail.py > "$T"
python3 "$T" places/arctic-station/wings/observatory.tscn
rm -f "$T"
