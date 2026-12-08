## Polar exterior: Weather, Snowfield, SnowDrift, Indoors (kit-polar, 2026-12-05, storm rework 2026-12-06)
Testbed: `places/kit-polar/` (hut in drifts, a glass room, a far ridge, a snowfield hole).
Render a state: `WANDER_WEATHER=<name> ./wander shots kit-polar [--draft]`. Names: any state, `storm` /
`storm_lull` / `storm_gust` (blizzard with the gust pinned at 0.5 / 0 / 1), `night_storm[_lull|_gust]`,
`<state>@0.3` (any pinned gust), `blizzard>clear:8` (a transition in progress).
- **`core/kit/weather.gd` (`Weather`)**: one node owns sky, sun/moon, fog, snow/hail particles and wind
  sound. **Delete the place's own WorldEnvironment** (Weather makes one). States are looks in
  `core/look/polar_*.tres`: `blizzard` (the station default: grey-white storm), `night_storm` (the same
  storm in the dark; snow and fog show only where lamps reach), `clear`, `overcast_hail`, `night`
  (clear starry). Look metadata carries sun, precipitation, indoor light and storm behaviour; add
  states with `looks = {"name": res}`. `set_state("night_storm", 60.0)` blends everything.
- **Storm** (group "Storm"): storm looks breathe on their own between lulls (a few hundred metres) and
  gusts (about 20 m): volumetric fog, depth fog, flake density and speed, ground drift, a veering wind
  and the wind sound (volume and pitch) all follow one gust value. `gust_range` (part of the 0..1 scale
  used), `gust_period` (s between gusts), `gust_veer` (degrees), `gust_pin` (>= 0 pins it). Per look:
  `metadata/gust_vfog`, `gust_fog_end`, `gust_precip`, `gust_wind` (Vector2 multipliers at lull, gust),
  `gust_db`, `storm` (0..1), `drift_*` (the ground-drift layer).
- **Day and night**: `day_night = true` alternates `day_state`/`night_state` (default blizzard /
  night_storm) every `day_night_hold` s with a `day_night_fade` s dusk, in view. Off by default.
- **Changes the player shouldn't see**: `change_only_when_unseen` queues requests until the camera is
  in a concealed `Indoors` (`sky_visible = false`, no portal on screen); a request made while concealed
  applies instantly. `advance_sequence` + `advance()` (or `weather_trigger.gd` with `mode = "advance"`,
  `once = false`): next listed state; ignored until the sky has been seen since the last change.
  `auto_cycle`/`cycle_hold` remain (timed). `sun_azimuth` rotates every state's sun.
- **Interiors** (`core/kit/indoors.gd`, a box: origin = interior floor centre, `size`): clears the
  weather's fog inside, steady indoor ambient (`daylight` x the state's indoor light), muffled wind, and
  its own grade: `exposure`/`contrast`/`saturation` replace the storm's, plus `storm_cast` (0..1; < 0 =
  auto from daylight, 0.15 underground .. 0.6 all-glass): the share of the storm's pale, cool,
  desaturated grade let back in, breathing with the gusts. Depth fog fades out inside. `sky_visible =
  false` marks a concealed room: there Weather switches off volumetric fog, sun, snowfield and all
  particles (that is what makes underground wings cheap). `portals` (Array[AABB], local): openings in a
  concealed room that can still show the sky (while one is on screen the room counts as seen).
- **Snow never shows indoors**: flakes inside any Indoors box near the camera are dropped in the flake
  shader (`core/look/precip.gdshader`, up to 8 boxes), whatever the roof is made of (glass too); a
  512² heightfield also kills flakes under outdoor roofs. Streaks always run with the wind (no
  turbulence). Two layers crossfade between states, a third is ground drift (`drift_particles`).
- **Indoors fog clearing (`clear_fog`, FogVolume density −4)** clears only its own box: Godot clamps fog
  density at 0 per fog cell, so −4 behaves exactly like −1.2 × the storm's density, and rays passing
  through a box lose only the fog inside it (tested 2026-12-06 with posts behind and beside a box in
  kit-polar `FogTestBox`: identical). It works on the froxel grid (64×64 screen tiles, depth slices
  ~1–2 m at 20–40 m), so it bleeds up to about half a cell past the box: keep boxes ~0.15 m inside glass.
  Objects inside or seen through a long glass hall do read crisper; that is the clear air in the
  hall. If a room should keep the storm's haze, set `clear_fog = false`.
- **Sun vs buried rooms**: `sun_cull_mask` (default all layers but 20). Put caves and shafts on render
  layer 20 only (`layers = 524288`) and no sun lights them through the ground.
- **EnvZone** overrides now go through Weather (`push_env_override`/`pop_env_override`): they hold over
  transitions and gusts, and exit restores the current weather. `vfog_grid` (default 64x64) sets the
  froxel grid while Weather is in the scene (project default 96x96 costs ~3x as much).
  Flakes (`core/look/precip.gdshader`) scatter lamp light whatever the quad's angle (custom `light()`,
  forward-scattering; `lamp_scatter` 1.5, sun scaled by `sun_scatter` 0.25), so snow streaks through
  lamp pools at night. Flakes only exist within `box_size` (24 m) of the camera, so in looks with
  `lamp_snow` > 0 (night_storm) the 4 nearest outdoor Fixtures 12–45 m away get a small emitter of
  their own (`lamp_snow_count`, `lamp_snow_range`; ≤3k particles each, off in day looks and when the
  sky is unseen).
