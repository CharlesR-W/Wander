# Water: lakes, rivers, falls (2026-12-07)

Water at any height, for landscapes (docs/fast-levels/LANDSCAPES.md). Scripts in `core/kit/water/`,
prefabs in `assets/shared/prefabs/water/` (`wander catalog --kind props` lists them). The sea stays the
Terrain's own plane (`water`, `water_level`); everything here sits on top of the Terrain and reads its
heights through its public `height_at()` only. Showroom: `places/water-show` (a tarn, a stream with a ford
and a cascade, a 13 m fall into a loch, a river out to the sea) under `vista_overcast_far` and
`vista_golden_hour` (`WANDER_WEATHER=vista_golden_hour`); its `terrain/landform.py` cuts the beds and
writes `water.tscn` on the same courses; `motion.py` renders the motion strips in `_shots/motion/`.

## The pieces

| prefab (script) | what a builder writes | what it does |
|---|---|---|
| `water_lake` (`WaterLake`) | one node: position over the deepest part of a hollow, **y = the water level**. Works as a `[[prop]]` (`pos = [x, level, z]`) | Flood-fills the basin (ground more than `sill` 0.12 m under the level, connected to the node, within `max_radius`) on the Terrain's own mesh grid, with the depth per vertex. Or `polygon` (local XZ) for a pool; without a terrain a polygon pool is `depth` deep on any floor. |
| `water_pool` | the same, a 9 × 8 m polygon pool | Springs, garden ponds, a pool in a hollow; no wade walls. |
| `water_river` (`WaterRiver`) | a node at the origin with `points = PackedVector3Array(x, 0, z, …)` (source first; y ignored on a terrain), `width`, `depth` | Ribbon along a Catmull-Rom of the points, a cross-section every `step` m, `lanes` quads across, reaching `overlap` beyond each bank. Needs a scene (a `[[prop]]` can't carry points). |
| `water_fall` (`WaterFall`) | a node at the lip at the water surface, water leaving toward its −Z; next to a river's last point it snaps to it (position, direction, width) | Falling sheet to the pool or ground below (`drop` 0 = found), churn, spray, mist, sound. Works as a `[[prop]]` (`pos` = lip, `yaw`). |

Scene text (from `places/water-show/water.tscn`):
```
[ext_resource type="PackedScene" path="res://assets/shared/prefabs/water/water_lake.tscn" id="lake"]
[ext_resource type="PackedScene" path="res://assets/shared/prefabs/water/water_river.tscn" id="river"]
[ext_resource type="PackedScene" path="res://assets/shared/prefabs/water/water_fall.tscn" id="fall"]
[node name="Tarn" parent="." instance=ExtResource("lake")]
position = Vector3(-25, 36, -128)
sill = 0.3
[node name="Stream" parent="." instance=ExtResource("river")]
points = PackedVector3Array(-12, 0, -122, -4, 0, -110, …, 0, 0, -16)
width = 3.4
depth = 0.3
[node name="Fall" parent="." instance=ExtResource("fall")]
position = Vector3(0, 23.4, -16)
```
Put them in a sub-scene listed as a `[[prop]]` at the origin, so `scaffold --force` keeps them.

## How each part looks right
- **One look for all water.** `water_common.gdshaderinc` takes the sea's colour and its two noise normal
  maps (`core/look/water.tres`), so lake, river and sea match. All of it is alpha-blended with no screen
  reads (no depth texture, no refraction, no SSR).
- **No hard shoreline.** Water depth is baked per vertex from the ground *as drawn* (`WaterGround.h()`
  interpolates the Terrain's own 2 m grid and its diagonal), so the surface meets the ground exactly where
  the depth reaches 0; the shader fades it in over `edge_fade` (0.16–0.22 m) of depth and shows the bed
  (`shallow_color`) through shallow water, deepening to `deep_color` over `clarity` m. A vertical cliff
  still meets the water in a sharp line, as it should.
- **No mirror-white lakes.** Grazing-angle water reflecting a bright overcast read as ice (land-alpine's
  lake). The script measures the terrain skyline on 16 bearings from the water; where the reflected ray
  points under it, the sky reflection is turned down and the land added instead (dark at the waterline,
  the look's haze colour just under the ridge, both taken from the fog colour at build). The switch is a
  soft band (±0.05 rad): a hard one made black specks on rippled water.
- **Wind.** The lake shader includes `core/kit/ambient/wind.gdshaderinc`: ripples drift downwind and
  AmbientWind's travelling gusts roughen it in patches (cat's paws). Put a `wind` prefab in the place.
- **Flow without seams.** The river's UV.y is *travel time* from the source (s), not distance. Textures
  sampled at `UV.y − TIME` move downstream at the local speed everywhere and stretch where it is fast,
  with no two-phase flow-map blending (the speed only changes along the flow). Two layers at 1.0 and 0.72
  of the speed keep it churning. Speed = `speed` × (1 + 12 × slope), 0.8 × `speed` to 5 m/s.
- **River surface.** Bed = lowest drawn ground across the middle half, + `depth`; then a pass from the
  mouth upstream: the surface never rises downstream and a dip fills as a pool to the next lip (at most
  `max_pool`). Towards the edges each vertex is held within a few cm of the ground, so on an *uncarved*
  bed (a side slope, a flat field) the ribbon is a shallow draped sheet with soft sides, not a ribbon in
  the air. Bends tilt by v²κ/g (≤ 6 cm). White water from `white_slope` (8 %) to full (32 %), running on
  ~5 m below a step; churn foam covers 0.6 × white² of it; thin broken streaks drift on smooth water; a
  lace line at the banks. On a source lake it starts at the lake's level, faded in over `fade_in` m on
  the lake; into a lake it sits 2 cm over it and fades out over `fade_out`; into the sea it keeps covering
  the Terrain's sea plane inside a channel cut below sea level until both banks are under water.
- **Falls.** `layers` (2) alpha cards on the ballistic path (`lip_speed` 1.6 m/s out), hugging the lip and
  `clearance` 0.5 m off the face below; one path for all columns (per-column paths made a saw-tooth).
  UV.y is fall time, so streaks and clumps fall with real timing and lengthen as they accelerate. A short
  glassy tongue, then broken white streaks with gaps that show the rock; beyond 45–200 m the sheet turns
  solid white, so it is a white thread at 300 m. Foot: churn disc (over a lake only), AmbientAir spray
  (bursts every ~1 s, 24 particles) and a small mist (3 sprites), drawn after the sheet (render_priority).
- **Seen from below** (an eye under a lake's level, looking up an outlet notch) the surfaces discard
  themselves; before that the underside showed as a white sheet.

## Wading and keeping people out
Water has no collision; the bed is the terrain, so a shallow ford is just walkable ground under water
(`walk` crosses both fords in water-show). **Lakes:** 1 m invisible walls (`_WadeWalls`) where the water
first gets deeper than `wade_depth` (0.8 m), up to the level + 0.4 m, like Terrain `wade_walls`: the
player wades in to the thigh and stops, the eye never goes under. `wade_depth` 0 = none (then the
terrain must keep people out). **Rivers:** none; keep `depth` ≤ ~0.5 so every reach is a ford, and make
a deep pool a WaterLake. **Falls:** none; the cliff or the pool's walls do it. No wading footstep sound yet.

## Sound (automatic; `sound = false` / `sound_spacing = 0` to leave out)
- Lake: `sound_lake.tscn` at its centroid with `metadata/radius` = its equal-area radius (Soundscape's
  lake layer).
- River: `sound_stream.tscn` every `sound_spacing` (20) m, +4 dB × white water, at most 16.
- Fall: `sound_waterfall.tscn` at the foot.

## Cutting a bed (landform)
The ribbon is robust on an uncarved bed but reads best in a channel. `places/water-show/terrain/landform.py`
has the 15-line `river(h, pts, width, depth, prof_z, prof_h, bank)`: walks the same Catmull-Rom as the
ribbon, bed height from a profile, cuts (never fills) `bed + depth × smooth(0.25 hw, hw, d) + (d − hw) ×
bank`. Call it **after** `L.path`, so the fords stay wet. Lake basins: an ellipse cone `max(bottom, level +
k (r − 1))` that rises steeply beyond r 1.15 (without that the cone carved the whole valley). Outlet
sills: bed 0.2 m under the lake level for **8 m** of length and lake `sill` 0.3: a shorter or deeper sill
lets the basin fill run on down the channel (the lake then covers the river all the way to the sea; the
fill warns when it reaches `max_radius`). Keep Terrain `relief` ≤ 0.05 near sills.

## Cost (Intel UHD 630, 1600 × 900, medium, one `perf --floor-steps hide:Props/water`)
- ShotLoch5 (the loch filling the lower half, the fall, spray, mist in view): 20.0 ms with water, 17.2
  without: **2.8 ms** for all of it.
- ShotStream5 (stream, ford, cascade): 23.4 with, 26.8 without: inside the ±3 ms noise (≈0).
- Geometry: tarn 1 046 triangles, loch 2 684, a 115 m stream 1 260, fall 2 × 320. Build at load:
  well under a second (GDScript height queries).
- Debug: `WANDER_WATER_DEBUG=1` prints each body's level, area, triangles, river profile and fall foot.

## Gotchas
- Lake colours (land reflection) are taken from the look at load; a Weather change later leaves them.
- Godot transparent order is render_priority first: lake 0, river 1, fall sheet 2, churn 3, spray and
  mist 4. A mist sprite behind the fall still draws over it (soft, not noticed).
- The heightfield face behind a fall is a smooth grey ramp from 5 m (water-show's scarp): line it with the
  nature set's `cliff_face_a/b` where people stand close (LANDSCAPES.md "Cliffs").
- Rivers are built after lakes; a fall after rivers (it is deferred twice). Don't rotate or scale lakes or
  rivers (their meshes are built in world space).
