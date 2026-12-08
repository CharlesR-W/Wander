# Adv Caldera

## Intent
An adventure level: a volcanic crater lake you want to reach from the first view. On a black plain
under broken cloud, a thread of smoke and a spark of fire stand over a notch in a caldera rim. You walk
toward it past great stone rings sinking into the ash, climb over the rim, and look down on a turquoise
lake with a basalt tower on an island. A black stair walks down into the water from the shore and
comes up again on the island. A crank at the stair head lets the lake out; the stair appears, wet; you
cross; the vents answer as you pass; at the tower top the beacon flares and the sky turns to evening.

## What the concept images contain (dream-caldera-1 and -2)
- Palette: black sand and near-black wet stone; turquoise-to-teal water, clear and pale over the shallows;
  rust-red and purple-grey banded cliffs on the rim; grey-ochre stone rings with yellow-green lichen;
  moss in yellow-green cushions on the island and shore rocks. Sky: broken cumulus with blue gaps and
  sun shafts (1); a burning orange-pink sunset with purple shadows (2).
- Key materials: black dressed stone (stair), basalt prisms (tower, island shore), pale dressed stone
  (rings), black sand/scree, rust cliff rock, turquoise water.
- Light: one warm sun low-ish behind the tower (backlight, long shadows); the beacon is a small orange
  fire at the tower top with a smoke column. Later: golden hour.
- Defining shapes: a straight wide stair centred on the view, going down into the water and continuing
  visibly under it; the island's stair climbing to a plaza; a tall thin tower of prisms, crown open with a
  fire basket; rings 15-30 m across standing half buried on edge round the lake; steam plumes along the
  shores; a continuous rim of cliffs round the bowl.
- Buildable: yes. Terrain caldera (kit recipe), RelicStair x3 (shore flight, flat drowned causeway, island
  flight), BasaltColumns island + RelicBeacon columns tower, RelicRing, GeoSteam vents, WaterDrain. Drowned
  steps can't show through the water (the lake shows the ground), so a pale ridge under the line hints at
  them instead, and the drain is what reveals them.

## Locations, in order
1. **The Ash Plain** (spawn, south): black sand, a few lava boulders; a line of half-sunk rings leads to
   the notch in the rim; over the notch, the tower's crown, its fire and smoke.
2. **The Ring Gate** (the saddle on the rim): the last ring stands across the path on the crest and frames
   the reveal: the lake, the island, the tower.
3. **The Inner Shore** (the caldera floor): a path down the inner wall; steam vents, more rings on the
   flanks, the head of the black stair.
4. **The Stair Head**: the stair goes down into the water; across the lake its twin comes up on the island.
   A crank on a stone post.
5. **The Drowned Stair** (crossing): after the drain, wet black steps down to a long causeway and up.
6. **The Island and the Tower**: basalt columns, moss, the stair's landing, the beacon tower.
- Off the path: a hot spring in a fold of the lava field west of the plain (its plume is the lure).

## Events
1. Crank at the stair head → the lake drops 3.6 m over ~16 s; the stair and causeway are uncovered.
2. Walking the causeway → vents along both shores burst into steam one after another.
3. Reaching the island landing → the smouldering beacon flares (fire, halo, light, sweeping beams), then
   the sky turns to golden hour.

## The past (for me)
Keepers built a processional across the plain: rings as gates, then a stair over the rim and down into
the crater. The tower stands over a gas vent on the island, so its fire never quite goes out. The lake
was held by a sluice: let down for crossings, raised to close the island. The keepers left, the water
rose over the stair, the rings sank in the ash; the fire smoulders alone. Turning the crank, you are
the first crossing in a long time, and the fire answers.

## Mood & references
Start: `vista_storm_light` or `vista_clear_day` (broken cloud, sun) → event: `vista_golden_hour`.
Concepts: concept/dream-caldera-1.png (stair head, the hero view), dream-caldera-2.png (sunset, ring frame).

## Sound
Wind bed (Soundscape + AmbientWind), vent hiss, lake lap, the beacon's crackle; event sounds from the kit.
No narration, no music.

## Status log
- 2026-12-07: brief written from the concepts; building from the volcanic showroom's caldera recipe.
- 2026-12-07: land (caldera, saddle Ring Gate, north notch, lava fold), three-flight wet stair, island + tower,
  rings, vents, events (crank drain 4.6 m, answering vents, beacon flare, own evening look). walk 21/21 ok
  (~250 s). Look: vista_clear_day with the sun moved NNW (backlight, concept 1). Fresh eyes said: bare
  smooth ground, low rounded rim, opaque water, island as black boxes; answered with knolls/outcrops,
  80 m walls + two organ walls, moss tint on shore/island, shallow_alpha via lake_tune.gd, rougher island.
- 2026-12-07: outer flank ribs, moss cards on the island only, evening = local copy of vista_desert_dusk
  (sun WNW), beams 0.3. walk 21/21 ok, 252 s. perf (Intel, busy machine): EvAnswer 30.8 ms (p95 39.7),
  EvEveningGate 27.8 ms (p95 33.7). Weak: inner walls dark when backlit, island columns blocky, lake mostly
  opaque (drowned stair only a faint band), plain still dune-like between rings.
- 2026-12-07 (polish): jagged crest and a steeper cliff band; four BasaltColumns walls along the whole
  north arc (CliffW/NW/N/NE); c_strata 0.95; look = vista_storm_light copy, low sun NNW (energy 1.8), darker
  sand; island fields varied (top_scale 2.2, noise 3+), rubble, two waterline stump fields; shallow_alpha
  0.12 + clarity 9 (drowned steps show before the drain). walk 21/21, 251 s. perf: EvAnswer 34.2 ms
  (p95 42.8), EvEveningGate 30.0 ms (p95 41.3).
