## Ice kit (arctic-station prep, 2026-12-06, revised the same day; testbed `places/kit-ice/`)
Glacial ice: white frost on the surfaces, deep blue only where the ice is thick (recesses, cores,
cracks). World-triplanar (no UVs), one draw call per node, trimesh collision, built at load like `Room`.
- **Material** `assets/shared/materials/ice.gdshader`, used by `ice_white.tres` (cavern walls,
  crystals), `ice_glassy.tres` (less frost, more clear lenses: the hex-column presets),
  `ice_blue_core.tres` (all-blue ice) and `ice_floor.tres` (compacted snow, Snow006, `textured = true`).
  How it reads as ice: `ice_scallops.png` (`tools/ice/make_scallop_texture.py`) adds ~0.7 m ablation
  dishes (normal + height); frost (`frost`, `frost_up`, `frost_ridge`) whitens upward faces and
  ridges; under it a body colour runs pale → deep blue with thickness (baked cavity in vertex `COLOR.b`,
  core in `COLOR.r`, banded strata `band_*`); clear dark lenses (`lens_amount`) and internal fractures
  sit *behind* the surface (parallax) and catch light rather than glow (`crack_glow` 0); a custom
  `light()` wraps light past the terminator as blue (`wrap`, `scatter_color`) with GGX glints.
  `AO = COLOR.b` stands in for SSAO. Opaque, two-sided, ~9 texture fetches (was ~21).
- **Crevasse material** `ice_crevasse.tres` uses `ice_crevasse.gdshader`, a frozen copy of the
  original ice shader, because the crevasse's look was approved. Don't point it at `ice.gdshader`.
- **Cavern shell** `core/kit/ice_cave.gd` (`IceCave`): large smooth swells (`relief`,
  `ceiling_relief`, `squareness`) plus big scalloped dishes (`scallop_size` 6 m, `scallop_depth`
  0.55) at `cell` 1.0 m, smooth-shaded (`softness` 0.9), concavity baked into vertex colour
  (`cavity`: ambient occlusion and bluer ice in recesses; `recess_blue` for the deepest). Origin =
  floor centre; walls at ±size.x/2, ±size.z/2. `openings` cut exact rectangles in a flat patch of wall
  with a reveal (walkable sill if raised); openings on different walls no longer disturb each other's
  edges. `flat_spots` = Vector3(x, z, r) force floor y = 0; `floor_height_at(x, z)` is callable.
  `keep_clear` = Array of AABB: the walls never bulge to within 0.3 m of them (catwalks and ladders
  near a wall; walls can otherwise bulge ~2.3 m inward). `visual_layers` (also on `IceFormation`)
  puts underground ice on its own render layer (below).
- **Multi-chamber cave** `core/kit/ice_cavern.gd` (`IceCavern`, testbed `places/kit-ice-cavern/`):
  IceCave's look in one implicit field meshed with surface nets: `chambers` (flat floor at center.y,
  dome), `passages` (polylines of floor points: ramps, slots, squeezes, fissures), `solids` (pillar,
  blob, shelf), `portals` (flat face for an airlock; bulkhead plate = (w + 2 margin) x (h + margin),
  bottom edge on the sill), `clear`, `exclude`, `flat_spots`, `dark_below`. Full contract in the
  header. Meshes are cached in `user://ice_cavern_cache/` (first build of a big cave takes ~2-6 s).
  Keep fissures/slots >= 2.5 m wide; walls never close a gap to less than ~1.2 m.
- **Formations** `core/kit/ice_formation.gd` (`IceFormation`, kind columns | crystals | terrace) and
  presets in `assets/shared/props/ice/`: `hex_columns_a` (to 7 m, cascades up toward -Z),
  `hex_columns_b` (low, 2.6 m), `crystal_cluster_a` (to 10 m), `crystal_cluster_b` (3.5 m), `terrace_a`
  (3 ledges of 0.9 m stepping up toward -Z; tops exactly flat at 0.9/1.8/2.7 m). Rotate/scale freely.
