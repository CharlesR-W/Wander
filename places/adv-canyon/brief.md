# Adv Canyon: the Canyon of Bells

## What the concept images contain
- **dream-canyon-1** (midday-to-afternoon gold): looking down a straight, fairly wide canyon reach. Two
  colossal faces carved in the walls look across the gap at each other in profile, eyes closed, sand
  banked up their cheeks to the chin. Five verdigris bronze bells hang from a sagging iron chain
  fixed to iron plates at the faces' temples. Beyond: palms, a turquoise pool, small cascades on the
  left, and in the far cliff a great arched stone door with a sun-wheel on its leaves, one leaf ajar,
  warm light inside, a short stair up to it. A worn sand path with tumbled blocks along its edge.
- **dream-canyon-2** (dusk, lavender sky): from the pool's edge; a chain of bells runs *along* the
  canyon, more carved faces far off in the basin walls, the door at right with columns and a stair,
  light pouring out and reflected in the pool; flagstone path round the pool, stepping stones under
  the water.
- Palette: red-orange sandstone with cream bands; pale pink sand; jade-turquoise water; dark green
  palms; verdigris bronze; warm gold light, lavender at dusk; the door's light amber.
- Key materials: banded red sandstone (ground C, `sandstone_banded`), red sand, dressed sandstone
  (relic `sandstone`), verdigris bronze (relic age 2), dark iron chain.
- Light: low sun from the south-west, hard; red bounce in shadow; warm interior glow from the door;
  dusk at the end.
- Can't build as drawn: faces carved *into* walls (heightfields can't hold relief) -> the colossal
  bust scan, reskinned in sandstone, set deep into the wall with only the face proud and sand banked
  to the chin. The arched door with sun-wheel -> RelicDoorway (posts, lintel, bronze leaves) at a
  RockTunnel mouth.

## The past (for me: it decides what goes where)
1. A people lived from the hidden spring in the basin and kept its source behind a great door.
2. They carved their keepers' faces into the canyon walls, facing each other across the way in.
3. Bells hung between the faces; ringing at the reach's head called the door open, bell answering bell.
4. They left; sand drifted to the faces' chins, a chain broke and dropped a bell, the door stuck ajar.
5. One later traveller camped on the rim watching the door; the lanterns inside still answer.

## Locations, in order
1. **The plain** (spawn): open red desert, a long mesa wall ahead; the slot mouth a cleft flanked by
   two colossal faces in the cliff; an avenue of sand-sunk monoliths leads to it, one toppled.
2. **The slot mouth and the winding slot**: narrow, curving, sand floor.
3. **The widening**: a round room in the slot, a bell fallen from a broken chain lying on its side.
4. **The Reach of Bells**: the slot opens into a straight reach; faces in both walls, sand to their
   chins; spans of bronze bells across; a hand-bell gantry at its head.
5. **The oasis basin**: palms, reeds, the jade pool; the great door ajar in the north cliff, light in it.
6. **Behind the door**: a lantern-lit passage through the cliff into the Spring Court, a sinkhole open
   to the sky with the spring and the greatest face, eyes turned up.
7. **The rim overlook**: up the gully to the mesa top, an old camp facing down on the oasis at dusk.

## Events
- [E] on the hand bell at the head of the reach: the great bells answer, span by span, down the reach.
- Arriving at the door's plinth: the door grinds wider open; then the lanterns light one by one into
  the passage.
- Entering the Spring Court: the light turns to dusk (`vista_desert_dusk`) over a minute.

## Route
Plain 160 m -> slot ~140 m -> reach 55 m -> basin round the pool -> door, passage, court and back ->
gully up -> rim to the overlook. About 6 minutes slow.

## Status log
- 2026-12-07: brief written from the dream images; desert-show copied in as the base.
- 2026-12-07: built: landform (440 m walk, widening, wide reach with sand banks, steep door wall, tunnel trench, Spring Court), faces (bust scan in sandstone, props/face.tscn), 3 bell spans + hand bell, door + passage + lanterns + dusk (events.tscn), traveller's lantern line and camp on the rim. Late-afternoon local look (sun low in the west); door glow is additive cards + spot + omni. Fresh-eyes review: flat light, weak oasis, empty walking; relit, pool enlarged to 46 x 30 m. walk 43/43 ok, 335 s. perf run 1 (volumetric fog on): ShotReach 43.9 / ShotPool 39.4 ms -> volumetric fog off, grass 160k.
- 2026-12-07: perf run 2 (fog off, grass 160k): ShotReach 41.3 ms (p95 52.6), ShotPool 37.0 (p95 45.7), load ~2-4: over the 35 ms budget. Likely levers not yet tried: terrain shadow pass (515k shadow prims with the 440 m cell-1 square), sun_shadow_distance, rock-pixel cost in the reach. Event probe: bell, door, lanterns, dusk all fire. Next: perf levers, a listen in play.
- 2026-12-07 (round 2): door recessed: landform NICHE (14 m wide, 4.5 m deep) with the doorway moved back to z -157.8 inside it, a RockOverhang DoorBrow roofing the niche above the lintel, jamb boulders; tunnel, lights, glow cards, lanterns, zone and waypoints moved with it. Faces: RockOverhang brows over every face's forehead (lip at bust y 0.445), sand mound to the reach faces' chins, court face pushed 1.6 m into the wall. Perf (props/shadow_trim.gd): terrain tiles outside the canyon stop casting, sun shadow 120 m (materials/env_canyon.tscn), orthogonal sun shadow instead of 2 PSSM splits (-2/-3 ms), HazeReach 10 -> 5 sprites (10 sprites priced 4.8 ms in the reach); door lights and ground_lod priced ~0. Floor-step pricing: baseline 36.8/33.6 steady. Confirming run: ShotReach 36.3 ms (p95 46.9, first view, warm-up in it), ShotPool 32.8. Remaining lever: drop HazeReach (~2.4 ms). walk 43/43 ok.
