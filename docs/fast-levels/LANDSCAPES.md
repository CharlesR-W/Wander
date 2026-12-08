# Landscapes: walkable 300–500 m, a world beyond (2026-12-07)

For places where the land is the product: long sightlines, shaped ground (valleys, coasts, cliffs,
hills), a horizon, buildings only as silhouettes. Worked example: `places/vista-pilot` (a coastal
headland at golden hour, 480 m walkable, 1.5 km height map, FarLand beyond; route ~10 min).

## Make one (about ten lines of your own)
1. **Shape the land.** Copy `places/vista-pilot/terrain/landform.py` to `places/<slug>/terrain/` and
   edit it: the coast polygon, a few hills (`np.exp` bumps, `smooth` ramps), a valley carved along a
   polyline (`L.dist`), the coast profile (`slope` 3 = cliffs, 0.1 = beach), then the paths
   (`L.path(h, [(x, z), …], width=3)`, last), then the ground paint passed to `L.save(h, rock=,
   worn=, heather=, cover=)` (masks 0..1: rock/scree, bare peat, heather tint, ground-cover density;
   `L.cover()` gives thick cover along the path edges and none on the track). Helpers are listed in
   `tools/wander/landform.py`.
   Run `./wander landform <slug>` and look at `_shots/landform/preview.png` (hill shade, contours,
   paths, walkable square), `paint.png` (the four paint channels over the walkable square) and the
   printed path grades (keep under ~40%; the player climbs 45°).
