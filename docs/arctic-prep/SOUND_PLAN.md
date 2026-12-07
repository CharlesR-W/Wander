# Arctic Station: sound plan (2026-12-06)

Sound groundwork for the assembled station: an audit of every wing scene, the intended sound of
each space, the new shared assets, and an exact change list per wing. Nobody has listened yet.
Levels come from measurement (ffmpeg `ebur128`) and from reading the scenes; every judgement
marked **(ears)** needs a listen on the first play-through.

Priorities: **must** = a fault you will hear (stacking, silence, wrong surface on a large floor);
**should** = a clear improvement; **nice** = polish.

## 1. How the station's sound works

- **The storm** is one global `Weather` wind (`sound_blizzard`, the howl loop at `volume_db` -8),
  following the gusts. Inside any `Indoors` box it is ducked by `indoor_volume_db` (-12) and
  low-passed to 600 Hz; in a concealed room (`sky_visible = false`) a further -10 dB applies. So the
  storm is already present, quietly, everywhere. Wing zones only add *texture* on top: wind through
  glass (`arctic_wind_muffled`), hail on glass, drift hiss outside, and vent grilles underground.
  **The master `place.tscn` must keep `sound_blizzard = arctic_blizzard_howl`,** as all nine dev
  places do. The arrival wing was written for a place without it (see §4 Arrival).
- **Room tone** is an `AmbientZone`: a 2D loop, not positional, fading in over 1.5 s on entry. No
  occlusion exists, so `AudioStreamPlayer3D` point sources are heard through walls and floors; keep
  their `max_distance` small.
- **Point sources loop only if their file's import says so.** `Wander.looped()` is applied to zone,
  hum, bed and car streams, not to a bare `AudioStreamPlayer3D` with `autoplay`. Every `arctic_*`
  ambience file (and `rail_car_wheels`) had `loop=false`, so each fridge, vent, hail and light-well
  emitter fell silent after its first 50–68 s. Fixed in this pass by setting `loop=true` in those
  `.import` files (all their uses are continuous); no scene change needed.
- **Reverb areas need a physics layer.** An `AudioStreamPlayer3D` gets an `Area3D`'s reverb only if
  its `area_mask` matches the area's `collision_layer`.
- **Level convention.** Every bed loop is mastered at -23 LUFS integrated, so the effective level
  of a zone is **-23 + `volume_db`** (`room_tone.ogg` is the exception at -19.6, so it is 3.4 dB
  hotter than its `volume_db` suggests). Target band for interiors: **-43 to -48 LUFS**,
  with the cavern at -40 and outdoors at about -31. Audiobook rule: no step between adjacent
  spaces larger than about 4 dB unless the change is the point (opening the storm door).

## 2. What each space should sound like

Effective levels are file LUFS + `volume_db`. "Storm" is how the global wind reaches the space.

