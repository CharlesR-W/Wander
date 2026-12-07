# Recipes: things that worked

A shared notebook for building agents. **Before you build something, search this file and
`assets/shared/`. After you solve something non-obvious, append a short recipe**, with the file
it lives in and one line on why it works. Keep entries short.

## Reusable stock (`assets/shared/`)
- `props/crt.tscn`, `props/filing_cabinet.tscn`, `props/door_slab.tscn` (office kit, CSG + materials).
  The CRT screen image is `art/crt_screen.png`; override it per place.
- `audio/ambience/room_tone.ogg`, `fluoro_hum.ogg`, `pc_fan.ogg`, `clock_tick.ogg`: synthesized
  loops (numpy + ffmpeg). Use them in `AmbientZone`, as `Fixture.hum`, or in an `AudioStreamPlayer3D`.
- `materials/`: door wood, knob metal, cabinet enamel, paper, CRT plastic.
- `assets/library/`: every CC0 download so far (`wander asset list`). Reuse before searching again.

## Worked example
`places/night-office/` is the first finished place: a 1990s office corridor at night, built from one
concept. Read its `place.tscn` and `brief.md` for how the kit, fixtures, materials and sound fit together.

## Materials
- **Wall grime that varies with height** (`places/night-office/materials/wall_beige.tres`): a grime
  texture as `detail_albedo` on UV2 world-triplanar, with a per-axis `uv2_scale` (tall on Y), so
  stains run vertically and don't repeat in step with the base texture.
- **Screens, signs and panel faces:** emission defaults to ADD and washes them out. Use multiply
  (`emission_operator = 1`), or `Fixture.source_texture` for a light's visible face
  (`source_glow` sets its brightness).
- **Anything that moves** (doors) needs local, not world, triplanar, or the texture swims.

## Lighting
- Leave a dark far end with one small coloured source (a red EXIT sign) at the end of a corridor. It
  gives the darkness a destination.
- Desaturate slightly and let light fall off between fixtures. Even lighting reads as a prototype.

## Frame time: finding what a view costs
- Measure, don't guess: `wander perf <slug> --only View --profile` lists GPU ms per render pass (opaque,
  depth prepass, transparent, tonemap+FSR, fog, glow, SSAO, cluster bake). Render CPU and physics are
  printed too; so far every place has been GPU-bound (render CPU under 4 ms).
- Then remove things and re-measure in one run: `--floor-steps hide:.:Light3D,hide:.:ReflectionProbe`
  (or per wing/group, `hide:Library:Light3D`), `set:@perf:scaling_3d_scale=0.5`, `set:<Node>:<prop>=<v>`.
  Steps are cumulative. `--draws Wing,Wing/*` (untimed, any lane) shows which node groups add draws.
- Worked example (arctic-station, 2026-12-07, Intel, medium): LibShotEntry 45 ms = opaque 22 + depth
  prepass 6 + tonemap/FSR 6 + fog 3 + glow 2 + SSAO 1. Hiding all lights saved 10–15 ms per view; the
  library's own lights alone 11.5 ms, and 6 ms even seen from the tower 75 m+ away. Shadows ~0,
  probes 1.5–2.5, decals 0, snow particles 1–2. So per-pixel lighting dominated: cut the number of
  lights whose ranges overlap what the camera sees, not their shadows.
- Flat costs in any view at medium: tonemap+FSR ~5 ms, volumetric fog ~3, glow ~2, SSAO ~1.2.

## Sound
- Loop flags are forced on at runtime for ambience, hum and bed streams, so `.import` edits aren't needed.
- **Level convention:** every `arctic_*` bed and the new loops below are -23 LUFS integrated, so an
  `AmbientZone`'s effective level is -23 + `volume_db` (`room_tone.ogg` is -19.6, 3.4 dB hotter).
  Interiors sit at -43 to -48 LUFS effective. Plan, audit and per-wing levels: `docs/arctic-prep/SOUND_PLAN.md`.
- `assets/shared/audio/make_arctic_sound.py` (`uv run --with numpy python …`) builds the loops and
  footstep sets below. Synthesised loops are made in the frequency domain over exactly the loop
  length (random phase, integer-cycle hums and LFOs), so they are seamless by construction; recorded
  ones are crossfaded tail into head. Freesound sources are cached in `~/.cache/wander-audio-src/`.
- `ambience/arctic_room_quiet.ogg`: still room, soft noise, no hum. Bedrooms, lounges, quiet rooms.
- `ambience/arctic_plant_thrum.ogg`: distant plant room (low rumble, 50/100/150 Hz with a slow beat).
  Underground corridors, tunnels, stair halls.
- `ambience/arctic_glass_hall.ogg`: big glazed hall: building rumble with slow pressure swells, wide
  soft air. Pair it with `arctic_wind_muffled` in glass rooms.
- `ambience/arctic_glass_ticks.ogg`, `_b`: sparse thermal ticks of glazing (mono point source,
  `volume_db` about -8, `unit_size` 3, `max_distance` 20). Use both variants, or vary `pitch_scale`,
  so neighbouring emitters don't tick in step.
- `ambience/arctic_ice_creaks.ogg`, `_b`: sparse deep ice creaks (Freesound 735401, CC0). Cavern point
  sources inside a reverb `Area3D`, `unit_size` 6, `max_distance` 70.
- `ambience/arctic_screen_rattle.ogg`: loose metal screen rattling in a storm (Freesound 870882, CC0).
  Exterior point source on a hut wall; it is restless, so keep it quiet and short-ranged.
- Footstep kinds `glass` (synthesised from the Kenney concrete heel plus slab modes), `ice` (boots on
  ice, Freesound Anthousai, CC0) and `linoleum` (Freesound 170503, CC0) live in `core/audio/footsteps/`.
  Set them with Room `footstep`, `metadata/footstep` on a CSG floor, or the kit's `footstep` export.
  `tile` and `default` are copies of `concrete`, and `gravel` is a copy of the old snow.

## Other legal asset sources (not wired into `wander asset` yet)
- **Quaternius** (quaternius.com) and **Kenney** (kenney.nl): CC0 low-poly models and packs, which
  fill the props Poly Haven lacks. Kenney downloads need a browser User-Agent and Referer header.
- **Sketchfab**: a huge range, including period props; filter by CC0 or CC-BY. CC-BY requires credit,
  so log the author in `assets/LICENSES.csv`. API token: `SKETCHFAB_API_TOKEN` in `.env.local` (gitignored;
  load with `set -a && source .env.local && set +a`).
- **Sonniss GDC bundles** (royalty-free SFX) and **freesound.org** (filter CC0): ambience and foley.
  Freesound key: `FREESOUND_API_KEY` in `.env.local` (pass as `token=`).
- Don't rip assets from commercial games (Source/HL2 etc.): their licences don't allow it.
Record every non-CC0 asset's licence and author in `assets/LICENSES.csv`.

## Switches, pressure doors and the crevasse car

- `assets/shared/props/light_switch.tscn` uses `core/kit/light_switch.gd`. Mount the centre at 1.2 m, with +Z into the room. Assign relative fixture paths, a group, or both. A mixed circuit switches on together. The `click` stream is replaceable. A `Fixture` supports `on`, `toggle()` and `set_on(value)`; set `clickable = true` on a lamp for a separate shade control.
- `assets/shared/props/airlock_door.tscn` uses `core/kit/slide_door.gd`. Put its origin in a 1.37 × 2.29 m opening at floor level. Allow 1.42 m of pocket space along local +X. Set `interlock` to the partner door and `auto_close` to the hold-open time in seconds. The threshold waits for the player to clear. The fixed jamb on the handle side remains operable with the slab open. v2 (2026-12-06): insulated leaf with stainless caps, gaskets, lever handles, window, a printed low-temperature sign (`assets/shared/art/signage/`), hazard-striped jambs, a yellow push-button box on the closing jamb, and a header `StatusLamp` (red = locked or partner open, amber = moving, green = may open). It hisses as the seal releases and thunks at the end stops (`Hiss`, `Thunk` children; swap the streams per instance if needed). The grey face frame reaches x ±0.83 and the drive hood x −0.83..2.06, y 2.42..2.62, so keep 0.85 m of plain wall on the closing side and the hood clear of ceilings.
- `assets/shared/props/rail_car.tscn` uses `core/kit/rail_car.gd`. Put its origin at floor height, with the first landing at +Z and the second at −Z. `travel` is the displacement in parent coordinates. The button runs the same trip back. Optional `landing_a` and `landing_b` paths point to separate sliding doors with `locked = true` and `auto_close = 0`. The car emits `departed` when motion starts and `arrived` when it stops. `progress` runs from 0 at A to 1 at B. v2 (2026-12-06): a red-and-white utilitarian cabin with side glazing (|z| < 1.355, sill 0.60, head 2.11), a walk-on glass floor strip (|x| < 0.335), birch bench, grab rails and poles, a ceiling luminaire, extinguisher, and a control panel (GO, E-stop, DOORS/MOVING lamps) on the +X wall at each end (`Control` at the B end, `ControlA` at the A end). Both end bulkheads are opaque, so the far dock can't be seen through the car. **Car-frame numbers:** floor y 0; rail head y −0.40 under wheels centred x ±0.88 (bogie centres z ±0.98, wheel r 0.105); underframe bottom −0.31; envelope x ±1.215 (rub rails), z ±1.861 (buffers), roof 2.55, roof pod top 2.82, antenna tip 3.16, door leaves at z ±1.691, clear doorway 1.14 × 2.13. Ride sound: `Hum` (the CC0 funicular loop) and `Wheels` (synthesised by `assets/shared/audio/make_car_door_sfx.py`) start on departure with volume and pitch following speed; `StartSound` and `Clunk` play at departure and arrival. A roof beacon and the MOVING lamps light while it moves.
- `assets/shared/props/rail_call_box.tscn` (`core/kit/rail_call_box.gd`): a wall call button for a dock. Mount at 1.15 m, +Z into the room, beside the landing door's closing side. Set `car` and `dock` ("A" or "B"). Pressing sends the empty car to that dock (`rail_car.call_car(to_b)`), or reopens the landing if it is already there; its green lamp stays lit until the car arrives. If the car is busy it is called back once it arrives. The empty trip waits while the player stands in the car.
- For `wander walk`, put a fixed waypoint near the centre of the cabin at the boarding dock. Set its `metadata/ride_car` to the car path relative to that waypoint. Follow it with a waypoint on the destination floor. The harness opens unlocked airlock pairs for the initial bake, rides the physical car with an eight-second crossing, and rebakes at arrival. Override `walk_ride_duration` in a harness job if needed.

Example scene entries, with the three PackedScenes declared as external resources. The complete dock dimensions, guarded landings and boarding waypoint are in `places/kit-interact/place.tscn`.

```ini
[ext_resource type="PackedScene" path="res://assets/shared/props/light_switch.tscn" id="switch"]
[ext_resource type="PackedScene" path="res://assets/shared/props/airlock_door.tscn" id="airlock"]
[ext_resource type="PackedScene" path="res://assets/shared/props/rail_car.tscn" id="car"]
[ext_resource type="PackedScene" path="res://assets/shared/props/rail_call_box.tscn" id="callbox"]

[node name="WallSwitch" parent="." instance=ExtResource("switch")]
position = Vector3(-1.13, 1.2, 2.003)
fixture_group = &"service_lights"

[node name="InnerSeal" parent="." instance=ExtResource("airlock")]
position = Vector3(0, 0, 1.9)
interlock = NodePath("../OuterSeal")
auto_close = 4.5

[node name="OuterSeal" parent="." instance=ExtResource("airlock")]
position = Vector3(0, 0, -0.7)
interlock = NodePath("../InnerSeal")
auto_close = 4.5

[node name="Cabin" parent="." instance=ExtResource("car")]
position = Vector3(0, 0, -8.805)
travel = Vector3(0, 0, -30)
duration = 120.0

[node name="CallA" parent="." instance=ExtResource("callbox")]
position = Vector3(-1.05, 1.15, -6.8)
car = NodePath("../Cabin")
dock = "A"
```

- The [Arctic Station asset inventory](arctic-prep/ASSETS.md) lists materials, props, sound, licences and placement notes.

