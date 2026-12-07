# as-l1: dev place for the Arctic Station L-1 wing

The wing itself is `places/arctic-station/wings/l1.tscn` (MASTER_PLAN §2.6, §4.1, §4.3); this place
only adds Weather, Spawn (in a commons stub at the top of S1) and stand-ins for the neighbours:
commons stub beyond T5, tunnel stub beyond T7, L-2 hallway stub beyond T10, flat snow with holes.
Both files are written by `l1_scene.py` here (run it after changing it; it overwrites them).

Concepts: `concept/lounge-clay.png` (chosen direction for the lounge: clay walls, daylight pool,
two plants, low birch shelf) and `concept/lounge-sage.png`.

Look: rooms domestic (bedroom sage paint + oak, lounge clay + oak, bath tiles), corridor/shaft/
gym/pantry station (white panels broken by grey felt dado, birch handrail and ply wainscot,
galvanised steel, concrete shaft). Weather checks: `WANDER_WEATHER=night ./wander shots as-l1 --only L1ShotLounge,L1ShotLoungeUp`.

## Status log
- 2026-12-06: wing built from the master plan; first shots, walk, lighting passes.
- 2026-12-06: well daylight fixed (spot moved 22 m up, glazing-bar shadows), lounge relit for contrast, coffee table,
  mirrors de-glared, lightboxes dimmed; fresh-eyes review done; walk all ok; perf 53–90 ms with Weather, 16–30 ms without.
- 2026-12-06: storm is now the default (user): dev Weather = blizzard, skylight re-authored for it (soft pool, gusts); night checked.
- 2026-12-06: second pass: lounge regrouped (sitting group under the well, bookcase, desk corner, pictures), pale lightbox panes, grey lantern glass; weather kit update applied (concealed rooms + portals, storm_cast, layer 20, night_storm).
- 2026-12-06: third pass (storm + night_storm): lamp pools strengthened, night well dark, unshaded lightbox mullions, matte paint, shared sturdy furniture + l1_oak_furn, lived-in dressing, locked service door east at the shaft foot (future route), shaft stencil, conduits and bounce fill, outline beacon on the shaft-top roof (highest point). Walk 13/13 ok; perf Intel 23–44 ms median (load 18–21 during).
- 2026-12-06: sound pass (SOUND_PLAN §4 L-1: plant thrum in spine/stair, quiet room tone in bedroom/lounge, linoleum steps); storm-view lightbox panes dimming at night, spine dome by the lounge door, lower-key day lounge, sofa contact shadow, gym poster.
- 2026-12-06: assembled-station night fixes: lantern glass floor + night-only warm glow in the lantern, snow on the roof glass, more bounce at the shaft foot.
