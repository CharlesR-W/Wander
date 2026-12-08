# Events: things that happen (2026-12-07)

The world answers the player: you walk somewhere, look at something, pull a lever or ring a bell, and
stones rise out of a lake, lanterns light down a path, a door grinds open, the water drains, the sky
turns. Everything is scene data, with no per-level code. Scripts are in `core/kit/events/`, prefabs in
`assets/shared/prefabs/events/` (`./wander catalog --kind props` lists them), and the showroom is
`places/events-show`.

## The contract

Every event node has `trigger()`. Triggers call it, and a Sequence plays when it is called.

| what sets it off | node | wiring |
|---|---|---|
| walking into an area | `TriggerZone` (`ev_trigger_zone`, an Area3D) | `targets = [NodePath(...)]`, `once` (default), `exit_method` (e.g. `"reverse"`), `delay`, `size` (a box, base at the origin) |
| looking at something for a moment | `GazeTrigger` (`ev_gaze`) placed ON the thing | `targets`, `hold` (s), `radius` (m; or `min_angle_deg`), `max_distance`, optional `zone` (an Area3D the player must stand in, such as the hill's crest), `need_sight` |
| a lever, crank or button | the traversal kit's `Actuator` (`lever_post`, `crank_post`) | `target = NodePath("../Beacon")`, **`method = "trigger"`** (its default `toggle` plays a Sequence back on the second pull) |
| [E] on the thing itself | `EventBell` (`ev_bell`) | itself |
| another event finishing | any Sequence's `then = [NodePath(...)]` (+ `then_delay`) | chains: the bell's answer lights the beacon |
| a step inside a sequence | `SeqStep` kind `fire` | for timing in the middle of a sequence |

TriggerZone and GazeTrigger also emit `activated`, and a Sequence emits `started(forward)` and
`finished(forward)`, for scripts that need them.

## Sequence: timed steps as data

`Sequence` (`core/kit/events/sequence.gd`, `ev_sequence`) is a list of `SeqStep` sub_resources, each
starting `at` seconds from the start:

| kind | does | main fields |
|---|---|---|
| `tween` | a property goes from A to B with easing | `target`, `property`, `to`, `from` (null = what it was), `relative`, `duration`, `trans`, `easing` |
| `set` | a property takes a value at `at` | `property`, `to`. Use it for `visible`, particles `emitting`, a loop's `playing`, `process_mode` 4 (collision off) |
| `sound` | a one-shot 3D sound at the target | `stream`, `volume_db`, `pitch`, `unit_size` (or no stream: plays the target player) |
| `call` | a method | `method`, `args`, `reverse_method` |
| `fire` | another Sequence plays (or anything's `method`, default `trigger`) | `target` |
| `weather` | the Weather turns to another look over `duration` | `state`, `look` (added to the Weather's `looks` if missing) |

`property` uses Godot's indexed form: `"position:y"`, `"rotation_degrees:z"`, `"light_energy"`,
`"material_override:emission_energy_multiplier"`, `"instance_shader_parameters/intensity"`. Paths are
relative to the Sequence. The Sequence's own options are `one_shot` (default true), `reversible`
(`trigger()` toggles), `loop`, `speed`, `autoplay` and `start_done`. Methods: `play()`, `reverse()`,
`toggle()`, `stop()`, `jump_to_end()`, `jump_to_start()`, `seek_to(t)`.

**Why it is reliable.** The state is a pure function of the playhead. Each property's value at `t`
comes from its steps (before the first step it is the scene's own value), and each discrete step (a
sound, a call, a fire or a weather change) runs when the playhead crosses its `at`, with its undo
running when the playhead crosses back. So a sequence plays backwards correctly, jumps to its end
instantly, and gives the same picture at the same `t` however it got there. Under the harness's
fixed 30 fps it is deterministic.

A hand-written sequence, all data (an example: a monolith rises and its lamp comes on):
```
[ext_resource type="Script" path="res://core/kit/events/sequence.gd" id="seq"]
[ext_resource type="Script" path="res://core/kit/events/seq_step.gd" id="step"]
[sub_resource type="Resource" id="rise"]
script = ExtResource("step")
kind = "tween"
target = NodePath("../Monolith")
property = "position:y"
to = 4.0
relative = true
duration = 6.0
[sub_resource type="Resource" id="glow"]
script = ExtResource("step")
kind = "tween"
at = 4.0
target = NodePath("../Monolith/Lamp")
property = "light_energy"
to = 3.0
duration = 2.0
[node name="Raise" type="Node3D" parent="."]
script = ExtResource("seq")
steps = Array[ExtResource("step")]([SubResource("rise"), SubResource("glow")])
```

## Set pieces

Each set piece is a Sequence subclass that builds its own geometry and steps. You drop it in, point
a trigger at it, and optionally set `then` to whatever comes next. You can add your own `steps` too,
and they run after the generated ones. Sounds default to `assets/shared/audio/sfx/ev_*.ogg`; every
`*_sound` export overrides one.

| prefab (script) | origin and placement | what happens |
|---|---|---|
| `ev_rising_stones` (`RisingStones`) | the water surface at the near shore's waterline, on the crossing's centre line; the stones run toward −Z (`count`, `spacing`, `start`, `bend`, `jitter`) | a rumble, then each stone rises `sunk` m to `top` m above the water in turn (`stagger`, `rise_time`), with a splash and a grind. Each collider spans `spacing` (no gaps), the end stones have ramps to the shore, invisible guards run along both sides, and a `WadeGap` opens the lake's wade walls along the line once the last stone is up |
| `ev_lantern_line` (`LanternLine`) | `points` = the path (local; with `snap` the posts stand on the Terrain), `spacing`, `side` (+ right of travel), `alternate` | Lantern_01 lanterns on timber posts with iron arms light one by one every `interval` s, with a catching flutter and a halo. Only `lights` (2) real unshadowed OmniLights exist, and they follow the lit lanterns nearest the camera |
| `ev_stone_door` (`StoneDoor`) | the ground at the threshold's middle, face toward +Z | a 3 × 5.5 m slate slab in a rubble portal: a rumble, the sigil glows, the slab shudders, then grinds open over `open_time` (`opens` = `sink`, `rise`, `slide_left`, `slide_right`) with dust and a thud. The slab is solid until it opens |
| `ev_beacon` (`Beacon`) | the ground | a rubble plinth with an iron brazier: sparks, flames, glowing coals, one light swelling (`light_energy`, `light_range`, `shadows` off), a halo, a crackle loop, and `beams` beam cones sweeping round every `sweep_s` s (a looping child Sequence) |
| `ev_bell` (`EventBell`) | the ground; frame across X | [E] rings it: the bell swings and strikes twice, then each of `answers` (positions far off, relative) answers with a softer bell `answer_delay` + n × `answer_gap` s later. Rung again and again. Use `then` to make the answer do something |
| `ev_water_drain` (`WaterDrain`) | the lake's middle (the sounds come from it); `lake` = the WaterLake, or empty for the nearest | a rumble and a draining sound, and the surface sinks `drop` m over `duration` s while the shallow fade follows the new depth. Wade walls are switched off where the water is then shallower than the lake's `wade_depth`. Shape what it uncovers in the landform (a causeway ridge 1 m under the level) |
| `ev_startled_flock` (`StartledFlock`) | the ground where the birds feed (`extent`) | `count` birds pecking; on trigger a clatter of wings, they vanish from the ground and the ambient kit's flock spirals up to `height`, widening to `radius`. Put a TriggerZone round them |
| `ev_time_shift` | anywhere | pure data: a chime, then the Weather turns to `vista_golden_hour` over 30 s. Edit its weather step's `state` and `look` |

The lines a builder writes (from `places/events-show/events.tscn`):
```
[node name="Stones" parent="." instance=ExtResource("stones")]
position = Vector3(0, 10, 59.6)
count = 13
spacing = 1.45
then = [NodePath("../Lanterns")]
[node name="StonesZone" parent="." instance=ExtResource("zone")]
position = Vector3(0, 10.4, 63.5)
size = Vector3(8, 3, 4)
targets = [NodePath("../Stones")]
[node name="BeaconLever" parent="." instance=ExtResource("lever")]
position = Vector3(1.6, 39.75, -37.2)
target = NodePath("../Beacon")
method = &"trigger"
[node name="Beacon" parent="." instance=ExtResource("beacon")]
position = Vector3(4.5, 39.6, -39)
then = [NodePath("../TimeShift")]
[node name="EvStonesAfter" type="Marker3D" parent="Views"]
position = Vector3(3, 12.5, 64.02)
script = ExtResource("marker")
metadata/events = {"Stones": "done", "*": "start"}
```
`events.tscn` is a `[[prop]]` of `layout.toml` at the origin, so its positions are world positions.

## The harness (no harness changes)

- **`wander walk`.** With `walk_done` (on by default) every Sequence starts at its end and ignores
  triggers, so the stones are up, the door is open and the pool is drained when the navmesh is baked
  and the walker sets out. Add waypoints on what the event creates, such as a stone's top. Turn
  `walk_done` off for an event that closes a way rather than opening one.
- **`wander shots` and `perf`.** Each view shows the start state unless it is told otherwise. Each
  Sequence finds the marker the camera stands on and reads that marker's `metadata/events`:
  - `"done"` or `"start"` sets every sequence in that view to its end or its start.
  - A dictionary sets sequences by node name: `{"Stones": "done", "Door": 4.0, "*": "start"}`. A
    number means that many seconds into the sequence, which is how you take a mid-event frame.

  Without a marker setting, the env var `WANDER_EVENTS` applies (`done`, `start` or
  `Name=done,Door=4`), and failing that each Sequence's own `preview_done` or `preview_time`. To take
  a before/after pair from one spot, use two markers 1 cm apart; the camera matches the nearest
  marker within 5 cm. Looping sequences (the beacon's sweep) run from `preview_time` in every view,
  so a beam is caught at the same angle each run. Sequences driven by another (`then`, `fire`) follow
  their driver. The spawn view reads the Spawn marker's metadata.
- Shot markers made by the landscape scaffold can't carry metadata, so put event views in a
  sub-scene (the showroom's `events.tscn`).

## Checking without playing

`core/kit/events/probe.tscn` runs a place headless at 30 fps, with no render lane and no ears:
```
WANDER_PLACE=res://places/<slug>/place.tscn WANDER_TRIGGERS=1 \
  ~/.local/opt/godot/Godot_v4.7.2-stable_linux.x86_64 --headless --fixed-fps 30 --path . res://core/kit/events/probe.tscn
```
It lists every Sequence with its length and whether it is driven, then sets each trigger off the way
the player would: it puts the player in each TriggerZone, stands it on the near edge of each
GazeTrigger's zone with a camera on the trigger for `hold` + 0.5 s, and presses [E] on every lever,
crank or bell that drives a Sequence. It prints each start and finish and each
sequence's playhead every second. `WANDER_FIRE=Stones,Door` calls `trigger()` directly instead, and
`WANDER_SECONDS` sets how long it runs (default 30).

## Gotchas

- **The Actuator's default `method` is `toggle`.** On a Sequence that means the second pull plays it
  back. Write `method = &"trigger"` for a one-way event.
- **Moving parts use local-triplanar copies** (`materials/ev_stone_wet.tres`, `ev_slab.tres`), because
  world-triplanar textures swim on anything that moves.
- **Collision on movers** is an AnimatableBody3D with `sync_to_physics = false`, as the door kit
  does it.
- **An emissive material must be per instance.** The set pieces duplicate theirs (lantern glass, the
  door's sigil, the halos), so lighting one lantern doesn't light them all.
- **Real lights are the frame cost.** The lantern line's glow is emissive glass plus `beacon_halo`
  quads, and only two OmniLights follow the camera. The beacon has one light, unshadowed by default.
- **Water level.** The water kit has no level API yet, so `WaterDrain` moves the lake's `_Surface`
  down and gives its material a copy of `lake.gdshader` with an `event_drop` uniform taken off the
  baked depth (a text patch of `v_depth = UV2.x;`). If that line changes, it warns and only moves
  the surface. Wade walls are the lake's own `_WadeWalls` shapes, switched `disabled` (`WadeGap`
  does this inside a box). See Requests.
- **A stepping-stone line needs a shore it can reach.** The end stones' invisible ramps are fitted to
  the Terrain's *collision* (its 1 m heightmap triangles, not the smooth `height_at`) across the full
  walkable width, starting at the end stone's centre (or up to one stone back) and at most 30°. A bank
  that rises more than ~0.5 m within a metre of the end stone makes the ramp float over the stones, so
  grade the shore down to about the water level + `top` where the line lands. `wander walk` reports
  `no_nav_path` to the stones if the ramp can't connect.
- **GPUParticles one-shot bursts** are `emitting` switched on and off by `set` steps, as the ambient
  kit found: `one_shot` + `restart()` emitted nothing under the harness.

## Requests to other owners

- **Water kit** (`core/kit/water/water_lake.gd`, `lake.gdshader`): a public `set_level_offset(m)`
  that moves `_Surface`, a `level_drop` uniform the shader subtracts from `v_depth`, and
  `set_walls_disabled(aabb, on)` for the wade walls. `WaterDrain` and `WadeGap` would then stop
  reaching into the lake's private children and patching its shader text.
- **Traversal kit** (`Actuator`): optional. A `signal activated(on: bool)` would let one lever drive
  several things without a chain. Nothing is needed today: `target` + `method = "trigger"` works.

## Cost (Intel UHD 630, 1600 × 900, medium)

`wander perf events-show --only EvBeaconAfter,EvEvening` (2026-12-07), the two heaviest views with
every event at its end: the beacon lit beside a lit lantern in the evening light, 26.8 ms median
(p95 33.5), and the whole hill from the plateau with everything done, 27.2 ms median (p95 37.5).
The kit adds three real lights at most (the lantern line's two followers and the beacon's), all
unshadowed; the rest is emissive material, halos and a few small particle systems.
