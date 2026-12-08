## Arctic Station: observatory wing (`places/arctic-station/wings/observatory.tscn`, 2026-12-06)
- **Glass sphere, cheap:** two thin CSG shells (`CSGSphere3D` r 5.0 minus r 4.98, 40×20) with a `cull_back` copy of
  `glass_clear` (`obs_glass_sphere.tres`), split at the floor chord into upper and lower combiners so the bottom
  cap sorts behind the glass floor. Cut the shells with boxes and cylinders for the collar and the drum. The frame
  is six `CSGTorus3D` meridians (`rotation_degrees = (90, 30k, 0)`, ring_sides 6), latitude-ring tori and a
  crown cap shell, all `white_steel`. A band where a box pierces the glass: shell r 4.9..5.13 ∩ a slightly
  larger box, minus the box (`CollarGasket`).
- **Helix you can actually walk** (CurvedStairs ×4, `rail_inner/outer = false`): the kit ramp is p/r steep, so it
  is too steep for the player inside r ≈ 0.75. Add your own `ConcavePolygonShape3D` helicoid 5 cm above the nosings
  (r 0.55..1.44, 3° steps, winding `[a, c, b, a, d, c]`), a backface trimesh guard wall at the outer edge, and a
  `CylinderShape3D` r 0.45 keep-out round the newel. One continuous `Railing` along the whole helix (points
  computed in the authoring script, `collision = false`), ending below the floor, avoids the doubled posts where
  the stair and landing railings meet. Put the landing's railing on its own node.
- **Navmesh on a helix:** a staircase that overlaps itself in plan breaks the default watershed regions into
  islands (`walk`: no_nav_path halfway up). Set `metadata/nav_partition = 2` (layers) on the place root;
  `core/harness/harness.gd` reads it. The assembled `place.tscn` needs it as well.
- **Underground meshes and the Weather sun:** Room, CurvedStairs and Railing have no render-layer option, so the
  sun lit the buried tunnel through the ground (bright wedges, panel-seam slits). `wings/obs_underground.gd` on a
  child node puts every mesh of its parent that lies wholly below y −0.05 onto layer 20 two frames after load.
  Copy it for any buried wing.
- **Kit limits seen here:** the Weather precipitation heightfield doesn't stop snow inside an all-glass room, and
  an up-facing disc hidden in the crown didn't help either. The `polar_clear` height fog (fog_height 2) and depth
  fog (from 40 m) also reach underground and wash out long buried corridors.
- Floor lamp `arctic_floor_lamp`: its shade is opaque black. Put `Fixture(lamp)` at shade height with `scale` 1.4,
  so its glowing shade envelops the model's.
- **Glass that doesn't glow at night:** `glass_clear` is unshaded, so a big glass room reads as a pale ball from
  afar at night. `obs_glass_sphere/floor.tres` drop `unshaded` and add `ROUGHNESS`/`SPECULAR`. They then darken
  with the weather and pick up real reflections. Keep floor glass rough (0.3) with low specular (0.15), or every
  lamp leaves a hot spot on it.
- **Obstruction lights** (cool, steady, readable through the storm from about 60 m): a 7 cm emissive lens
  (energy 9), an additive billboard halo (`QuadMesh` 2.4 m, radial `GradientTexture2D`, albedo (1, 1.35, 2)) and a
  tiny unshadowed omni. See `Beacon*` in the observatory wing.
- **v2 low geodesic dome** (`docs/arctic-prep/OBSERVATORY_V2.md`): frequency-3 icosphere, vertex up, built in the
  authoring script. 105 struts are `CSGBox3D` 0.08×0.16×L placed with a `Transform3D` from the two hub positions,
  31 hubs are `CSGSphere3D` r 0.13, and one combiner subtracts a below-floor box and the collar box. Few unique
  meshes, and it reads as a triangulated frame from inside and out. Glass is a thin CSG sphere shell with collision.
- **Walkable curved steps:** treads are concentric `CSGCylinder3D`s ∩ a sector (two rotated half-plane boxes,
  `INT`). Add an invisible `ConcavePolygonShape3D` cone through the nosings, about 30°. **Winding matters for the
  navmesh:** Godot's front faces are clockwise seen from above. Counter-clockwise triangles bake as downward-facing,
  so they're unwalkable and the island had no path. Use `[a, c, b, a, d, c]`, with a/b inner/outer at bearing b0
  and c/d at b1. A half-round parapet with a gap: wall ring minus a child combiner with `operation = SUB` holding
  a cylinder ∩ sector.
