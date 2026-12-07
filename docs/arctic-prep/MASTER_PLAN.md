# Arctic Station master plan (2026-12-06)

The geometric source of truth for assembling `places/arctic-station/`. Every wing is placed, sized and
joined here; wing builders take their numbers from this file and nothing else. Intent and look stay
in `places/arctic-station/brief.md` (including the user's corrections of 2026-12-06, which this plan
follows: wooden wall shelves along the library walls, no perpendicular bays; snow pressed flat and
grey against the glass; less cosy dressing; a desolate, slightly oppressive clear day; an understated
far room; white structure broken by ordinary coloured materials, never a seamless white "UFO"; living
quarters with domestic materials). Revised 2026-12-06 after a Codex critique: §10 lists what changed. Drawing: `docs/arctic-prep/master_plan.svg` (to scale,
eight panels, each with its own scale bar). The arithmetic was checked by a script (overlaps per level,
every threshold on both walls, every stair's rise against its level difference, walk times);
§7 gives the results.

**Conventions**
- Master frame: +X east, −Z north, +Y up, metres. Y = 0 is the surface floor (commons, library lower
  floor). The commons is centred on the origin.
- Room sizes are **interior** boxes (what `Room.size` means). Walls lie outside them. Two rooms that
  share a wall have interiors exactly one wall thickness apart; the plan names the owner of each wall.
- A threshold's position is the centre of the opening at floor level, on the mid-plane of the wall
  (on the shared face where two walls stand back to back). "Normal" is the direction of travel along
  the route.
- Angles in plan are measured counter-clockwise from +X (east) toward −Z (north), as seen from above.
  This matches Godot's `rotation_degrees.y`, so a node rotated by θ has its local +X pointing at bearing θ.
- Each wing scene is authored with **translation only** (no rotation) from its wing origin (table
  in §1), so local = master − origin. The far room is the one exception: it already exists in its own frame.
- Shared walls: `Room` builds n/s walls across the full outer width (they close the corners) and e/w
  walls across the interior depth only. The owner keeps the wall and cuts the opening; the other
  room lists that wall in `skip_walls`. Where a doorway passes through two walls back to back, the
  owner of the door also lays the threshold plate across both thicknesses.
- One owner per floor surface: where two kit pieces would both make a floor at the same height
  (vault floor and deck, cave reveal and airlock floor), the plan names which one keeps it.
- Walk times use the player's 2.4 m/s. On stairs the plan length is allowed 15 % extra.

## 1. Master frame and levels

| level | Y (m) | what is there |
|---|---|---|
| cavern floor | −23.00 | ice cavern floor; foot of the catwalk stair |
| cavern room | −21.64 | airlock 2 and cavern room (8 risers above the cavern floor) |
| catwalk | −18.50 | foot of the L-2 flights, airlock 1, catwalk (4.5 m above the cavern floor) |
| L-2 | −9.50 | L-2 hallway (ceiling −6.7) |
| L-1 | −6.00 | stair shaft foot, spine, bedroom, bath, gym, pantry, lounge, tunnel, observatory lobby |
| surface | 0.00 | commons, boot room, laundry, library lower floor, tower shaft floor, instrument hut |
| observatory / rail | +3.00 | observatory glass floor, rail-car floor, far room floor |
| gallery | +3.40 | library galleries, warm-room platform and arm, tower landing C2 |
| library vault | +5.40 / +8.40 | springing line / crown (raised from the sketch's +7.5: see decision D2) |
| observatory crown | +11.00 | top of the glass sphere |
| far ice cliff | +9.50 | crest of the ice cliff along the crevasse's north side, over the far room |
| tower room | +15.30 | glass room floor (ceiling +18.3). The sketch said +15; +15.3 puts a landing at +3.4 (D7) |

Wing origins (each wing scene is authored relative to its origin, translation only):

| wing scene (`places/arctic-station/wings/…`) | origin (master) | contains |
|---|---|---|
| `arrival.tscn` | (0, 0, 0) | approach dressing, boot room, guide rope, instrument hut, spawn |
| `commons.tscn` | (0, 0, 0) | commons (kitchen, coffee), laundry |
| `library.tscn` | (79.5, 0, 0) | main glass vault (whole 144 m), galleries, wall shelves, straight stairs, end cross-bridges |
| `library_centre.tscn` | (79.5, 0, 0) | platform over the crossing, warm-room arm and its plinth, horseshoe stair, kitchenette, sleeping corner |
| `tower.tscn` | (154.6, 0, 0) | shaft, wrap-around stair, glass room |
| `l1.tscn` | (0, −6, 0) | commons→L-1 shaft, spine, bedroom, bath, gym, pantry, lounge and light well, L-1→L-2 stair |
| `observatory.tscn` | (0, 0, −84) | tunnel, lobby, helix, drum, glass sphere, dock collar, landing A |
| `crossing.tscn` | (0, 0, −116) | crevasse with its north ice cliff, guideway, rail car, portal frame round the far room's face, car sounds |
| `far_room.tscn` (exists, v2) | (0, 3, −141.0) | unchanged; its `DockStub` (a stand-in for the car, with collision) must be removed in `place.tscn` (deleted, or freed/collision disabled by instance override), not merely hidden |
| `cavern.tscn` | (−112, −23, −6.2) | L-2 hallway, flights, airlock 1, cavern, catwalks, ladders, airlock 2, cavern room |

The global `Weather` and `Snowfield` live in `place.tscn` (one each).
**Snowfield** origin (60, 0, −10), `size` 220 (walkable square x −50..170, z −120..100), `cell` 2.0.
`flat_areas` (local = master − origin) under every surface footprint in §7 plus 3 m.
**Kit addition (required): `holes`** on `Snowfield`, an Array of Rect2 in local XZ where the walkable
mesh, its collision and the far skirt are all left out, cut with straight edges (today it can only
flatten). Holes, in master XZ:
- the crevasse's rim rectangle, x −130..130, z −182..−86 (copy it from the crevasse's `rim_rect()`,
  see §2.8; never retype it by hand after changing crevasse parameters);
- the S1 shaft, x 4.25..7.15, z −12.85..−5.15 (interior grown 0.15, so the edge lies under its walls);
- the light well, x −6.6..−3.4, z −12.3..−9.1 (edge under the lantern's 0.5 m solid kerb);
- the observatory drum's square concrete footing, x −1.9..1.9, z −83.9..−80.1 (footing box x −2..2,
  z −84..−80, Y −0.6..+0.25, hollowed by the drum).
**Outdoor bounds.** The walkable outdoors is x −45..45, z −20..75 (arrival, boot room, hut, the
commons' roof area and the library's west end). Its edge is a line of flagged marker poles every 8 m
with a sagging rope, and a thin invisible wall. The boundary never enters a building: at x 45 it
stops against the library's glass on each side (z ≤ −4.2 and z ≥ 4.2) and the vault itself closes the
gap. Nobody reaches the crevasse on foot.

## 2. Wings

### 2.1 Arrival exterior and boot room (`arrival`)
- **Approach.** Spawn at (14, 0, 62), facing bearing ≈ 102° (toward the boot-room door at (2.6, 0, 9.6)):
  53.6 m, 22 s on foot through the blizzard. Old footprints lead to the door, half filled in.
- **Boot room.** Interior x 1.5..5.5, z 5.3..9.3 (4.0 × 4.0), floor 0, ceiling 2.7, walls 0.3; it
  projects south from the commons' south wall (it lists `skip_walls = "n"`; the commons owns that wall).
  Exterior door in the south wall at x 2.6 (1.0 × 2.1, insulated, hinged), with a caged lamp above it.
  Window in the south wall at x 4.6 (1.2 w × 1.0 h, sill 0.9), frosted on its lower half, with a
  small lamp left on in it, so the boot room's light is what you see from the snow.
  Inside: bench, coat hooks, boots, gloves drying, the guide-rope reel by the door.
  **On entering** from the storm: a small warm-white room, the door closing behind you on the wind,
  wet snow on the mat, and through the open inner door the commons.
- **Instrument hut.** Interior x −31.5..−28.5, z 43.5..46.5 (3 × 3), floor 0, ceiling 2.4. Door in
  its north wall at (−30, 0, 43.4), facing the base. One small window. Inside: a logger rack, a
  thermometer screen bracket, a stool, a clipboard. Mast and anemometer on the roof.
- **Guide rope.** From a post beside the boot-room door at (2.6, 1.0, 10.6) to a post beside the hut door
  at (−30.0, 1.0, 42.4): 45.5 m, posts every 4 m at 1.0 m, rope sagging between them. 19 s each way.
- **What you see arriving** (concept `r2-arrival-1`): bearing north, through blowing snow, first the
  lamp over the door and the lit window, then the boot-room facade with the commons to its left
  (west, the weather mast on its roof) and to the right (east) the library's glass vault running
  away into the storm, glowing, its lower glass drifted over (snow at +3.0 on both sides).

### 2.2 Commons (`commons`)
- Interior x −7..7, z −5..5 (14 × 10), floor 0, ceiling 3.2, walls 0.3 (outer faces ±7.3, ±5.3).
  Origin (Room) at (0, 0, 0). Openings: east wall → library (1.8 × 2.4, open, z 0); south wall →
  boot room (x 3.5, hinged); west wall → laundry (z 2.5, hinged); north wall → L-1 stair shaft
  (x 5.7, 1.1 × 2.1, hinged). Windows: south wall at x −5.5 and −2.5, west wall at z −2.5 (sill 0.9).
- Layout: kitchen run along the north wall from x −7 to −1 (sink under no window: the north side is
  buried), dining table in the middle, coffee corner (counter, moka pot, kettle, two mugs) by the
  library door in the north-east, two plain chairs by the south windows. Domestic, not station
  fit-out (brief, 2026-12-06): painted plaster walls in a real colour, timber floor, ordinary kitchen
  units and light fittings, a curtain at each window; the white steel structure shows at the edges.
- **On entering** from the boot room: a long low white room, the kitchen opposite, the open doorway
  to the library on the right with the vault's light coming through it.
- **Laundry.** Interior x −11.3..−7.3, z 0.5..4.5 (4 × 4), ceiling 2.7, `skip_walls = "e"` (commons
  owns the shared wall). Washer, dryer, basket, drying rack, a shelf of folded textiles.

### 2.3 Library trunk (`library`)
- **Vault.** `GlassVault`, origin (79.5, 0, 0), `rotation_degrees.y = 90` (its local north end becomes
  west, its local "e" side becomes north). `length` 144.0 (interior x 7.5..151.5), `width` 8.0
  (z −4..4), `wall_height` 5.4, `rise` 3.0 (crown +8.4), `rib_spacing` 1.5, `column_every` 3 (a
  column every 4.5 m, at x = 7.5 + 4.5k), `transoms` [3.3]. West end (local `end_n`) `solid`, 0.2
  thick (x 7.3..7.5), `end_doors` [{w 1.8, h 2.4, at 0}] (floor-based, well below the eaves, so the
  kit handles it). East end (local `end_s`) **`open`**: `end_doors` are floor-based cuts clamped below
  the eaves, and the gallery doorway T23 (sill +3.4, head +5.6) rises above the springing (+5.4), so
  the library wing authors the east end wall itself: a `CSGPolygon3D` of the vault's end profile,
  extruded 0.2 (x 151.5..151.7), with `use_collision`, minus two boxes: T22 (z −0.5..0.5, Y 0..2.2)
  and T23 (z −2.525..−1.525, Y 3.4..5.6). Both doorways sit far below the arch there (the arch is
  above +7.5 at |z| 2.5). A sill-aware `end_doors` in the kit is the alternative. `crossings`:
  `[{"at": 0.0, "side": "e", "width": 8.0, "wall_height": 5.4, "rise": 3.0, "groin": true}]` (the arm
  in this vault's frame). `snow_height` 3.0 on both sides, pressed flat (see risk R9).
  Floor: warm pale birch or linoleum, not grey concrete.
- **Lower floor (0 to +3.15).** Wooden wall shelving against the glass in runs, with glazed gaps where
  the snow shows: per 4.5 m bay, column 0.28, `ShelfRun` 2.85 m (3 bays of 0.95) × 2.3 h × 0.32 deep,
  then a 1.37 m gap of bare glass. Thirteen runs per side per half: x 7.5..67.5 and 91.5..151.5
  (the shelves stop in the crossing zone x 67.5..91.5). Shelf faces at |z| 3.68: 7.36 m between them.
  Reading tables and a few chairs sit in the central floor and in the glazed gaps (keep chairs few).
  The shelves are wood, a warmer and darker wood than the base's pale birch ply: the library's
  own character against white steel.
- **Galleries (+3.4).** Two `Walkway`s per half, deck 1.5 deep (|z| 2.5..4.0), x 7.5..75.5 and
  83.5..151.5, `legs = ""` (the kit spreads legs evenly over the length, which would miss the column
  lines), brackets on the glass side, balusters. The inner edge is carried on explicit posts (white
  steel 0.08 square, the kit's leg look) at |z| 2.55 on the column lines x = 7.5 + 4.5k: k = 1..14
  (x 12.0..70.5) and k = 18..31 (x 88.5..147.0). k = 15 and 17 are left out because the platform's
  corner columns stand at x 75.5 and 83.5. Wall shelves on the glass side, 0.32 deep × 1.9 h (+3.4..+5.3),
  continuous except a 1.37 m gap every third bay. At those gaps you see out at eye height over the top
  of the drift to the snowfield. Gallery shelves also stop at x 67.5 and 91.5. Cross-bridges 1.5 wide
  at both ends: x 7.5..9.0 and 150.0..151.5, spanning z −2.5..2.5 to join the two galleries (the east
  one also reaches the tower doorway T23).
- **Library ladders (2, usable).** The brief asks for ladders between floors. Fixed steel `ladder.gd`,
  `height` 3.4, against the gallery's inner edge mid-bay: (54.75, 0, −2.32) rotation 0 to the north
  gallery, and (104.25, 0, 2.32) rotation 180 to the south gallery, each with a 0.6 m gap in the
  gallery's inner railing. They are never the only way up. Wooden rolling ladders on the shelves are
  dressing only.
- **Straight stairs (2)** between floor and gallery (S7, §4.4): west half on the south side, east half
  on the north side.
- **On entering** from the commons: the vault opens 8 m wide and 8.4 m high and runs away 144 m. The
  galleries are overhead on both sides, and wooden shelves line the walls, with grey compacted snow
  pressed against the glass in the gaps between them. Daylight comes only from the vault. Far off you
  see the warm platform crossing the nave and, beyond it, the tower door.

### 2.4 Library centre: warm room, horseshoe, arm (`library_centre`)
- **Platform** (deck at +3.4, underside +3.0): one CSG slab x 75.5..83.5, z −18.0..+4.0, Y 3.0..3.4,
  birch on top. It is the only floor at +3.4 in the centre: over the crossing (z −4..4) it is carried
  on four white columns at (75.5 / 83.5, ±2.5); north of z −4 it sits on the plinth. The galleries enter it at all four corners (x 75.5 and
  83.5, |z| 2.5..4.0). Its west edge between the stair tops and its east edge between the
  gallery entries have railings. Through them you look down both halves of the library.
- **Arm.** `GlassVault` origin (79.5, 3.4, −9.0), no rotation, `length` 18.0 (its south end on the main
  axis, z 0..−18), `width` 8.0, `wall_height` 2.0, `rise` 3.0 (crown +8.4, the same as the main vault: a
  true groin), `end_s = "open"`, `end_n = "glazed"`, **`has_floor = false`** (the platform slab is the
  floor), `crossings` `[{"at": 9.0, "side": "ew",
  "width": 8.0, "wall_height": 2.0, "rise": 3.0, "groin": false}]`. Its floor exists only north of
  the main glass, so the room's floor is x 75.5..83.5, z −4..−18 at +3.4, 14 m north into the snow.
  Snow 1.0 up its sides and 1.2 at its north end (the deepest drift, +4.6).
  **Plinth** under it: a solid block x 75.5..83.5, z −4.0..−18.25, Y 0..3.0 (up to the slab's
  underside, so no two faces share +3.4). Its south face, at the
  main vault's north glass line, is the north wall of the space under the platform. Panel it white and
  hang a long whiteboard of maths on it. The main vault's north glass there is cut by the crossing or
  hidden behind this face.
- **Furniture** (from `r3-centre-room-2`, fewer and plainer): kitchenette island 1.6 × 0.8 × 0.9 at
  (78.4, 3.4, −6.0), with a kettle, sink and two mugs; two chairs and a low table at about (80.5, 3.4,
  −10.5); one floor lamp. **Sleeping corner** at the north-east corner (x 80.8..83.1, z −17.9..−16.6):
  sleeping bag along the north glass, pillows propped round it, a folded blanket, a lamp, a glass of
  water, a book.
- **Horseshoe** (S8, §4.5): two J-shaped flights from the platform's west edge (tops at z ±1.7) that
  meet at one landing on the axis at x ≈ 69.9..71.6.
- **Under the platform:** the aisle passes beneath with 3.0 m clear, through the middle of the
  horseshoe (2.18 m between the stair legs) and along both side passages under the galleries.
- **On arriving** up the horseshoe: you come out onto a warm plain floor at gallery height, with the
  library running away to both ends, and the arm opening north to a wall of snow and the sleeping
  corner against it.

### 2.5 Tower (`tower`)
- **Shaft** interior x 151.95..157.25, z −2.65..2.65 (5.3 × 5.3), floor 0, up to +15.3, walls 0.25
  (its west wall stands back to back with the library's east end wall; each cuts the two doorways).
  Narrow slit windows. Wrap-around stair (S9, §4.6).
- **Glass room** interior x 151.1..158.1, z −3.5..3.5 (7 × 7), floor +15.3, ceiling 3.0 (+18.3),
  centred over the shaft and overhanging it by 0.85 m on each side. Glazed all round, sill 0.9 to head 2.7,
  solid roof, mast on top. The stair arrives through a floor opening along its east side (T29,
  §4.6). The room's floor is a CSG slab (`has_floor = false` on the room; the shaft Room has
  `has_ceiling = false`). Desk along the
  west glass facing down the library: weather radio (playing), two flat monitors with weather plots,
  a chair, a mug.
- **On arriving:** the whole station below you to the west. The library's vault runs away 144 m,
  with the warm room's arm sticking out of it, the commons beyond. Farther off are the observatory
  sphere and the dark line of the crevasse at the foot of the ice cliff, and on clear days the
  snowfield to the horizon.

### 2.6 L-1 (`l1`), floor −6.0
All rooms have walls 0.3 and floor −6.0. Lightbox "windows" (backlit panels) in the bedroom and gym:
these rooms try not to feel underground. Bedroom, bath and lounge are domestic (painted plaster in a
real colour, timber or carpet, tiles in the bath, ordinary doors and fittings); spine, gym and pantry
are station: white steel and panels broken by grey felt, rubber, galvanised steel. Wall ownership:
the spine owns its north, south and west walls (gym, bedroom, bath, pantry and lounge skip the wall
they share with it); the shaft owns x 4.1..4.4 (spine skips "e"); the gym owns the wall it shares with
the bedroom (bedroom skips "w").
- **Commons → L-1 shaft** interior x 4.4..7.0, z −12.7..−5.3, Y −6..+3.2: a dog-leg stair (S1,
  §4.1) outside the commons' footprint, so no floor slab is cut. Built as two Rooms: `ShaftLower` (Y −6..0,
  all walls, no ceiling) and `ShaftUpper` (Y 0..3.2, `skip_walls = "s"` because the commons owns
  that wall, `has_floor = false`; the top landing is a CSG slab).
- **Spine** x −12.0..4.1, z −7.4..−5.0 (16.1 × 2.4), ceiling 3.0. `skip_walls = "e"` (the shaft
  owns that wall). Doors off it: bedroom, bath, gym (south); pantry, lounge, tunnel (north); the
  L-2 stair (west end).
- **Bedroom** x −4.0..2.0, z −4.7..0.3 (6 × 5), ceiling 3.0: the user's real bedroom. Bed, wardrobe,
  bedside lamp, a lightbox window. Door to the bath in its east wall.
- **Bathroom** x 2.3..4.1, z −4.7..−0.7 (1.8 × 4.0), ceiling 2.6: shower at the far end, basin, WC.
  It is narrowed so its north side lies wholly under the spine's south wall (the spine owns it; the
  bath skips "n"); its west side is the bedroom's east wall (bath skips "w").
- **Gym** x −12.0..−4.3, z −4.7..1.3 (7.7 × 6), ceiling 3.2: treadmill, exercise bike, bench,
  kettlebells, a mirror, a lightbox window.
- **Pantry / stores** x 1.5..3.8, z −10.7..−7.7 (2.3 × 3), ceiling 2.6: steel shelving, tins,
  sacks, labelled boxes.
- **Lounge** x −8.0..−2.0, z −13.7..−7.7 (6 × 6), ceiling 3.0, under a 3 × 3 **light well**
  (x −6.5..−3.5, z −12.2..−9.2) that rises from the ceiling at −3.0 to a glazed lantern 1.2 m
  above the snow. Sofa, armchair, rug and plants in the daylight pool. It is the one L-1 room
  that sees the sky.
- **L-1 → L-2 stair** in an enclosure x −17.9..−12.3, z −6.8..−5.6, Y −9.5..−3.0 (S2, §4.3).
- **On arriving** at the foot of S1: a calm white corridor with lit doorways, the lounge's daylight
  spilling into the spine on the right, and to the left the mouth of the long tunnel.

### 2.7 Tunnel and observatory (`observatory`)
- **Tunnel** x −1.2..1.2, z −78.7..−7.7 (2.4 wide, 71.0 long), floor −6, ceiling 2.8. White ribbed
  panels, a light every 6 m. Halfway, at z −43, an alcove on the east side with a bench and a glazed
  panel onto raw ice (remedy for length, §6).
- **Lobby** x −3..3, z −85..−79 (6 × 6), floor −6, ceiling 3.0. The helix (S6) stands free in its
  middle, centre (0, −82). The lobby ceiling has a round opening r 1.45 there.
- **Drum**: a cylinder, inner r 1.45, wall 0.25, from −3.0 to +3.0, centre (0, −82). Its top is the floor
  hatch. Between the snow (0) and the sphere's bottom (+1.0) it is the visible stem, rising out of a
  square concrete footing x −2..2, z −84..−80, Y −0.6..+0.25 (the snowfield's hole lies inside it).
- **Sphere**: R 5.0, centre (0, 6.0, −84): bottom +1.0 (1 m above the snow), crown +11.0. The glass
  floor is the chord at +3.0, 2.0 above the bottom, so the floor is Ø 8.0 (z −88..−80). Snow is
  visible 1–3 m beneath through the floor and the glass bottom cap. White steel meridian ribs and
  rings; four raking struts from the floor rim to footings in the snow. The hatch is offset 2.0 m
  south of the sphere's centre, which leaves a clear floor 4.3 m deep on the north (crevasse) side
  and 1.76 m strips beside the hatch to walk round it. Furniture: one reading chair facing north,
  a side table, a lamp, a small rug.
- **Dock collar** interior x −1.0..2.2, z −87.6..−89.8, Y +3.0..+5.6: a white steel vestibule that
  pierces the sphere's glass on the north side. Landing A (`airlock_door`, locked, `auto_close = 0`)
  sits in its north wall (z −89.8..−90.0) at x 0, on the car's axis. Its leaf slides east: open, it
  reaches x 0 + 0.65 + 1.42 = 2.07, inside the 2.2 of solid wall east of the door (0.13 spare), so the
  collar is off-centre (1.0 west of the door, 2.2 east). The car's A end parks against that wall's
  outer face (z −90.0).
- **On arriving** up the helix: you come out through the railing gap on the hatch's north-east side
  into glass on every side. Under your feet is the snow 2–3 m down; north, 3 m past the floor's
  edge, is the crevasse lip and across it the ice cliff, with the guideway running out to its portal.
  South, small across 80 m of snow, is the base.

### 2.8 Crossing: crevasse, north ice cliff, guideway, rail car (`crossing`)
- **Crevasse**: `IceCrevasse` at (0, 0, −116), long axis X, `length` 260, `width` 50 (lips at
  z ≈ −91 and −141), `depth` 45, `zigzag` 0 and `width_variation` 2 (lips within ±1 m of nominal,
  risk R3), `rim_width` 3. Today `rim_extent()` = 25 + 2 + 0 + 3 = 30, so the south rim ends at z −86,
  clear of the drum footing (z −84).
- **North ice cliff (kit addition to `ice_crevasse.gd`, default off):** `ridge_height` 9.5 raises the
  north side: the fluted north wall continues straight up from the lip to +9.5, then a plateau
  `ridge_plateau` 14 m deep (falling back gently, so the crest is its highest line), then a snow back
  slope `ridge_back` 25 m down to 0, i.e. to z ≈ −182. Full crevasse length at full height, and at each
  pinched end it wraps round the crevasse's tip (curving south over its last 30 m, still at +9.5)
  before falling away, so no sight line from below +9.5 reaches far-bank ground anywhere. A new `rim_rect()` returns the whole
  rectangle the crevasse owns (x −130..130, z −182..−86 here) for the snowfield's hole.
  `portals`: rectangles on the north face where the ice is cut back to a flat plane at a given z; here
  one, x −2.6..5.6, Y −1.5..+7.0, plane z −141.0, for the far room's face and the guideway's end
  bearing. The crossing wing lines it with a steel portal frame and a concrete headwall round the far
  room's south wall (which is its own, unchanged). The cliff hides the whole far bank from the car,
  the observatory and the arrival (all eyes below +9.5); the tower (eye +16.9) sees over it to a
  plateau with nothing on it.
- **Guideway** (rail-head section, panel 6): the car's bogies hang to +2.555 (car floor +3.0, bogie
  centres at local (±0.88, −0.27, ±0.98), 0.35 tall). Two rails at x ±0.88, head at +2.555; each on a
  white box girder |x| 0.68..1.08, top +2.405, 2.5 deep (bottom −0.1); the slot between the girders
  (|x| < 0.68) stays open, with only cross-frames every 6 m, so the car's floor glass looks straight
  down into the crevasse. A truss under each girder (in its own plane, so the slot stays clear) makes
  it visibly over-engineered; its depth is the builder's call (R15). Near end on an A-frame pylon at
  z ≈ −90.5; far end on a bearing in the portal at z −141.0.
- **Rail car**: `assets/shared/props/rail_car.tscn` (cabin 2.36 × 3.61, half-length 1.805; A gate at its
  +Z end, B at −Z). Origin start (0, 3.0, −91.805) (A end at z −90.0), `travel` (0, 0, −47.39) (B end
  at z −141.0, origin −139.195), `duration` 120 (mean 0.395 m/s, sine eased). `landing_a` = the
  collar door; `landing_b` empty: the B gate opens straight into the far room's doorway (the far room
  is the dock; the car only moves with the player inside it, so that doorway is never open onto the
  drop while anyone is in the room). End bulkheads opaque; side glazing stops at least 0.8 m short of
  each end (opaque posts if the prop's glass runs further, on a copy or an optional property); glazed
  floor panels between the bearers.
- **Car sounds** (the prop has none): an `AudioStreamPlayer3D` riding with the car (child of a node
  that follows it), playing a motor hum loop and a slow wheel-joint rhythm while it moves
  (`departed` → play, `arrived` → stop), and a louder exterior wind loop in the cabin.
- **During the ride:** see §5.

### 2.9 Far room (`far_room`, exists, v2)
Instance at (0, 3.0, −141.0), no rotation: its origin is the dock doorway's threshold on the outer face
of its south wall, which is the docking plane where the car's B end stops. Interior x −1.8..4.8,
z −146.6..−141.2 (6.6 × 5.4), floor +3.0, ceiling +6.2 (roof about +6.4, so the cliff's +9.5 gives
3.1 m of cover). The 1.8 × 2.2 doorway is at x 0 in the 0.2 m south wall (z −141.0..−141.2); the room
runs east of the car's axis. No other change: remove its `DockStub` (a collidable car stand-in that would sit inside the real car: delete it or disable its collision, not just hide it) and
renumber its waypoints by instance override in `place.tscn` (§8). **On arriving:** the car's gate
opens on an ordinary landing, finished a little too well (lino, birch trim, a bench, a radiator).
Understated on purpose: the journey carries the weight. It is windowless and buried, so the sky
advances here (§5).

### 2.10 L-2, cavern approach, cavern, cavern room (`cavern`)
- **L-2 hallway** x −68.2..−18.2, z −7.2..−5.2 (50 × 2.0), floor −9.5, ceiling 2.8, running due west.
  Owns the wall at its east end (cuts T10).
- **Flights down** (S3, §4.3), continuing west in the same 2.0-wide hall with a stepped ceiling,
  x −68.2..−85.48, then a bottom landing x −85.48..−87.2 at −18.5.
- **Airlock 1**: chamber x −89.8..−87.4 (2.4 long), z −7.2..−4.0 (3.2 wide, off-centre: 1.0 north of
  the door line z −6.2 and 2.2 south of it, because each leaf slides south and reaches 2.07 from the
  door's centre), floor −18.5, ceiling 2.8, walls 0.2; it owns both end walls (the bottom landing
  skips "w"). An interlocked pair of `airlock_door`s at x −87.3 and x −89.9. The inner face is flush
  with the cavern's east wall plane, x −90.0.
- **Ice cavern**: `IceCave` origin (−112, −23, −6.2) (the wing origin), `size` (44, 14, 36):
  interior x −134..−90, z −24.2..11.8, floor −23, crown about −9 (9 m of ice above it). Openings:
  `{"wall": "e", "at": 0.0, "sill": 4.5, "w": 2.0, "h": 2.8, "depth": 0.2, "margin": 2.5}` (airlock 1)
  and `{"wall": "n", "at": 0.0, "sill": 1.36, "w": 2.0, "h": 2.8, "depth": 0.2, "margin": 2.5}`
  (airlock 2). Each hole lies inside its chamber's end wall (outer faces z −7.4..−3.8 and
  x −113.2..−109.6), and each `depth` equals that wall's thickness, so the reveal's walkable floor is
  the threshold and the chamber's floor stops at the wall's inner face: one floor owner each. Flat spots
  under every stair foot, ladder foot and catwalk leg. Big enough to echo (44 × 36 × 14), small
  enough that the walls stay in view.