## Structural white steel: galleries, catwalks, stairs, ladders (kit-steel, 2026-12-05)
Testbed: `places/kit-steel/` (hall with gallery, straight stair, 180° U stair, catwalk on legs, ladder).
All nodes build ONE mesh (one draw call per material) from `core/kit/steel_mesh.gd`, write UVs in
metres, and give railings a thin invisible 1.2 m collision wall. 300 m of gallery + railing +
legs costs ~0 ms on the UHD 630 (+4 draws, +22k prims).
- Materials: `assets/shared/materials/white_steel.tres` (white enamel, world triplanar, fine for CSG
  too); `steel_grating.tres` (galvanised bar grating shader, UV-mapped: see-through alpha-scissor
  holes up close, fades to opaque grey with distance/grazing angle so it never moirés;
  `see_through = false` for the cheap opaque fake); `birch_tread.tres` (birch_ply textures, UV-mapped
  so grain follows each curved tread). Grating and birch_tread need the kit's UVs: not for CSG.
- `core/kit/walkway.gd`: deck + channel frame. Origin = centre of START edge at deck top, runs -Z.
  Sides l(-X) r(+X) s(start) e(end). `gaps` = [{"side":"r","at":<m from start>,"w":1.1}] (s/e: `at`
  = offset along X). `legs = "lr"` + `leg_height`; `leg_skip` ranges; `brackets = "l"` for wall knee
  brackets. `balusters = true` for vertical bars (library look) instead of mid rails. footstep "metal".
- `core/kit/steel_stairs.gd`: open-riser straight stair, same convention as `Stairs` (origin = centre
  of bottom edge of first step, climbs -Z, last tread flush with the landing at z = -run).
- `core/kit/curved_stairs.gd`: helical stair. Origin = arc centre on the lower floor; first step on
  +X axis, climbs toward -Z turning left through `sweep`°. 180° = a U (ends heading back). `mirror`
  turns right; two mirrored 90° sweeps = the horseshoe pair. Keep inner slope < ~40° (see header).
- `core/kit/railing.gd`: free-standing balustrade, straight `length` toward -Z or a local `points` polyline.
- `assets/shared/props/ladder.tscn` (`core/kit/ladder.gd`): climb face +Z, landing `standoff` behind
  it at `height`. Climbable: the player mounts only when walking into the climb face (within 50°)
  or stepping down onto it from the landing, so walking past does nothing; jump dismounts.
  `wander walk` can route over a ladder. (Revised 2026-12-06.)
```
[node name="Gallery" type="Node3D" parent="."]
position = Vector3(-11.9, 3.2, -8.1)
rotation_degrees = Vector3(0, -90, 0)     ; now runs +X; local -X (left) = -Z wall side
script = ExtResource("walkway")           ; res://core/kit/walkway.gd
length = 23.8
width = 1.8
deck_material = ExtResource("birch")      ; or steel_grating.tres
steel_material = ExtResource("steel")     ; white_steel.tres
rail_left = false
gaps = [{"side": "r", "at": 17.9, "w": 1.1}]
legs = "r"
leg_height = 3.2
brackets = "l"
balusters = true

[node name="Stair" type="Node3D" parent="."]
position = Vector3(6, 0, -2.52)           ; top lands on the gallery's front edge (z = -7.2)
script = ExtResource("steel_stairs")
rise = 3.2
run = 4.68
tread_material = ExtResource("grating")
steel_material = ExtResource("steel")
```
Gotchas: stair walking ramps run 3 cm under the nosing line; if a ramp sits lower (sh/2 like
`Stairs`), open-riser treads poke through and `walk`'s navmesh disconnects the stair foot. Keep
ladder goosenecks and posts out of the walking width or the navmesh pinches shut on 1 m catwalks.

## Arctic Station: far-room wing (`places/arctic-station/wings/far_room.tscn`, 2026-12-05)
- A finished wing as a plain `Node3D` scene; dev place `places/as-far-room/`. Frame: origin = dock doorway
  threshold centre on the OUTER face of the south wall, floor level, room toward −Z. Doorway 1.8 × 2.2.
  `DockStub` (vestibule + closed leaf) is a placeholder: delete it when the rail car docks.
  ```
  [node name="FarRoom" parent="." instance=ExtResource("far_room")]
  position = Vector3(0, 3, -150)
  ```
- **Painted panel walls with joints and screws** (`materials/fr_wall_panel.tres`, `fr_ceiling_panel.tres`):
  generated 2048² textures for a 3.0 × 2.4 m tile (1.5 m panels, joint at 2.4 m), mapped with
  `uv1_world_triplanar = false` so the panel grid follows the Room, not the world: it stays put
  when the wing is moved to its master-frame position. Same trick for `fr_floor_lino.tres` (0.6 m tiles).
- **Drum-shade floor lamp without shadow noise:** an open `CylinderMesh` shade (cull off, emissive,
  `cast_shadow = 2` double-sided) around an unshadowed `Fixture(kind=lamp)` for the glow, plus a
  plain `OmniLight3D` with shadows, `light_size` 0 and `shadow_blur` 3 for the soft up/down pools.
  Fixture's lamp light has `light_size` 0.15, whose PCSS penumbra turns into visible grain after FSR at
  render scale 0.6. Avoid soft-shadow light_size on lights that graze white walls.
- **White room that reads warm, not grey:** one broad unshadowed warm omni (energy ~0.75, range 11,
  attenuation 0.6, `light_specular = 0`) placed off-centre toward the entrance, so the far corner
  (stair top, panelled door) still falls off. The ceiling panel needs no shadows at 4.5 m.
- **Gotcha:** metallic paint (`metallic > 0`) on surfaces outside a ReflectionProbe's box goes black
  against a dark background. Painted steel should be `metallic = 0`.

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

## Glass vault kit (`core/kit/glass_vault.gd`, `core/kit/snow_bank.gd`; testbed `places/kit-vault/`)
- **GlassVault**: a glazed barrel-vaulted hall in one node. Vertical glass side walls to `wall_height`,
  a faceted vault of `vault_panels` facets rising `rise` (<= width/2), ribs every `rib_spacing` (down the
  walls only every `wall_rib_every`), purlins, transoms, eaves, sill, heavier columns every `column_every`,
  glazed/solid/open ends with `end_doors`, floor + footstep, collision (glass shell set back to the rib
  faces, floor box, column boxes). Origin = floor centre at mid-length; runs along Z ("n" = -Z end).
  Meshes are chunked every `chunk_length` m (1 frame mesh + 1 glass mesh per chunk, auto mesh LODs).
- **Crossings / junctions**: `crossings = [{"at": z, "side": "e"|"w"|"ew", "width":.., "wall_height":..,
  "rise":.., "panels":.., "groin": true}]` cuts this vault's glass/frame exactly along the intersection with a
  perpendicular vault and draws groin ribs. The other vault lists this one back with `"groin": false`
  (its floor then stops at our glass). Cross (+) and T junctions both tested (header has the T recipe and
  the rotation sign). The other vault's crown must not be above ours.
- **Snow against glass**: `snow_height` (2.5-3 m = buried above head height), `snow_sides`, `snow_ends`,
  `snow_relief` (0 = compacted snow pressed flat on the panes, 1 = loose sculpted drift), material
  `assets/shared/materials/snow_drift.tres`. For other straight glass use the `SnowBank` node
  (`assets/shared/props/snow_bank.tscn`): origin on the glass foot, +X pointing OUT of the building.
- **Uneven, enclosing snow line** (2026-12-06): `snow_peak` (e.g. 7.3 under a 7.8 m crown) adds long dunes
  (`snow_dune_len`, default 28 m) in which the drift climbs the vault glass toward the crown;
  `snow_windward = "e"|"w"` gets the full height, the lee side is scaled by `snow_lee` (0.7). Dunes fade
  out within ~16 m of ends and crossings, so junctions meet at about `snow_height`. Drift ends at crossings
  are capped (a flat snow face) and pressed flat for a few metres so the other wing's drift never pokes
  through. `snow_shadows = true` makes the drifts cast sun shadows (buried glass stops letting sunlight onto
  the floor; ~0-2 ms). SnowBank has `peak`/`dune_len` too.