| space | room tone (character, effective level) | point sources | footsteps | storm |
|---|---|---|---|---|
| Outside (arrival, hut path) | none | loose screen rattling on the hut (nice) | snow | Weather howl, full (-31), plus drift hiss layer (-33) |
| Boot room | soft ventilation, -46 | radiator tick | linoleum (rubber matting) | loud for an interior: wind through the door and walls, -40 |
| Instrument hut | none | logger fan | wood | -38 through thin walls |
| Commons, kitchen | still domestic room, -45 | fridge (short reach), clock | wood | ducked Weather only |
| Laundry | small tiled room, -44.6 | none | tile | ducked Weather only |
| Library nave | big glazed hall: low building rumble, wide soft air, -44 | thermal ticks of the glazing, 3 spread along the vault | carpet centre, wood borders and galleries, **glass** side strips | the loudest indoor wind: through glass, -40 |
| Library centre (pit, mezzanine, arms) | still, warm, -44 | fridge at the island | wood | through glass but quieter than the nave, -44 (shelter) |
| Tower shaft | none (wind only) | radio from above | concrete, metal thresholds | moan in the shaft, -42 |
| Tower lookout | soft ventilation, -47 | weather radio (the feature), one glass tick | concrete | through glass, -42 |
| L-1 spine, stair down | distant plant room thrum (the station's machinery under the floor), -45 / -46 | vent grilles (muffled wind) | **linoleum** | ducked and concealed: a low moan, about -53 |
| L-1 bedroom, lounge | still room, no hum, -45 | lounge: wind down the light well | wood | concealed; light well has its own vent |
| L-1 bath, pantry, gym | small-room tone -41.6, -41.6, -43 | freezer hum (pantry) | tile, **linoleum** (pantry), carpet (gym rubber) | concealed |
| Observatory tunnel (71 m) | plant thrum, quiet, -47 | the alcove vent | tile | concealed |
| Observatory lobby, drum | soft ventilation, -45 | none | concrete, wood helix | concealed |
| Observatory dome | big glazed hall, -45 | 2 glazing ticks | **glass** deck, wood terrace and furniture | the most glass of any room: -41 |
| Rail car | none at rest | motor hum, wheels, start/stop, wind and hail rising mid-span (exists) | metal | already scripted |
| Far room | faint ventilation, the quietest room, -49 | empty fridge hum, hail on the windows | tile (terrazzo) | ducked Weather, hail on glass louder than the tone (deliberate) |
| L-2 hallway, flights, airlock 1 | plant thrum, -45 / -48 | 3 vent grilles | concrete, metal (airlock) | concealed |
| Ice cavern | low cavern bed, -40 | 4 deep ice creaks, far apart, in the reverb | **ice** floor, metal catwalks | none heard (concealed, -22 dB, 600 Hz) |
| Cavern room | still room, -44 | a small fan heater by the armchair | wood | none |

## 3. Audit findings (scenes as of 2026-12-06 16:00)

Master offsets from MASTER_PLAN §1 were applied to compare zones across wings.

### The three most important faults

1. **Wind would be doubled outdoors (arrival, must).** `OutdoorWind` (`arr_wind_zone.gd`) plays
   `arctic_blizzard_howl` at -5 dB across the whole exterior. Every other dev place, and so the master
   `Weather`, also plays the same howl loop at -8 dB. Outside, the same loop sounds twice at random
   offsets (phasey, +3 to +5 dB), and only one copy follows the gusts. `BootWind`/`HutWind` likewise
   sit on top of the Weather's own muffled wind (acceptable as texture, but see levels).
2. **The library centre stacks three loops and is the loudest room in the station (must).** The
   library's `Sound/RoomTone` and `Sound/WindOnGlass` boxes run the full 144 m, including the
   centre crossing, so in the pit you hear hvac (-47) + muffled wind (-40) + the centre's `LowTone`
   (`room_tone` at -16 = **-35.6 LUFS**, the hottest room tone anywhere, 8 dB above the nave). The
   mezzanine has no centre zone at all, and the south arm (`ArmSouth`) has no tone.
3. **Three big spaces are silent or nearly so, and the same two loops are used everywhere
   (must/should).** The observatory dome (the largest glazed room) has no room tone and no wind on glass;
   the L-2 flights and airlock 1 (20 m of stairs) have no tone, so the hallway's bed fades out
   halfway down; `arctic_hvac_soft` is used in 10 zones over 7 wings and `room_tone` in 11, so
   walking from room to room seldom changes the sound (commons to boot room: the same hvac loop at
   -43 and -44).

Three mechanical faults found on a second pass are as important as these: point sources that stop
after one play (fixed here), `ambient_zone.gd` going silent after a quick exit and re-entry (core),
and the cavern reverb being switched off by its collision layer. Details below.

### Other faults

- **`ambient_zone.gd` can go silent while you stand in the room (must, core).** Leaving starts a
  1.5 s fade whose callback calls `stop()`; re-entering within 1.5 s doesn't cancel it (the player is
  still playing, so only a new fade-in starts), and the old callback then stops the loop while you
  are inside, until you leave and come back. Doorways make this likely. `places/arctic-station/props/arr_wind_zone.gd`
  already does it right (it kills the previous tween and starts at a random offset). See §4 Orchestrator.
- **Point sources stopped after one play** (fixed here, see §1): commons, far-room, centre and L-1
  fridges; L-1, cavern and observatory vents; the light well; far-room hail.
- **The cavern reverb is switched off.** `CaveReverb` has `collision_layer = 0`, so no player's
  `area_mask` matches it and nothing (footsteps included) is reverberated. Layer 1 isn't the answer:
  the player's interact ray collides with areas on layer 1 and a cave-sized area would block it.
