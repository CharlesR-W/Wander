# Water show

Showroom for the water kit (docs/recipes/water.md): a hill tarn (level 36) feeding a stream with a cascade
and a ford, a 13 m fall over a scarp into a loch (level 9), an outlet ford and a river running out to the
sea. Land: terrain/landform.py (also writes water.tscn). Looks: vista_overcast_far (default) and
vista_golden_hour (`WANDER_WEATHER=vista_golden_hour`; the second look is a hand edit of place.tscn's
Environment `looks`, re-add it after `scaffold --force`). Motion: `python3 places/water-show/motion.py`.

## Status
- 2026-12-07: built; walk 40/40 legs ok (both fords), perf ShotLoch5 20.0 ms (water 2.8), ShotStream5 23.4.