- **Crevasse** `core/kit/ice_crevasse.gd` (`IceCrevasse`): chasm along X, fluted vertical walls
  fading to near-black at `depth`, ends pinch shut. `rim_rect()` returns the local XZ Rect2 the node
  covers (snow rims, and the cliff when on): cut exactly that out of the snowfield. Optional north
  ice cliff (`ridge_height` > 0, default 0 = unchanged): the north (-Z) wall continues up to
  `ridge_height`, a plateau `ridge_plateau` deep falls `ridge_fall`, then a snow slope `ridge_back`
  long; over the last `ridge_wrap` m the crest curves south across the pinched tip and an apron falls
  away beyond each end, so the rect grows to x = ±(length/2 + ridge_back). `portals` =
  [{"x0", "x1", "y0", "y1", "z", "margin"}] (local): a hole in the north face with the ice round it
  cut back to the plane z; the wing fills it. `visual_layers` lets a layer-limited sun light it.
- **Floodlight** `assets/shared/props/floodlight.tscn`: tripod, twin glowing heads, one SpotLight3D
  (5800 K-ish white, 30 m, unshadowed by default; `shadows`, `tilt`, `energy`, `beam` for haze shafts).
  Heads face -Z; rotate Y to aim (θ = atan2(-dx, -dz) to aim at a point dx, dz away). `tilt` 3-6
  throws a pool up the nearest wall, which reads better than another pool on the floor.
- **EnvZone** `core/kit/env_zone.gd` (Area3D + BoxShape3D): while the player is inside, overrides
  Environment properties (restored on exit) plus renderer-wide `ssao_quality`, `ssao_half_size`,
  `vfog_size`, `vfog_depth`. Quality levels still win (never re-enables what the quality turned off).
  The harness applies it to shots/perf cameras inside it, so `perf` measures what the player sees.
  The cavern uses `{"ssao_enabled": false, "volumetric_fog_enabled": false, "fog_enabled": true,
  "fog_density": 0.012, "fog_light_color": Color(0.36, 0.43, 0.52, 1), "fog_light_energy": 1.0,
  "fog_sky_affect": 0.0}`: dark blue-grey depth fog instead of volumetric fog, no SSAO (the baked
  cavity does its job). A softer option that keeps lamp halos: `{"ssao_enabled": false, "vfog_size": 64,
  "vfog_depth": 64}` (~8 ms more).
- **Haze** `assets/shared/props/ice/cavern_haze.tscn`: a FogVolume (density 0.02, faint emission).
  Only does anything where volumetric fog is on, so it is inert under the EnvZone above.
- **Breath** `core/kit/cold_zone.gd` (Area3D + CollisionShape3D): on player entry adds a small
  CPUParticles3D to the player's camera: a small faint puff low in the view every `breath_period`..
  `breath_period_max` s at random, in camera space (world-space puffs got walked through and filled the
  screen; the user found them "way too big", 2026-12-08); freed on exit. `preview =
  true` shows a stream on `wander shots` cameras inside the zone (testing only); several preview
  zones now share the emitter correctly.

