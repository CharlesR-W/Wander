# Soundscape test (2026-12-07)

Not a place to visit: a test bed for `core/kit/soundscape.gd` (docs/recipes/sound.md, "Outdoor
soundscape"). Land from `terrain/landform.py` (`./wander landform soundscape-test`): a bare ridge, a
hollow ringed by hills with a spring (`sound_stream` prefab), a mixed wood (pines west, oaks east),
a sand beach, a cliff headland. Five waypoint markers, one per cue.

Probe (headless, no render lane):
`WANDER_SOUNDSCAPE_PROBE=1 ~/.local/opt/godot/Godot_v4.7.2-stable_linux.x86_64 --headless --path . res://places/soundscape-test/place.tscn`
(`=night`, `=dawn`, `=dusk` force the time of day).

## Status
- 2026-12-07: built; probe logs the mix at Ridge, Hollow, Trees, Shore, Clifftop.
