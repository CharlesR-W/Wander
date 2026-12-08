# Events Show

## Intent
The showroom of the events kit (docs/recipes/events.md): an overcast moor where the world answers as you
walk. Rooks feeding on the meadow fly up as you pass; at the mere's shore stepping stones rise and then
lanterns light the path up the hill; a bell on the bench is answered by distant bells; a lever on the
summit lights the beacon and the sky turns to evening; looking down from the summit at the pool drains
it, uncovering a causeway; on the apron the great door in the scarp's notch grinds open.

## Mood & references
Overcast moorland, heather and grass, a grey scarp; golden hour after the beacon. No concept art.

## Spaces (keep it to 2–5)
Meadow and mere (south), the hill with its bench and summit, the pool basin and the notch, the plateau.

## Route
Spawn (0, 95) -> stepping stones over the mere -> lantern path up the hill -> bench (bell) -> summit
(beacon, lever) -> switchback down -> causeway -> door -> plateau. About 2.5 min at walking pace.

## Sound
Shared moor ambience and wind (extras.tscn); event sounds from assets/shared/audio/sfx/ev_*.ogg.

## Status log
- 2026-12-07: land (terrain/landform.py), water and markers built; events.tscn with nine set pieces and
  before/after views. Full shots read; walk ok on every leg over the stones and the causeway with events
  at their end; perf EvBeaconAfter 26.8 ms / EvEvening 27.2 ms median (Intel). Next: the user's eye and
  ears (sounds were never heard), and a graded shore at the stones' ends.
