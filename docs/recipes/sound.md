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
  `stone` (boots on stone flags, Freesound 409610, CC0) too. Set them with Room `footstep`, `metadata/footstep` on a CSG floor, or the kit's `footstep` export.
  `tile` and `default` are copies of `concrete`, and `gravel` is a copy of the old snow.

- `ambience/tv_static_hiss.ogg` (28 s, -26 LUFS): an old CRT tuned to nothing (Freesound 649637, CC0). Point
  source on a TV with static on screen, `unit_size` 1.5, `max_distance` 8.
- `ambience/car_pass_wet.ogg` (57 s, -28 LUFS): wet road at night, mostly quiet; a close car passes at
  about 12 s and a farther one at about 48 s (Freesound 613963 + 462862, CC0). Use it as a lot/roadside bed
  or as a point source on the road. Both loops are made by `assets/shared/audio/make_street_sound.py`.

## Outdoor soundscape (2026-12-07)
For landscapes (docs/fast-levels/LANDSCAPES.md, OUTDOORS.md): one `Soundscape` node mixes the whole
outdoor sound from where the player stands, so a ridge, a hollow, a wood, a beach and a clifftop each
sound different, quietly enough to walk to an audiobook. Two lines in `place.tscn`:
```
[ext_resource type="Script" path="res://core/kit/soundscape.gd" id="soundscape"]
[node name="Soundscape" type="Node3D" parent="."]
script = ExtResource("soundscape")
```
- **What it does** (header of `core/kit/soundscape.gd`): once a second it works out height above the
  sea (Terrain `water_level`), shelter (the terrain horizon on 12 bearings plus 8 physics rays and one
  up), prominence (ridge or hollow), distance to the sea (rings of Terrain samples) and to lakes,
  conifers and broadleaf trees within 30 m (every `NatureScatter`'s tree items, instanced `tree_*`
  prefabs), Weather wind/gusts/rain and the time of day (Weather state name). From those it sets the
  level of up to 16 loops (wind soft/moor/strong, pines, leaves, grass, sea far/shore, lake, rain,
  thunder, moor birds, dawn chorus, night insects, gulls, and an always-on high-air floor), fading over
  ~4 s; at most `max_voices` (5) play at once, the loudest. One-shots: a bird 40–150 m away in a random
  direction every 20–90 s (dawn more often, an owl at night), gusts on exposed ground, now and then a
  far sheep, dog, bell, or stones on a slope.
- **Weather:** it switches off the preset's own bed (`mute_weather_bed`) and plays on the Weather bus,
  so it is muffled inside `Indoors` like the old bed.
- **Tuning:** `master_db` (-14: a full layer ~-37 LUFS, the mix about -33 to -38), `wind` (0..1),
  `time_of_day` ("auto" reads the Weather state), `layer_db` ({"gulls": -6}), `streams` (replace a
  loop), `event_weights` ({"dog": 0}), `grass`, `rain`.
- **Water Terrain can't see:** a lake: instance `assets/shared/prefabs/ambient/sound_lake.tscn` at its
  centre with `metadata/radius`; a sea: any Node3D in group `soundscape_sea`. Trees placed by hand
  outside the nature set: group `soundscape_trees`, `metadata/kind` "conifer" or "broadleaf".
- **Point sources** stay ordinary 3D players, as `SoundPoint` (`core/kit/sound_point.gd`: loops
  whatever the import says, random start, slight pitch jitter, Weather bus) prefabs in
  `assets/shared/prefabs/ambient/`: `sound_stream` (one every 15–25 m along a brook, audible to ~40 m),
  `sound_waterfall` (Near inverse-square + Far inverse-distance to 400 m; at the foot of the fall),
  `sound_mast_creak` (windmill hub, mast, gate; to 40 m), `sound_lake` (a marker, above).
- **The loops** (`ambience/out_*.ogg`, 61–119 s, all -23 LUFS integrated, crossfaded tail into head,
  seams measured): wind soft/moor/strong, wind_pines, wind_leaves, grass_rustle, sea_far, sea_shore,
  lake_lap, stream, waterfall_near/far (mono), rain_grass, insects_night, birds_dawn, birds_moor,
  gulls_far, thunder_far, air_high (synth), creak_mast (mono). One-shots `sfx/out_*.ogg` (mono, peak
  -3 dBFS): bird_a–e, owl, gust_a/b, bell_far, rock_clatter, dog_far, sheep_far, creak_a/b. All Freesound
  CC0 except the air tone; sources, measurements and spectrograms: `assets/shared/audio/make_outdoor_sound.py`
  and `assets/shared/audio/_review/` (`.gdignore`). 22 MB in all. Nobody has listened to them yet.
