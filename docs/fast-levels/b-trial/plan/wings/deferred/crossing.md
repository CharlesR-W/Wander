# Wing: crossing (rail line) — reuse, not rebuilt

**Not suited to pipeline B.** The line is one long kit/generator piece (rail, ties, guideway lamps,
crevasse rift shader, car pose, ride light and sound) with no rooms to furnish. Load
`places/arctic-station/wings/crossing.tscn` (the long line, RAIL_V2, the only one since 12-10) as is.

## What it is
- Rail car `rail_car.tscn` (2.36×3.63 cabin), floor +0.88, rail head +0.48.
- Runs straight north from landing A (z −90, observatory porch) ~170 m to the far dock at
  (0, 0.88, −262), about 130 s. Crevasse meanders beside and under the line; no far cliff.
- `CarIndoors` keeps snow out of the moving cabin (hand-added; do not re-run
  `author_crossing_v2.py`, which lacks the ride-sound nodes).
- Crevasse set pieces stay removed (owner: pointless).

## Set pieces
- None. `rail_call_box` at each end (catalogue). Sound is out of scope (existing nodes may stay).

## Fixtures
- Existing guideway lamps and cabin light; cool beacons at both docks (`fr_beacon`).

## Shots
1. `CrBoard` inside the car at landing A, looking N out of the front glass.
2. `CrMid` the car's pose at the line's midpoint, looking down into the crevasse (W side).
3. `CrArrive` the car at the far dock looking N at the far room door.

## Waypoints
Landing A → (operate car; `walk` rides it) → far dock → far room door. Return the same way.

## Joins
- S: observatory landing A, floor +0.88, `airlock_door`.
- N: far room dock door 1.8×2.2 in its S wall at the origin of `far_room.tscn`.

## Check
- Delete `DockStub` from the far room (the white mass that blocked the car door on 12-08).