```
[ext_resource type="Script" path="res://core/kit/ice_cave.gd" id="cave"]
[ext_resource type="Script" path="res://core/kit/env_zone.gd" id="envzone"]
[ext_resource type="Script" path="res://core/kit/cold_zone.gd" id="cold"]
[ext_resource type="Material" path="res://assets/shared/materials/ice_white.tres" id="ice"]
[ext_resource type="Material" path="res://assets/shared/materials/ice_floor.tres" id="icefloor"]
[ext_resource type="PackedScene" path="res://assets/shared/props/ice/hex_columns_a.tscn" id="cols"]
[ext_resource type="PackedScene" path="res://assets/shared/props/floodlight.tscn" id="flood"]
[sub_resource type="BoxShape3D" id="cavebox"]
size = Vector3(44, 14, 36)

[node name="Cavern" type="Node3D" parent="."]
position = Vector3(-112, -23, -6.2)
script = ExtResource("cave")
size = Vector3(44, 14, 36)
openings = [{"wall": "e", "at": 0.0, "sill": 4.5, "w": 2.0, "h": 2.8, "depth": 0.2, "margin": 2.5}, {"wall": "n", "at": 0.0, "sill": 1.36, "w": 2.0, "h": 2.8, "depth": 0.2, "margin": 2.5}]
flat_spots = [Vector3(-3.48, 0, 1.5)]
keep_clear = [AABB(19, 3.8, -13.8, 1.2, 2.0, 13.1)]
wall_material = ExtResource("ice")
floor_material = ExtResource("icefloor")
visual_layers = 4

[node name="Columns" parent="Cavern" instance=ExtResource("cols")]
position = Vector3(-8, 0, 12)
visual_layers = 4

[node name="Flood1" parent="Cavern" instance=ExtResource("flood")]
position = Vector3(6.5, 0, -2.5)
rotation_degrees = Vector3(0, -45, 0)
shadows = true

[node name="Env" type="Area3D" parent="Cavern"]
position = Vector3(0, 7, 0)
script = ExtResource("envzone")
overrides = {"ssao_enabled": false, "volumetric_fog_enabled": false, "fog_enabled": true, "fog_density": 0.012, "fog_light_color": Color(0.36, 0.43, 0.52, 1), "fog_light_energy": 1.0, "fog_sky_affect": 0.0}
[node name="Shape" type="CollisionShape3D" parent="Cavern/Env"]
shape = SubResource("cavebox")

[node name="Cold" type="Area3D" parent="Cavern"]
position = Vector3(0, 7, 0)
script = ExtResource("cold")
[node name="Shape" type="CollisionShape3D" parent="Cavern/Cold"]
shape = SubResource("cavebox")
```
Gotchas:
- **Underground vs the sun.** The cave shell casts no shadows, so a DirectionalLight sun would light
  the cavern floor through the ice. Put the shell, formations (`visual_layers = 4`, layer 3) and any
  meshes the floods light (floodlight, catwalk: their `layers`) on layer 3, and leave layer 3 out of the
  sun's `light_cull_mask`. Floods and fills keep the default all-layers mask.
- Footsteps default to "snow" (core/audio/footsteps/snow).
- Keep formations ~2.5 m clear of the walls: the shell bulges inward by up to ~2.3 m and swallows
  them. Use `keep_clear` for anything that must stay clear (catwalks, ladders).
- Raised openings (sill > 0) don't flatten the floor in front of them: add `flat_spots` under the
  steps and landing that reach them.
- Don't stand a floodlight right beside a shot's camera pointing the same way: its beam washes the view.
- Shadowed floods cast dithered, blocky shadows into volumetric fog (64³); keep at most one, and
  none in front of formations, if volumetric fog stays on.
- Breath is unshaded white; lower `tint` in dim places.
- Lighting of the testbed: Environment ambient 0.25 (cool white), two unshadowed OmniLight3D fills
  high in the vault at 0.8 (range 26), five floods (one shadowed). Darkness between the pools comes
  from the low ambient plus the dark depth fog.
- Godot's `wander perf` timings swing ±10 ms while other agents render; take the minimum of 2-3 runs
  and watch the crevasse views as a control.
- `wander perf` (UHD 630, medium, 1600×900, min of runs): cavern views 21-26 ms with the EnvZone (were
  39-47 ms before this revision; the crevasse control views moved 30-32 → 25-29 between those runs, so
  load differed a little). Roughly: SSAO off ~10 ms, depth fog for volumetric fog ~8 ms, the cheaper
  shader (9 fetches, was 21) ~5 ms. The ice shader's custom `light()` costs about what the built-in did.


## Guarding a crevasse or fissure (2026-12-08)

- The user fell into the arctic cavern's fissure and was stuck. A walkable lip anywhere along a pit needs a
  barrier: `core/kit/railing.gd` polylines ~0.5 m back from the lip, closed onto bridge rails and into the
  ice at the ends (`FissureRailN/S` in `places/arctic-station/wings/cavern.tscn`).
- Finding the lips: `/tmp`-style probe (flood fill of standable cells from the waypoints, then cells that
  can't get back) is quicker than walking; sample ground heights under each rail point, the ice is uneven.
- Backstop: `core/kit/fall_return.gd` (FallReturn, a VoidReturn that triggers on Area3D boxes instead of a
  height): one node per place, an Area3D child per pit bottom. It fades and puts the player back on the
  last solid ground they stood on. Inert under the harness.