- **Snow look** (`snow_drift.tres`, unshaded, 4 texture reads per pixel like before): cellular grain a few mm
  across, soft compaction strata with thin icy crusts that waver over metres, rare soft voids and a melt gap
  under the top edge, blue translucency near the top, grey and heavy lower down, sunlit crest. Knobs:
  `strata`, `crusts`, `voids`, `grain_strength`, `glow_energy`/`glow_falloff`, `sun_energy`, `daylight`,
  and `sun_dir` (world direction TO the sun: the DirectionalLight3D's basis z) for the crest highlight.
- **Glass**: `assets/shared/materials/glass_clear.tres`: one unshaded alpha layer, fresnel + fake sky
  reflection + faint pane-edge bands (from UVs GlassVault writes). ~0.3 ms for a full-screen vault.
  Panes seen from OUTSIDE (a neighbouring wing's wall seen edge-on through our glass at a junction) use
  `outside_reflect` (0.15) of the grazing reflection; at full strength they read as an opaque white wedge.
```
[ext_resource type="Script" path="res://core/kit/glass_vault.gd" id="vault"]
[node name="Library" type="Node3D" parent="."]
script = ExtResource("vault")
length = 150.0
width = 9.0
wall_height = 4.2
rise = 3.6
wall_rib_every = 2
crossings = [{"at": 0.0, "side": "ew"}]
end_doors = [{"end": "n", "at": 0.0, "w": 1.8, "h": 2.4}]
glass_material = ExtResource("glass")    # assets/shared/materials/glass_clear.tres
frame_material = ExtResource("steel")    # assets/shared/materials/white_steel.tres
floor_material = ExtResource("floor")
snow_height = 2.8
snow_peak = 7.3                          # optional: dunes up the vault (crown here is 7.8)
snow_windward = "e"
snow_shadows = true
snow_material = ExtResource("snow")      # assets/shared/materials/snow_drift.tres
```
- Gotchas: (1) the snow material is UNSHADED (cheaper; it is outside, lit by daylight): at night or in a
  storm use a local copy with lower `daylight` (0.1-0.3); likewise lower the glass's `reflect_energy` at
  night. (2) The look matters more than the kit: `fog_sky_affect` above ~0.2 turns the sky behind the glass
  the same grey as the white ribs and the vault disappears; keep the sky's `ground_bottom_color` darkish
  so rib undersides shade. (3) The harness navmesh fails ("Baking interrupted") if the scene holds a
  ground mesh much bigger than ~200 m. (4) Perf at medium on the UHD 630, long 150 m view: +11 ms over an
  empty sky view under an overcast look, +14 ms with a shadowed sun; most of that is SSAO on any filled
  screen (~3.6 ms) and lighting, not the kit (glass ~0.3 ms, snow ~1 ms, triangle count irrelevant).

## Library shelving and books (kit-books, 2026-12-06)
Testbed: `places/kit-books/` (75 m aisle, shelving both sides on two levels, a table of loose books).
- **`ShelfRun`** (`core/kit/shelf_run.gd`): a wall run of bookshelf bays full of books. Origin = floor at
  the run's LEFT FRONT corner; runs along +X for `length`, books face +Z. Rotate the node to place it
  (`rotation_degrees = Vector3(0, 90, 0)` faces +X and runs toward -Z). Default look: warm birch-ply
  carcass with visible ply edges (`assets/shared/materials/birch_ply*.tres`); white steel is just
  `frame_material` + `side_edge_material` (see `assets/shared/props/bookshelf_bay_white.tscn`).
  Boards sit a slot (3.2 cm) higher/lower from bay to bay (`board_jitter`), which stops the long view
  turning into a comb. One `StaticBody3D` box per run. Same `seed` = same books; give each run its own.
  ```
  [ext_resource type="Script" path="res://core/kit/shelf_run.gd" id="shelf"]
  [node name="ShelvesWest" type="Node3D" parent="."]
  position = Vector3(-1.53, 0, 38)
  rotation_degrees = Vector3(0, 90, 0)
  script = ExtResource("shelf")
  length = 76.0
  seed = 11
  ```
  Useful knobs: `height` 2.3, `depth` 0.32, `levels` 7, `fill` 0.9, `extras_chance`, `near_range` 7,
  `books = false` for empty shelving.
- **How it stays cheap:** MultiMeshes per 8-bay chunk (sides, plinth, back, boards, cards, extras)
  plus per-2-bay groups of per-book boxes that exist only within `near_range` (visibility range).
  Beyond that each shelf is ONE alpha-tested quad showing the *same* strip of the spine atlas, placed
  1.8 cm behind the spine faces, so it hides inside the near books and shows the same books when they
  go. Book layouts: `assets/shared/props/books/spines.png` + `spines.json` (12 strips x ~4 m, ~1700
  books, made by `make_spines.py`; per-shelf random window + mirroring, so no visible repeats).
  The back panel shader bakes occlusion under each board and beside each side (the bays read as
  recesses under flat light). `cheap_materials` (default on) redraws the carcass's StandardMaterials
  with `books/carcass.gdshader` (one box-projected albedo fetch, grain along each board): world
  triplanar textured materials cost ~4 ms full-screen on the UHD 630. Draw calls (115 vs 400) made
  no measurable difference; per-pixel material cost did. Cost: the 75 m two-level double-sided
  aisle view adds ~4.5 ms at medium (empty hall 35.9 ms -> 40.4 ms; noisy +-1-2 ms on the iGPU).
- **Loose books** (`core/kit/book_prop.gd`, `BookProp`, a MeshInstance3D): `pose` closed / open /
  face_down, `seed` or `book` picks a spine from the same atlas (cover = cloth detail tinted with that
  book's colour), `size` overrides (x cover width, y thickness, z height). Origin = centre of the
  footprint on the table; the head points -Z (reader at +Z). Ready scenes in `assets/shared/props/`:
  `book_closed.tscn`, `book_open.tscn` (maths spread `books/page_spread.png`, or set `pages_texture`),
  `book_face_down.tscn`, `book_stack.tscn` (4 books). ~100-250 triangles, 3-4 draw calls each.
- **Gotchas:** regenerate the atlas with `python3 assets/shared/props/books/make_spines.py` (it also
  rewrites `spines.png.import`: Godot sometimes marks the re-generated 4096^2 atlas `valid=false`,
  and a fresh .import fixes it on the next `wander check`). Shelves tighter than ~0.21 m clear fall
  back to the shortest strip and drop too-tall books. Library textures from `wander asset get` are
  imported without mipmaps, so they sparkle at distance; the birch materials use their own copies
  with mipmapped .import files.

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
  CPUParticles3D to the player's camera (a puff every `breath_period` s); freed on exit. `preview =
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

### Far room v2 (2026-12-06, supersedes the far-room notes above)
- Rebuilt understated: one 6.6 × 5.4 × 3.2 m `Room`, dock door 1.8 × 2.2 at the wing origin (same frame as
  before; interior x −1.8..4.8, z −0.2..−5.6), birch skirting, bench, oil radiator on castors with a
  lead to an east-wall socket, a wall grille, two opal domes on a `light_switch`. v1 is in
  `wings/_old/far_room_v1.tscn` (gdignored). A birch dado was tried and rejected: it reads as a changing room.
- **`Fixture(kind="dome")`**: round opal surface-mounted ceiling light, `dome_diameter` (0.4). Wide
  downward spot with extra shadow bias (wide cones otherwise speckle grazing walls with PCF dots) plus
  a small fill for the ceiling. **`power_children = true`** makes authored `Light3D` children (e.g. a
  floor-bounce omni) switch and fade with the fixture.
- Room-local panel/lino textures are generated by `places/arctic-station/materials/fr_textures.py`.
  Generated PNGs need `mipmaps/generate=true` in their `.import`, or thin joints render as dashes.
  Write them atomically (another agent's Godot run can import a half-written PNG and mark it `valid=false`).
- **Wall bulkhead from a stock Fixture** (far room v3): `kind = "sconce"` with `rotation_degrees = Vector3(0, 180, 180)`
  on a north wall turns the uplight into a downlight that pools on whatever sits below it (keep `light_range`
  ~5.5 so the far corners fall off). Wrap its glowing box in a CSG base plate, hood and two cage bars; add a
  small unshadowed `Halo` omni child (range 0.8) so the wall round the fitting isn't black. Children of the
  flipped node map local (x, y, z) → world (x, −y, −z).
- **Wear painted into a room-local floor texture**: with `uv1_world_triplanar = false` and `uv1_offset (0.5, 0, 0.5)`
  on an 8 m tile, pixel = 1024 + 256 × (Room-local metres), so dust along the skirting, castor tracks and heel
  marks can be drawn at exact spots (`fr_textures.py`).

## Arctic Station: library centre wing (`places/arctic-station/wings/library_centre.tscn`, 2026-12-06)
- Dev place `places/as-library-centre/` (stand-in main vault per master plan §2.3, short galleries, commons box).
  Wing frame = master − (79.5, 0, 0). Platform slab + plinth + four columns, arm `GlassVault` with
  `has_floor = false` (the slab is the floor), horseshoe of two `CurvedStairs` + `SteelStairs` J flights.
- **Doubled railing posts** where stair, platform and gallery rails meet: hide them with CSG newels/cheek
  plates (0.1 thick, 1.12 high) on the platform edge over the end posts; no kit change needed.
- **Steep winders**: `CurvedStairs` ramps reach the top one tread early, so with `inner_radius` 1.15 and a
  1.02 m rise over 55° the inner edge is ~49° (> the player's 45.8° `floor_max_angle`) and `walk` gets stuck
  there. Fix in the scene: a `StaticBody3D` of thin boxes (2.4 high) along r = 1.3 inside each curve keeps
  walkers on the walkable part; r = 1.45 closes the navmesh (agent radius 0.3 from both sides).
- **Gltf material override without touching the model**: `[editable path="X/Bag"]` plus a node entry
  `[node name="defaultMaterial" parent="X/Bag/Sketchfab_model/Collada visual scene group/Cube_001" index="0"]`
  with `material_override` (used to make the Sketchfab sleeping bag olive).
- Cheap soft cushions: `CSGCombiner3D` of a thin `CSGBox3D` core plus a flattened `CSGSphere3D` (16×8).
- `lc_oak_floor.tres`: Poly Haven oak planks turned 90° (`materials/lc_textures.py` rotates the normal map's
  channels too) so planks run along a north–south room under world-triplanar projection.

## Arctic Station: commons wing (`places/arctic-station/wings/commons.tscn`, 2026-12-06)
- The station's shared room (14 × 10 × 3.2) and the laundry, at master origin; dev place `places/as-commons/`
  (Weather, Snowfield, GlassVault stand-in per §2.3, boot-room and shaft stand-ins). Materials `cm_*` in
  `places/arctic-station/materials/`; reusable dining chair `places/arctic-station/props/cm_dining_chair.tscn`
  (CSG, origin under the seat, sitter faces +Z, one collision box).
- **Domestic room inside the polar look:** turn the `Indoors` probe off (`reflections = false`; the probe baked a
  blue cast into every glossy surface) AND add an `EnvZone` over the room with
  `{"reflected_light_source": 1}` only (round 3 dropped the fog override: the brief bans zones that only undo
  milkiness). Without the zone, every surface reflects the bright blizzard sky and the room washes out to mint
  and salmon; with it, the room looks the same in every weather. Keep `base_ambient_energy` ~0.12 so fixtures make pools.
- **Curtains:** `CSGPolygon3D` with a sine-wave strip polygon (0.42 m gathered width, 3 cm amplitude,
  1.2 cm thick), `rotation_degrees = (90, 0, 0)` so the depth extrudes upward (`depth` = drop). Linen
  `cm_curtain.tres` (cull off, a little backlight). See `WindowSW/Curtain*` in the wing.
- **Pendant over a table:** use a `Fixture(kind=dome)` (a downward spot plus a soft unshadowed fill) at the
  bottom of your own shade mesh, with `shadows = true`, and set the shade's `cast_shadow = 0`. An omni `lamp`
  with shadows paints the beams' and the shade's shadows onto the ceiling as dithered blobs at night, and its
  own white shade mesh pokes out of a smaller shade. For lamps inside a model's shade (desk, table, wall
  lamps), use `kind=bulb`, `cord = 0.01`, low `source_glow`.
- **Room next to a room with `skip_walls`:** the kit's ceiling (and floor) slab spans the skipped wall, so
  its end face lies flush with the neighbour's inner wall face and z-fights there (a white stripe above the
  doorway, easily mistaken for a light leak). Set `has_ceiling = false` on the room that skips the wall
  and add its own slab that stops 2 mm short (see `LaundryCeiling` in the commons wing).
- **Glitter on steel under close lights** came from the Metal011 roughness map (and a gloss-0.3 enamel):
  `cm_steel.tres` uses a constant roughness 0.55 instead. Plaster normal maps on a ceiling read as a dotted
  moiré at night; `cm_ceiling.tres` is flat paint.
- **Pale oak floor:** `cm_oak_floor.tres` is ambientCG Wood090A (strips east-west), slightly cooled. It is
  much less orange than Poly Haven `oak_wood_planks`.
- An under-cabinet `Fixture(panel)` close to glossy tiles glitters badly after FSR; I left it out.
- **Storm glass that goes dark at night:** `fr_glass.gdshader` draws the quad's FRONT face as the outside, so
  the pane quad must face OUT of the room (`rotation_degrees = (0, 180, 0)` on a south pane whose kit default
  faces in); facing in, it shows a flat grey-blue slab at night. Give every pane `instance_shader_parameters/
  pane_size`, and add a `Node` with `wings/lib_storm_light.gd` and `glass_material` = your glass so tint and
  reflection scale with the Weather's indoor light (`cm_glass.tres`, `StormGlass` in the commons).
  Seen from outside, fr_glass's front face is a fixed pale grey: in `cm_glass` set `outside_alpha` 0.28 and let
  `wings/cm_storm_glass.gd` darken `outside_color` with the weather, so at night the panes are dark glass with the
  lit room behind. Don't drive the shader's `light` with `fr_storm_light.gd` in the assembled place: there it
  left a black patch over part of the commons at night (cause not found).
- **Sturdy furniture with a wing's own wood:** `props/cm_table.tscn`, `cm_chair.tscn`, `cm_armchair.tscn` reuse
  the shared `reading_*` OBJ meshes with `cm_furniture_wood` (pale birch, surface 0) and `cm_upholstery`
  (surface 1); collision boxes copied from the shared scenes. Scale the table for coffee or low tables
  (`(0.55, 0.58, 0.68)`); the top scales with y, so put items at 0.75 × y_scale.
- **Prop bases washed white in the daytime storm:** the `Indoors` box stopped at the floor, so the lower few
  cm of props fell outside it and took the storm light. Start the box 0.3 m below the floor
  (`position.y = -0.3`, `size.y` + 0.6).
- **Lamp pools in both weathers:** `daylight` 0.12, `base_ambient_energy` 0.08, a shadowed `dome` pendant at 3.0
  as the main light, a floor `lamp` at only 1.3 (range 4: an unshadowed omni at 2.0 lit every wall evenly),
  worktop downlights 0.24 and hall domes 0.2. Pools read in `storm` and the room falls into shade between them at
  `night_storm`.
- **White plates on a shelf read as holes** at night. Give them a dark rim (a slightly larger `cm_enamel_rim`
  disc behind a white well) and paint the rack back dark (`cm_dresser_back`); see `Dresser/DPlate*` in the commons.

## Arctic Station: tower wing (`places/arctic-station/wings/tower.tscn`, dev place `places/as-tower`, 2026-12-06)
- Concrete shaft (`Room` 5.3 × 15 × 5.3, no ceiling) with nine `SteelStairs` flights (rise 1.7, run 2.8, width 1.1)
  wrapping round a 2.8 m well, 1.25 m `Walkway` corner landings, and a glass lookout `Room` (7 × 3 × 7, `has_floor = false`)
  standing on a CSG slab at +15.3 with a hatch cut for the last flight. Narrow 0.32 × 1.7 slit windows in the shaft
  walls, one per half-turn, give the climb its glimpses out.
- **Doubled posts at stair/landing joins (SteelStairs + Walkway rails)**: turn every kit rail off
  (`rail_left/right = false` on the stairs, no rails on the landings) and run **one continuous `Railing`** whose
  polyline follows the well edge up the whole stair: corners at landing heights, slopes along the flights. One
  polyline means one post per corner. The outer side needs no rail because it is the shaft wall.
- **Navmesh on a spiral stair (watershed partition)**: if a rail's collider *or* its visual mesh sits right on the
  stair's walkable edge, Recast's watershed partition can merge cells from different flights into one polygon,
  and `walk` reports "stuck" halfway up. Keep the rail at least one cell (≥ 0.07 m) inboard of the stringer line
  (here x/z = ±1.33 for treads starting at ±1.4). MONOTONE or LAYERS partition would also fix it (the harness uses watershed).
- **Abutting CSG subtractions leave slivers**: two hole boxes that meet exactly at a face (x = 1.4) leave a
  zero-width wall that blocks headroom on the navmesh. Overlap them by ≥ 0.1 m.
- Lookout dressing: a CSG birch desk, two CSG monitors with matplotlib screens (`art/tw_screen_a/b.png`), a CSG radio
  playing a band-passed Kokoro weather bulletin (`audio/tw_radio.ogg`, a 49 s loop), an open `BookProp` log book
  (`art/tw_logbook.png`), a school chair, and binoculars plus a flask on a side table. Snow banks (`SnowBank`, height 3)
  against the outside of the shaft.
- Weather check: `WANDER_WEATHER=blizzard ./wander shots as-tower --only TwShotDesk,TwShotRoomWest,TwShotSlitW`.
  Known kit limit: the odd precipitation streak renders inside the lookout at +15–18 m (the `Weather` collision
  heightfield doesn't fully cull particles under a high roof right after a teleport).
- **Caged bulkhead from a stock sconce**: under a flipped `Fixture(kind="sconce")` (`rotation_degrees` z = 180), add a
  `Cage` Node3D with `rotation_degrees = Vector3(0, 0, 180)` to undo the flip. Inside it, add CSG boxes with `cast_shadow = 0`:
  a back plate (0.3 × 0.22), a hood, two side cheeks, two front bars, and a galvanised conduit running up the wall.
  Light grating: `places/arctic-station/materials/tw_grating.tres` (shared grating shader, tint 1.3, far_color 0.66).

## Arctic Station: arrival wing (`places/arctic-station/wings/arrival.tscn`, dev place `places/as-arrival`, 2026-12-06)

- **Storm door with a closer**: `places/arctic-station/props/arr_storm_door.gd` extends `door.gd`. It swings shut
  `auto_close` s after the player is `clear_distance` m from `doorway_offset` (the doorway centre in the hinge frame,
  measured from the *closed* basis). It fades an optional `draught` AudioStreamPlayer3D in and out with the leaf, and
  plays `open_sound` and `close_sound`. Leave `door.gd`'s `sound` empty.
- **Weather-keyed wind zone**: `places/arctic-station/props/arr_wind_zone.gd` is an Area3D whose `streams` and
  `volumes` dicts are keyed by Weather state, with `"default"` as the fallback. It reacts to `state_changed` and
  crossfades over `fade_time`. Cover the outdoors with box shapes that leave the buildings out. Inside, a muffled copy
  of the same wind at about −17 dB makes the outside → inside step loud.
- **A lamp you can see through a blizzard**: Light3D fog contribution and emissive FogVolumes do not survive volumetric
  fog at 20 m or more. What reads is an emissive lens: a small sphere (r 0.085) on the fixture with emission energy
  about 30, plus a frosted window pane (`arr_frost`: transparent, backlit, emission 0.8) lit from behind by an
  unshadowed lamp.
- **Footprints**: decals 0.5 × 1.4 × 1.5 with a print albedo of (0.58, 0.64, 0.76) and alpha × 0.85
  (`arr_prints_*`, made by `places/arctic-station/materials/arr_textures.py`). Prints any closer to the snow's colour
  disappear in the haze.
- **Guide rope**: `CSGPolygon3D` in path mode with `path_node = NodePath("../GuideRopeLinePath")`. The path is *relative to the
  polygon*; a sibling name without `../` renders nothing, and no error is printed.
- **Doors in the snow**: the snowfield sits a few cm below a Room floor, so the lip plus a 2.4 cm threshold plate
  (about 9 cm) meets the capsule's rounded bottom at more than 45° and acts as a wall. The navmesh still links it, and
  `walk` reports "stuck". Put a collision-only ramp (StaticBody3D + BoxShape3D, about 11°) outside the threshold. A
  0.8 m doorway with an inward leaf is also too narrow for the walk navmesh (agent r 0.3): use 0.9.
- **Warm focal point through the storm**: an amber lens (emission (1, 0.7, 0.4) × 18; white lenses clip) plus a
  separate unshadowed `SpotLight3D` aimed down and out, with `light_volumetric_fog_energy` 4. That casts a visible cone
  and a warm pool on the doorstep. Also a warm-tinted frosted pane (`arr_frost`: albedo alpha 0.5, emission × 0.32)
  and, for the clear pane, `arr_glass_warm.tres`: a copy of glass_clear with a warm tint at alpha 0.22. Seen from
  outside, the interior gets the storm's cool grade, so a lamplit room behind plain glass reads grey.
- **Warm lamp glow from far off** (`places/arctic-station/materials/arr_halo.gdshader`): a warm version of
  `fr_beacon_halo` with a near fade (6 m → 18 m), so it shows only where the real light can't (the spawn at 54 m), plus
  `quad_scale`. **The `walk` navmesh is baked from visual meshes**, so a 2 m halo quad by a door was a wall, and walk
  quietly routed 130 m round through another building. Author the QuadMesh at 1 cm, scale it in the shader, and set
  `extra_cull_margin`.
- **Indoors box at a wall that holds a door** (second pass): the Indoors probe blends over the last 0.25 m (plus
  0.05). A box stopping at the inner wall face leaves that face sky-lit (cool and pale), and a box reaching the outer face
  lights the door leaf's outside warm-brown. Put the leaf toward the outside face (hinge 0.1 m out, leaf in the outer
  half of the wall), and end the box about 0.2 m into the wall. Both faces then read right.
- **Door closer vs `walk`**: `arr_storm_door` counts down only after the player has been in the doorway since the door
  opened, so doors that `walk` opens from afar stay open.
- **Wind that follows the gusts**: `arr_wind_zone` `gust_db` / `gust_pitch` (lull, gust) read Weather's gust value, so
  the zone's loop swells and whips with the fog. Outdoors (−4, +3) dB, inside (−3, +2).
- **Outline beacon**: the hut mast top (+6.06 m, the wing's highest point) carries `props/fr_beacon.tscn`. The
  first pass's corner-lens MultiMesh was removed; the commons owns its own roof and mast.
- **A glowing window that doesn't glow indoors**: an emissive frosted pane shows from both sides. Use two one-sided
  quads: the outer one `arr_frost` (emissive, `cull_mode` back), the inner one `arr_frost_in` (plain translucent
  frost, no emission), 12 mm apart.
- **Night route without killing the dark**: one OmniLight3D high over the approach, `omni_attenuation` 0 (flat inside
  its 52 m range), cool, energy 0.022, no shadows, `light_volumetric_fog_energy` 0. Add white, fairly smooth
  reflective tape (`arr_reflect`) round the rope-post tops. At night_storm the dune shapes, posts and rope then read
  faintly; by day it is lost.
- **Windows that go dark at night**: the shared `glass_clear` is unshaded, so its grazing "sky" reflection stays pale
  in night_storm and an unlit window reads as a pale square. `arr_glass_lit.tres` is a shaded transparent
  StandardMaterial (dark albedo, alpha 0.35, roughness 0.06): grey in the storm, near black at night, a highlight
  from a nearby lamp, and the lit room behind it shows through.
- **Sound (SOUND_PLAN §4)**: the howl is the global Weather's. `OutdoorWind` only adds drift hiss
  (`arctic_blizzard_field`, −10 dB, follows the gusts). Boot room: hvac at −23, muffled wind at −17, linoleum steps.
  Hut: wind at −15, plus `HutScreen` (screen rattle at −18, max 18 m) outside its lee wall.
- **Boundary poles**: bamboo poles and red flags as two MultiMeshes, sagging ropes as path CSG, and a 10 m-tall
  StaticBody wall of boxes behind them.

## Arctic Station: L-1 wing (`places/arctic-station/wings/l1.tscn`, dev place `places/as-l1`, 2026-12-06)
- The wing is written by `places/as-l1/l1_scene.py`, which also writes the `l1_` materials and `l1_skylight.gd`. Edit the
  generator and re-run `python3 places/as-l1/l1_scene.py`. Hand edits to the `.tscn` are overwritten.
- **Daylight down a light well:** use `places/arctic-station/props/l1_skylight.gd` on a Node3D whose Light3D children
  are authored for the default storm (`blizzard`). The script scales them per `Weather` state (it listens to
  `state_changed`) and dims by up to `gust_depth` (0.25) with the storm's gusts. It samples the Weather's gust every
  0.25 s, or drifts at random if there is none. Its optional `glass` (a glass_clear-style ShaderMaterial) follows
  the light, tint and reflection colours alike, so the lantern goes dark at night inside and out. Write `sky_reflect`,
  `ground_reflect` and `edge_tint` into the material explicitly: a parameter left at the shader default reads back as
  null, and the script can't dim it.
  - Put the shadowed SpotLight far above the glazing (here 22 m over the lantern, `spot_angle` 4.6°,
    `spot_attenuation` 0.15, energy 6.5, `shadow_blur` 4 for a soft storm pool). If it sits just above the roof, the ridge and rafters 0.2 m below it shade
    the whole cone and the floor gets no pool. From far up they print thin glazing-bar shadows instead.
  - Glass made from CSG casts shadows unless its combiner has `cast_shadow = 0`.
- **Lantern glass:** `l1_lantern_glass.tres` is a milky grey copy of `glass_clear` (tint 0.64/0.67/0.71, base_alpha
  0.3). It reads as storm light from below and doesn't glow from outside.
- **One wall, two finishes:** with the `skip_walls` owner rule, the owner's material shows on both faces. Add a 2–3 cm
  CSG "lining" box with the other room's material on its side of the wall, with holes for the openings. Here the lounge
  S wall, bedroom N/W walls, bath N/W walls and pantry W wall (which also coincides with the tunnel's E wall) are lined.
- The 0.8 m door gotcha noted above (arrival wing) applies to interior doors too: both L-1 bath doors are 0.9 m.
- **Mirrors without SSR:** at medium the Indoors probe reflects almost nothing, and a glossy dark mirror shows a white
  highlight from every light. `l1_mirror.tres` is a soft blue-grey pane (roughness 0.15) with `specular_mode = 2`.
- Unshadowed `Fixture(panel)` lightboxes behind window openings fake windows underground (bedroom, gym). Leave
  shadows off: a shadowed panel grazing the wall makes PCF speckle.
  - **Pale pane, same light:** the kit panel's albedo is its near-white `color`, so lowering `source_glow` doesn't
    grey it, and its fill light 0.3 m out puts a glint on it. Cover it with an *unshaded* CSG sheet
    (`l1_diffuser.tres`, albedo 0.6/0.63/0.67) just in front of the panel box. The panel box is 2 cm deep, on the
    fixture's local −Y, so the sheet goes 2.5–3 cm from the fixture origin. The unshadowed light passes through, so
    the pale reflection on the floor stays.
- **Underground layer:** `places/arctic-station/props/l1_underground.gd` is a copy of `wings/obs_underground.gd` whose
  `below_y` is in the parent's (the wing's) frame. The same value (5.95) then works in the dev place and in the
  assembled station.
- **Concealed rooms with portals:** the whole wing has `sky_visible = false`, except the well itself. The lounge has a
  portal over the well's mouth, and the shaft top one over T5. In the lounge and bedroom, `storm_cast` 0.45–0.6,
  `exposure` 1.1–1.15 and `saturation` 0.85–0.9 carry the pale storm light the user liked. The lounge also needs
  `base_ambient_energy` ~0.16, or the clay walls go dark brown.
- Materials: `l1_paint_clay/sage/well` (tinted PaintedPlaster017), `l1_oak` (Wood090A), `l1_lino` (flat blue-grey
  plus linoleum normal), `l1_rubber` (matte gym floor), `l1_tile_wall/floor`, `l1_felt` and other Fabric034 tints,
  `l1_rug_navy/oat`, and `l1_tin` (vertex-coloured, for MultiMesh pantry tins and packets).
- **Perf with a `Weather` in the dev place** (before the storm rework): as-l1 measured 53–90 ms median on Intel at
  medium with `Weather` (clear) and 16–30 ms with it removed.
- **Lamp pools in the daytime storm** (third pass): with the lounge's `daylight` 0.2 and ambient 0.11, warm lamps
  (1.0/0.82/0.62) at energy 1.1–1.5 still make their own pools beside the well's storm-light pool. Set the skylight's
  `night_storm` energy to 0 (`l1_skylight.gd` `states`), so at night only the lamps light the room.
- **Lightbox mullions without streaks:** make the glazing bars in front of a lightbox *unshaded* (`l1_mullion.tres`,
  0.4/0.41/0.43). Shaded thin bars catch a bright streak from the panel's fill light.
- **Sturdy furniture, one wood:** the shared `reading_table`, `reading_chair` and `reading_armchair` set the
  furniture timber. `l1_oak_furn.tres` (their `furniture_oak` textures, clearcoat, normal 0.22) is used for the
  L-1 builds (bed, wardrobe, bookcase, coffee table) so they match. Paint copies need `metallic_specular` ~0.2 and
  normal ≤0.3, or plaster glitters under lamps.
- **A closed second route:** `door(..., locked_text=...)` in the generator sets `door.gd`'s `locked`. The L-1 shaft
  foot has a locked grey service door east, with an enamel sign (`art/l1_sign_service.png`) and its own caged lamp,
  as a later link toward the library and tower.
- **Sprayed stencil on concrete:** build an alpha mask from a `--art` image with
  `magick in.png -colorspace gray -level 24%,58% -negate mask.png` and composite it onto a flat dark colour
  (`art/l1_stencil_level_paint.png`). Put it on a quad with `transparency = 2` (alpha scissor 0.45). Use percent
  levels, because plain numbers are in the 16-bit quantum range.
- **Stair shafts:** caged `sconce` fixtures aim their spot down, so tall concrete walls stay black. Add one or two
  unshadowed warm omnis (energy ~0.55, range 4.5, `light_specular = 0`) per flight for the bounce.
- **A lightbox that looks onto the storm:** a `--art` whiteout image (`art/l1_window_storm.png`: frost at the edges,
  a drift along the bottom) on an unshaded `QuadMesh` pane in front of the panel (`l1_window_storm.tres`; `_wide`
  crops it for the gym). Use a quad, not a CSG box, so the UVs run 0..1. Crop with `uv1_scale`/`uv1_offset`.
  List the pane materials in `l1_skylight.gd`'s `panes`, and they dim with the weather to `pane_floor` (0.4) at night.
- **Contact shadow under a model:** a `Decal` (`size` = footprint + 10 cm, 0.3 tall, fades 0.3) with
  `art/l1_contact_shadow.png` (a blurred black rounded rectangle, alpha ≤ 0.75). Sink the model 1–2 cm into a rug.
- **Sound** (SOUND_PLAN §4 L-1): the spine and the L-2 stair use `arctic_plant_thrum` (−22/−23); the bedroom and
  lounge use `arctic_room_quiet` (−22); the spine and pantry floors use the `linoleum` footstep.
- **`skip_walls` z-fight:** the skipping room's ceiling slab still runs to the far face of the shared wall, so its end face
  z-fights with the neighbour's wall there (a grey patch above the L-1 T6 door). Cover it with a 1.5 cm lining box.
- **A skylight at night that isn't a hole:** `l1_skylight.gd` keeps the glass at least `glass_floor` (0.12) bright.
  Light3D children with `metadata/night = true` run inverted (energy × (1 − daylight)): here a warm `NightGlow` omni
  in the lantern, as if the lamp-lit room were glowing up the well, so the frame reads from outside. Snow lying on the
  roof glass (`l1_glass_snow*.tres`, alpha-scissor quads, unshaded and two-sided, in `panes`) gives the night pane a
  texture from below.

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

## Arctic Station: library arms (`places/arctic-station/wings/library.tscn`, dev place `places/as-library`, 2026-12-06)
- **Generated, not hand-edited.** `python3 places/as-library/gen_library.py` writes both the wing and the dev place
  (52 lower ShelfRuns, 20 continuous gallery runs, MultiMesh posts/linings/soffits, lights, furniture, markers).
  Edit the generator, not the `.tscn`. The centre-zone numbers (shelf/gallery stop at ±12/±4, skipped posts,
  vault crossing) sit together in its `CENTRE ZONE` block for the CENTRE_V2 rework.
- **"Warm, not quite succeeding" palette:** `materials/lib_oak.tres` (oak_veneer_01 tinted (1, 0.8, 0.6), own
  mipmapped copy), `lib_lino.tres` (albedo-only warm lino, 2 m tiles, no normal map: cheaper and calmer at length),
  `lib_steel.tres` (plain untextured enamel: the brushed white_steel maps speckle on thin ribs at distance),
  `lib_snow.tres` (snow_drift copy, greyer, daylight 0.72). Oak column linings, oak gallery fascias and handrail caps
  hide the white frame at eye level; white steel and glass only show above.
- **Shelves that don't cast shadows:** ShelfRun has no `cast_shadow` option, so parent them under a Node3D with
  `wings/lib_no_shadows.gd` (sets SHADOW_CASTING_SETTING_OFF on every GeometryInstance3D, deferred). Saved ~15 ms
  of sun-shadow cost over 144 m of books.
- **Under-gallery shelf light:** one emissive soffit-strip MultiMesh plus one unshadowed SpotLight3D per run
  (energy 1.6, range 3.8, angle 62) instead of panel Fixtures (2 lights each).
- **Props:** `props/lib_table.tscn` (2.0×0.85 oak top, steel frame, collision), `lib_chair.tscn` (sitter faces −Z),
  `lib_whiteboard.tscn` (A-frame on castors, face `art/lib_whiteboard.png`, looks +Z). Desk-lamp glow: a `bulb`
  Fixture with `cord = 0.01` (0 warns "cannot be normalized") placed inside the desk_lamp_arm_01 head; a `lamp`
  Fixture draws its own floating shade.
- **Walker vs ladders:** `walk` will route down a gallery ladder and stick; give it waypoints via stairs/bridges.

### Far room v4 (2026-12-06, supersedes the far-room v2/v3 notes above)
- `wings/far_room.tscn` is now WRITTEN by `places/as-far-room/far_room_scene.py` (edit that and re-run it; hand edits
  are overwritten). Interior 8.2 × 6.0 × 3.8, walls 0.3; dock door unchanged at the origin. v1–v3 in `wings/_old/`.
  Dev place `places/as-far-room/` is in MASTER coordinates (wing at (0, 3, −141)) with Weather (blizzard), the
  crevasse + cliff with a widened portal, headwall, guideway, the real rail car docked at B (`dev_car_at_b.gd`), and
  base stand-ins with outline lights.
- **Indoors box flush with the interior washes the room out.** The Indoors ReflectionProbe's ambient override fades
  over its last 0.25 m (`blend_distance`), so on walls, floor and ceiling the sky's ambient (energy 1.0 in a storm)
  wins and every surface goes evenly bright and hazy. Make the box reach ~0.3 m PAST the interior faces (into the
  walls, floor and ceiling; not past an exposed outer face). Here it took the room from flat grey to real falloff.
- **Storm glass** (`places/arctic-station/materials/fr_glass.gdshader`, `fr_glass.tres`): one unshaded alpha layer,
  grey (tint 0.3, base_alpha 0.42, so windows sit darker than the walls instead of reading as light boxes), ragged rime
  in the lower corners and along the bottom, frozen pellets, and hail ticking (per-3.5 cm cell flashes at random
  times, `hit_rate` per m²·s). Per pane: a QuadMesh with `instance_shader_parameters/pane_size = Vector2(w, h)`.
- **Outline lights seen through a blizzard** (`places/arctic-station/props/fr_beacon.tscn`): a small emissive lens plus
  a 2.4 m camera-facing additive halo that is NOT fogged (`fog_disabled`) and fades with distance (`fade_distance`
  220 m) instead; `blink_period` on the halo material makes it pulse. Lens-only lights vanish into the storm at 50 m.

## Arctic Station: cavern wing (`places/arctic-station/wings/cavern.tscn`, dev place `places/as-cavern`, 2026-12-06)
- **IceCave and `Indoors`: make the probe box bigger than the shell.** The shell's recesses push past ±size/2 and the
  crown past `size.y`, and any pixel outside an Indoors box falls back to the sky's ambient: in a storm that lit
  random wall and ceiling patches bright white (it looked like the ice was evenly lit). The cavern uses an
  Indoors at y −3 with size (52, 22, 44) for a (44, 14, 36) cave.
- **A dark cavern:** Indoors `base_ambient_energy` 0.04 (grey-blue), EnvZone depth fog `fog_mode` 0 with a near-black
  `fog_light_color`, and floods aimed *along* walls from close to them (grazing) rather than at them: grazing light
  shows the scallops as white frost with blue in the hollows; head-on light makes a flat stage-spot oval. Floodlight
  `light_range` 12–18 and `spot_angle` 36–48 instead of 30 m / 70°, or five floods light the whole cave.
- **Ice material copy** `places/arctic-station/materials/cv_ice_wall.tres`: `fine_amount` 0 (the fine crack network
  read as water caustics up close), `crack_amount` 0.12 / `crack_scale` 0.04, `lens_amount` 0.06, deeper
  `body_deep`, `core_glow` 0, `vertex_core` 0.6 (the stock terrace front-lit by a flood went saturated blue).
  `cv_ice_floor.tres` drops `fine_amount` too (it drew a tiled web over the dark floor). Pass `material` to the
  formation presets so they match.
- **Airlock end walls flush with an ice wall:** don't use a `Room` for the chamber. Its floor, ceiling and n/s walls
  span the full outer box, so their end faces lie exactly in the ice wall plane and z-fight. Build the chamber
  from CSG and stop everything 1 cm short of the plane. The airlock door's drive hood (0.31 deep, 2.89 long)
  pokes 5 cm out of a 0.2 m wall into the cave as a stray bar; a 7 cm steel cover box on the ice face over it
  reads as a drive housing (`HoodCovers`).
- **`CSGPolygon3D` sloped soffit rendered unlit whichever way it was wound.** Sloped stair soffits are three
  rotated `CSGBox3D` slabs (rotation z = atan(rise/run)) plus flat boxes over the landings.
- **Reverb:** the project has no reverb bus. `wings/cav_reverb.gd` on an Area3D adds one `AudioEffectReverb` bus at
  runtime (once) and routes the area's 3D sounds to it (footsteps are 3D, so they echo in the cavern).
- **Buried wing on layer 20:** `wings/cav_underground.gd` (child of the wing root) moves every mesh of the wing to
  layer 20, the one the Weather sun skips; the IceCave and formations take `visual_layers = 524288` directly.
  The ice kit's "layer 3" advice only works if the place also takes layer 3 out of `sun_cull_mask`; layer 20
  needs nothing.

## Arctic Station: library centre v2 (2026-12-06)
- Geometry: `docs/arctic-prep/CENTRE_V2.md`. Scene `places/arctic-station/wings/library_centre.tscn` (v1 kept in `wings/_old/`).
- **Sunken floor without a kit change:** give the perpendicular vault its own floor and set its origin below the
  main floor (arm origin y −0.68, `wall_height` 6.08 so the eaves still meet the main's 5.4). Its `crossings`
  entry for the main uses the same lowered frame. Cut a `Snowfield` `holes` rectangle over it, or the ground
  fills the room.
- **Wide horseshoe without guide walls:** `SteelStairs` legs (rise 2.38, run 3.92, width 1.6) into a mirrored pair
  of `CurvedStairs` (inner_radius 2.2, width 1.6, sweep 75, rise 1.87, origin 1 riser below the leg top, so the
  curve's first tread is the leg's landing). West flight = `mirror` true, rotation 0 (mirror already starts on −X).
  Kit rails off; timber `Railing` nodes with `points` along the nosing line, one continuous inner rail over the landing.
- Materials: `places/arctic-station/materials/lc_dark_floor.tres` (mid-dark oak boards), `lc_dark_timber.tres`
  (dark oak veneer for fascias, treads, stringers, rails); bookcases use the library's `lib_oak.tres`.
- Gotchas: `Indoors` origin is the FLOOR (size.y goes up from it); a box centred mid-air leaves fog in the
  room below it. `arctic_white_mug.gltf` needs scale 0.006 (it is 19 m tall raw) — forgetting it gives a giant
  grey blob that looks like a fog or snow bug.

## Arctic Station: crossing wing (`places/arctic-station/wings/crossing.tscn`, dev place `places/as-crossing`, 2026-12-06)

- Written by `places/as-crossing/author_crossing.py` (edit its numbers, re-run). The near end hangs off one
  number, `NEAR_DOCK_FACE`; heights off `CAR_Y` (car floor, +0.8824 since observatory v2).
- **Dim cabin inside a moving, thin-walled car:** `Indoors` blends its ambient out over 0.25 m, so sized to the
  cabin it barely reaches the walls (the cabin stays as bright as the snow), and oversized it blacks out the
  car's outside. Add a second `ReflectionProbe` child with `blend_distance` 0, `interior` true, box just inside
  the shell's inner faces, `ambient_mode` 2 (colour) at low energy. Both move with the car; Weather's cull boxes
  follow a moving `Indoors` (they refresh from `global_transform`).
- **Shots from inside a moving car:** a dev-place node that reads `CROSS_P` and sets the car's `progress`,
  `position = _origin + travel * p` and `_set_gate(0)`, synchronously in `_ready` (an await lets the harness
  read the marker transforms before the car moves). See `places/as-crossing/car_pose.gd`.
- **Rim/snowfield seam (white line where the crevasse rim meets the snow):** the rim's outer edge is at y 0
  and the snowfield rolls and sinks below it, so you see under the rim. Add a Snowfield `flat_areas` rect 3 m
  larger than `rim_rect()` all round, plus a skirt of thin tilted snow boxes under the rim edges (`RimApron`).
- **Crevasse pinched ends show a white slit** (kit gap): plug each end with an ice box above y −8 and a dark
  box below (`EndPlugs`). A cap in `ice_crevasse.gd` would be better.
- **Frost on glass:** an alpha quad just inside each pane, texture from `materials/cr_textures.py` (frost grows
  in from the edges, heavier at the sill). Lit, cull disabled, so it catches the cabin light.
- Ride sound and light (`wings/crossing_ride.gd`): wind and hail follow `pow(sin(pi*progress), 0.6)` with
  noise gusts; cabin light sags via the Fixture's `_set_power` (setting `energy` rebuilds the fixture).
- Materials: `cr_girder.tres` (albedo 0.44: lighter girders vanish in the storm), `cr_concrete`, `cr_rail`,
  `cr_galv`, `cr_marker_lamp`, `cr_frost`, `cr_grime` (decal).

## Arctic Station: library arms, second pass (`wings/library.tscn`, 2026-12-06: nave 6.8 m, crown 8.1)
  - *Bands of storm light*: in a storm there is no sun, so `snow_shadows` alone darkens nothing. The wing has 24
    `Indoors` boxes along its length with `daylight` from 0.16 (buried) to 0.48 (open). The values come from the
    real drift crest: `places/as-library/lib_dunes.gd` re-runs snow_bank.gd's noise headless, and `gen_library.py`
    turns that into the bands. `storm_cast` is fixed at 0.25, so only the ambient steps between bands, not the grade.
  - *Enclosing drift*: snow_height 3.6, peak 7.8, dune_len 42, seed 2, lee 0.82. Seen through the glass, the drift needs
    a darker `lib_snow` (daylight 0.42, deep_color 0.44/0.47/0.52), or it reads as the same white as the sky.
  - *`lib_glass.tres`*: a glass_clear copy with grey tint (0.56, 0.6, 0.63), base_alpha 0.16 and reflect 0.6. It
    turns a white vault into grey glass under a grey sky.
  - *`wings/lib_storm_light.gd`*: scales the unshaded snow `daylight` and the glass `tint`/`reflect_energy` by the
    Weather's current `indoor_light_energy`, so at night_storm the drifts and panes go dark instead of glowing.
    Reusable for any unshaded snow/glass: export both materials.
  - *Timber*: `lib_floor` (dark oiled oak_wood_planks, albedo only), `lib_fascia` (darkened rosewood for
    fascias, parapet panels, rails and posts), `lib_oak` / `lib_oak_dark` (two shelf tones, about 30% dark).
    The runner is a UV-mapped PlaneMesh with `art`-style worn texture `lib_runner_diff.jpg` (uv1_scale.x = length / 1.2).
  - *Props*: `props/lib_catalogue.tscn` (card catalogue: the drawer front is drawn with ImageMagick,
    `art/lib_catalogue_front.jpg`), `lib_trolley.tscn` (a 2-level steel ShelfRun on castors), `lib_ladder.tscn` (a
    leaning oak ladder; the root is an unrotated Node3D, because an instance's transform overrides the root's own).
  - *Narrow galleries (1.3 m, 0.95 clear)*: nothing may stand on them. A chair or floor lamp in a glazed gap cut the
    walk navmesh for the whole gallery, so the reading lamps hang from the eaves (bulb Fixture + enamel shade, deck + 2.0).

- **Crossing addendum (2026-12-06): `walk` after a rail-car ride.** The harness re-bakes the navmesh after each
  ride but waits two frames; Godot 4.7's async navigation iterations need ~10–14, so the next leg is planned on
  the old mesh (car still at the other dock) and fails `no_nav_path`. Until the harness waits for the
  iteration id, put `places/as-crossing/nav_sync.gd` in your dev place (turns async iterations off).

## Arctic Station: library centre v3 (`wings/library_centre.tscn`, 2026-12-06)
  - *A room the nave passes through*: Stairs kit steps (rise 0.68, run 1.8, width = nave) on both sides down into a
    pit with its own CSG floor; the trunk vault gets `has_floor = false` plus two floor boxes that stop at the room.
    The arm vault's `"ew"`/`groin: false` crossing removes its floor under the nave, so the pit floor there is yours.
  - *Turning a finished stair round*: wrap it in a Node3D with `rotation_degrees (0, 180, 0)` and an offset
    (`Horseshoe` at (0, 0, −20.4)): nothing inside needs re-authoring.
  - *Panelling over buried glass*: a 0.04 box just inside the wall columns (x ±5.69 here, columns' inner face 5.72),
    floor to the drift line, with battens on the column lines, a cap rail and skirting. Hides the bright fog of
    buried panes and the white steel at eye level.
  - *Walk gotchas*: the walk navmesh takes a climbable `ladder.gd` as a ramp, so a route may come down a ladder
    the walker can't climb: add a waypoint that pins the route you mean. A dev place's Snowfield needs a `holes`
    rect over any floor below 0, or the flat snow plane closes it.
  - *Daybed*: the sleeping corner without its headboard, turned 90°, reads as a daybed facing over a rail.
  - *v3.1, the cross*: a second arm is a copy of the first GlassVault with `end_n`/`end_s` swapped, origin on the
    other side and crossing `at` negated; the trunk's crossing becomes `"side": "ew"`.
  - *Warm materials that read*: `lc_wood_mid` (Poly Haven walnut_veneer_02 tinted 0.8/0.62/0.48) and
    `lc_dark_timber` (black_walnut_veneer_02 at 0.5/0.37/0.28); `lc_carpet` (ambientCG Carpet004, a grey, tinted
    madder 0.78/0.33/0.24). Tinting a neutral CC0 carpet is the quickest way to any carpet colour.
  - *A hung timber canopy* (boards + ribs + edge + four rods, ~2.9 m over a mezzanine floor) turns an open glass loft
    into a room without closing the vault; hang the pendants from it.
  - *`arctic_sofa`* is 1 m long raw: scale 2.2, y offset 0.18 × 2.2, rotation 180 to face −Z; recolour the beige
    linen with a material on its `Object_4` (`[editable path=...]`).

## Arctic Station: cavern v2 (`wings/cavern.tscn`, 2026-12-06; layout in `docs/arctic-prep/CAVERN_V2.md`, v1 in `wings/_old/cavern_v1.tscn`)
- Built on `IceCavern` (chambers, passages, pillars, shelf, fissure, portals). **Narrow passages:** keep `w` ≥ 3.8 m with
  `floor_relief: 0`. At w 2.8–3.2 the 1 m berm fillets meet in the middle, the navmesh routes over the berm, and `walk` sticks.
  Start a passage at its chamber's floor height (the slot's first point is level with the vestibule), or the smooth union
  leaves a 0.3–0.4 m dip and lip. Ice lips (shelf solids) blend across gaps narrower than about 2 × `blend`: leave ±2.8 m at a bridge.
- **Area3D zones overlapping an airlock door broke `walk`** (the walker's interact ray stops on them). Give
  EnvZone/AmbientZone/ColdZone/reverb areas `collision_layer = 0`, and end them short of the door plane.
- **Cutting a room out of cave-wide zones:** several CollisionShape3D boxes around the hole (EnvZone `_contains` checks every
  shape). Leave the EnvZone's depth fog *continuous* through a glazed room, or the view out loses its depth when you step in.
- **Elevated room on steel (`House` in the scene):** Room kit with `skip_walls = "e"` + white steel posts + a tinted pane
  (`materials/cv_glass.tres`, alpha 0.3, lit), dark timber cladding/soffit (`lc_dark_timber`), slatted birch ceiling as one
  `MultiMesh` (`buffer` = 12 floats per instance: basis rows + origin), birch cove `Fixture(panel)` along the back wall.
  Approach: two in-line `SteelStairs` (birch_tread) with `Walkway` landings. A hinged door in a north (−Z) wall: leaf along
  −X from the hinge, `open_angle = 95` swings it inward (+Z).
- `materials/cv_birch.tres` = shared birch_ply at a 1 m tile (0.5 m reads as woven grass at room scale). The white
  `wall_clock` face reads as a lamp in a warm dim room; leave it out or light the wall evenly.
- **IceCavern shelf segments are separate round-capped slabs.** Where a flat segment meets a sloped one, the flat one's
  cap (radius w/2) overhangs the slope and leaves a lip up to slope × w/2 high, which `walk` can't climb. Make a ramp
  one straight segment and let its end cap be the landing; start stairs on that cap. A shelf's edge can also curl up
  ~0.3 m: a `clear` box with its bottom 0.05 below the top shaves it at a stair head.
- **Switchback stair tower** (pass 3): three `SteelStairs` of 4 m rise, alternating rotation 90/−90 in two rows 1.8 m
  apart, `Walkway` landings spanning both rows (`rail_start = false` on the stair side); the top landing's legs stand
  on the landing below (`leg_skip` for the rest) and plain CSG columns carry its far side.
- **Making a fine room read as fine** (pass 4): birch lining at a 1.67 m tile with `normal_scale` 0.18 (`cv_birch`; at 1 m
  or full normal it read as burlap), sheet joints as one `MultiMesh` of unit boxes in `fr_dark_gap` standing 16 mm proud
  (4–9 mm z-fought into dashes), an oak skirting via Room `trim_material`, a limed-oak floor (`cv_oak_floor`, a paler copy
  of `lc_oak_floor`), 70 mm ceiling slats at 150 mm pitch (45/90 read as corrugated sheet), oak mullion fins inside the
  glass, a built-in seat with an oak top and panelled front, and the shared reading table, chair and armchair.
- Tall catwalk legs (16 m) read as spindly; a braced frame of 250 mm CSG columns with ties and X-braces in one plane,
  plus struts back to the wall, reads as structure (`gen_cave.py: steel()` builds a brace between two points).
- **IceCavern `exclude` around a built room:** take the box at least 0.3 m above the roof. Ice triangles that cross the
  box's top edge hang into the ceiling void and show as a thin blue line through ceiling slats.
- `Fixture(bulb)` with `cord = 0` makes a zero-height cord mesh and a "Vector3 cannot be normalized" warning; use 0.02.
  `arctic_winter_jacket.gltf`'s geometry sits far from its origin and read as a standing figure on a shelf; it was removed.
- **Built things in the ice need their own light.** The ice shader glows by itself; concrete or timber beside it renders
  near-black under the same uplights, and a far floor flood lit flat-on turns it into a tan billboard. What worked (pass 6
  room wall): two small floods bracketed 0.9 m off the wall's foot grazing up it, one dim unshadowed ice-blue omni in
  front as fake bounce, and ice solids (IceCavern shelves) over its roof, ends and foot so it is half swallowed.
  Horizontal lift joints on a big lit slab read as a wooden crate from 20 m.

## Arctic Station: library arms, third pass (`wings/library.tscn`, 2026-12-06: warmer, snow hidden at eye level)

- **Palette** (all `places/arctic-station/materials/`): honeyed oak shelving (`lib_oak`, oak_veneer_01 re-graded, albedo
  near white), walnut joinery (`lib_fascia` = walnut_veneer_02 darkened, uv 1.0), claret carpet with a small ochre lattice
  (`lib_carpet`, recoloured Carpet012 pile, 1.2 m tile), warm dark boards (`lib_floor`). One warm timber for the cases and
  one dark one for every frame reads as furniture; mixing three or four mid-browns read as plywood.
- **Shelf joinery without touching ShelfRun:** walnut cornice (two stepped boxes), plinth face, end panels and a 45 mm
  pilaster over each bay divider, all instances of one unit `BoxMesh` in a single `MultiMesh` (scale in the basis; world
  triplanar materials don't care). `board_jitter` 0.15 for calmer bays. `gen_library.py: shelf_trims()`.
- **Hiding snow behind glass but leaving it there:** walnut raised-panel dado in every glazed gap (`lib_panel.tres`,
  one UV-mapped QuadMesh per panel, 1.4 × 0.96 m texture), a panelled frieze on the glass above the lower shelves, and
  curtains (`lib_curtain.tres`: QuadMesh with `subdivide_width` 24, pleats displaced in the vertex shader, pleat count
  per quad so narrow = gathered). Drawn / half-drawn / tied back at random; tied back where something stands in the gap.
  The snow then shows above the cases, in slits and at the vault. GlassVault's `sill_size.y` is the kerb's inward depth:
  set it to 0.03 or the white kerb shows in front of panels (and as white teeth under a pleated hem).
- **Glass floor strip over snow:** carpet box, then a walk-on strip (one invisible `BoxShape3D` collider, footstep
  "tile"), panes of `lib_floor_glass.tres` (obs_glass_floor copy, darker tint, base_alpha 0.24), boards across at column
  lines and under furnished gaps, timber liners down to −0.6, a snow bed at −0.55 and squashed `SphereMesh` drifts
  (`lib_snow_trough.tres` = shared snow dimmed blue-grey; full-white snow under a spot reads as a white plastic strip).
  The Indoors boxes start at −0.65 so the trough isn't fogged. Snowfields under such a floor need `holes`.
- Warmth: Indoors `storm_cast` 0.12, saturation 1.12, contrast 1.06, `base_ambient` (0.92, 0.7, 0.48) × 0.14; pendants
  (1, 0.88, 0.72), soffit spots (1, 0.8, 0.56) × 3.0, task lamps (1, 0.78, 0.52) × 2.0. In the daytime storm the nave
  reads amber against a grey vault.

## Arctic Station: library arms, fourth pass (`wings/library.tscn`, 2026-12-06; section in `docs/arctic-prep/LIBRARY_V4.md`)

- **Bookcases that carry the gallery:** ShelfRun fronts at the gallery's inner edge (|z| 2.12, just behind the
  fascia), full height to the edge-channel underside (3.2 under a 3.4 deck; `Walkway.beam_depth` 0.2), 9 shelves.
  Posts and knee brackets go; the nave becomes a 4.2 m canyon of books. Breaks ("pauses", 1.5 m, mid-bay so you look at
  a pane, not a column) let the snow through, framed by the glass mullions and a pair of tied-back curtains.
  Gallery gaps above sit over the same pauses. Plain `lib_oak_dark` backs, one MultiMesh, for the back aisle.
- **Back aisle behind cases in a GlassVault:** the vault's columns sit *inside* the glass line (inner face = glass −
  `column_size.y`), so a 0.96 m aisle pinches to 0.68 at each column. `walk` passes, but anything left in it closes it:
  give imported chairs a `StaticBody3D` box so the walker and player agree.
- Plain carpet that reads as wool, not grass: Carpet012 colour → grey, blur 0.6, `-level -60%,160%` (flatten the pile),
  multiply by the colour (`lib_carpet_diff.jpg`, moss green); a darker band at the case fronts (`lib_carpet_border.tres`).
- `lib_steel_warm.tres` (cream enamel) for furniture, stairs and walkways next to walnut; the vault frame keeps `lib_steel`.

## Library furniture set: reading table, side chair, armchair (2026-12-06; testbed `places/furniture-test/`)

- **Scenes** (each a `StaticBody3D` root + one `MeshInstance3D` + one `BoxShape3D` = the mesh bounds; instance and place):
  `assets/shared/props/reading_table.tscn` (1.90 × 0.88 m, top at 0.75, long axis X, origin = floor under the centre),
  `reading_chair.tscn` (0.48 × 0.54 m, 0.91 tall, seat 0.45), `reading_armchair.tscn` (0.80 × 0.81 m, 0.91 tall, cushion
  top about 0.44, arms 0.625). Chairs: origin = floor under the seat centre, the sitter faces **−Z** (back at +Z), so a
  chair at a table's +Z side uses rotation 0, at its −Z side 180. `*_walnut.tscn` = the same meshes in dark walnut.
- Style: Arts-and-Crafts / Mission, chunky on purpose (the user found earlier furniture spindly). Table: 46 mm top with
  a chamfer and a stepped lip, 85 mm legs on foot pads, aprons, H-stretcher with through-tenons. Chair: 44 mm legs,
  slatted back raked 11°, domed leather drop-in seat. Armchair (Morris type): 65 mm legs, 125 mm flat arms, slatted sides,
  back raked 16°, rounded leather seat and back cushions.
- **Built, not downloaded.** Poly Haven had no fitting library table or chair (`WoodenTable_01` is 0.55 m high, the
  chairs are gothic, painted or mid-century). `assets/shared/props/generators/gen_furniture.py` writes one OBJ per prop
  (`assets/shared/props/furniture/*.obj`) from chamfered boxes (edges catch a highlight) and rounded smooth-normal
  cushions, with **UVs in metres and u along each part's grain**, so grain runs along every leg, rail and arm whatever
  its direction. Triplanar can't do this: a horizontal board along Z gets cross grain on top. Edit dimensions there
  and re-run it, never the OBJ. Surfaces are material slots (`oak`, `leather`), set as overrides in the `.tscn`.
- Materials (`assets/shared/materials/`, UV-mapped, not triplanar): `furniture_oak` (the library's honeyed oak, Poly Haven
  oak_veneer_01, CC0, image turned so the grain runs along U, light clearcoat), `furniture_walnut` (walnut_veneer_02,
  CC0, darkened), `furniture_leather` (ambientCG Leather007, CC0, shifted toward oxblood, uv 4 = a 0.25 m tile; at
  1.6 its crackle read as mud). Any UV-mapped material with grain along U can stand in for the oak.
- Use them with `generate_lods` on (the importer's default). The armchair is about 5k triangles, mostly cushion.

## Arctic Station: library arms, fifth pass (`wings/library.tscn`, 2026-12-06; section in `docs/arctic-prep/LIBRARY_V4.md` § v5)

- **A walkable book aisle behind the nave:** double cases (two ShelfRuns back to back: 0.28 deep facing the nave, 0.22
  facing the aisle) under a 1.75 m gallery; low oak cases (1.25) on the glass in every other bay, walnut casings round
  the vault columns, open glass bays opposite the pauses. `gen_library.py: run_props()` places a ShelfRun by its front
  plane and facing; `case_trims()` dresses a double case. The aisle is 0.91 clear at its pinch (player needs 0.6).
- **Window seat that doesn't block a route:** widen that pause (2.1 m), put the armchair at one end facing out through
  the aisle to the glass (1.2 m clear beside it), and its floor lamp across the aisle against the glass.
- **Frost on panes:** `materials/lib_frost.tres` + `lib_frost.png` (ImageMagick: a gradient^2 haze × blurred noise blobs,
  lightened with a thresholded speckle; RGB pale blue-white, alpha from that), one QuadMesh per bay just inside the glass.
- **Snowbound vs warm:** the aisle gets one cold, dim spot per open bay (0.92, 0.94, 1.0) × 1.3 while the nave cases get
  warm spots; the snow pressed on the glass does the rest.

## Library centre v5 notes (2026-12-06)
- **Merge decorative CSG cheaply:** turn a `Node3D` group of non-colliding CSG boxes (panelling, battens, a canopy's ribs)
  into a `CSGCombiner3D` by changing its type in the `.tscn`. The children become one mesh with one surface per material,
  and non-CSG children (fixtures) are unaffected. Don't do it to groups whose children carry `use_collision` (only the
  combiner's own flag counts).
- **Walk flake:** a `walk` can come back with every leg `no_nav_path (closest -)` and an empty route, even though the
  navmesh baked. Rerun before you start bisecting: in the library centre the identical file passed on its next run.

## Far room, second pass (`wings/far_room.tscn` via `places/as-far-room/far_room_scene.py`, 2026-12-06)
- **Quiet terrazzo:** `places/arctic-station/materials/fr_floor.gdshader` samples a library terrazzo, desaturates it and
  pulls its contrast toward a flat `base` (so a loud chip texture becomes a pale fine one), planar-projected in object
  space, with optional fwidth-antialiased slab joints on floor faces only (`joint_spacing`, `joint_strength`).
- **Storm light that does the work by day and goes at night:** an *unshadowed-in-effect* SpotLight3D high outside each
  window (5 m up, 1 m out, −64°, 15°) with a `light_projector` cookie: the window opening, frame and bars as seen from
  the light, ray-traced and blurred by `places/as-far-room/make_window_cookie.py`. Soft blizzard edges, unlike a shadow
  map's crisp bars. Gotcha: Godot only builds a spot's projector matrix with `shadow_enabled` on (off = the cookie is
  ignored and the cone sparkles), so turn shadows on with `shadow_caster_mask` set to an unused render layer (19)
  and the shadow pass is empty. Plus a dim cool unshadowed omni near the floor for the bounce. `props/fr_storm_light.gd`
  scales them by (Weather `indoor_light_energy` / 0.25)² and hides them below 0.2, so they're off at night (no grey
  patch inside, nothing lighting the cladding seen from outside); it also dims the glass.
- **Interior ambient is the flatness:** with the pendants switched off, a windowed room still looked lit evenly. Lowering
  Indoors `base_ambient_energy` (0.03) and `daylight` (0.16) plus `storm_cast` 0.12 is what lets lamp pools and window
  light read; then keep one shadowed pendant as the main light and a dimmer unshadowed companion.
- **Storm glass from outside:** `fr_glass.gdshader` uses `FRONT_FACING` to draw the outward face as opaque grey ×
  `light`, so from far away lit windows don't glow; `room_light` keeps the inside rime and hail faintly lit at night.
- **Blank wall that reads as chosen:** repeat the opposite wall's pilasters on it (same order, nothing between them).

## Tower, second pass (`wings/tower.tscn`, dev place `places/as-tower`, 2026-12-06)
- **Beacon close up:** `fr_beacon`'s halo is a 2.4 m additive disc with no near limit. On a roof a few metres from glass,
  in the daytime storm, it blew frames out to white and magenta, including through nearby reflection probes.
  `near_fade` (30 m, first in `materials/tw_beacon_halo.gdshader`) fades the halo in from 15 to 30 m, so up close only
  the lens shows. `fr_beacon` has it built in (its old `tw_beacon` copy was deleted 2026-12-07).
- **Lamps that don't light the storm outside the glass:** `wings/tw_no_fog.gd` (a Node with `targets`: NodePaths) sets
  `light_volumetric_fog_energy` = 0 on every Light3D under them, including a Fixture's internal light, and re-applies it
  twice a second (Fixture rebuilds its light). For a plain SpotLight3D, set `light_volumetric_fog_energy = 0.0` in the scene.
- **Frost quads are lit:** a shaded frost layer just inside the glass (`tw_frost`, a copy of `lib_frost` at alpha 0.3)
  catches the lamps, so at alpha 0.6 the lower panes glowed amber at night. Keep frost faint in lamp-lit glass rooms.
- **Snow on the glass from outside:** a steel drip ledge (0.13 deep) under each pane, with a `CSGPolygon3D` wedge of
  `snow.tres` pressed against the glass (0.13 high at the pane, thinning to 1 cm at the ledge edge), extruded along the pane.
- **Glass lookout in the storm:** Indoors `daylight` 0.25, warm `base_ambient` (0.9, 0.78, 0.64) × 0.1, ceiling
  tubes off by default (on the switch), a desk spot (1, 0.76, 0.5) × 3 and a floor lamp (`arctic_floor_lamp` +
  `Fixture(lamp)` × 1.4 at 1.45 m) × 2.4. Shared reading chair and armchair; desk, sill and boards in `tw_oak`
  (fr_oak desaturated to (0.84, 0.81, 0.77)); pale painted ceiling, so there is one wood.
- **Dev place against the real neighbours:** instance the neighbour wings' `.tscn` read-only at their origins
  (wing frame), copy the master Snowfield, and add stand-in beacons at the far wings' beacon positions. Render with
  `--only` your own markers, because the instances bring theirs too.
- **Tower sound and climb detail (third pass):** one `AmbientZone` for wind covers both shaft and lookout (a second
  `CollisionShape3D` over the room) so two wind loops never overlap on the last flight. Painted landing numbers are
  `Label3D` (`shaded`, `alpha_cut` 1, `double_sided` false, dark grey `modulate`, font 80 at pixel 0.005 = about 0.4 m)
  0.006 m off the wall, with the landing height in small type beneath. Handrails in worn grey enamel (`tw_rail`) read against
  white stringers. Grating seen from below read as solar panels until the `tw_grating` tint went warm (1.45, 1.42, 1.36).
  A shared `reading_table` turned 90° makes a solid desk along a window wall, in place of a thin CSG desk that looked as if it floated.
- **Glow blob (white/magenta) on glass seen from outside, Intel only** (library, 2026-12-06): many `Indoors` boxes in a
  row (the library had 24 bands, 24 ReflectionProbes) made the Intel GPU return corrupt (Inf/NaN) probe reflections at
  random, usually after a camera cut. The vault glass and the snow against it, both inside the boxes, reflected that
  as a blown blob that glow spread, seen from outside and from far down the hall inside. NVIDIA renders were clean, and
  bisecting by node group only moved the blob around. Fix: `reflections = false` on the Indoors boxes (the ambient
  override still works; at medium the probes added little). Check with `WANDER_GPU=intel` and at least two `--view`s,
  because the first view after load was often clean.
- **No clearcoat (Intel NaN):** `clearcoat_enabled` on a StandardMaterial3D yields NaN pixels on the Intel UHD 630 in the
  storm look. TAA spreads them and glow blooms them into a white/magenta blob over the whole room, seen from outside. The
  NVIDIA lane renders it clean, so check with `WANDER_GPU=intel`. The shared `furniture_oak`/`furniture_walnut` have it;
  the library centre overrides them with `lc_furniture_*.tres` (copies without clearcoat) via `[editable]`.

- **No clearcoat (2026-12-06).** `clearcoat_enabled = true` produces NaN/Inf pixels on the Intel UHD 630
  (the player's GPU) that TAA history and glow spread into a white/magenta blob; NVIDIA renders are
  clean, so pin `WANDER_GPU=intel` when checking. It is off in `furniture_oak`, `furniture_walnut` and
  `l1_oak_furn`. Don't enable clearcoat in any material; lower roughness instead.
- **Drift round a free-standing tower** (tower wing, 2026-12-06): `SnowDrift` banks taper to nothing at each wall end
  (taper >= 2.2 x height), so three banks on three faces leave a V notch at each corner. Fill each corner with a
  `mound` rotated 45 deg so its `length` runs out along the diagonal, centred far enough out (~1.9 m beyond the
  inner corner) that its edge doesn't show inside the building. Leave `material` empty so the drift blends into the Snowfield.
- **Dim only the ambient on a lit material with the weather** (observatory, 2026-12-06): in the shader, `AO = daylight;
  AO_LIGHT_AFFECT = 0.0;` scales indirect light (sky, Indoors ambient, probes) and leaves lamps alone; a small node
  sets `daylight` from the Weather's `indoor_light_energy` (`places/arctic-station/wings/obs_storm_light.gd`, after
  `lib_storm_light.gd`, which does the same for unshaded materials). Use it for pale snow seen indoors at night.
- **Who owns the draw calls in a view** (observatory, 2026-12-06): `places/as-observatory/probe/drawprobe.py
  <res://place.tscn> <wing node> <shot markers> <out.json>` renders off-screen in a lane, hides each group of a wing's
  top-level nodes (and each other top-level node of the place) in turn and records the draws and primitives that go.
  About a minute; doesn't block other renders the way `perf` does.

## Far room on open snow (rail v2, `places/as-far-room/far_room_scene.py`, 2026-12-06)
- **Drift banked against a building:** `places/as-far-room/make_drift.py` writes an OBJ heightfield (wing
  coordinates) whose height is H(b)·(1 − d/L)² with d the distance to the footprint rectangle and H(b) the drift
  height at the nearest wall point (so corners round off by themselves); grid lines on the outer faces, inside
  vertices dropped 1 m so the seam hides in the wall; flat triangles culled. Use the shared snow material. CSG
  ellipsoids read as pillows or igloos, and extruded wedges as blocks.
- **Moving a group to the opposite wall:** author it as before, then parent it to a Node3D turned 180° about Y
  (x → −x, z → 2c − z); the generator's `reparent(start, group)` moves a run of nodes under it. Hinged doors still work.
- **A building that must read at night from 170 m in a blizzard:** fog hides everything but unfogged additive
  billboards. The far room has two outline beacons plus a larger (4.5 m) cool halo on its door lamp, made with the
  beacon's halo shader (`fade_distance` 320, `near_fade` 40), and reads as one small cool light at the end of the line.
- **Shadowed pendant without an omni shadow:** an unshadowed omni Fixture plus a shadowed SpotLight3D pointing down
  out of the shade gives the table's shadow from one atlas slot.

## Library, sixth pass: draw calls, outside snow, fog (2026-12-06)
- **Many short ShelfRuns cost draws, not length:** each run draws ~8 MultiMeshes whatever its length, and the
  library had 120 runs (the pauses cut the cases): ~1,500 draws. `wings/lib_shelf_merge.gd` on the parent merges their
  always-drawn MultiMeshes into one per kind and material per `segment` (back shader keyed by its params; near books
  left as built). Picture unchanged. The library's nave views went from 2,044 to 914 draws assembled (plus the cuts below).
- **Distance-cull instanced props:** `wings/lib_far_cull.gd` sets `visibility_range_end` by name prefix on everything
  inside a prop instance (books 14 m, chairs 20, tables 28) and turns small clutter's shadows off. Merge repeated small
  meshes you own (lamp shades, cords) into one MultiMesh each.
- **Counting draws without `perf`:** a headless `SceneTree` script that instances a wing and sums mesh surfaces per
  node group (and a frustum + visibility-range test per view) finds who owns the draws in seconds, without blocking the lanes.
- **Snow against glass, seen from both sides:** keep the GlassVault's own bank as a low pressed layer (`lib_snow`,
  `snow_height` 3.0, `snow_spread` 0.3, no dunes) for the view from inside, and cover it outside with overlapping
  `SnowDrift` banks (34 m, ≥14 m overlap, height from the dune profile, caps 0.12 m out from the glass). The drifts go
  on visual layer 2 and the hall's lights drop layer 2 (`wings/lib_light_mask.gd`), or reading lamps light their
  caps through the glass and the windows turn white at night.
- **Indoors boxes must stay inside the glass:** the -4 density fog volume doesn't only clear its box. It cancels the
  fog along any view ray that enters it, so a box reaching past the glass left the vault frames crisp in the storm from
  outside. Keep boxes 0.15 m inside glass and end walls.

## Rail line v2 along the crevasse (`wings/crossing_v2.tscn` via `places/as-crossing-v2/author_crossing_v2.py`, 2026-12-06)
- **A long curved crevasse:** `places/arctic-station/wings/cr_rift.gd` (@tool) takes control points (x, z, width) on a
  Hermite centreline in z, plus `bands` (Rect2s). It builds smooth-normal ice walls (normals computed over the whole wall
  before it is split into 30 m `section`s, so the culled sections show no seams), broken lips, lobed cornices and snow
  rims that fill each band out to its straight edges, set onto the Snowfield's real ground there (`ground_at`, so
  the horizon sink outside flat areas is followed), with aprons under every end row no neighbouring band continues. The place's
  Snowfield `holes` must equal the bands. The generator writes them to `rift.json`, growing the narrower band 0.1 m into
  its neighbour so that no two holes share a grid line.
- **Ice that keeps its depth in a storm:** `cr_ice_rift.gdshader` writes its own `FOG`. `cr_rift.gd` copies the live
  Environment's fog settings (depth, height and volumetric) into uniforms every frame, so gusts follow, and the part of
  each ray below the lip uses thinner, bluer "chasm air". A FogVolume with negative density can't do this: it lowers
  extinction but never removes in-scattered light. Depth also darkens the ice through `AO`/`AO_LIGHT_AFFECT`, driven by
  vertex `COLOR.g`.
- **Lights that read at 150–300 m in storm and at night:** (since 2026-12-07 `props/fr_beacon.tscn` itself uses it, cool
  cyan (0.15, 0.8, 1), energy 4, ring_dark 0.4, min_angle 0.02, fade 500 m; `StationBeacons` in the master adds three on
  the library vault) `materials/cr_far_halo.gdshader` is `fr_beacon_halo`
  plus `min_angle`. Beyond the distance where the quad would subtend less than `min_angle` (radians), it grows to keep
  that angular size. Set `quad_size` to the mesh size. It blends premultiplied, so the glow adds while `ring_dark`
  (with `ring_inner`/`ring_outer`) darkens a ring around it. An additive blue-white glow alone vanishes against a pale
  daytime storm, but a dark ring around a saturated cool core still reads there. Base beacons: cyan (0.15, 0.8, 1),
  energy 4, ring 0.4, angle 0.02, quad 2.4, fade 500, near_fade 30. They are faint in lull, readable in storm, and
  clear at night. The real ones are the shared `props/fr_beacon.tscn` (these numbers) and the master place's
  `StationBeacons`; as-crossing-v2's `BeaconStudy` nodes are dev stand-ins only. Guideway lamps: blue-white (0.78, 0.9, 1), energy 0.5, no ring, angle 0.008, quad 1.2, near_fade
  14, every 24 m.
- **A lull on cue without touching the Weather kit:** `wings/cr_ride_lull.gd` lowers the top of `Weather.gust_range`
  toward 0.12 once the car passes progress 0.55 on the way out. It holds while docked and eases back on the return. It
  changes no state, so `change_only_when_unseen` doesn't gate it, and it does nothing while `gust_pin` is set (shots).
- **Night through faint glass:** an unshaded pane at alpha 0.07 with a pale albedo adds a fixed ~0.1 linear grey,
  invisible by day but ~95/255 against a black night: the whole window reads as a grey card. Keep the albedo dark
  (≈0.06) at that alpha. The rail car prop's `Laminated_glass` now uses (0.06, 0.07, 0.07, 0.07).
- **Window views from a rail car:** the car's side sill (+0.60) hides ground nearer than about 4 m from a standing eye,
  and the end bulkheads are opaque. Keep the rim 3.5–5.5 m off the line where the chasm should fill a side window, and
  put lamp heads inside the window band (car floor +1.5..+2.9). Use MultiMeshInstance3D for ties, ribs, snow poles and
  fence slats (a `buffer` of 12 floats per instance, written from Python): one draw call per kind.
- **A light's cost is the pixels its range overlaps, so shorten fills and merge neighbours** (observatory, 2026-12-07):
  six 7 m under-deck fills cost 2–3 ms on the Intel GPU; cut to 4 m they cost ~0. The rest of their reach is
  added in the receiving shader (`obs_snow_bowl.tres` glow_*: window(R)² − window(r)² × d^-attenuation × N·L, as
  EMISSION = albedo × light), so the snow is lit exactly as before; `obs_storm_light.gd` copies the lights in.
  Two inverse-distance (attenuation 1) pendants up to ~2 m apart can share one light at their midpoint (sum of
  energies) to within a few per cent; shrink their Fixture `light_range` to ~0.35 so the shades stay lit inside.
  Measure with `perf --floor-steps "set:<light>:omni_range=…,hide:<light>"` in one run: run-to-run noise is ±2 ms.
- **Light budget in a long hall** (library v7, 2026-12-07; `LIB_BUDGET=0` regenerates the old lights for A/B): the
  library's lights cost 12–15 ms per nave view on the Intel GPU; now 6–9 ms (opaque pass −4.5 to −5.8 ms). What
  paid, by measured cost: (1) the dome Fixtures' 0.6×range fill omnis switched off (`lib_light_mask.gd` `no_fill`),
  with a short unshadowed up-spot child (`power_children`) for the vault ribs instead: 85°, range 4.2, specular 0.8;
  (2) `distance_fade` on everything decorative, set by role: furniture lamps 15+5 m, back-aisle spots 12+4,
  soffits 26+8, up-spots 26+8, pendant pools 55+20 (`far`, for lights the kit makes internally); far pools in
  haze don't read but every one still costs pixels in the vanishing-point tiles; (3) tighter ranges and cones with
  energy raised to keep the near pool: desk bulbs 5→3.8 m (×1.15), floor and gallery lamps 4.5→3.6 (×1.1),
  pendants 10→8.5 (×1.46), soffits 70°→55°, aisle 70°→50°. A wide hemisphere up-light with no fade cost more than
  the fill it replaced in views up the vault. Storm shots barely change; check night, where lost fills show first.

## Arctic Station v2 (rail v2 assembled; `places/arctic-station-v2/`, 2026-12-07)
- **A second place from one master, without copying**: `places/arctic-station-v2/make_v2.py` rewrites the v1
  master (`places/arctic-station/place.tscn`) into `arctic-station-v2/place.tscn`. It swaps the Crossing to
  `wings/crossing_v2.tscn`, moves FarRoom to z −262, drops the master nodes the v2 wing makes redundant
  (DockAGapPlate, DockALink/DockBLink, the CallB override), re-centres the Snowfield to (60, −100), size 400,
  with v1's rects shifted plus the v2 rail rects and `noise_offset` (0, −90), so the base keeps v1's dunes.
  It also adds the CarPose node (`CROSS_P` parks the car for shots) and V2* shot markers. Inherited scenes
  can't swap an instance or delete nodes, hence a generator. **Re-run it after any edit to the v1 master**;
  it asserts if the v1 nodes it edits have moved.
- **`walk` bakes in tiles past 12M columns** (`harness.gd` `_walk_bake_tiles`). The v2 route is 432 × 380 m
  (16.4M columns). Baked in one go, it didn't crash, but Recast silently lost the library and tower
  (27 no_nav_path). The area is now split into z strips, each baked with `border_size` 1 m on its own
  NavigationRegion3D, and joined by the map's edge connections. v1 (10.8M) still bakes as one region,
  same polygon count as before.