- **`core/kit/snowfield.gd` (`Snowfield`)**: rolling ground, walkable `size` square (footstep "snow") plus
  a visual skirt to `horizon`. `flat_areas` (Rect2, local XZ) under footprints sit at `flat_height`.
  `holes` (Rect2, local XZ) are cut out of mesh, skirt and collision with straight edges (collision is
  then a trimesh). `cast_shadows` (off) for low-sun shadows. Hidden in `plan` renders.
  **Shape** (2026-12-06; deterministic from `seed`; faded to nothing within `relief_margin` (18 m) of
  every flat area and hole edge, so doors, rims and banks stay flat): `wind` (Vector2, keep it the
  look's `precip_wind` x,z: 12, 3.5) lays everything along the storm. Opt-in, because they move the
  walkable ground: `dunes` (whalebacks ~70×20 m; **0.8**), `hollows` (scoops ~35 m; **1.0**),
  `sastrugi` (~10×3 m ridges, only at `cell` ≤ 1; **0.12**). On by default and visual only:
  `far_relief` (8 m, ~250 m rises beyond the walkable square; reads as landscape in a lull),
  `skirt_growth` (1.2; lower = more shape far off, more triangles). After turning on dunes/hollows,
  run `walk`: a Spawn or waypoint left at the old y can end up under the ground (spawns fall through).
  The shape noises are sampled in Snowfield-local XZ, so moving or re-centring a field changes every dune.
  To keep another field's ground, set `noise_offset` = new position − old position (XZ); the fades and
  horizon sink stay local (a few cm of difference near the base). Hand-written `.tscn` lines for script
  properties must come **after** `script = ...`, or Godot drops them silently.
  Ground material: unset or the shared snow.tres now means `snowfield.tres` (`core/look/snowfield.gdshader`,
  flat XZ projection, 5 texture reads instead of 12): ripples, streaks, windward/lee tone and a fake
  overcast skylight (`relief_shade` 2.4) that makes slopes read in sunless storm light, plus the
  baked vertex `tone` (hollows darker and cooler, crests brighter). kit-polar: 120 m field ≈ 140k
  prims, storm 20–27 ms on UHD 630, same as before.
- **`core/kit/snow_drift.gd` (`SnowDrift`)**: `bank` (origin at the base of a wall's outside face,
  spreads +Z; keep `length` within the wall), `dune`, `mound`; sits on the Snowfield.
- **`assets/shared/materials/snow.tres`**: Snow008A ripples (~7 m tiles) plus a ~40 m detail layer of
  soft tone and wind-scour undulation (so it isn't flat carpet from a tower).
- Wind sound: `sound_blizzard` (also used by night_storm), `sound_overcast_hail`, `sound_clear`,
  `sound_night`; `sounds = {"state": stream}` for others. Low-passed and ducked indoors.
- **Cost** (UHD 630, 1600x900, medium, 2026-12-06, other renders sharing the GPU): kit-polar storm
  outdoors 21-31 ms (gust 21-29, night_storm 22-33), was 27-34; inside the hut 35-43 (two shadowed
  lamps). `as-l1` (underground) 28-41 ms, was 43-58 (its own interior look alone: 37-51). Remaining
  cost in concealed rooms is the room's own SSAO (~6 ms) and glow (~3 ms).
```
[ext_resource type="Script" path="res://core/kit/weather.gd" id="weather"]
[ext_resource type="Script" path="res://core/kit/indoors.gd" id="indoors"]
[ext_resource type="Script" path="res://core/kit/snowfield.gd" id="snowfield"]
[node name="Weather" type="Node3D" parent="."]
script = ExtResource("weather")
state = "blizzard"
gust_period = 45.0
[node name="Snowfield" type="Node3D" parent="."]
script = ExtResource("snowfield")
size = 160.0
flat_areas = Array[Rect2]([Rect2(-6.5, -5, 13, 10)])
holes = Array[Rect2]([Rect2(12, -14, 3, 6)])
[node name="HutIndoors" type="Node3D" parent="Hut"]
script = ExtResource("indoors")
size = Vector3(8, 3, 5)
daylight = 0.5
[node name="BunkIndoors" type="Node3D" parent="Bunk"]
script = ExtResource("indoors")
size = Vector3(6, 2.7, 4)
sky_visible = false
daylight = 0.0
```
- Gotchas: (1) `glass_clear.tres` reflects a pale fake sky at a fixed `reflect_energy`: at night it
  shows as grey-blue slabs; use a night copy or lower it when the state is dark. (2) The clear state
  (steel sky, low sun, crisp far ridge, spindrift) is kept but no longer used by the station.
  (3) Every concealed room needs `sky_visible = false`; a room left `true` pays for the storm.

