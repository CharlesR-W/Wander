# Floating isles

Islands of turf and rock drifting over a cloud sea, joined by bridges. Scripts in `core/kit/isles/`,
prefabs in `assets/shared/prefabs/isles/`, showroom `places/isles-show` (markers ShotLanding, ShotBridge,
ShotBack, ShotUnder, ShotLip, ShotWide; headless checks in `places/isles-show/tools/probe.gd`).

## Islands (2026-12-07)

| prefab | what |
|---|---|
| `isle_small` | ~18 x 14 m top, 6 m cliff, 13 m deep |
| `isle_medium` | ~36 x 28 m, 10 m cliff, 24 m deep |
| `isle_large` | ~62 x 48 m, 3 m rise on top, 16 m cliff, 40 m deep |
| `isle_huge` | ~84 x 65 m, 4 m hill, 22 m cliff, 55 m deep |
| `isle_spire` | rock needle ~13 x 11 m, 42 m sheer jointed walls, flared foot, 54 m deep |
| `isle_far` | decor island ~50 x 38 m for 200-800 m away: coarse, no collision, no tufts |
| `void_return` | catches a fall into the void (below) |

**FloatingIsland** (`floating_island.gd`): origin = the middle of the top at **lip level**: the top
rises gently from about y 0 at its edge to `dome` in the middle. So `position.y` is the island's
height. Under the turf lip: a soil band with hanging roots, a sheer cliff (`cliff` m, world-space
strata ledges, joints, big crags, moss near the top), and a ragged underside tapering to `depth` m
with `stalactites`. Built at load from its exports; nothing generated is saved.
- Shape: `shape` isle/spire, `radius`, `aspect`, `lobes`, `crumble` (the lip's bites, m), `cliff`,
  `depth` (< 0 = auto), `flare` (wall widens toward its foot), `seed`.
- Top: `relief`, `dome`, a hill `rise` at `rise_at` (local XZ) of `rise_radius` (walkable while rise
  < 0.6 x rise_radius), `paths` (local XZ polylines, worn earth, sunk 6 cm, no tufts), `path_width`,
  `worn` (bare patches and a worn lip), `pads` ((x, z, radius): level spots; the lip is levelled too,
  for bridge heads and buildings such as a windmill).
- Rock: `strata`, `strata_h`, `joints`, `roughness`, `moss`, `lip`, `overhang`, `roots`.
- Tufts: `grass` (cards per m², 1.3), `grass_height`, `grass_fade`, `grass_tint`, `grass_textures`.
- Skin: `material` (default `materials/isle_ground.tres`, terrain.gdshader: A turf, B path earth,
  C rock on every face steeper than ~45° triplanar), optional `rock_material` (a triplanar
  StandardMaterial for everything below the turf, one more draw).
- `decor` (distant: ~1/5 the triangles, no collision, tufts, roots, paint or shadow), `cell` (mesh
  spacing), `collide`, `footstep` ("grass").

```
[ext_resource type="Script" path="res://core/kit/isles/isle_set.gd" id="isle_set"]
[ext_resource type="PackedScene" path="res://assets/shared/prefabs/isles/isle_medium.tscn" id="isle_medium"]
[ext_resource type="PackedScene" path="res://assets/shared/prefabs/isles/void_return.tscn" id="void_return"]

[node name="Isles" type="Node3D" parent="."]          # first child of the place root
script = ExtResource("isle_set")

[node name="Landing" parent="Isles" instance=ExtResource("isle_medium")]
position = Vector3(0, 50, 0)                           # y = the lip
paths = Array[PackedVector2Array]([PackedVector2Array(-6, 6, 0, 0, 7, -5, 14, -9.5)])
pads = PackedVector3Array(14.5, -9.7, 3)               # bridge head

[node name="VoidReturn" parent="." instance=ExtResource("void_return")]
fall_y = -5.0                                          # a few m under the cloud top
```
Place root: `metadata/nav_parse = 1` (colliders only, so tuft cards are not obstacles) and
`metadata/nav_cell = 0.2` for rope bridges.

**Ground API.** Each island answers analytically (noise, so it works before its mesh is built):
`height_at(x, z)` (local top; beyond the lip, the lip's height), `ground_at(world)`, `top_y()`,
`contains(world_xz, margin)`, `scatter_ok(x, z, r)`, `edge_toward(world_target, inset := -0.3)` (a
point on the lip toward a target, 0.3 m outside it: a bridge end) and `wall_at(y, angle_deg)` (the
cliff's distance from the axis at local y below the lip, ±`roughness` m: wind a stair round a spire
at wall_at + half its width + 0.3).
**IsleSet** (`isle_set.gd`) holds the islands (children or grandchildren). Put it first under the
place root, at the origin:
- `TimberMesh.find_ground()` (TrailBridge, Boardwalk, CliffSteps, RopeRail) finds it first:
  `ground_at(world)` is the top of the island under x, z (stacked: the top nearest the query's y),
  or the query's own y off every island (+ `margin` 0.6 m round each lip).
- It joins group "snowfield", so relics, lantern lines and FX that look there get `height_at(x, z)`
  (the highest top under the point; off every island, the nearest island's middle).
- NatureScatter: `ground = NodePath("../Isles")` with `respect_ground` (default): items stand only on
  tops, their radius + 1 m inside the lip, off painted paths. Or `ground` = one island.
- `isle_at(world)` returns the island itself.

**Bridges between islands.** Put a `pad` (radius 3) at each bridge head on the lip and the
TrailBridge ends at `edge_toward(other_island)`, i.e. 0.3 m *outside* the lip: the deck then meets
the turf at the edge. Ends 1-2 m inside the lip put the sagging deck under the turf lip of the higher
island (a 0.2-0.3 m step: `walk` finds no path). Print the points with a headless script (see
probe.gd `_info`). Rope bridges need `width` 1.5 here: at 1.2, `walk`'s navmesh (cell 0.2) lost the
deck.

**VoidReturn** (`void_return.gd`): nothing in the player or Place handles falling. It remembers
the player's spot after `hold` (0.5) s on a floor with floor all round (four rays `margin` 0.8 m out),
so a lip, a rope bridge or a narrow ledge never counts. Below `fall_y` the screen fades to `color`
(cloud white) over `fade_out`, the player is put back with zero velocity facing the remembered way,
and fades in over `fade_in`. Spawn before any safe spot. Inert under the harness.
Checked headless (`WANDER_PROBE=void`, probe.gd): off the west lip and off the bridge, both back to
the last spot on the island.

**What mattered.**
- One continuous grid per island: rings from the middle out to the lip, over the turf roll, down the
  soil band, cliff and underside to a tip, so there is no seam to hide; stalactites and roots are
  extra grids in the same mesh. One material (the terrain shader) does turf, path and rock by slope:
  one draw per island plus the tufts.
- Extruding the outline straight down made fluted columns and vertical light/dark stripes. Below the
  lip the outline turns with depth (`tw`), the fine bites wander with depth, and big crags (3D
  noise, ~radius/3) grow toward the foot.
- The underside: a rounded belly ((1-t)^0.6), lobing more toward the tip, crags capped at 30% of
  the local radius (more read as an artichoke), joints cut to a quarter (they radiated as creases),
  and 3-12 stalactites. A straight cone reads as a spinning top.
- The shader's `c_ledges` streaks drew vertical bands on round islands: off; the geometry has strata.

**Cost** (Intel UHD 630, 1600x900, medium, `perf --only ShotWide,ShotBridge`, golden hour + CloudSea,
5 walkable isles + spire + 3 decor): median 23.9 / 23.9 ms, p95 28.0 / 26.1, 8-12 draws, ~200k
primitives. Load: about 1.5 s for the eight islands (GDScript build). Triangles: small 3k, medium
10k, large 26k, huge 39k, spire 9k, decor 3-9k; near islands get automatic LODs.

**Gotchas.**
- `position.y` is the lip, not the island's middle: the cliff and underside hang below it.
- Keep islands to translation + yaw (no tilt, no scale): the ground API assumes it.
- The wall's crags can stand a little proud of the turf lip; from above that reads as rock spurs.
- `edge_toward` etc. follow the outline, which changes with `crumble`, `lobes`, `radius`, `seed`:
  re-place bridge ends after changing them.

**Still weak.** The turf lip is a smooth rolled edge with tufts, not broken sods; seen from right at
the edge, a spur can look like a slab. Undersides still show soft radial creases. The grass top is
flat-coloured between tufts (no flowers, stones). Waterfalls off the edges are not part of the kit.

## Cloud sea (2026-12-07)
`CloudSea` (`core/kit/isles/cloud_sea.gd`, shader `cloud_sea.gdshader`, prefab
`assets/shared/prefabs/isles/cloud_sea.tscn`): a sunlit cumulus deck below the islands, out to
the horizon. Test bed: `places/isles-clouds` (stand-in rock stacks; markers Sun, Away, Across, Down).

```
[ext_resource type="PackedScene" path="res://assets/shared/prefabs/isles/cloud_sea.tscn" id="cloud_sea"]
[node name="CloudSea" parent="." instance=ExtResource("cloud_sea")]
position = Vector3(0, 0, 0)   # y = a typical cloud top. Heaps reach ~+20 m, hollows ~-20 m, gaps lower
```
Only y matters: the mesh is centred under whichever camera renders it. Defaults suit
`vista_golden_hour` and `vista_clear_day` as they are. Exports, if you need them:
- Shape: `billow` (40 m, the middle domes; big domes are 3.4x, small puffs 0.3x), `billow_height`
  (30 m, the big domes), `heap_size`/`heap_height` (900 / 24 m, the broad swell), `coverage`
  (0.85; lower opens lanes and holes `gap_depth` 45 m down into darker cloud, never through), `detail`
  (0.6, small puffs and fine fluff near the camera), `shadows` (1, domes shading the hollows behind
  them from a low sun).
- Colour: `lit_color`, `shadow_color`, `hollow_color`, `energy` (2.2), `sun_tint` (0.5 of the sun's
  colour), `wrap`, `silver` (rims toward the sun), `glow`, `horizon_haze` (extra fog at the rim),
  `rim_rise_deg` (0.6).
- Motion: `follow_weather` (the look's wind via `Weather.wind_vector()` x `wind_scale`), else
  `speed` m/s toward `wind_deg`; `evolve` (domes swell and shrink).
- `lit_by`: empty finds the scene's DirectionalLight3D (Weather's `_Sun`), as FarLand does.

**What mattered.**
- One opaque mesh, not layers. A polar grid of 256 segments with rings no finer than 1 m (the
  player is always 30 m+ above) and coarser beyond 400 m (~50k vertices) follows the camera in 24 m
  snapped steps; the shader displaces it. Opaque means no overdraw and no way to see the void.
- Sphere caps, not value noise, make clouds. Jittered caps per cell joined by a smooth max give
  round puffs with soft creases; value noise alone gives sand dunes. Each cap is blended
  toward a smooth bump (`soft`): pure hemispheres read as bubble wrap and pebbles. A floor under the
  caps stops cells that are left uncovered from reading as pits.
- Octaves fade where the grid can't carry them (vertex spacing > 0.2-0.5 of the cell), so the
  far deck doesn't alias. The fragment shader puts the big domes back as shading only far out.
- One vertex-shader shadow sample toward the sun (is the deck 0.8 billows sunward higher than
  the ray?) gives the cool shaded hollows under a low sun that make it read as volume. Shadowed
  hollows keep 30% of the sun (light scattered on inside the cloud), or they turn into blue holes.
- Exposure: the sunlit term is partly normalised by how much sun a flat top gets. Without that the
  clear-day deck burned to white while the golden-hour deck stayed grey.
- Horizon: the outer ring rises to 0.6° above the eye line, which covers a photographed sky's grey
  horizon row. Fog distance is lengthened toward the rim (FarLand's VERTEX-times-k trick), so the
  look's own aerial-perspective fog takes the deck into the sky colour with no seam.
- Motion is accumulated on the CPU (`scroll`, `evo_time`), so nothing jumps at TIME's rollover.

**Cost** (Intel UHD 630, 1600x900, medium, off-screen `perf --floor-steps`, ±0.5 ms): the deck
adds 4.7 ms where it fills half the view (Sun: 18.5 with it, 13.8 without) and 5.7 ms looking
straight down onto it with the whole screen cloud (Down: 15.4 / 9.7). Of that, `detail` is
0.4-0.7 ms and `shadows` 0.7-0.9 ms. The rest is the vertex shader: the depth prepass runs it a
second time. Small puffs were per-pixel at first and cost 2.9 ms on a full screen of near cloud,
so they moved to the vertex shader (the grid near the camera is 1-3 m, fine enough). If a view
is over budget, set `detail = 0` and `shadows = 0`, or lower `segments`.

**Look settings.** The presets work as they are. Optional, in a place-local copy of the look:
- `fog_height` ~12 and `fog_height_density` 0.005-0.02 wrap mist round the island flanks where
  they enter the deck and soften the deck (0.02 is very dreamy and blurs the near puffs;
  `places/isles-clouds/look_golden_mist.tres`, state `isles_golden_mist`).
- The sky's `ground_color` up to a pale cloud colour (e.g. 0.62, 0.58, 0.66): it is the ambient
  light from below, so island undersides are lit by the clouds and not by dark ground.

**Gotchas.**
- Godot's front faces wind clockwise: the first mesh was invisible from above (back faces culled).
- Big cap heights stack up: the first deck rose 60 m and swallowed the islands. Node y is now a
  typical top, with heights centred on it.
- Keep `radius` (3700) under ~3800: the camera far plane is 4000 m and the vista drift dome sits
  at 3900 m.
- Nothing is shadowed onto the deck (unshaded): islands cast no shadow on the clouds.

**Still weak.** The far deck past ~1 km is smooth haze, with less heaped structure than the
concept. There is no translucency at the puffs' edges, only a rim brightening. Islands meet the
deck at a hard line unless the look has height fog. The golden-hour deck is lavender-white, not
the concept's peach (raise `sun_tint`). Motion (drift, swelling, the 24 m snap) is unverified
in stills.