- **Glass-dome ambient:** an Indoors box with `daylight` 2.0 alone left vertical faces and the underside of the
  struts near-black in `storm`. `base_ambient` (0.66, 0.7, 0.76) at energy 0.22 lifts them, and at night the dome
  is still dim pools of lamp light. 0.5 lit the frame white at night.
- **Dock behind a door:** a small closed white vestibule (Room with a `door.gd` hinged door on the dome side and
  the airlock landing on the outside face). The car stays outside: it's glimpsed through the glass but never framed
  as a hangar. Put `CallBox` beside the door.
- **Arctic kitchen models are cm-scale and have odd origins:** use `arctic_electric_kettle` × 0.016,
  `arctic_moka_pot` × 0.07 (+0.07 y), `arctic_white_mug` × 0.009. Unscaled, one swallowed the whole island and
  blocked its navmesh.
- **Snowfield hole corners:** a rectangular snowfield hole round a round building leaves open pits at the corners,
  and the dome looked like it hovered on a stalk. Fill the hole with a CSG snow slab (top +0.02, `snow.tres`,
  collision) minus a cylinder inside the plinth.
- **v3 dome with a terrace** (2026-12-06; `docs/arctic-prep/OBSERVATORY_V2.md`):
  - The raised terrace is a cylinder about its own centre, intersected with the dome-floor cylinder and minus
    the hatch bore. So it meets the glass, and the helix surfaces in it.
  - A window seat (annulus ∩ terrace circle) keeps the player off the band where the glass is lower than head
    height.
  - Shelving is radial spokes of back-to-back ShelfRuns about the dome centre, each with one oak cap box. In
    practice that reads as an orderly "sea" from above, with aisles that lead the eye to the glass. Concentric
    rows clipped by the dome came out patchy.
- **Glass floor over snow:** cut the deck in an annular sector and lay a CSG glass slab with collision, steel
  curbs and radial mullions. Under it, put a snow annulus at +0.12 with a few squashed CSG-sphere drifts. Cut the
  plinth below the glass to a beam and put a glass skirt under it, so daylight reaches the void. Start the lowest
  Indoors box at the snow, so the void isn't fogged.
- **Dome glass sun disc:** a lit glass shader with ROUGHNESS 0.1 shows the storm sun's large angular disc as a
  flat pale ellipse. Add `specular_disabled` to its render_mode: the fake reflection stays and the disc goes.
- **Indoors over a dome:** use stacked octagons (two boxes rotated 0 and 45 per layer), sized to the sphere at
  each layer top. Put a layer seam above any wall that reaches the glass: a probe or fog seam crossing a wall
  showed as a pale band.
- **A dock door in a curved skin:** a glazed porch box outside the plinth line. Its dome-side wall is a thin
  cylinder shell of glass clipped to the box, with a narrow steel door panel. Turn the hinged door by `bearing −
  90` so it sits on the tangent. When the snowfield dominates the harness plan, a quick top-down dump of node
  positions is faster: `places/as-observatory/plan_svg.py` parses the `.tscn` and draws an SVG for ImageMagick.
- **v4 maze of bookshelves** (2026-12-06; `docs/arctic-prep/OBSERVATORY_V2.md`):
  - Author the maze as cells on a 2 m grid plus a list of *open* edges. Every other edge of a maze cell is a
    wall. Merge collinear unit edges into lines and clip each line to the dome radius.
  - Build each line from two back-to-back ShelfRuns (depth 0.26), an oak spine and an oak cap. Split a face
    only where another wall leaves from that side, so a T-junction's far face runs straight through.
  - Put posts (wall-thick squares) at line ends, L corners and X junctions, never at a T. Raise vertical-line
    caps 3 mm, or the overlapping caps z-fight.
  - Generator: `places/as-observatory/gen/` (`build.sh` writes the wing; `render.py` draws the maze plan). 46 runs
    for 66 m of wall.
  - Walls mostly *along* the line of sight from the overlook. A cross wall hides about 2× its distance of floor
    behind it, so a maze seen from a 1.76 m terrace reads best as east–west rows with alternating gaps.
  - Oak carcass: `obs_shelf_oak.tres` (the library's oak veneer stained toward the floor). Set it on all four
    ShelfRun materials.
  - Long-cord pendants: `Fixture` `bulb` with `cord` = glass height − bulb height, plus a green CSG cone shade.
    At night they light the passages and read from the terrace as lamps floating over the maze.
- **Snow under a glass floor (v4):**
  - Use `SnowDrift` `bank`s (`follow_ground` off) on chords against the void's inner wall, one every ~2.4 m
    with varied height, so the snow line scallops. Add small `mound` lumps further out.
  - Use a close-range copy of the snow material (`obs_snow_under.tres`: ~1.4 m ripple tiles, normal 0.8,
    cooler tint).
  - Make the floor's curbs and mullions dark (`obs_frame_dark.tres`), so the snow is the bright thing.
  - Lower the floor glass's `reflect_energy` (0.4), or at an oblique view the pale fake reflection washes the
    panes flat.
  - At night, an unshaded strip under the inner curb (`obs_strip_light.tres`) with a few weak omnis (0.16)
    makes the snow glow without turning the void into a white tray.
- **Walk on a tall helix:** with 49 risers the walker cut toward the newel and stuck near the top. A waypoint
  three-quarters of the way up (r 1.0) fixed it.
- **v5 mezzanine wrapped by the maze** (2026-12-06): to make an overlook feel enclosed rather than islanded,
  - Let maze cells run right up to the raised deck, and skip any wall edge that would fall *under* the deck
    (`TCELLS` in `gen/v4_maze.py`). Line the deck's faces with one-sided ShelfRuns instead (5 levels, full face
    height), so the deck reads as one more book wall from below.
  - Where a maze wall butts a shelved face (`on_face()`), trim the line by the shelf depth and give that end no
    post and no cap overhang. Otherwise a post and cap poke into the books.
  - Overhang the oak deck 0.28 m past its faces for a crisp edge, and put a straight glass balustrade on it.
  - A straight `Stairs` flight notched into the deck edge reads more like a mezzanine than wide curved steps, and
    it drops into a maze passage rather than onto open floor.