- **Catwalk system** (deck −18.5, 4.5 above the floor, grating, legs every 4 m): pier C1 1.4 wide
  from the door due west x −90..−104 on z −6.2, platform P1 x −104..−107, z −7.7..−4.7, then stair
  S4 west to the floor (foot x −115.48). Branch C2 from P1 south along x −105.5 to z +6.0, over
  the crystal clusters, with ladder L1 at its end. Branch C3 (1.2 wide, x −93.0..−91.8) from C1's
  north edge (z −6.9, a railing gap in C1) north to z −20.0 (13.1 m), with ladder L2 at its end. It
  stands 1.8 m off the east wall plane because the shell's `relief` (1.3) can bulge that far; the
  builder checks at least 0.3 m clear along its length in the plan and shots, and nudges C3 or `seed`.
  Ice formations: crystal clusters south-west, column cascades along the south wall, a
  terrace below C3 with steel steps (0.9 m terraces need steel steps: the player can't climb them).
- **Airlock 2** in the north wall at x −112: chamber z −24.4..−26.7, x −113.0..−109.8 (1.0 west of
  the door, 2.2 east; leaves slide east), floor −21.64, reached from the floor by steps S5 onto a steel
  landing x −113.5..−110.5, z −24.2..−22.2. It owns its south wall (inner leaf, T13); its north wall
  is the cavern room's south wall (T14, cavern room owns it, airlock skips "n").
- **Cavern room** x −116..−108, z −33..−27 (8 × 6), floor −21.64, ceiling 3.6: the second
  "opening unto grandeur, stifled and made passable" room. Understated, like the far room v2 (the
  user found a panelled-over grand doorway and a stair to nowhere too on the nose): warm-enough,
  plain, a little too large for what is in it (a chair, a lamp, a radiator). No symbolic props.
- **On arriving** through airlock 1: you step out onto a steel grating 4.5 m above a white ice
  floor, in a carved hall 44 m across with lamps on stands, blue only deep in the cracks, your breath
  showing, and across the floor the second door on its little steel landing.

## 3. Interface table

Every shared threshold, in master coordinates (floor level, wall mid-plane or shared face).
"Normal" is the direction of travel along the route: +X east, −X west, +Z south, −Z north.
The script checked that each one lies within the wall band of both spaces it joins and fits
inside both walls' extents.

| id | joins (from → to) | centre (x, y, z) | normal | clear w × h | cut by (owner) | door |
|---|---|---|---|---|---|---|
| T1 | outside → boot room | (2.6, 0, 9.45) | −Z | 1.0 × 2.1 | boot S wall (arrival) | hinged, insulated exterior |
| T2 | commons → boot room | (3.5, 0, 5.15) | +Z | 0.9 × 2.1 | commons S wall (commons) | hinged |
| T3 | commons → laundry | (−7.15, 0, 2.5) | −X | 0.9 × 2.1 | commons W wall (commons) | hinged |
| T4 | commons → library | (7.3, 0, 0) shared face | +X | 1.8 × 2.4 | commons E wall (commons) and library W end wall (library) | open |
| T5 | commons → L-1 shaft top landing | (5.7, 0, −5.15) | −Z | 1.1 × 2.1 | commons N wall (commons) | hinged |
| T6 | shaft bottom landing → spine | (4.25, −6, −5.95) | −X | 1.1 × 2.2 | ShaftLower W wall (l1) | open |
| T7 | spine → tunnel | (0, −6, −7.55) | −Z | 2.0 × 2.4 | spine N wall (l1); tunnel `skip_walls` "s" | open |
| T8a–e | spine → bedroom / bath / gym / pantry / lounge | (−1.0, −6, −4.85) / (3.2, −6, −4.85) / (−8.0, −6, −4.85) / (2.65, −6, −7.55) / (−5.0, −6, −7.55) | ±Z | 0.9, 0.8, 1.2, 0.9, 1.6 × 2.1–2.4 | spine S and N walls (l1) | domestic hinged (gym, lounge open) |
| T8f | bedroom → bath | (2.15, −6, −3.2) | +X | 0.8 × 2.1 | bedroom E wall (l1); bath skips "w" | domestic hinged |
| T9 | spine → L-1/L-2 stair top | (−12.15, −6, −6.2) | −X | 1.2 × 2.2 | spine W wall (l1) | open |
| T10 | L-1/L-2 stair foot → L-2 hallway | (−18.05, −9.5, −6.2) | −X | 1.2 × 2.4 | hallway E wall (cavern); enclosure `skip_walls` "w" | open |
| T11 | L-2 bottom landing → airlock 1 | (−87.3, −18.5, −6.2) | −X | rough opening 1.37 × 2.29 (clear aperture a little less, between the jambs) | airlock E wall (cavern); landing skips "w" | `airlock_door`, slides south, interlocked with T12 |
| T12 | airlock 1 → cavern catwalk | (−89.9, −18.5, −6.2) | −X | as T11; ice hole 2.0 × 2.8 | airlock W wall, flush with the IceCave E wall plane x −90 (cavern); the reveal's floor is the threshold | `airlock_door`, slides south, interlocked with T11 |
| T13 | cavern steel landing → airlock 2 | (−112.0, −21.64, −24.3) | −Z | as T11; ice hole 2.0 × 2.8 | airlock S wall, flush with the IceCave N wall plane z −24.2 (cavern) | `airlock_door`, slides east, interlocked with T14 |
| T14 | airlock 2 → cavern room | (−112.0, −21.64, −26.85) | −Z | as T11 | cavern room S wall (cavern); airlock skips "n" | `airlock_door`, slides east, interlocked with T13 |
| T15 | tunnel → observatory lobby | (0, −6, −78.85) | −Z | 2.0 × 2.4 | lobby S wall (observatory) | open |
| T16 | lobby → drum (stair passes up) | round, r 1.45, centre (0, −3.0, −82) | +Y | Ø 2.9 | lobby ceiling slab (observatory) | none (stair passes through) |
| T17 | drum → sphere floor (hatch) | round, r 1.45, centre (0, 3.0, −82); railing gap bearings 15°–55° | +Y, exit NE | gap 1.0 | glass floor (observatory) | none; railing round the hatch |
| T18 | sphere → dock collar | collar interior x −1.0..2.2, z −87.6..−89.8, through the glass | −Z | 3.2 × 2.6 | sphere glass cut by the collar box (observatory) | open |
| T19 | collar → rail car (A end) | (0, 3.0, −89.9) | −Z | rough opening 1.37 × 2.29 | collar N wall (observatory) | `airlock_door` as `landing_a`, locked, `auto_close` 0, slides east |
| T21 | rail car (B gate) → far room | (0, 3.0, −141.1); car B end on the plane z −141.0 | −Z | 1.8 × 2.2 | far room S wall (far_room, existing, unchanged) | open doorway; the car's B gate is the door |
| T22 | library (floor) → tower shaft | (151.7, 0, 0) shared face | +X | 1.0 × 2.2 | library E end wall (library) and shaft W wall (tower) | open |
| T23 | library E cross-bridge (+3.4) → tower landing C2 | (151.7, 3.4, −2.025) shared face | +X | 1.0 × 2.2 | library: authored east end wall (vault end `open`); tower: shaft W wall | open; C2 extends west as a 1.0 × 0.45 deck plate x 151.5..151.95 through both walls (tower owns it, and the floor plate of T22) |
| T24a–d | galleries → platform | x 75.5 (W) and 83.5 (E), z ±3.25, y 3.4 | ±X | 1.5 × open | platform edge (library_centre); gallery decks end there (library) | open |
| T25 | horseshoe tops → platform | (75.5, 3.4, ±1.7) | +X | 1.1 | platform W edge railing gaps (library_centre) | open |
| T26 | outside → instrument hut | (−30.0, 0, 43.4) | +Z | 0.8 × 2.0 | hut N wall (arrival) | hinged, insulated exterior |
| T27 | arm ↔ main vault (groin) | x 75.5..83.5 at z −4.0, y 3.4..8.4 | −Z | 8.0 × vault | main vault owns the groin (`groin: true`) | open |
| T28 | lounge → light well | 3 × 3, centre (−5.0, −3.0, −10.7) | +Y | 3.0 × 3.0 | lounge ceiling (l1) | none (glazed lantern at the surface) |
| T29 | tower shaft → glass room | slab opening at +15.3 over F9 and C8: x 156.0..157.25, z −1.4..2.65, plus x 154.7..156.0, z 1.4..2.65; C9 (x 156.0..157.25, z −2.65..−1.4) stays as floor | +Y, exit north onto C9 | (see §4.6) | room floor CSG slab (tower) | none; railing round the opening except its north edge (the exit) |

## 4. Vertical connections (dimensioned)

Kit conventions used: `Stairs` and `SteelStairs` have their origin at the centre of the foot of the
first step, climb toward local −Z, `run` = risers × going, and the last tread is flush with the
upper landing. `rotation_degrees.y` = 0 climbs north, 90 west, 180 south, −90 east.
`CurvedStairs` has its origin at the arc centre and its first edge on local +X, and turns CCW (or CW
with `mirror`, starting on local −X). Inner-rail slope limit from its header: rise / (sweep_rad ×
(r_i + 0.3)) < 0.84.

### 4.1 Commons → L-1 (S1): dog-leg in its own shaft (panel 2)
- Rise 0 → −6.0 = 6.0 m = 34 risers × 0.1765 (6.0 / 34). Two flights of 17 (3.0 m each), going 0.28
  (2R + G = 0.633), run 17 × 0.28 = 4.76 per flight. Clear width 1.2 each, 0.2 well between them
  (shaft interior 2.6 = 1.2 + 0.2 + 1.2).
- Shaft interior x 4.4..7.0, z −12.7..−5.3. Length check: top landing 1.3 + flight 4.76 + half
  landing 1.34 = 7.40 = 12.7 − 5.3 ✓.
- Top landing x 4.4..7.0, z −6.6..−5.3, Y 0 (CSG slab 0.3, underside −0.3); entered from T5.
- Flight A (east half, x 5.8..7.0) descends north: `Stairs` origin (6.4, −3.0, −11.36),
  rotation 180, rise 3.0, run 4.76, width 1.2. Its top tread is flush with the top landing at z −6.6.
- Half landing x 4.4..7.0, z −12.7..−11.36, Y −3.0.
- Flight B (west half, x 4.4..5.6) descends south: `Stairs` origin (5.0, −6.0, −6.6), rotation 0,
  rise 3.0, run 4.76. Its top tread is flush with the half landing at z −11.36.
- Bottom landing x 4.4..7.0, z −6.6..−5.3, Y −6.0, directly below the top landing; exit west through T6.
- **Slab openings:** none. The shaft is outside the commons footprint and the top landing is the
  only slab at Y 0 inside the shaft. **Headroom:** bottom landing 5.7 (to the top landing's underside);
  nothing passes over either flight; the half landing is open to the shaft roof (+3.5).

### 4.2 L-1 → tunnel → observatory, and the rail dock (panel 6)
- Tunnel floor −6.0 for 71.0 m (z −7.7 → −78.7), then the lobby (floor −6.0, ceiling −3.0).
- **Helix (S6)**: rise −6.0 → +3.0 = 9.0 m = 51 risers × 0.17647. `CurvedStairs`, centre (0, ·, −82),
  `inner_radius` 0.35, `width` 1.0 (outer 1.35, inside the drum's inner radius 1.45), walking line r 0.85,
  19 risers per turn: going 2π × 0.85 / 19 = 0.281 (2R + G = 0.634), rise per turn 19 × 0.17647 = 3.353.
  Total sweep 51 × 360 / 19 = 966.3°. Developed run at the walking line 0.85 × 966.3° in radians = **14.34 m**.
  Inner-rail slope 3.353 / (2π × 0.65) = 0.821 < 0.84 ✓. The kit caps `sweep` at 270°, so four nodes,
  stacked (not mirrored, so they climb CCW):

  | node | position (x, y, z) | `rotation_degrees.y` | risers | `rise` | `sweep` |
  |---|---|---|---|---|---|
  | H1 | (0, −6.0000, −82) | 113.68 | 13 | 2.2941 | 246.32 |
  | H2 | (0, −3.7059, −82) | 0.00 | 13 | 2.2941 | 246.32 |
  | H3 | (0, −1.4118, −82) | 246.32 | 13 | 2.2941 | 246.32 |
  | H4 | (0, +0.8824, −82) | 132.63 | 12 | 2.1176 | 227.37 |

  H4 ends at bearing 0° (due east of the drum centre) at +3.0, heading north. A flat top landing
  sector at +3.0 runs from bearing 0° to 60° (r 0.35..1.45), past the end of the railing gap. The hatch railing (1.05 high, all round
  r 1.45) has its gap between bearings 15° and 55° (a 0.99 m chord), so you step out north-east onto the
  floor, 1.6 m from the sphere's axis.
- **Headroom:** one turn above is 3.353 m; less the 0.28 stringer and tread that leaves 3.07 ✓. In the
  lobby you reach the first tread (bearing 113.7°) from the clockwise side. The first turn's end is
  above you there, its underside about −3.1, so 2.9 clear ✓. The lobby ceiling's hole (r 1.45) is
  outside the stair's outer radius (1.35), so nobody on the stair passes under the slab.
- **Slab openings:** the lobby ceiling at −3.0 (round, r 1.45, T16) and the glass floor at +3.0
  (round, r 1.45, T17). Between them the drum (inner r 1.45, wall 0.25) runs from −3.0 to +3.0;
  above ground (0 to +1.0) it is the pedestal's stem.
- **Sphere arithmetic:** R 5.0, centre Y +6.0. Floor at +3.0 is 3.0 below the centre, so the floor
  radius is √(25 − 9) = 4.0 (Ø 8.0). Bottom +1.0 (1.0 above the snow), crown +11.0. Drum centre 2.0
  south of the axis: north of the hatch the floor runs 2.0 − 1.7 + 4.0 = 4.3 m to the glass. Beside
  the hatch the floor's half-chord is √(16 − 4) = 3.46, so the walkway beside the drum is
  3.46 − 1.7 = 1.76 m ✓.
- **Rail dock:** car floor +3.0 = sphere floor. Collar interior z −87.6..−89.8, x −1.0..2.2 (2.6 clear
  high); landing A in its north wall at z −89.9; the car's A end at z −90.0 (origin −91.805 = −90.0 −
  1.805). Far end: the car's B end on the far room's docking plane z −141.0 (origin −139.195).
  `travel` = −139.195 − (−91.805) = **−47.39 m**. The crevasse lips are about −91 and −141 (±1), so the
  guideway spans the gap; the portal cut (x −2.6..5.6, plane z −141.0) keeps the cliff's flutes out of
  the car's path at the far end.

### 4.3 L-1 → L-2 → flights → airlock → catwalk → cavern floor → airlock 2 (panels 7, 8)
All bearings are due west (−X) on the line z −6.2 until the cavern floor.
- **S2** (L-1 → L-2): rise −6.0 → −9.5 = 3.5 = 20 × 0.175, going 0.28 (2R + G 0.630), run 5.6, width 1.2.
  `Stairs` origin (−17.9, −9.5, −6.2), rotation −90 (climbs east), top at x −12.3. Enclosure
  ceiling −3.0: clear 3.0 over the top tread and 6.3 at the foot.
- **L-2 hallway:** x −18.2 → −68.2, 50.0 m at −9.5, ceiling −6.7.
- **S3**, three flights of 17 × 0.17647 = 3.0 (total 9.0 = −9.5 → −18.5), going 0.28, run 4.76,
  width 2.0 (full width of the hall), 1.5 m landings:

  | element | x from → to | Y |
  |---|---|---|
  | F1 (`Stairs` origin (−72.96, −12.5, −6.2), rot −90) | −68.20 → −72.96 | −9.5 → −12.5 |
  | landing 1 | −72.96 → −74.46 | −12.5 |
  | F2 (origin (−79.22, −15.5, −6.2)) | −74.46 → −79.22 | −12.5 → −15.5 |
  | landing 2 | −79.22 → −80.72 | −15.5 |
  | F3 (origin (−85.48, −18.5, −6.2)) | −80.72 → −85.48 | −15.5 → −18.5 |
  | bottom landing | −85.48 → −87.20 | −18.5 |
  | airlock 1 (leaves at −87.3 and −89.9) | −87.40 → −89.80 | −18.5 |
  | cavern E wall plane | −90.0 | sill 4.5 above −23.0 = −18.5 ✓ |

  Ceiling steps: −6.7 over F1, −9.7 over landing 1 and F2, −12.7 over landing 2 and F3, −15.7 over the
  bottom landing. Each step sits at the foot of a flight, so the clear is at least 2.6 everywhere
  (2.8 at each flight's top, 2.6 just past each step). A soffit sloped parallel to the pitch is
  nicer if CSG allows.
- **Airlock 1** sits in the cavern's east wall at mid-length (`at` 0), at catwalk level. The
  chamber is 3.2 wide and off-centre (z −7.2..−4.0): each leaf is 0.65 m from centre to edge and slides
  1.42 south, so it reaches z −6.2 + 2.07 = −4.13, inside the wall that runs to −4.0.
- **Pockets (every `airlock_door`: T11–T14, T19):** on its pocket side the end wall is built hollow, two
  0.02 skins round a 0.16 slot centred on the leaf's plane (leaf 0.13 thick), from the opening's edge to
  2.2 m from the door's centre; total thickness stays 0.2. The leaf slides into the wall, not across
  its face. Build the pocket wall as two thin boxes per side, not as a `Room` wall with an opening.
- **Catwalk** deck −18.5 = −23.0 + 4.5: you can walk under it (4.5 minus a 0.2 beam = 4.3 clear).
  Pier C1 14 m west, platform P1 3 × 3, branches C2 (south, 10.7 m) and C3 (north, 12.2 m along the wall).
- **S4** (catwalk → floor): rise 4.5 = 26 × 0.1731, going 0.28 (2R + G 0.626), two flights of 13
  (2.25 each, run 3.64) with a 1.2 m landing at −20.75, width 1.0, descending west from P1:
  Fa x −107.0 → −110.64, landing −110.64 → −111.84, Fb −111.84 → −115.48. `SteelStairs` origins at
  the feet (each climbs east, rot −90): Fa (−110.64, −20.75, −6.2), its top flush with P1 at x −107.0;
  Fb (−115.48, −23.0, −6.2), its top flush with the landing at x −111.84. The cavern above is open.
- **Ladders** (`ladder.gd`: origin at the foot, climbed from its +Z face, landing `standoff` 0.18
  behind it), `height` 4.5: L1 at the south end of C2, foot (−105.5, −23, 6.18), rotation 0; L2 at the
  north end of C3, foot (−92.4, −23, −20.18), rotation 180. Each deck end gets a 0.6 m railing gap.
  `walk` can't test ladders, so they are never the only way anywhere.
- **S5** (floor → airlock 2): rise −23.0 → −21.64 = 1.36 = 8 × 0.17, run 2.24, width 1.2, climbing north:
  `SteelStairs` origin (−112.0, −23.0, −19.96), rot 0, onto the landing z −22.2..−24.2. Airlock 2
  leaves at z −24.3 and −26.85 (slide east to x −109.93, inside the chamber's 2.2 m east of the door);
  cavern room floor −21.64.

### 4.4 Library gallery stairs (S7, panel 3/4)
Two straight `SteelStairs`, rise 3.4 = 20 × 0.17 (`step_height` 0.17), going 0.28 (2R + G 0.620), run 5.6, clear width 1.0,
parallel to the axis and just inboard of a gallery (stringers |z| 1.19..2.31; gallery edge 2.5,
gallery legs at |z| 2.5 every 4.5 m, so at least 0.14 clear):
- West half, south side: origin (25.9, 0, 1.75), rot −90 (climbs east), top at x 31.5. Top landing
  x 31.5..32.7, z 1.19..2.5 at +3.4, joining the south gallery through a 1.2 m railing gap.
- East half, north side: origin (133.1, 0, −1.75), rot 90 (climbs west), top at x 127.5. Top
  landing x 126.3..127.5, z −2.5..−1.19, joining the north gallery.
- Headroom: both stand in the open well under the vault. The central floor beside them keeps
  5.0 − 1.2 = 3.8 m. With the horseshoe and the tower that makes four ways between the floors, plus
  the two usable ladders (§2.3). The gallery posts at x 30.0 and 129.0 (|z| 2.51..2.59) clear the
  stringers (|z| ≤ 2.31) by 0.2.

### 4.5 Horseshoe (S8, panel 3)
- Rise 0 → +3.4 = 20 × 0.17 per flight: 6 risers on a 55° curve plus 14 risers straight.
  Arc centre C = (71.58, 0, 0), `inner_radius` 1.15, `width` 1.1 (outer 2.25; stringers to about 2.31).
  - South curve: `CurvedStairs` at C, rise 1.02, sweep 55, `mirror` false, rotation 215: from bearing
    215° CCW to 270° (due south of C, z +1.7).
  - North curve: same, `mirror` true, rotation −35: from bearing 145° CW to 90° (z −1.7).
  - Straight legs: `SteelStairs` origins (71.58, 1.02, ±1.7), rot −90 (climb east), rise 2.38
    (14 × 0.17), run 3.92 (14 × 0.28), width 1.1. Their tops are flush with the platform edge at x 75.5.
  - The curve's last tread (+1.02) is the leg's lower landing, so the flight is continuous.
- Going on the curve at the walking line (r 1.7): 0.96 rad × 1.7 / 6 = 0.272 (2R + G 0.612); at the
  inner edge 0.18, as winders are. Inner-rail slope 1.02 / (0.96 × 1.45) = 0.733 < 0.84 ✓.
- **Landing:** at floor level (no dais: the player can't step up a 0.17 riser without a ramp), the
  70° wedge between bearings 145° and 215° plus a birch inlay disc r 2.8 round C on its west side.
  The flights start 35° either side of the axis, so you walk from the landing into the U through a
  1.32 m chord (at r 1.15). Inside it, 2.18 m between the legs' stringers leads east under the
  platform.
- **Fit in the nave:** footprint x 69.27..75.5, |z| ≤ 2.31. Nave glass at |z| 4.0, gallery edge 2.5
  (0.19 clear of the legs' stringers below the gallery level); side passages |z| 2.31..4.0 under the
  galleries (1.69 m wide, 3.15 headroom; the shelves stop here). There is no gallery post at x 75.0
  (§2.3: the platform's corner columns at (75.5, ±2.5) carry the end). The post at (70.5, ±2.55) is
  2.72 m from C, 0.41 outside the curve's outer stringer. **Headroom:** the whole stair is under the
  open vault; the aisle under the platform has 3.0 m.
- Rails: keep both the stair's outer railing and the gallery's inner railing beside each straight leg.
  At the leg's foot the gallery deck is 2.38 m above the treads, so the strip between them must not be
  filled or opened; close the 0.19 m slot with a fascia plate below the gallery deck.

### 4.6 Tower (S9, panel 5)
- Rise 0 → +15.3 = 90 × 0.17, going 0.28 (2R + G 0.620), nine flights of 10 risers (1.7 each),
  run 2.8 each, clear width 1.1 (strip 1.25), corner landings 1.25 × 1.25, round a 2.8 × 2.8 well.
  Shaft side = 2.8 + 2 × 1.25 = 5.3 ✓. Developed run 9 × 2.8 = **25.2 m** (90 treads).
- The stair climbs counter-clockwise seen from above: north along the east strip, west along the
  north strip, south along the west strip, east along the south strip, and round again.

  | flight | `SteelStairs` origin (x, y, z) | rot | lands on | at Y |
  |---|---|---|---|---|
  | F1 | (156.625, 0.0, 1.4) | 0 | C1 NE | 1.7 |
  | F2 | (156.0, 1.7, −2.025) | 90 | C2 NW (T23, gallery door) | 3.4 |
  | F3 | (152.575, 3.4, −1.4) | 180 | C3 SW | 5.1 |
  | F4 | (153.2, 5.1, 2.025) | −90 | C4 SE | 6.8 |
  | F5–F8 | as F1–F4, +6.8 in Y | | NE, NW, SW, SE | 8.5, 10.2, 11.9, 13.6 |
  | F9 | (156.625, 13.6, 1.4) | 0 | C9 NE = room floor | 15.3 |

- **Ground floor:** T22 is mid west wall, under F3 (whose underside there is about 3.9), so you walk
  across the well to the SE corner and climb F1. Box in the space under F1 and the first half of F2,
  where the clear is under 2.0.
- **Gallery level:** T23 opens onto C2 (NW corner, +3.4); the landing above it is C6 at +10.2.
- **Headroom:** every flight has the same flight one turn (6.8 m) above it. At the top, the glass
  room's floor slab (+15.3, underside +15.0) is cut away over F9 and C8 (x 156.0..157.25,
  z −1.4..2.65) and over the end of F8 (x 154.7..156.0, z 1.4..2.65). F8's smooth ramp rises
  1.7 / 2.8 = 0.607 per metre from x 153.2 (+11.9), so at x 154.7 it is at 12.81 and the slab
  underside is 2.19 above it ✓. **C9 (x 156.0..157.25, z −2.65..−1.4) is kept** as part of the room
  floor at +15.3: you come off F9 heading north onto it and turn west into the room. Railing round
  the opening's west and south-west edges; none on its north edge (the exit). The shaft Room has
  `has_ceiling = false`; the room's floor is a CSG slab with this opening subtracted.

## 5. Sightlines, reveals and where the sky changes

- **Warm-room platform** (eye (79.5, 5.02, 0)). West: down the open well between the gallery
  railings (|z| < 2.5) for 72 m to the west end wall and its doorway under the cross-bridge. East: the
  same 72 m to the tower doorways. The horseshoe's and S7's rails stop at about +4.4, below the eye.
  Pendant lamps over the axis must hang no lower than +6.2 so they don't cut the long view. North:
  the arm's 14 m to the drifted glass end (snow to +4.6) and the sleeping corner.
- **Tower room** (eye +16.92). The vault roof below for 144 m, the arm sticking out north at its
  middle, the commons beyond. Farther off: the observatory sphere 176 m away (west-north-west),
  the crevasse as a dark line at 180–200 m at the foot of the long ice cliff (crest +9.5, below the
  eye, so an empty plateau shows beyond it). The far room is buried: at most the small steel portal
  shows in the cliff face. On a clear day this view is the desolate one: hard pale sky, a weak low
  sun, glare, featureless snow to a hazy horizon, spindrift. Nothing in it is picturesque.
- **Observatory** (eye (0, 4.62, −84)). South: the base 80–180 m away. It is "just within sight":
  small on clear days, lights at night, gone in blizzard and hail. North: the lip is 3 m beyond the
  floor's edge, so you look down into the crevasse only from the north side of the floor ("slightly
  overlooked"); across, the cliff face rises above your eye along the whole crevasse, with the
  guideway running into its portal.
- **Rail car** (eye +4.62; opaque end bulkheads; side glazing set back at least 0.8 m from each end;
  floor glass over the open slot between the girders). Start (z −91.8): sideways the crevasse opens,
  the sphere is behind you. Middle (z −115.4): the walls run away east and west, and through the floor
  you look 45 m down. Dock (z −139): the cliff fills the forward edges of the side windows and the
  portal takes the car. **What "you can't see the far side" means here:** neither the far room nor any
  of the far bank's surface is visible from the car. The far room is inside the cliff; the cliff's
  crest (+9.5) is above the eye along the whole crevasse (|x| ≤ 100 at full height), so no level or
  falling sight line from the car reaches ground beyond the north lip, and rising ones see only sky
  (the plateau falls back from the crest). This also answers the oblique side views that a short ridge
  failed (a ray from (0.75, 4.62, −115.4) reached far-bank snow near x 72), and the cliff's wrapped ends
  close the views along the crevasse. Check start, middle and dock with `shots --view` once the car is in.
- **Arriving on foot** (blizzard): see §2.1. Visibility about 30–40 m, so the base appears as the
  door lamp first, then the lit window, then the boot-room facade and the library glowing to the right.
- **Where the sky advances, unseen.** The brief: each underground, airlock or rail transition advances
  the sky; cycle storm-dusk → clear day → hail → clear night. `Weather.change_only_when_unseen = true`;
  "unseen" means the camera is inside an `Indoors` with `sky_visible = false`.
  **Kit additions (required, small):** (1) `weather.gd`: a request made while already unseen applies
  instantly, not over `transition_time` (today it crossfades for 20 s, which can still be running when
  you step back into view); (2) `weather_trigger.gd`: an `advance` mode that requests the next state of
  a new `advance_sequence` on the Weather (blizzard → clear → overcast_hail → night → blizzard …),
  separate from `auto_cycle`, which stays **empty** in `place.tscn` (a non-empty list changes the sky
  every `cycle_hold` seconds on its own); and `once = false` with the rule that an advance is ignored unless
  the sky has been seen since the last change, so one underground stretch advances it once. Triggers
  then fire on every pass, in either direction; (3) `indoors.gd`: optional `portals`, each a
  `VisibleOnScreenNotifier3D` box over an opening that can show the sky through a chain of spaces;
  while any of its portals is on screen, a concealed Indoors counts as seen, so a request waits (and
  then applies instantly) until you look away. Portals: the far room's doorway (the docked car's glass
  shows through it from almost everywhere in the room) and T5 at the top of the L-1 shaft.

  | trigger (advance, re-arming) | volume (all inside concealed space) | on the brief's route |
  |---|---|---|
  | WA | L-1 shaft: half landing and flight B (Y −6..−1), not the top landing | storm-dusk → clear (going down) |
  | WB | far room, its north half (z −144..−146.6), away from the doorway | clear → hail (return ride in hail) |
  | WC | L-2 hallway, x −25..−60 | hail → night (back on the surface after the cavern) |

  Coming back up the shaft after the cavern, WA is ignored (no sky seen since WC). Any later trip down
  advances again, so the cycle continues. The guide-rope walk happens in whatever the sky is.
  `sky_visible = false`: the L-1 shaft below Y −1, all L-1 rooms except the lounge, the tunnel, the
  lobby, the far room, L-2, the flights, both airlocks, the cavern, the cavern room. `sky_visible =
  true`: commons (daylight 0.4), boot room (its window is frosted only on its lower half; it is not a
  concealed space), library and arm (1.0), tower room (1.0) and shaft (slit windows, 0.2), lounge
  (0.3), observatory and collar (1.0), rail car (1.0), hut (0.3). The far room's doorway looks into the
  docked car, whose side glass is visible through it from most of the room, so WB relies on the
  doorway portal: the hail arrives the moment you turn away from the doorway.

## 6. Walking times (route from the brief, 2.4 m/s, stairs at plan length + 15 %)

| leg | distance (m) | time (s) |
|---|---|---|
| Arrival: spawn → boot-room door | 54 | 22 |
| Boot room → commons → library west door | 11 | 4 |
| Library west half: door → horseshoe landing | 62 | 26 |
| Up the horseshoe to the island | 11 | 5 |
| Warm room: to the arm's end and back | 26 | 11 |
| Library east half by a gallery → tower door C2 | 73 | 31 |
| Tower: +3.4 → +15.3 | 29 | 14 |
| Tower: back down to the floor door | 39 | 19 |
| Back west along the lower aisle to the commons | 146 | 61 |
| Commons → L-1 stair → spine | 19 | 9 |
| Spine → tunnel → observatory lobby | 79 | 33 |
| Up the helix | 17 | 8 |
| Observatory: chair, look round, to the dock | 12 | 5 |
| Rail car crossing (ride + gates) | — | 126 |
| Far room: in and back to the car | 14 | 6 |
| Rail car return | — | 126 |
| Observatory → helix → tunnel → spine west end | 104 | 44 |
| L-1 → L-2 stair → L-2 hallway | 56 | 24 |
| Flights down to airlock 1 | 19 | 9 |
| Airlock 1 cycle | 2 | 7 |
| Catwalk pier, platform, stair to the floor | 26 | 11 |
| Across the cavern floor, up to airlock 2 | 16 | 7 |
| Airlock 2 cycle + cavern room | 8 | 10 |
| **Main route** | | **≈ 616 s ≈ 10.3 min** (the rounded rows sum to 618; 4.2 min of it riding) |
| Side trip: boot room ⇄ hut by the guide rope | 2 × 46 | 38 |

Brief targets met: library 72 m (30 s) to the centre and 72 m (30 s) more to the end; rail crossing
2 min; L-1 (spine's west end) → cavern door 33 s (sketch: 35 s). **Tediously long legs and remedies:**
1. *The 146 m walk back west after the tower (61 s).* The brief's route needs it ("tower → back; down
   to L-1"). Remedy: go out by one level and back by the other (the gallery out, the aisle back),
   so the return is new views. The S7 stairs and the horseshoe let you change level at 31 m, 72 m and
   127 m. Sprint (4 m/s) makes it 37 s.
2. *The tunnel, 71 m, walked twice (30 s each way).* Remedy, kept inside the brief: the halfway
   alcove at z −43 with a bench and a glazed panel onto raw ice; lights in a slow rhythm, with the
   lobby's warmer light visible at the end. Shortening it would bring the observatory closer than
   "just within sight". Don't.
3. *Rail rides, 2 × 2 min.* That is the brief's figure. Remedy only if it drags in play: shorten the
   return (`duration` is per car; a second, faster return isn't possible with one prop, so ask the
   user before changing 120 s).
4. *L-2 hallway, 50 m (21 s).* The brief asks for a long hallway. Leave it.

## 7. Footprints by level and the checks

Interior boxes (walls outside them). Script result: **no unintended overlaps** at any level
(pairs that touch by design are listed below the table); **every threshold in §3 lies within the
wall band of both spaces it joins**; **every stair's rise equals its level difference**, with risers
0.170–0.176, goings 0.272–0.281 at the walking line, and 2R + G 0.612–0.634.

| space | wing | x min | x max | z min | z max | floor | ceiling |
|---|---|---|---|---|---|---|---|
| commons | commons | −7 | 7 | −5 | 5 | 0 | 3.2 |
| boot room | arrival | 1.5 | 5.5 | 5.3 | 9.3 | 0 | 2.7 |
| laundry | commons | −11.3 | −7.3 | 0.5 | 4.5 | 0 | 2.7 |
| instrument hut | arrival | −31.5 | −28.5 | 43.5 | 46.5 | 0 | 2.4 |
| library | library | 7.5 | 151.5 | −4 | 4 | 0 | 8.4 (crown) |
| plinth (solid) | library_centre | 75.5 | 83.5 | −18.25 | −4 | 0 | 3.0 (slab 3.0..3.4 above) |
| arm (warm room) | library_centre | 75.5 | 83.5 | −18 | −4 | 3.4 | 8.4 (crown) |
| tower shaft | tower | 151.95 | 157.25 | −2.65 | 2.65 | 0 | 15.3 |
| tower room | tower | 151.1 | 158.1 | −3.5 | 3.5 | 15.3 | 18.3 |
| L-1 stair shaft | l1 | 4.4 | 7 | −12.7 | −5.3 | −6 | 3.2 |
| light well + lantern | l1 | −6.5 | −3.5 | −12.2 | −9.2 | −3 | 1.2 |
| spine | l1 | −12 | 4.1 | −7.4 | −5 | −6 | −3 |
| bedroom | l1 | −4 | 2 | −4.7 | 0.3 | −6 | −3 |
| bathroom | l1 | 2.3 | 4.1 | −4.7 | −0.7 | −6 | −3.4 |
| gym | l1 | −12 | −4.3 | −4.7 | 1.3 | −6 | −2.8 |
| pantry | l1 | 1.5 | 3.8 | −10.7 | −7.7 | −6 | −3.4 |
| lounge | l1 | −8 | −2 | −13.7 | −7.7 | −6 | −3 |
| L-1/L-2 stair | l1 | −17.9 | −12.3 | −6.8 | −5.6 | −9.5 | −3 |
| tunnel | observatory | −1.2 | 1.2 | −78.7 | −7.7 | −6 | −3.2 |
| lobby | observatory | −3 | 3 | −85 | −79 | −6 | −3 |
| drum (r 1.45 in) | observatory | −1.45 | 1.45 | −83.45 | −80.55 | −3 | 3 |
| sphere (bbox, R 5) | observatory | −5 | 5 | −89 | −79 | 1 | 11 |
| dock collar | observatory | −1.0 | 2.2 | −89.8 | −87.6 | 3 | 5.6 |
| rail car swept path | crossing | −1.18 | 1.18 | −141.0 | −90 | 3 | 5.5 |
| crevasse (void, nominal) | crossing | −130 | 130 | −141 | −91 | −45 | 0 |
| north ice cliff + plateau + back slope (solid) | crossing | −130 | 130 | −182 | −141 | 0 | 9.5 |
| far room (v2) | far_room | −1.8 | 4.8 | −146.6 | −141.2 | 3 | 6.2 |
| L-2 hallway | cavern | −68.2 | −18.2 | −7.2 | −5.2 | −9.5 | −6.7 |
| L-2 flights | cavern | −85.48 | −68.2 | −7.2 | −5.2 | −18.5 | stepped |
| bottom landing | cavern | −87.2 | −85.48 | −7.2 | −5.2 | −18.5 | −15.7 |
| airlock 1 | cavern | −89.8 | −87.4 | −7.2 | −4.0 | −18.5 | −15.7 |
| ice cavern | cavern | −134 | −90 | −24.2 | 11.8 | −23 | ≈ −9 |
| airlock 2 | cavern | −113.0 | −109.8 | −26.7 | −24.4 | −21.64 | −18.84 |
| cavern room | cavern | −116 | −108 | −33 | −27 | −21.64 | −18.04 |

Designed contacts (allowed by the check): arm/plinth/library (groin and plinth face at z −4); L-1
shaft/commons (shared wall z −5.3..−5.0); light well inside the lounge's plan; drum inside the lobby
and the sphere; collar through the sphere; car path against the collar and the far room's south wall; tower room over the shaft and overhanging the library's end; tunnel
against the spine and the lobby; L-2 hall, flights, landing and airlock 1 in a line; both airlocks
against the cavern; airlock 2 against the cavern room; the far room inside the cliff.
Lengths agree with the times: library 144.0 m (72 + 72 → 30 s + 30 s), tunnel 71.0 m (29.6 s),
L-2 hallway 50.0 m (20.8 s), rail travel 47.39 m (120 s, 0.395 m/s mean).

## 8. The BUILD_PLAN critique items, resolved

1. *Harness, as it is today.* `walk` sets its fall limit to the lowest waypoint − 8 m; with waypoints
   on the cavern floor (−23) that is −31, below every walkable floor, and the crevasse is unreachable
   (car enclosed, outdoors bounded), so no change is needed. Route order: the `order` property on
   waypoints, ascending. Blocks by route leg (a wing visited twice has separate waypoints for each
   pass): 100 arrival, 200 commons in, 300 library west, 400 centre, 500 library east, 600 tower,
   700 back west and commons, 800 L-1 down, 900 tunnel and observatory out, 1000 crossing out,
   1100 far room, 1200 crossing back, 1300 observatory and tunnel back, 1400 L-1 → L-2, 1500 cavern
   approach, 1600 cavern, 1700 cavern room. The far room's own orders 1–4 become 1101–1104 by instance
   override in `place.tscn` (the wing file stays unchanged).
2. *Rail car.* `walk` already rides it: a boarding waypoint with `metadata/ride_car` pointing at the
   car (the harness shortens the ride to 8 s). Waypoints: in the cabin at the A dock (0, 3.0, −91.8)
   with `ride_car`, then (0, 3.0, −145.0) in the far room; back in the cabin at (0, 3.0, −139.2) with
   `ride_car`, then (0, 3.0, −84.5) in the sphere.
3. *Airlocks.* `walk` opens every unlocked door at the start with `open_immediately()`, which skips
   the interlock, so it proves the path, not the cycle. Harness addition (small, required before the
   cavern wing is signed off): doors with `metadata/walk_cycle = true` stay shut, and a waypoint with
   `metadata/open_door` (a NodePath) makes the walker call `request_open()` on arrival and wait for
   `is_fully_open()` (10 s timeout, reported). A dev route in `as-cavern` crosses each airlock in
   both directions: outer leaf, chamber, inner leaf; then back.
4. *Marker names.* Prefixes per wing: `Arr`, `Com`, `Lib`, `Cen`, `Tow`, `L1`, `Obs`, `Cro`, `Far`, `Cav`.
   One `Spawn`, in `place.tscn`, at (14, 0, 62).
5. *Dimensioned sections and thresholds.* §3 and §4 (observatory: 14.34 m developed helix for 9.0 m;
   tower: 25.2 m developed for 15.3 m; cavern approach: bearings, landings and levels from the L-2
   hall's west end at x −68.2 to the cavern's east face at x −90.0; the commons stair and its absence
   of slab cuts; every threshold with owner and door).
6. *Library perf.* Build one dressed 4.5 m bay (column, 2.85 m lower run, glazed gap, gallery and
   its shelves, lamps), repeat it 32 times to 144 m in a dev scene, and measure median and p95 seated
   and axial in clear and hail before dressing the real thing.
7. *Rail car sightlines.* §5: opaque bulkheads, side glazing set back 0.8 m, the full-length cliff
   hides the far bank; check at start, middle and dock.
8. *Sound.* The brief overrides the BUILD_PLAN's "none underground": wind is the one sound present
   everywhere, muffled differently through each wall. Exterior wind in exterior zones; attenuated wind
   loops in the glazed rooms (library loudest, hail on glass in the hail state; arm, tower room,
   observatory, rail car); in L-1 and L-2 a faint, heavily low-passed wind from the vent grilles (point
   sources, so it has a visible cause); in the cavern only a distant sub-bass moan under its reverb,
   creaks and breath. Rail car: motor hum and wheel rhythm (§2.8). Tower: weather radio.

## 9. Risks and conflicts, with recommended resolutions

- **R1 Vault crossing below the platform.** The groin crossing may cut the main vault's north glass
  from the floor up, not only above +3.4. Resolution: the plinth's south face closes it either way.
  Check the first shots under the platform.
- **R2 North ice cliff and portal need kit work** (`ridge_height`, `ridge_plateau`, `ridge_back`,
  `rim_rect()`, `portals` on `ice_crevasse.gd`, all default off). Fallback if that fails: a separate
  cliff mesh matched to the wall, or run the rail and far room below the lips (car at −6, docking at
  the observatory lobby), which hides everything but loses the car jutting from the sphere.
- **R3 Crevasse walls vs fixed docks.** `zigzag` 0 and `width_variation` 2 keep the lips within ±1 m;
  the portal cut and the pylon hide the rest.
- **R4 No glass-sphere kit.** Resolution: CSG sphere (one transparent layer, no shadows) with white
  steel meridians and rings, cut by the floor chord, drum and collar. If CSG is slow or ugly, a
  small `glass_sphere.gd` kit node. Measure with `perf`.
- **R5 Double glass under the floor** (floor glass over the bottom cap) can sort badly. Resolution: drop
  the bottom cap and leave the frame open underneath if it shows.
- **R6 "Two curved flights" vs an 8 m nave.** A fully curved 20-riser flight needs a 3.4 m
  walking-line radius on 90°, which is about 8 m across, so it doesn't fit beside the galleries.
  Resolution: J flights. The curves meet at the foot (the horseshoe silhouette) and straight arms rise
  to the platform. Widening the nave at the crossing would break "no breadth".
- **R7 Weather.** Needs the two small kit changes in §5 (instant apply while unseen; `advance` with
  re-arming). Without them the cycle runs once and a change can be caught mid-crossfade.
- **R8 Long legs.** §6.
- **R9 Snow look.** `SnowBank` makes sculpted crests and pockets; the user wants it flat, compacted
  and grey against the panes. Resolution: a flatter preset (small spread, no drop, flatter face) and a
  greyer, rougher snow material for the library wing.
- **R10 Library perf** (144 m vault, 52 lower runs, 272 m of gallery shelving). Resolution: critique
  item 5 before full dressing; hide wings out of sight if the assembled `perf` needs it.
- **R11 Ladders** are untestable by `walk`. Resolution: none is ever the only way.
- **R12 Library east end** is authored as a CSG wall (vault end `open`) because `end_doors` are
  floor-based and clamped below the eaves. Match its profile to the vault's frame in the first shots.
- **R13 Rail-car prop glazing.** If its side glass runs further than 0.8 m from each end or it has no
  floor glass, the crossing wing adds opaque end posts and floor glass, on a copy or through an
  optional property, never by changing the shared prop's behaviour.
- **R14 Wishes in tension**, resolved: "observatory within sight of the base" vs "far side unseen"
  (the cliff); "sky changes in the rail car if enclosed" vs "side and floor views" (the car is glazed,
  so the change happens in the far room); "tower room +15" vs "a landing at the gallery" (+15.3);
  "crown +7.5" vs "upper gallery wall shelves under a vault" (+8.4).

- **R15 Guideway structure.** Girder and truss sizes are indicative; the builder sizes them by eye,
  keeping the slot between the girders open and nothing above +2.555 under the car.
- **R16 Crevasse ends.** The cliff must keep full height round the pinched ends (§2.8); confirm with
  shots looking along the crevasse from the car.
- **R17 Snowfield holes** are a required kit addition (§1); until then the shaft, light well, drum and
  crevasse are covered by snow and its collision. The outdoor bounds (§1) keep players off the cliff
  and out of the crevasse.
- **R18 C3 and the cave shell.** The shell's relief may bulge toward C3; check the clearance and nudge.

## 10. Decisions made here (for the user to revisit)

- D1 Library 144 m (72 + 72), 8.0 m nave glass to glass, galleries 1.5 m at +3.4.
- D2 Crown raised from +7.5 to +8.4 (springing +5.4, rise 3.0) so the gallery's wall shelves fit under the vault.
- D3 Lower floor: wooden wall shelves in 2.85 m runs with 1.37 m glazed gaps on a 4.5 m module.
  Gallery shelves continuous with a gap every third bay to look out over the drift. Shelves stop in the
  crossing zone x 67.5..91.5 on both levels.
- D4 Snow against the library glass at +3.0, just below the gallery deck.
- D5 Horseshoe as two J flights (55° curve + straight arm) meeting at a floor-level landing, no dais.
- D6 Two straight gallery stairs (x 25.9–31.5 south, x 127.5–133.1 north) besides the horseshoe and the tower.
- D7 Tower room at +15.3; wrap-around stair round an open well, from the lower floor, with a gallery door at +3.4.
- D8 Commons → L-1 stair in its own shaft at the commons' north-east corner (no slab cut).
- D9 L-1: east–west spine; bedroom, bath and gym under the commons; lounge north under its light
  well; pantry beside the tunnel; L-2 stair at the spine's west end.
- D10 Observatory: sphere R 5, glass floor chord at +3.0 (Ø 8.0), hatch 2 m south of centre, helix in a
  drum from a lobby at −6.
- D11 Rail car at +3.0 docking into the sphere; crevasse 50 m wide, E–W at z −116; travel 47.39 m in 120 s.
- D12 Far room (v2) buried in a full-length ice cliff on the far bank (crest +9.5); the car docks
  straight onto its doorway (no far vestibule, no landing B).
- D13 Cavern 44 × 36 × 14 at x −134..−90; airlock 1 mid east wall at catwalk level; airlock 2 mid north
  wall on 1.36 m steel steps; cavern room beyond it.
- D14 L-2 approach runs straight west: 50 m hall, then three straight flights.
- D15 A lamp is left on in the boot room's window (frosted on its lower half).
- D16 Sky: three re-arming `advance` triggers (L-1 shaft, far room, L-2); the boot room is not a
  concealed space and has no trigger.
- D17 Laundry west of the commons; instrument hut at (−30, 0, 45) with 45 m of guide rope; spawn at (14, 0, 62).
- D18 The arm is a glass groin vault of the main profile, not the concept's gabled truss roof.
- D19 Sleeping corner at the arm's north-east corner.
- D20 Airlock chambers and the dock collar are off-centre to their doors (1.0 / 2.2) so the sliding
  leaves have real pockets; ice-cave holes 2.0 × 2.8 sit inside the chambers' end walls.
- D21 Gallery inner edges on explicit posts at the column lines; two usable library ladders.
- D22 One floor owner at +3.4 in the centre (the platform slab); plinth to +3.0; arm vault without floor.
- D23 Bathroom narrowed to 1.8 × 4.0 so the L-1 walls have single owners.
- D24 Outdoor bounds x −45..45, z −20..75, marked by flagged poles and a rope.
- D25 The cavern room is understated, like the far room v2.
- D26 Weather concealment uses `Indoors` portals (far room doorway, T5) instead of trusting room volumes.
- D27 The north ice cliff wraps round the crevasse's ends at full height.

**Changed in the 2026-12-06 revision** (after Codex's critique and the far room v2): §0 conventions;
§1 (far room origin, snowfield and holes, outdoor bounds); §2.2–2.10 (domestic living rooms, library
east end and gallery posts and ladders, centre floor owner, tower slab, bathroom, drum footing and
collar, the crossing rewritten, far room v2, airlocks, C3, ladders, cavern room); §3 (T8, T11–T14,
T18–T21, T23, T26, T29); §4.2–4.6; §5 (rail-car sight lines, weather); §6; §7; §8; §9; §10.
