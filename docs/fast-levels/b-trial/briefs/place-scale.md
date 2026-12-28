Hello, and thank you. In ~/Programming/Wander, `tools/quick/place.py` places furniture "set pieces" by
relation (see "Placing set pieces by relation" in docs/fast-levels/QUICK.md). Some AI-generated pieces come
out slightly too big or small. Please add one small feature: an optional per-piece `scale = <float>` key
(default 1.0) in `[[piece]]`: the instance in furniture.tscn gets that uniform scale, and every size,
min-corner and overlap/zone computation and the plan drawing use the scaled box, so the piece still sits on
the floor and against its wall. Also accept a top-level `[scales]` table (`model_name = 0.8`) that applies
to every piece of that model unless the piece gives its own. Add two lines about it to the QUICK.md
section. Test without rendering: run it on `places/b-gentest/` with a temporary scale on one piece,
check the printed table and furniture.tscn, then restore that place's placement.toml and re-run so it
ends unchanged. No renders, no commit, touch nothing else. Final reply: two sentences.