- **Checking the mix without ears:** put `waypoint` (or `shot`) markers where the land changes and run
  `WANDER_SOUNDSCAPE_PROBE=1 ~/.local/opt/godot/Godot_v4.7.2-stable_linux.x86_64 --headless --path . res://places/<slug>/place.tscn`
  (no render lane; `=night`/`=dawn`/`=dusk` force the time of day). It prints the cues and each
  playing layer's volume_db at every marker. `debug = true` prints the same every second in play.
  Test bed: `places/soundscape-test` (ridge, hollow with a spring, wood, beach, clifftop).

## A heavy car: weight layers and wind heard through the shell (2026-12-10)
Arctic-station crossing (`core/kit/rail_car.gd`, `places/arctic-station/wings/crossing_ride.gd`). The aim is
"more massive, not louder": more layers, each one quiet, with the top end taken out.
- **Gotcha: `AudioStreamPlayer3D` clamps at `max_db` (default +3).** With a large `unit_size` (the car's
  `_ride_mix` sets 40 aboard) every source reaches the ceiling, so `volume_db` and any modulation of it do
  nothing. Set RailCar `exact_ride_levels = true` (attenuation off while aboard, restored on leaving) so
  `volume_db` is the level heard. It is off by default, which leaves old scenes sounding as before.
- Optional RailCar children, all driven from the ride's sine speed profile: `Rumble` (loop, level and
  pitch follow speed), `Strain` (motor loop, loudest while pulling away and braking, pitch sags under
  load), `Joint` (one hit per rail joint, front and rear axle `axle_spacing` apart, so cadence follows
  speed; set `joint_spacing`), `Creak` (random every `creak_interval` s; `creak(strength)` from script),
  `Jolt` (departure) and `Settle` (arrival). Give `Joint` and `Creak` an `AudioStreamRandomizer`.
- Files: `ambience/ride_rumble_loop.ogg`, `ride_strain_loop.ogg`, `sfx/ride_joint_{a,b,c}`, `ride_creak_1..6`,
  `ride_jolt`, `ride_settle` (Freesound 726352, 742725, 794554, 500008, CC0), built by
  `assets/shared/audio/make_ride_sound.py` from the cache.
- Outside the shell: wind goes to a runtime bus with low-pass filters at 750 Hz (24 dB/oct) and 1200 Hz, played from two
  sources on either side of the car (meta `ride_pan` 0.45 keeps some panning aboard). A centre copy on a
  150 Hz bus gives pressure buffeting on gusts; hail goes through 4.5 kHz so it reads as taps on the
  panels. A strong gust calls `car.creak()`.
- Listening without ears: `core/harness/ride_listen.tscn` (headless, dummy audio) records a whole ride to
  WAV, logs joint/creak/jolt events, and `--mute=Rumble,Hum` routes named car sources to a muted bus.

## Music (2026-12-08)
- `Place.music` (+ `music_volume_db`, default -18; `music_fade_in`, 6 s): one looped track for the whole
  place on the **Music** bus (`default_bus_layout.tres`), fading in from silence after load. Not played
  under the harness. **M** mutes/unmutes the Music bus in game (saved in `user://settings.cfg`), for
  players listening to an audiobook. Anything else that is music should also use `bus = &"Music"`.
- `assets/shared/audio/music/*.ogg`: 12 Kevin MacLeod tracks (incompetech.com, CC BY 4.0; rows in
  `assets/LICENSES.csv`, then `python3 tools/credits.py`). Each is the original's first ≤ 300 s, 2 s fade
  in, 3–6 s fade out, -23 LUFS integrated (two-pass `loudnorm`, linear), Vorbis q3 (~70–110 kbps). Set
  under ambience at -18 to -22 dB. One per place so far: tide_orrery (adv-stacks), ship_in_the_ice
  (adv-glacier), canyon_of_bells (adv-canyon), caldera, line_to_the_door (adv-railway), lantern_wood
  (adv-forest), mill_in_the_air (adv-isles), night_office, headland (vista-pilot), steppe_night,
  alpine_valley, gorge_moor (land-*). Picked by title/genre, not by ear: swap freely.
- Kevin MacLeod mp3s: `https://incompetech.com/music/royalty-free/mp3-royaltyfree/<Title>.mp3`
  (URL-encoded title; a 404 means the title is spelt differently on the site).

- **Sound inside a vehicle (2026-12-08).** Near-field emitters in a small cabin pan ear to ear as the rider walks or turns. `core/kit/rail_car.gd` sets every AudioStreamPlayer3D under the car to `panning_strength = 0` and `unit_size = 40` (gain pinned at `max_db`) while a rider is aboard, and restores them on arrival. Do the same for any ride.