2. **Lay it out** in `places/<slug>/layout.toml` (copy the pilot's): `environment = "vista_…"`,
   `[terrain] shape = "map"` + `height_map` + the pilot's size/cell/chunk/relief lines, `spawn`,
   `waypoint` and `shot` lists (`at = [x, z]` stands on the map, eye height added for shots),
   landmarks and other props as `[[prop]]` (below), `[[facade]]`, `[[farland]]`
   (core/kit/farland.gd) and `[[scatter]]` (NatureScatter: `items` = prefab names from
   `assets/shared/prefabs/nature/`, `count`, `extent`, `clumping`, `center`; `disc`, `core`,
   `edge_density`, `spacing` for a stand of trees; `height_band`, `slope`, see "Scatter rules").
   `look = "./materials/look_x.tres"` next to `environment` swaps in a place-local copy of the look.
3. `./wander scaffold <slug>`, `check`, `shots --draft`, `walk` (2–3 min for a 1.5 km route), `plan`.

**Props on the ground.** Write a landmark as
```
[[prop]]
name = "Chapel"
scene = "lm_chapel_spire"      # a name from prefabs/{outdoor,landmarks,nature,ambient}, res://…, or ./x.tscn
at = [86, 70]                  # x, z: the scaffold stands it on the ground (y = offset, default 0)
yaw = 200
```
A landmark with `metadata/pad` (every `lm_*`) gets a flat pad of that footprint at the mean ground
level under it (`level = 11.5` to choose, `pad = [w, d]` to resize, `pad = false` for none), blended
out over Terrain's `pad_falloff`; trees and grass keep off it. The scaffold prints a warning when the
ground under a pad spans more than 4 m (move it, or shape a knoll in the landform). A bridge
(`lm_stone_bridge`, metadata `abutments_x`) gets an 8 × 8 m pad at each end, both at the deck: put
`at` on the gap's centre with `yaw` along the span, and the scaffold prints both lips and the deck
height (`level = 2.8` to set it; route the paths to it with `floor =` that height). `pos = [x, y, z]`
places a prop exactly (no pad); a `[[prop]]` with neither is put at the origin.

**Re-scaffolding.** `place.tscn` carries a hash of what the scaffold wrote. While it matches,
`./wander scaffold <slug>` rewrites it from the layout, and `./wander landform <slug>` re-scaffolds
by itself after saving the maps, so markers and pads follow the new ground. Once you have edited
`place.tscn` by hand, the scaffold refuses and lists the nodes that differ. Then either (a) keep
hand-made things in a sub-scene (`places/<slug>/extras.tscn`, listed as `[[prop]] scene =
"./extras.tscn"`) and re-scaffold with `--force`, or (b) run `scaffold --markers`, which only
re-snaps Spawn, waypoints and shots to the current ground and leaves the rest alone.

## What the pieces do
- **`Terrain` shape `"map"`** (core/kit/terrain.gd): heights from the `.r16` (bilinear, the `.json`
  sidecar gives size and range) plus Snowfield's small `relief` noise; collision is the usual 1 m
  heightmap over the walkable `size`; beyond it the visual skirt carries the rest of the map (cells
  grow 1.04× per step out to the map's edge, or with `skirt_fine_cell = 6` stay 6 m there and are
  culled in 128 m tiles, so a far island's cliff has several cells across its face), then sinks to
  the horizon. `cell = 2` for the walkable mesh, `chunk = 64` (tiles, so the half behind the
  camera is culled; Terrain `grass` then also comes in tiles drawn only within ~90 m). `water`,
  `wade_walls`, `pads`, `patches_*` work as before. `normal_at(x, z)` (with `height_at`) lets a
  placed piece such as a cliff face lean with the slope or face downhill. `scatter_ok(x, z, r)` says
  whether an item may stand there (off landform paths and peat, off `pads`/`clear`); NatureScatter
  asks it by default (`respect_ground`), so trees and gorse keep off the paths and landmarks.
- **Ground cover** is Terrain `grass` with `grass_textures` (cards picked at random; repeat a name to
  weight it): on a map with an RGBA paint each try is kept with the paint's cover density, so the
  cards bunch along the path edges where the camera always is. The pilot: 300k tries,
  `moor_tufts_grass` ×2 + `moor_tufts_heath` (drawn in the ground's palette by
  `assets/shared/prefabs/nature/textures/make_moor_tufts.py`; the photo clumps `moor_grass`/
  `heather_clump` shrink to orange and purple blobs at 10 m), height 0.15–0.36 m, `grass_width`
  1.2, `grass_fade` 18–32 m with `grass_thin` 0.6 (each card fades at a random 40–100% of that, so
  the cover thins out instead of ending in a line). Big NatureScatter cover clumps read as stickers
  on a landscape; keep NatureScatter for gorse, rocks and trees.
- **Ground shader** (core/look/terrain.gdshader): Terrain passes the landform paint map (R = layer B:
  paths, peat; G = layer C: rock, scree; B = heather tint of layer A) and `rock_triplanar` (on for
  maps), so 70° cliffs show rock projected from the side instead of smeared. Moorland options, all
  off by default: `a_far` (layer A read again at that multiple of its size and blended in from
  15–70 m, so its tiling does not show across a long view), `heather_macro`/`heather_color`/
  `heather_scale` (large heather-brown patches of layer A), `shore_tint` (layer B paler on the beach
  than on the paths), `c_far` (rock read again at that multiple beyond 40–160 m) and `c_strata`
  (horizontal tone bands on steep faces). The pilot's `materials/ground_moor.tres`: A
  `coast_sand_rocks_02` (mossy patchy ground) at 6 m, B `rock_path` (brown stony earth), C Rock013,
  `a_far` 5, `heather_macro` 0.45, `c_far` 8, `c_strata` 0.6, no `rock_patches` (blue puddles).
- **Plan**: map Terrains draw in `wander plan` / `walk` as hill shade + 5 m contours + paths + sea
  (core/harness/plan_terrain.gdshader); other Snowfields keep hiding (`plan_visible` opts in).
- **Walk**: the scaffold writes `metadata/nav_cell = 0.25` and `metadata/nav_parse = 1` on map places:
  colliders only (heather and grass cards are not obstacles), coarser cells (a 0.1 m bake of a
  400 m route timed out at 600 s; 0.25 m bakes in about a minute). Fine for open land; a doorway
  you must walk through still wants 0.1.

## Recipes (tools/wander/landforms/, each a working landform.py to copy)
- **`plain_scarp.py`: a flat plain with an escarpment** (land-steppe). Keep the plain within a few metres
  over hundreds (more reads as hills). Make the scarp with `L.scarp(h, polyline, height=26, side=1)`: a
  ~55° face 0.7 × height wide with a scree apron and a flat crest; a `smooth()` ramp 60 m wide reads as
  a dune, not a scarp. A track climbs it through a notch whose ramp starts at the foot and cuts *back*
  into the plateau (`ramp = np.interp(z, [behind, foot], [top, foot])`); a ramp cut forward into the
  plain is 50% steep. Material: `c_ledges` 0.6–0.7.
- **`valley.py`: a U-valley with a lake** (land-alpine). The wall height against the sky is the whole
  look: keep each crest under ~0.35 × its distance from the route (about 20° up), or every view is wall
  (the first draft, 400–520 m crests 240–560 m out, showed no sky anywhere). FarLand peaks beyond the
  map give the height instead. Material: `rock_slope` 0.6 (see below), `c_ledges` 0.6, `snow_line`.
- **`gorge.py`: a stepped river gorge to the sea.** Walls are a few 2 m cells across, so they read as
  smooth ramps without `c_ledges` 0.8; line the wall foot seen from the floor path with cliff faces
  (`[[scatter]] line`, below). A bridge over it is a `[[prop]]` on the gorge line (both lips padded).

`L.side(polyline)` (signed distance, + left of travel), `L.scarp(...)` and `L.sees(h, a, b)` (is the line
of sight clear?) are new helpers in tools/wander/landform.py.

## Ground settings that mattered
- **`rock_slope` 0.6 on green valley walls.** The default 0.86 turns every slope over ~30° to rock, so
  a valley reads as grey walls round a green floor. At 0.6 only real faces are rock.
- **`c_ledges` (0..1) and `c_ledge_size` (m, default 4)**: horizontal ledges on steep rock, with lit
  lips and shadowed undersides, from two cheap macro reads. This is what makes a heightfield face
  read as rock at 50–300 m; 0.6–0.8 on scarps and gorges.
- **Snow by height**: `snow_line` (m, default off), `snow_fade` (m of blend, 40), `snow_slope` (faces
  steeper than this stay bare, 0.6), `snow_color`, `snow_rough`. Snow sits on ledge lips. Put the line
  above the highest flat ground or a level valley head goes white (alpine: 170 m, fade 45).
- **Far ground cover is automatic.** Beyond the tufts' fade the bare ground used to read as a clean
  plane. Terrain `grass_far` (default 0.6) now tints the ground toward the tufts' average colour where
  the paint has cover, from where the cards thin to where they end. 0 turns it off.
- **Tufts no longer go black under overcast or moonlight.** Half the cards were back faces, which
  Godot lights as facing down (ambient from below). Map Terrains now light both sides as facing up
  (foliage.gdshader `up_both_sides`). So the old workaround, `grass_tint` 0.95–1.0 under flat light,
  now reads pale yellow; tint for the colour you want (0.6–0.8) and check a full-size shot.
- **`grass_max_slope`** (0.85): no tufts on faces steeper than that (they stood out as dark hairs on
  cliffs).

## Scatter rules (NatureScatter; header of nature_scatter.gd)
- `height_band = [lo, hi]` (+ `height_fade` m): only between those ground heights, thinning over the
  fade. A treeline: pines `height_band = [12, 120]`, `height_fade = 50`.
- `min_slope` / `max_slope` (gradient, rise over run): `max_slope` 0.8 keeps trees off rock;
  `min_slope` 1 keeps rocks *on* it.
- `face_downhill = true` + `lean` (degrees): each item turns to face down the slope and tips forward,
  sunk to the lowest ground under its front edge. With `cliff_face_a/b` and `min_slope` 1 this lines
  every steep face in the extent.
- `line = [[x, z], …]` (relative to `center`): items set along the polyline instead, every
  `line_step` m (0 = 0.85 × the piece's width), front edge on the line, `line_offset` m downhill,
  ± `line_jitter`. A row of cliff faces along a wall foot. Put the line at the *foot* of the face, on
  the side the path is on: a line on the slope buries the pieces, and their backs poke through the
  ground as dark slivers (land-gorge ShotLip, from the older `terrain/cliffs.py` placement).

## Frame budget (read before adding detail)
Aim for a median under ~35 ms per view on the Intel GPU at medium (night-office is 32–35).
- **The ground's pixels are the frame.** About 10 ms is fixed whatever you place (tonemap 5, glow 2,
  SSAO 1, depth). The rest is mostly the ground shader times the screen area it covers. Hiding the
  Ground in land-alpine took 37 ms to 19–20. Trees, landmarks, rocks and FarLand each cost about 1 ms;
  grass cards at the pilot's density cost about 1 ms.
- **Sky is cheap and rock is not.** A steep rock pixel is read three times (triplanar), plus ledges
  and snow. Walls that fill the view at 100–400 m are the most expensive thing you can build. The
  valley recipe's rule (crest under 0.35 × its distance) also keeps the cost down.
- **Kit defaults do the rest; leave them on.** Terrain `ground_lod` 70 drops the normal maps between
  35 and 70 m and reads only the far rock beyond 160 m. `0` restores full detail: in land-steppe it
  added 3.0 / 1.7 ms. `grass_budget` 5000 shrinks `grass_fade` when `grass` × fade² would put more
  cards than that near the camera, with a warning. `grass_max_slope` keeps cards off cliffs.
- **Don't trust one reading on a busy machine.** The Intel GPU shares power with the CPU: land-steppe
  read 46.8 ms (p95 74) while other agents were working and 24.7 ms on a quiet machine, with the
  same content. `perf` now prints a WARNING when the CPU was busy or a view's p95 is over 1.6 × its
  median. Compare steps within one run (`--floor-steps`, which now also takes `set:Node:prop=value`),
  not runs an hour apart.

## Measured (Intel UHD 630, 1600×900, medium, vista_golden_hour)
- vista-pilot round 2 (moor paint and shader, 300k tuft tries faded at 18–32 m, a 380-tree wood,
  360 hill pines, 6 m far cells): median 30.9 / 27.0 / 30.8 ms, p95 35.1 / 40.3 / 34.4 (ShotVista /
  ShotCove / ShotRidge). With the tufts fading at 22–40 m it was 34.2 / 28.4 / 34.9: the tufts'
  fade distance is the dial (the cards are alpha-tested overdraw).
- Round 1 (FarLand, 20k moor cards, gorse, rocks, copse, 260 pines, 3 landmarks):
  median 28.5 / 25.0 / 27.1 ms, p95 40.3 / 33.1 / 31.5.
- What binds: the ground itself, per pixel. Hiding the Terrain (ground + sea) saved 10–13 ms; the
  scatter, FarLand and landmarks were each inside the ±3 ms noise. Halving the terrain's triangles
  (442k → 190k primitives) changed nothing measurable (that run was noisy: other load). So budget
  the ground shader (texture reads, triplanar) and the screen, not triangles or scatter draws.
- Load: a shots run of the pilot takes ~25 s on NVIDIA (300k tuft tries in GDScript are most of it).
- land-steppe (moonlit plain, scarp, 150k tufts), ShotStart / ShotEscarpment: 22.5 / 23.0 ms, p95
  29.4 / 26.9. In the same run, with `ground_lod` 0 and the old 250k tufts at 18–32 m, it was
  23.4–26.7 / 22.0–24.7. The builder's 46.8 ms (p95 74) was machine load.
- land-alpine (valley walls, lake, 150 pines, chapel, barn, bridge), ShotStart / ShotShoulder: 36.9 /
  37.1 ms, p95 50.2 / 53.3, against 43.1 / 40.0 (p95 55.0 / 47.7) before the walls were lowered and the
  shader LOD added. The new run was under moderate load (load average ~5), which shows in the p95.
  Ground hidden: 19.8 / 18.9 ms.

## Spike: why the kit's Terrain and not Terrain3D (2026-12-07)
Same height map, same views, both in one scene and toggled (`--floor-steps`), dusk preset:
| | ours (Terrain "map") | Terrain3D 1.1.0 |
|---|---|---|
| Intel ms, Vista / Cove | **23.3 / 21.4** | 30.1 / 33.7 (p95 38 / 77) |
| shots / walk | yes / yes (29 legs ok) | yes / only through a nav proxy mesh (no parser; 6 of 7 legs) |
| collision | 1 m heightmap, whole square | its own, needs FULL_GAME mode headless |
| library materials | ShaderMaterial with library textures | own packed texture arrays (albedo+height, normal+roughness) |
| cliffs | triplanar rock | lightweight shader has no triplanar |
| PS1 look | ordinary geometry | needs a forked shader (snapping vs its clipmap) |
| authoring | one script + layout lines | same height map + loader script + texture packing + control map |
Terrain3D wins on scale (clipmap LOD for multi-km ground) and editor brushes, neither of which an
agent-built 500 m place needs. It was removed again (no add-on in the repo, nothing in CREDITS).
Evidence: `places/vista-pilot/_shots/spike-terrain3d/`.

## Cliffs
Heightfield cliffs (coast `slope` 3, about 70°) with triplanar rock read well from 50 m to 600 m
(ShotCove, ShotSea). Far cliffs showed regular vertical stripes: a 3 m rock tile repeated across a
face 400 m off (moiré), coarse skirt cells (12–20 m) and one 30 m coast noise cutting evenly spaced
gullies. Fixed with `c_far` + `c_strata`, `skirt_fine_cell = 6`, and coast noise at several scales
with a varying `slope`. Reskinning `ice_crevasse.gd`'s cliff with `Rock013` (tested, sheet in
`_shots/spike-cliff/`) gives a wall of regular vertical flutes with a flat top: a mesa or a
columnar-basalt face, not a sea cliff, and it needs terrain holes. So no new cliff tool: heightfield
cliffs, plus the nature set's `cliff_face_a/b` prefabs where a cliff is seen up close (set them
with NatureScatter `line` or `face_downhill`, "Scatter rules"; not by hand-computed positions). Heightfields
can't overhang; that's accepted.