- **v6: a glass deck over snow** (2026-12-06, `docs/arctic-prep/OBSERVATORY_V2.md` § v6):
  - **Hovering glass floor.** Use one walkable glass slab, with deep white primary beams (0.10 × 0.40) on the bookcase grid
    and flush with the glass, plus slim columns down into the snow. Deep beams read as structure through the glass. Add
    half-line mullions (1.5 m panes) and the floor reads as bathroom tiles.
  - **Snow seen from above in flat light:** `places/arctic-station/materials/obs_snow_bowl.tres`, a world-triplanar snow
    shader shaded by *height* (hollows blue-grey, crests white, steep lee faces darker). Overcast storm light has no shadows
    to show relief, so the colour has to carry it. Scoop the snow into a bowl (−0.4) under a raised deck, as under a station
    on stilts. Add banks up the skirt, a few wind ridges reaching the beam undersides, and small tails in each column's lee.
  - **A bank's reach is visual geometry too.** A `SnowDrift` reaching into a stair shaft blocks the walk navmesh there.
  - **Two wall heights in one maze.** Keep inner walls just under eye height (1.6) and walls that face open floor at 1.05,
    so standing or seated you see over them to the glass.
  - **Before chasing frame time in a glass room, measure an outdoor-only view.** Here the dome views were about 55 ms and
    the outdoor view alone about 40. With fewer shelves, fewer lights, no floor glass, no drifts or no dome glass, each A/B
    moved it by less than the noise (±5 ms under load). The cost was the weather and outdoor world seen through the glass,
    not the room.


- **Dim only the ambient on a lit material with the weather** (observatory, 2026-12-06): in the shader, `AO = daylight;
  AO_LIGHT_AFFECT = 0.0;` scales indirect light (sky, Indoors ambient, probes) and leaves lamps alone; a small node
  sets `daylight` from the Weather's `indoor_light_energy` (`places/arctic-station/wings/obs_storm_light.gd`, after
  `lib_storm_light.gd`, which does the same for unshaded materials). Use it for pale snow seen indoors at night.
- **Who owns the draw calls in a view** (observatory, 2026-12-06): `places/as-observatory/probe/drawprobe.py
  <res://place.tscn> <wing node> <shot markers> <out.json>` renders off-screen in a lane, hides each group of a wing's
  top-level nodes (and each other top-level node of the place) in turn and records the draws and primitives that go.
  About a minute; doesn't block other renders the way `perf` does.


- **A light's cost is the pixels its range overlaps, so shorten fills and merge neighbours** (observatory, 2026-12-07):
  six 7 m under-deck fills cost 2–3 ms on the Intel GPU; cut to 4 m they cost ~0. The rest of their reach is
  added in the receiving shader (`obs_snow_bowl.tres` glow_*: window(R)² − window(r)² × d^-attenuation × N·L, as
  EMISSION = albedo × light), so the snow is lit exactly as before; `obs_storm_light.gd` copies the lights in.
  Two inverse-distance (attenuation 1) pendants up to ~2 m apart can share one light at their midpoint (sum of
  energies) to within a few per cent; shrink their Fixture `light_range` to ~0.35 so the shades stay lit inside.
  Measure with `perf --floor-steps "set:<light>:omni_range=…,hide:<light>"` in one run: run-to-run noise is ±2 ms.