- **A loud tunnel buzz.** `TunnelLight5` (observatory, `gen/v2_body.py` l.47) has `hum = fluoro_hum`.
  `fixture.gd` plays it at -18 dB, unit 2, no `max_distance`; the file is -9.6 LUFS, so about
  -27.6 LUFS at 2 m, 19 dB over the tunnel bed. A buzzing tube near the alcove is a good touch, but
  far too loud.
- **Footstep surfaces that don't match the floor:** library glass side strips play `tile`
  (which is a copy of the Kenney concrete steps); the observatory's glass deck (`DeckGlass`, the
  whole lower ring) plays `metal` grating; the cavern's ice floor plays `snow` (the `IceCavern`
  kit default); the library galleries and their two stairs, timber-decked (`lib_floor`), play
  `metal` (walkway and steel_stairs defaults); the L-1 spine and pantry (`l1_lino`) play `tile`;
  the boot room (rubber matting) plays `concrete`. Before today there was no glass, ice or
  linoleum set; `tile` and `default` are copies of `concrete`, and `gravel` is a copy of the old snow.
- **Levels out of line:** cavern bed -35 (5 dB over anything indoors; should be -40); laundry
  -37.6 (5.5 dB louder than the commons it opens off); observatory lobby -39 and tunnel -41
  (louder than the rooms they connect); tower shaft wind -38 (louder than the library glass, which
  the brief says is the loudest); hut wind -35.
- **Point sources that carry through floors:** commons `FridgeHum` (-14 dB, unit 1.5,
  `max_distance` 12) sits about 5 m above the L-1 bedroom and would be heard there at about -47 LUFS,
  as loud as the bedroom's own tone. Library-centre `Island/Fridge` has no `max_distance`.
- **Hail in the far room:** two hail emitters at -13 dB give about -36 LUFS near the windows, 13 dB
  over the room tone. That is the intent ("remind one of the hail"), but it is the busiest sound in
  the "clean, quiet" room, in a storm that is snow, not hail. Lowered a little below; **(ears)**.
- **Lockstep:** `ambient_zone.gd` restarts its loop from 0 on every entry, and identical point
  sources started by `autoplay` run in step. The new tick and creak loops come in two variants and
  are given different `pitch_scale`s.

### Audit tables

Zones (wing-local positions; effective LUFS = file + `volume_db`):

| wing | node (owner) | stream | vol | eff | extent (size) |
|---|---|---|---:|---:|---|
| arrival | BootTone (scene; hand-edited after generation) | hvac_soft | -21 | -44 | boot room 4×2.7×4 |
| arrival | BootWind (scene) | wind_muffled (per state) | -17 | -40 | same box |
| arrival | HutWind (scene) | wind_muffled | -12 | -35 | hut 3×2.4×3 |
| arrival | OutdoorWind (scene) | **howl** | -5 | -28 | 14 boxes over the whole exterior |
| commons | CommonsTone (scene; edit directly) | hvac_soft | -20 | -43 | 14×3.2×10 |
| commons | LaundryTone (scene) | room_tone | -18 | **-37.6** | 4×2.7×4 |
| library | Sound/RoomTone (`gen_library.py` l.607) | hvac_soft | -24 | -47 | 144×8.1×6.8, includes the centre |
| library | Sound/WindOnGlass (gen l.607) | wind_muffled | -17 | -40 | same |
| library_centre | Sound/HallTone (hand) | room_tone | -18 | -37.6 | north arm 12×9×11.6 |
| library_centre | Sound/LowTone (hand) | room_tone | -16 | **-35.6** | pit 12×3.6×6.8 |
| tower | Sound/ShaftWind (hand) | wind_muffled | -15 | -38 | shaft 5.3×15×5.3 |
| tower | Sound/LookoutTone (hand) | hvac_soft | -24 | -47 | 7×3×7 |
| l1 | ToneSpine (`l1_scene.py`) | hvac_soft | -17 | -40 | 16.1×3×2.4 |
| l1 | ToneShaft, ToneStair | room_tone | -20 | -39.6 | shaft, stair |
| l1 | ToneBedroom, ToneLounge | room_tone | -24 | -43.6 | rooms |
| l1 | ToneBath, TonePantry | room_tone | -22 | -41.6 | rooms |
| l1 | ToneGym | hvac_soft | -20 | -43 | 7.7×3.2×6 |
| observatory | TunnelTone (`gen/v4_tail.py` l.25) | hvac_soft | -18 | -41 | 2.4×2.8×71 |
| observatory | LobbyTone (v4_tail l.26) | hvac_soft | -16 | -39 | 6×3×6 |
| observatory | dome, drum, porch | **none** | | | |
| far_room | RoomTone (`far_room_scene.py` l.484) | hvac_soft | -26 | -49 | 8.2×3.8×6 |
| cavern | HallSound (hand) | hvac_soft | -22 | -45 | L-2 hall 50.3×2.8×2 |
| cavern | flights, airlock 1 | **none** | | | |
| cavern | CaveSound (hand) | ice_cavern | -12 | **-35** | 8 boxes, whole cave |
| cavern | House/HouseTone (hand) | room_tone | -22 | -41.6 | 8×3.6×13 |
| crossing | none (car sounds in `rail_car.tscn` and `RideSound`) | | | | |