## Gotchas
- `walk` takes the shortest way between waypoints, not your path: on open land it cuts corners
  (fine; the player can too). Put a waypoint at every bend you care about and read `plan_route.png`.
- Scaffold heights leave out Terrain's `relief` noise (≤ 0.2 m): markers can sit a few cm off. After
  changing the land, markers follow by themselves while `place.tscn` is unedited (landform
  re-scaffolds); otherwise run `scaffold --markers`, or shots float or sink into a new hill.
- NatureScatter keeps off landform paths through `scatter_ok`, but only by the path's painted track
  plus the item's radius: a gorse bush can still stand a metre from the path. Keep a wood's dense
  core away from the route (inside a dense stand measured 41.5 ms) and run `walk`.
- Peat patches (paint R on flat ground) read as grey puddles if large or pale: keep them small and
  give layer B a dark `b_tint`.
- The `.r16` / `.rgba8` (older maps `.rg8`) are read with FileAccess; `wander release` ships them
  (release.py DATA).

## Water (lakes, rivers, falls above sea level)
The Terrain's `water` is the sea only. For a tarn, a stream, a fall or a lake at any height use the water
kit (docs/recipes/water.md, `assets/shared/prefabs/water/`; showroom `places/water-show`):
- **Shape it in `landform.py`**, after the paths:
  `h = L.lake(h, (x, z), (rx, rz), level, name="tarn")` carves the basin (cut only; it warns if the rim
  is lower than the level anywhere; `keep=` a mask it must not cut, such as a cliff that is its wall).
  `h = L.river(h, [(x, z), ...], width=3.4, depth=0.3, name="stream")` cuts the channel (cut only). The
  bed is the ground along the course, never rising downstream, or `profile=` one height per point or a
  function `(x, z) -> bed`. A river whose first point is in a lake gets the lake's outlet: an 8 m sill
  0.2 m under the level (a shorter sill let the lake run on down the channel). A path laid after a
  river fills the ford, and you are told. Both are drawn on the preview in blue and recorded in
  height.json.
