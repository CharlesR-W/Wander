# Drum: the shell of the six outlying rooms

A cylinder 8 m across and 30 m long whose axis leans, with level floors terraced inside, one long glazed slot and one glass
end. `drum.gd` builds the shell; `drum_link.gd` builds the glazed way from its door to a gondola landing. Bench: `places/arm-drum`.

## Placing one

Instance the scene at the position below. **Do not rotate it**: the turn is already in the scene, and the node must stay
upright (`lean` tilts the shell, never pitch or roll the node). Each scene already contains its ways to the cars
(`ToInnerCar`, `ToMiddleCar`).

| room | scene | position | lean | floors | clear floor, m² | total |
|---|---|---|---|---|---|---|
| Stores | `drum_stores.tscn` | `Vector3(9.79, 7.09, -39.18)` | 9.96° | 3 | 55.6 / 58.5 / 57.1 | **171** |
| Long room | `drum_long.tscn` | `Vector3(-9.79, -7.09, 39.18)` | -9.96° | 3 | 61.6 / 62.9 / 59.8 | **184** |
| Helm | `drum_helm.tscn` | `Vector3(105.96, -46.19, 18.13)` | -23.24° | 5 | 31.8 / 31.6 / 31.6 / 31.6 / 40.3 | **167** |
| Listening room | `drum_listen.tscn` | `Vector3(-105.96, 46.19, -18.13)` | 23.24° | 5 | 29.9 / 33.1 / 33.1 / 33.2 / 33.2 | **162** |
| Chart loft | `drum_chart.tscn` | `Vector3(27.73, 71.26, 19.83)` | 64.43° | 8 | 33.6, then 29.1 each | **237** |
| Lens room | `drum_lens.tscn` | `Vector3(-38.26, -98.33, -27.36)` | 64.43° | 8 | 17.0, then 29.1 each | **221** |

**The place's root needs `metadata/nav_cell = 0.05`.** With the default 10 cm cells `walk` can report narrow stairs as unreachable.

Gondola stations: landings use `exit = "back"` at all eight stops (the block-out leaves Stores' landing by its side; here it is by the back too), and `door_side = -1` on both loops. Doors and station
directions are read from `design.toml`:

| way | door | `station_dir` | walk to the car |
|---|---|---|---|
| Stores → Inner | floor 3, W at 27.13 | `(0.229, 0.1477, -0.9622)` | level |
| Long room → Inner | floor 3, E at 27.3 | `(-0.2317, -0.1544, 0.9605)` | level |
| Chart loft → Inner | floor 1, S at 1.65 | `(0.3845, 0.9184, 0.0932)` | 5.9 m of stairs |
| Chart loft → Middle | floor 8, E at 11.51 | `(0.3814, 0.8882, 0.2561)` | 3.9 m of stairs |
| Lens room → Inner | floor 8, E at 11.51 | `(-0.3935, -0.9184, -0.0404)` | 6.6 m of stairs |
| Lens room → Middle | floor 1, E at -0.02 | `(-0.4039, -0.8772, -0.2597)` | 2.0 m of stairs |
| Helm → Middle | floor 1, E at 3.13 | `(0.8929, -0.4259, 0.1461)` | level |
| Listening room → Middle | floor 1, W at 3.28 | `(-0.8952, 0.4204, -0.1477)` | level |

A landing's ring-side door is solid until a car is there, so a bench without a car cannot be walked through it.

## Finding your way inside

Origin = centre of the start end's disc. A place inside is `Vector3(across, level, -run)`: `run` metres from the start end,
`across` metres to the right, `level` above the origin. These are the design file's numbers (levels there are absolute).

- `at(run, across, level)`: the point itself. Floors count from 0 in the calls below.
- `half_width(floor, run)`: clear width from the centre line, for someone 1.8 m tall. About 3.0-3.5 m at mid-floor.
- `headroom(floor, run)`: 5.0-5.8 m under the vault on terraces; 2.8 m on tower floors; 9.5 m on a tower's top floor.
- `lamp_points(floor)`: where pendants hang. The drum holds no room lamps: **add your own there**.
- `area(floor)`, `door_transform(k)` and `_Attach<k>` markers (floor level, +Z into the drum).

## The ends

| end | how |
|---|---|
| clear glass | `glass_end = "start"` or `"end"` (one per drum) |
| plain doorway | `doors = [{"floor": 0, "side": "S", "at": 0}]`: S/N are the start/end sides, E/W right/left. `at` is run for E/W and across for S/N |
| landing beside the drum | a door with `"leaf": false` and an `ArmDrumLink` child with `rooms` |
| passage or covered stair round a loop | the same, with `flights` (straight) or `shafts` (square stairwell) |
| dark collar | `collar_start`, `collar_end`. Off at the glass ends of Helm and Listening room, whose collar the exterior builder makes |

## Adding partitions and furniture

- Add them as children of the drum instance, in the coordinates above. The shell curves in overhead: a wall or tall cupboard
  needs its top checked with `half_width`, or stop partitions at 2.1 m and leave the vault open.
- Keep the slot side clear of anything above 0.9 m. `slot_angle` says which side (0 = right, ±180 = left, -90 = underneath).
- Leave 0.9 m at every stair head and foot, and in front of doors.
- The joinery under each terrace edge is solid. `berths` opens a sleeping berth in it.
- Lower walls are grey-green to 0.9 m with an oak cap; most of the 1950s feel comes from what you put against them.
- Triplanar materials are the `_local` ones, so nothing swims when a drum is turned.

## If the design moves

Run `places/arm-drum/tools/regen.sh` from the repo root. It re-reads `design.toml` (floors, stairs, doors, landings), rewrites
the six scenes and the bench, and prints each passage's distance from the drum and from the loop's metal, marking any that are
`TOO CLOSE`. **It overwrites `drum_<id>.tscn`, so never furnish inside those files**; instance them. Floor finishes and berths are
tables at the top of `from_design.py`. The loops' axes and radii are constants at the top of `links.py`.

Then check that everything joins (about 20 s):
`~/.local/opt/godot/Godot_v4.7.2-stable_linux.x86_64 --headless --path . --script res://places/arm-drum/tools/navtest.gd -- stores lens`.
`tools/others.py` takes pictures of the three drums the bench does not hold.

## Known limits

- Looking straight down the axis still reads as a tunnel of ribs. Furniture, a curtain or a bookcase across the line of sight is
  the cure.
- Helm's stair sides, and the upper walls of tower floors, are large and plain.
- The Stores berth is partly behind a flight of stairs.
- Lens room's lowest floor is only 17 m² and 2.8 m deep.
- Bilge lamps (the glow under the floors by the slot) have no visible fitting, and towers have none.
- Passage lamps cast no shadows, so a faint glow falls on the drum's plating beside them.
- About 55,000-68,000 triangles per drum, before its passages. Frame time has not been measured.

## Second integration pass (2027-01-01)

**No floor levels, door positions or `lamp_points()` changed.** Regenerated with `regen.sh`.

- Rails shorter than 0.5 m are not built (`MIN_RAIL`).
- Tie beams run to the lining and end in a bolted shoe; in the glazing slot they end on a trimmer between two uprights.
- The oak picture rail is gone: on leaning walls it broke into floating pieces.
- The Deck door sleeve is oak. The Listening room's berth (edge 3) is closed in `from_design.py`.
