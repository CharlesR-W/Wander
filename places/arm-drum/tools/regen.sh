#!/bin/sh
# Rebuilds the six drum scenes and the bench from design.toml, measuring the doorways in between. Run from the repo root.
set -e
D=places/armillary/parts/drum
python3 $D/from_design.py --doors > /dev/null
${WANDER_GODOT:-$HOME/.local/opt/godot/Godot_v4.7.2-stable_linux.x86_64} --headless --path . --script res://places/arm-drum/tools/measure.gd 2>&1 | grep -iE 'error|at:' || true
python3 $D/from_design.py
python3 places/arm-drum/tools/layout.py