- **Place the water in `layout.toml`** by the same names. The scaffold puts each node on the recorded
  course, so the water and its bed can't drift apart:
  ```
  [[lake]]
  name = "tarn"          # position, level and sill 0.3 from height.json
  clarity = 1.0          # any other key is passed to the node
  [[river]]
  name = "stream"        # points, width, depth from height.json
  [[fall]]
  river = "stream"       # a WaterFall at its last point, facing downstream
  ```
  Without a landform record, give them directly: `[[lake]] at = [x, z]`, `level`; `[[river]] points =
  [[x, z], ...]`, `width`, `depth`; `[[fall]] at = [x, z]`, `y`, `yaw`. Rebuilt this way, water-show (its own
  profiles passed as `profile=` functions) rendered almost exactly like its hand-written water.tscn.
- **The face behind a fall** is a smooth grey ramp without strata: give the ground material `c_ledges`
  0.7 (`c_ledge_size` 3.5).
- Cost: 2.8 ms for a loch filling half the view with a fall, spray and mist; a stream is within noise.

## Crossing and climbing the land (traversal kit)
Bridges over a gorge between two lips, boardwalks over marsh, stone steps and switchbacks up a slope,
ladders up a sheer band, rope/chain rails along a lip, cairns, waymarks, gates, a lever-worked
drawbridge: docs/recipes/traversal.md (`core/kit/traversal/`, showroom `places/traversal-show`).
They stand on the Terrain by themselves; put them in the place's `extras.tscn`. Shape the land for
them in `landform.py` (level lips, a sheer face for a ladder, a bench per switchback leg: see "What
mattered" there), and put `walk` waypoints on decks with an explicit `[x, y, z]`.

## Layout additions (2026-12-07, evening)
- `[[prop]] set = { key = value, … }` writes extra properties on the instance, so kit nodes that
  take points are one layout entry: numbers and bools as given, `[x, y]` / `[x, y, z]` become
  `Vector2` / `Vector3`, a list of `[x, y, z]` points becomes a `PackedVector3Array`, and a string
  that is already a Godot literal (`"Array[Vector3]([…])"`, `"NodePath(\"../X\")"`) is written as is.
  Example: `{ scene = "bridge_rope", name = "Span", set = { from = [12, 0, -40], to = [36, 0, -44] } }`.
- `[terrain] nav_cell = 0.2` sets the walk navmesh cell (default 0.25). Lower it for decks and
  bridges narrower than about 1.3 m; the bake gets slower.
- `[[prop]] scene = "name"` now finds a prefab in any folder of `assets/shared/prefabs/`.

## Mesa country and slot canyons (desert kit)
`tools/wander/landforms/mesa_slot.py` (worked place `places/desert-show`, docs/recipes/desert.md): a sand
plain under a mesa wall, a slot canyon through it (a trench along a wiggled polyline, floor 4–6 m, walls
8:1) ending in a straight reach aimed at a planar cliff across a walled oasis basin, and a gully to the rim.
Needs Terrain `cell = 1` (the slot), `cast_shadows = true` (the walls' shadows are the look) and the ground
material `assets/shared/materials/desert/ground_desert.tres` (`c_strata` 0.7, `c_ledges` 0.7,
`c_ledge_size` 5, `rock_slope` 0.72). Cliffs are `wall()`: face ≈ H/5, 7 m benches faded out at the top.

## Things that happen (events kit)
For the moments when the world answers: `docs/recipes/events.md`, prefabs in `assets/shared/prefabs/events/`,
showroom `places/events-show`. Put event props and their trigger zones in a sub-scene (`events.tscn`, a
`[[prop]]` at the origin), because they need NodePaths and polylines that a layout line can't carry; the
same sub-scene holds before/after shot markers with `metadata/events`. Shape in the landform what an
event uncovers or crosses: a crossing deeper than the lake's `wade_depth` (stepping stones open its wade
walls), a causeway ridge 1 m under a pool's level with ~1 m of water beside it after the drop (WaterDrain),
a notch behind a door portal. `wander walk` runs with every event at its end, so put waypoints on what
the events make (`{ at = [0, 10.3, 50] }` on the stones).

## Relics: destinations with a past (relics kit, 2026-12-07)
Big built things to walk toward: `docs/recipes/relics.md` (prefabs `rl_*` in
`assets/shared/prefabs/relics/`, scripts in `core/kit/relics/`, showroom `places/relics-show`). Single
sites go in as `[[prop]]` with `at`/`yaw` (they carry `metadata/pad`); pieces that need parameters or a
route (`RelicAvenue`, `RelicLine`, `RelicAqueduct` `points`) go in the place's `extras.tscn` at the origin,
and stand each post on the Terrain themselves. A stair into a lake needs a cutting in the landform
(relics-show's `terrain/landform.py`, "a cutting for the RelicStair").

## Caves, arches, stacks, overhangs and slot walls (rock kit, 2026-12-07)
Rock a height map can't make: `docs/recipes/rock-forms.md` (scripts `core/kit/rock/`, prefabs
`rock_arch_walk`, `rock_arch_great`, `rock_stack_table`/`_tall`, `rock_pillar`, `rock_overhang`,
`cave_mouth`/`_straight`/`_bend`/`_chamber` in `assets/shared/prefabs/rock/`, showroom `places/rock-show`).
Arches, stacks and overhangs are one `[[prop]]` each. A cave through a hill is a trench cut in the
landform (`trench()` in rock-show's `landform.py`, floor 0.3 m under the cave floor) roofed by
`RockTunnel`'s lid, which samples the Terrain; its mouth face hides the cut. `SlotCanyon` walls line
a trench the same way; end it 8 m inside the plateau so the trench makes the cliff notch. Both go in
`extras.tscn` with their `points`; cave waypoints need an explicit `[x, y, z]`.

## Volcanic land (docs/recipes/volcanic.md)
`tools/wander/landforms/caldera.py` is a caldera with a breached rim, a crater lake with an island, a lava field
and a black plain (showroom `places/volcanic-show`); `assets/shared/materials/volcanic/ground_volcanic.tres`
is its ground (black sand, paths, rock, moss carpet by the tint paint). Basalt columns (`BasaltColumns`:
organ-pipe walls along a landform face, walkable causeways, island tops, towers), lava boulders and the
geothermal prefabs are in `assets/shared/prefabs/volcanic/`.


## A railway (docs/recipes/rail-ride.md)
`core/kit/rail/railbed.py` runs in `landform.py`: `railbed.Line(L, control_points, heights=...)`, then
`halt`, `tunnel`, `viaduct`, `marker`, `h = line.cut(h)` (formation shelf, cuttings and embankments, the
tunnel slot), `cover *= line.bare`, `line.save(h)` before `L.save`. It writes `terrain/rail_<name>.json`,
which one `RailLine` node in `extras.tscn` builds from (track, viaducts, lined tunnels with a rock cap over
the slot, halts, poles), plus an `inspection_car` the player rides. Showroom `places/rail-show`.

## Glacier valley (glacier kit, 2026-12-07)
`tools/wander/landforms/glacier.py` (copy to `terrain/landform.py`) adds a glacier to the method: it
also writes `glacier.r16`/`.json`/`glacier_paint.rgba8`, which `GlacierSurface` (a `[[prop]]` at the
origin) turns into crevassed ice over the Terrain, and it prints the `glacier_cave` `[[prop]]` pos and
the ice heights along its marked route. Markers on the ice need `at = [x, y, z]`: the Terrain is 4 m
under the ice. Showroom `places/glacier-show`; details in docs/recipes/glacier.md.

## A deep forest (forest kit, 2026-12-07)
Set `environment` to `res://assets/shared/prefabs/forest/env/forest_mist.tscn` and the Terrain `material` to
`assets/shared/prefabs/forest/materials/ground_forest.tres` (fern tuft cards for `grass_textures`). Giants,
the canopy, far trunks and sun patches go in `extras.tscn`; a fallen-trunk bridge is a `[[prop]]`
(`trunk_bridge_18|26`, `level` = the lips' ground). For a ravine, use `bank=2.5` on `L.river`: the default
cuts steep walls into cones. Showroom `places/forest-show`; details in docs/recipes/deep-forest.md.