Zone overlaps in master coordinates: only the library ones above (nave RoomTone + WindOnGlass
with the centre's LowTone). L-1's adjacent rooms touch but don't overlap.

Point sources (`AudioStreamPlayer3D`):

| wing | node | stream | vol | unit / max | note |
|---|---|---|---:|---|---|
| arrival | DoorDraught, HutDraught | blizzard_field | script | 3 / 2.5 | driven by the storm door, fine |
| arrival | RadiatorTick | fr_radiator_tick | -20 | 1.5 / 8 | fine |
| arrival | LoggerHum | pc_fan | -26 | 1 / 6 | fine |
| commons | FridgeHum | fridge_hum | -14 | 1.5 / 12 | carries into the L-1 bedroom |
| commons | ClockTick | clock_tick | -22 | 1 / 8 | fine |
| library_centre | Island/Fridge | fridge_hum | -22 | 1.5 / none | add max_distance |
| tower | Lookout/Radio/Voice | tw_radio | -8 | 1.5 / 14 | fine; carries down the shaft (plausible) |
| l1 | VentWind0/1 | wind_muffled, LP 900 Hz | -20 | 1.2 / 9 | fine |
| l1 | LanternWind | wind_muffled | -18 | 2 / 12 | fine |
| l1 | FreezerHum | fridge_hum | -20 | 1 / 8 | fine |
| observatory | AlcoveVent | wind_muffled | -14 | 2 / 14 | fine |
| far_room | FridgeHum | fridge_hum | -17 | 1.2 / 10 | fine |
| far_room | HailOnGlass0/1 | hail_on_glass | -13 | 1.4 / 14 | see above |
| cavern | VentWind0/1/2 | wind_muffled | -20 | 1.5 / 12 | fine |
| crossing | RailCar Hum/Wheels/StartSound/Clunk, RideSound/Wind, /Hail | | script | | fine |

Doors: arrival storm doors use `arctic_door_latch` for open and close; L-1 hinged doors use
`arctic_door_latch` (`sound`); commons and cavern hinged doors and the observatory porch door
have **no sound** (nice: give them `arctic_door_latch`, but it is a heavy metal latch, so a
domestic latch would be better; none exists yet); airlock doors carry Hiss/Thunk; the rail car
has its own. Light switches all click (`light_switch.tscn`). One `Fixture` has a `hum`:
observatory `TunnelLight5` (see above).

Footstep surfaces found: concrete, wood, carpet, tile, metal, snow (all have sets; tile, default
and gravel are copies). Cavern `Ice` uses the kit default `snow`; walkways and steel stairs default
to `metal`.

## 4. Change lists per wing

Paths are wing-local. "eff" = effective LUFS. New streams are all under
`res://assets/shared/audio/ambience/`; footstep kinds are plain strings. Where a wing scene says it
is edited by hand (arrival, commons, library centre, tower, cavern), change the scene, not a generator.

### Orchestrator: master `place.tscn` and two one-line core fixes
- **must** `Weather`: `sound_blizzard = arctic_blizzard_howl.ogg` (as in every dev place), keep
  `volume_db -8`, `indoor_volume_db -12`, `indoor_cutoff_hz 600`.
- **must** (core) `core/kit/ambient_zone.gd`: keep the tween in a member and `kill()` it at the top of
  `_set_inside()` (as `arr_wind_zone.gd` does), so a quick exit and re-entry can't stop the loop.
  Optionally start at a random offset (`_player.play(randf() * stream.get_length())`). If core can't
  change now, builders can use `places/arctic-station/props/arr_wind_zone.gd` for new zones with
  `streams = {"default": <stream>}`, `volumes = {}`, and, for a steady room tone, `gust_db =
  Vector2(0, 0)`, `gust_pitch = Vector2(1, 1)`, `fade_time = 1.5` (its defaults follow the storm).
- **should** (core) `core/kit/fixture.gd`: add `@export var hum_db := -18.0` and use it where the hum
  player is made (l.226), so a fixture's hum can be quiet and still stop when the light is switched
  off. Then set observatory `TunnelLight5` `hum_db = -32` (below).
- **should** (core) `core/player/player.tscn` `Footsteps`: `area_mask = 524289` (layers 1 and 20), so
  footsteps pick up the cavern reverb once `CaveReverb` is on layer 20 (below). Layer 20 is unused.

### Arrival (`wings/arrival.tscn`, hand-edited; `gen_arrival.py` is stale)
- **must** dev place `places/as-arrival/place.tscn`: give its `Weather` `sound_blizzard =
  arctic_blizzard_howl.ogg` (`volume_db` -8), as the other dev places have, so the standalone arrival
  still has a howl once `OutdoorWind` stops playing one.
- **must** `OutdoorWind`: `streams` → `{"default": ExtResource(<arctic_blizzard_field.ogg>)}` (the file
  `DoorDraught` already uses); `volumes` → `{}`; `volume_db` -5 → **-10** (eff -33: drift hiss under the
  Weather's howl, not a second howl).
- **should** `BootTone`: `volume_db` -21 → -23 (eff -46).
- **should** `HutWind`: `volume_db` -12 → -15 (eff -38).
- **nice** `BootRoom`: `footstep` "concrete" → "linoleum" (rubber matting).
- **nice** new `AudioStreamPlayer3D` `HutScreen`: position (-31.6, 1.4, 45.0) (outside the hut's
  west wall), `stream = arctic_screen_rattle.ogg`, `volume_db` -18, `unit_size` 2, `max_distance` 18,
  `autoplay` true. **(ears)**: it is a restless contact-mic rattle; drop it if it draws attention.

### Commons (`wings/commons.tscn`, edit directly)
- **should** `CommonsTone`: `stream` hvac → `arctic_room_quiet.ogg`, `volume_db` -20 → **-22** (eff -45).
- **must** `LaundryTone`: `volume_db` -18 → **-25** (eff -44.6).
- **should** `FridgeHum`: `volume_db` -14 → -16, `max_distance` 12 → **7**.

### Library (`places/as-library/gen_library.py`)
- **must** `Sound/RoomTone` and `Sound/WindOnGlass` (`build_wing`, l.607): replace the single 144 m
  box with two `CollisionShape3D`s per Area (several shapes act as one zone): local positions
  (-39, 0, 0) and (39, 0, 0), size **(66, 8.1, 6.8)** each, so x ±6 (the centre) is left to the centre wing.
- **should** `Sound/RoomTone`: `stream` hvac → `arctic_glass_hall.ogg`, `volume_db` -24 → **-21** (eff -44).
  `WindOnGlass` stays `arctic_wind_muffled` at -17 (eff -40).
- **must** side strips (`build_floor`, l.870–895): today one invisible `Strip{N,S}{W,E}` collider
  (footstep "tile") lies under both the timber boards and the glass panes. Build the `merged` list
  first, then replace that collider with one `StaticBody3D` per board interval (`metadata/footstep`
  **"wood"**, box (w − u, 0.2, zw) at ((u + w)/2, -0.1, sz·zc)) and one per pane gap (`"glass"`, box
  (g1 − g0, 0.2, zw) at ((g0 + g1)/2, -0.1, sz·zc)).
- **should** the 8 gallery `walkway` nodes and the 2 `steel_stairs` (timber `lib_floor` decks and
  treads): add `footstep = "wood"` (both scripts default to "metal").
- **nice** three `AudioStreamPlayer3D` under `Sound/`: `Ticks0` (-50, 6.8, 3.2) `arctic_glass_ticks.ogg`;
  `Ticks1` (14, 6.8, -3.2) `arctic_glass_ticks_b.ogg`; `Ticks2` (55, 6.8, 3.2) `arctic_glass_ticks.ogg`
  with `pitch_scale` 0.88. All `volume_db` -8, `unit_size` 3, `max_distance` 20, `autoplay` true.

### Library centre (`wings/library_centre.tscn`, hand-authored)
- **must** delete `Sound/HallTone` and `Sound/LowTone`; add `Sound/CentreTone` (`ambient_zone.gd`):
  position (0, 3.8, -1.575), one `BoxShape3D` **(12, 9, 27.45)** (pit, mezzanine and both arms, z
  -15.3 to 12.15), `stream = arctic_room_quiet.ogg`, `volume_db` **-21** (eff -44).
- **must** add `Sound/CentreWind`, same box, `stream = arctic_wind_muffled.ogg`, `volume_db` **-21**
  (eff -44; the nave is -40, so walking in reads as shelter). Requires the library change above.
- **nice** `Island/Fridge`: add `max_distance = 10.0`.

### Tower (`wings/tower.tscn`, hand-authored)
- **should** `Sound/ShaftWind`: `volume_db` -15 → **-19** (eff -42), and give it a second
  `CollisionShape3D` over the lookout at local **(0, 9.3, 0)**, box **(7, 3, 7)**, so one wind
  player covers shaft and lookout (two separate wind zones would both play on the last flight).
  `LookoutTone` unchanged (-47).
- **nice** `Lookout/Ticks` `AudioStreamPlayer3D` at (2.5, 2.6, -3.2) under `Lookout`,
  `arctic_glass_ticks_b.ogg`, `volume_db` -12, `unit_size` 2, `max_distance` 10, `autoplay` true.

### L-1 (`places/as-l1/l1_scene.py`)
- **should** `ToneSpine`: `stream` hvac → `arctic_plant_thrum.ogg`, `volume_db` -17 → **-22** (eff -45).
- **should** `ToneStair`: `stream` room_tone → `arctic_plant_thrum.ogg`, `volume_db` -20 → -23 (eff -46).
- **should** `ToneBedroom`, `ToneLounge`: `stream` → `arctic_room_quiet.ogg`, `volume_db` -24 → -22 (eff -45).
- **nice** `ToneShaft`: `volume_db` -20 → -23 (eff -42.6).
- **should** `room("Spine" …)` (l.596) and the pantry `room(…)` (l.1082, `l1_lino`): `footstep`
  "tile" → **"linoleum"**.

### Observatory (`places/as-observatory/gen/`)
- **must** `v4_tail.py` l.25–26: `TunnelTone` `stream` → `arctic_plant_thrum.ogg`, `volume_db` -18 →
  **-24** (eff -47), plus a second shape over the alcove at local **(2.3, -0.05, 0.2)**, box
  **(2.2, 2.7, 3)** (today the bed fades out in the alcove). `LobbyTone` keeps hvac, `volume_db` -16 →
  **-22** (eff -45), plus a second shape over the foot of the helix at local **(0, 2.5, 0)**, box
  **(3.4, 2, 3.4)** (wing y -3 to -1), so the helix meets the dome cylinder with no gap.
- **must** new `DomeTone` and `DomeWind` (`ambient_zone.gd`), each with one **`CylinderShape3D`,
  radius 13.0, height 13.0, at (8.6, 5.5, 6.2)** (DC x/z; y -1 to 12). This stays inside the glass at
  walking height (shell radius about 13.6 at the deck), stops short of the porch's outer face and the
  docked car (at x 0.65 it reaches only z -4.1), and starts above the lobby (no overlap; the last
  3.6 m of the helix fade into the dome). Don't copy the `DomeIndoors` boxes: the 45° ones reach
  18.6 m out along the axes, into the snow and the car. `DomeTone`: `arctic_glass_hall.ogg`,
  `volume_db` **-22** (eff -45). `DomeWind`: `arctic_wind_muffled.ogg`, `volume_db` **-18** (eff -41).
  Give both a second shape over the porch, matching `PorchIndoors`: box **(3.5, 2.6, 3.5)** at wing
  **(0.65, 2.18235, -4.2)** (z -5.95 to -2.45, just inside the dock threshold at -6), so the porch,
  where you wait for the car, is not silent.
- **must** `v4_dome.py` l.46: `DeckGlass` `metadata/footstep` "metal" → **"glass"**.
- **should** `v2_body.py` l.47: `TunnelLight5` keeps its `hum` (so the tunnel switches still silence
  it) with `hum_db = -32` once the core export exists (about -41 LUFS at 2 m). Until then, drop the
  `hum`: at -18 dB it is 19 dB over the tunnel bed.
- **nice** two `AudioStreamPlayer3D`: `DomeTicks0` at (17.6, 6, 6.2) `arctic_glass_ticks.ogg`,
  `DomeTicks1` at (2.6, 7.5, 13.2) `arctic_glass_ticks_b.ogg`; `volume_db` -10, `unit_size` 3,
  `max_distance` 20, `autoplay` true.

### Crossing (`places/as-crossing/author_crossing.py`)
- No changes. The ride sounds are scripted (`crossing_ride.gd`, `rail_car.gd`). **(ears)**: wind
  peaks at -5 dB and hail at -8 dB mid-span on top of the motor; check it is not the loudest thing
  in the station by much.

### Far room (`places/as-far-room/far_room_scene.py`)
- **should** `HailOnGlass0/1` (l.488): `volume_db` -13 → **-16**. Everything else stays: it is the
  quietest room (-49) on purpose.

### Cavern (`wings/cavern.tscn`, hand-authored)
- **must** `Ice` (the `ice_cavern.gd` node, l.2597): add `footstep = "ice"`.
- **must** `CaveReverb`: `collision_layer` 0 → **524288** (layer 20 only; layer 1 would block the
  player's interact ray). Every emitter that should reverberate needs `area_mask = 524289`.
- **must** new `FlightTone` (`ambient_zone.gd`, no position) with two shapes: (34.3, 10.4, 0) size
  (19.6, 12.4, 2.6) (the flights) and (23.4, 5.9, 0.6) size (3.0, 3.4, 3.8) (airlock 1);
  `arctic_plant_thrum.ogg`, `volume_db` **-25** (eff -48).
- **should** `HallSound`: `stream` hvac → `arctic_plant_thrum.ogg`, `volume_db` -22 (eff -45).
- **should** `CaveSound`: `volume_db` -12 → **-17** (eff -40).
- **should** four `AudioStreamPlayer3D` creaks: `Creak0` (10, 6, -12) `arctic_ice_creaks.ogg`;
  `Creak1` (-41, 2, -11) `arctic_ice_creaks_b.ogg`; `Creak2` (-101, 8, 20) `arctic_ice_creaks.ogg`,
  `pitch_scale` 0.85; `Creak3` (-85, -6, -20) `arctic_ice_creaks_b.ogg`, `pitch_scale` 1.12. All
  `volume_db` -4, `unit_size` 6, `max_distance` 70, `area_mask` 524289, `autoplay` true. Move each
  onto the nearest ice wall if these points are inside the ice (they come from the chamber centres
  and sizes, not a 3D check).
- **should** `House/HouseTone`: `stream` → `arctic_room_quiet.ogg`, `volume_db` -22 → -21 (eff -44).
- **nice** `House/HeaterFan` `AudioStreamPlayer3D` at (-135, -1.4, 6.36) (the heater),
  `pc_fan.ogg`, `volume_db` -30, `unit_size` 1, `max_distance` 6, `autoplay` true.

## 5. New shared assets

All made by `assets/shared/audio/make_arctic_sound.py` (`uv run --with numpy python …`; sources are
cached outside the repo in `~/.cache/wander-audio-src/`). 44.1 kHz Ogg Vorbis q5. Synthesised loops are
built in the frequency domain over exactly the loop length, so the end runs into the start sample
for sample; the measured step at the seam is below the 99.9th percentile of in-loop steps for every
loop.

| file | made from | licence | length | level |
|---|---|---|---:|---|
| `ambience/arctic_room_quiet.ogg` | synthesis: pink-ish noise 35 Hz–4.5 kHz, -4 dB/oct, slow ±0.8 dB drift, no hum | CC0 (own) | 60 s, stereo | -23.0 LUFS |
| `ambience/arctic_plant_thrum.ogg` | synthesis: low rumble below 260 Hz, 50/100/150 Hz family with a 20 s beat, faint air | CC0 (own) | 60 s, stereo | -23.0 LUFS |
| `ambience/arctic_glass_hall.ogg` | synthesis: building rumble with 15 s/60 s swells, mid body, four long-hall modes, wide air | CC0 (own) | 60 s, stereo | -23.0 LUFS |
| `ambience/arctic_glass_ticks.ogg`, `_b` | synthesis: sparse filtered ticks with glass-frame modes, 2.5–9 s apart | CC0 (own) | 60 s, mono | about -36 LUFS, peak -6 |
| `ambience/arctic_ice_creaks.ogg`, `_b` | Freesound [735401](https://freesound.org/people/Vrymaa/sounds/735401/) (Vrymaa), 7 creaks spaced 5–11 s | CC0 | 64 s, mono | -33 LUFS, peak about -11 |
| `ambience/arctic_screen_rattle.ogg` | Freesound [870882](https://freesound.org/people/CHallSmith/sounds/870882/) (CHallSmith), 63 s, high-passed 200 Hz, crossfaded loop | CC0 | 60 s, mono | -23.0 LUFS |
| `core/audio/footsteps/linoleum/` (10) | Freesound [170503](https://freesound.org/people/SpliceSound/sounds/170503/) (SpliceSound), sneakers on tile | CC0 | 0.16–0.32 s, stereo | see below |
| `core/audio/footsteps/ice/` (9) | Freesound [405631–405638](https://freesound.org/people/Anthousai/sounds/405632/), [539683](https://freesound.org/people/Anthousai/sounds/539683/) (Anthousai), boots on ice | CC0 | 0.17–0.28 s, stereo | see below |
| `core/audio/footsteps/glass/` (10) | synthesis on the Kenney concrete steps (CC0): high-passed heel plus four damped slab modes (about 450, 1200, 2400, 4000 Hz) | CC0 | 0.32 s, stereo | see below |

Footstep level target, matching the existing sets: RMS of the first 150 ms about -21 dB, peak
≤ -1 dBFS (existing sets: -17.8 to -22.7 dB RMS). Measured: glass -21.0 dB RMS, peak -5.2;
ice -23.1 dB, peak -1.1 (peak-limited, so 1–2 dB under the Kenney sets); linoleum -23.4 dB, peak -1.5.
The ambience imports now have `loop=true` (see §1); the footstep imports keep `loop=false`. Existing beds measured: every `arctic_*` loop
-23.0 ± 0.2 LUFS; `room_tone` -19.6, `pc_fan` -15.8, `fluoro_hum` -9.6, `clock_tick` -33.3.

Things the new assets are not: there is no CC0 recording of footsteps on a glass floor (Freesound
has only broken glass), so `glass` is synthetic **(ears)**; the `ice` steps are boots on piled ice,
crunchier than a carved floor **(ears)**; no breath loop was made: the brief mentions breath in the
cavern, but a breathing loop needs the player node (core) and is the sound most likely to annoy
someone listening to an audiobook.

## 6. Checks run

- `./wander check as-cavern` and `./wander check as-library` after the new files were added and the
  loop flags set: both import and load (as-library OK; as-cavern reports one pre-existing geometry
  warning, `Vector3 cannot be normalized`, unrelated to sound). All 74 new files were imported.
- Not run: `shots`, `walk`, `perf` (shared lanes), `play`.

## 7. What to listen for on the first play-through

1. Outside: one storm, not two. Through the boot-room door the wind should drop, but you should still hear it.
2. Walk the library end to end: the wind on the glass should be the loudest indoor sound, steady,
   with an occasional tick from the vault. Step onto a side strip: footsteps should change to glass.
   Climb to the gallery: wood, not grating.
3. Into the centre: the wind should drop by a few dB and the room should feel still, with no swell
   and no doubling as you cross from nave to pit to mezzanine.
4. Commons → laundry → L-1: no jump in level; the fridge should be gone once you are below.
5. L-1 spine: is the plant thrum a comfortable floor, or a hum you notice? (If you notice it, -3 dB.)
6. Observatory: does the dome sound open and windy after the long quiet tunnel? Glass footsteps on
   the deck: convincing, or like tapping on a tile?
7. Cavern: the bed should be bigger than anything before it but not loud; the creaks should be rare,
   far off and reverberant. Ice footsteps: right, or too crunchy?
8. Cavern room and far room: both should be the quietest places on the route.
9. Anything that loops audibly within a minute of standing still.
