# Arctic station: assembly brief (2026-12-06, evening)

> **2026-12-10:** the long line is now the only one. It is `wings/crossing.tscn` in `places/arctic-station/`; the
> short crossing, `arctic-station-v2` and `make_v2.py` were retired (git ref `refs/backup/pre-fold-2026-12-10`).

Goal: `places/arctic-station/place.tscn` instances every wing at its master origin and is walkable
end to end, with shots per wing in storm and night storm, a whole-place `walk`, and frame-time
numbers on the Intel GPU. The wings stay the source of truth: the master place only instances them,
sets the shared nodes (weather, snowfield, look), and wires cross-wing references. Wings will keep
changing after assembly (instanced scenes pick that up), so write nothing that copies wing content.

Read first: `AGENTS.md`, `docs/arctic-prep/MASTER_PLAN.md`, `docs/arctic-prep/WING_BRIEF.md`,
`docs/RECIPES.md` (links to each wing's interface notes in `docs/recipes/arctic-*.md`), the dev places
`places/as-*/place.tscn` (each shows how its wing is instanced, with which Weather/Snowfield/look
settings), and `places/arctic-station/brief.md` (the user's direction, verbatim sections).

## Frame and origins (master: +X east, −Z north, Y = 0 snow)
| wing scene | node name | origin |
|---|---|---|
| arrival.tscn | Arrival | (0, 0, 0) |
| commons.tscn | Commons | (0, 0, 0) |
| library.tscn | Library | (79.5, 0, 0) |
| library_centre.tscn | LibraryCentre | (79.5, 0, 0) |
| tower.tscn | Tower | (154.6, 0, 0) |
| l1.tscn | L1 | (0, −6, 0) |
| observatory.tscn | **Observatory** (name required) | (0, 0, −84) |
| crossing.tscn | **Crossing** (name required) | (0, 0, −116) |
| far_room.tscn | FarRoom | (0, 0.8824, −141.0) |
| cavern.tscn | Cavern | (−112, −23, −6.2) |

Verify each against the wing's dev place and recipe topic file before trusting this table; where they
disagree, the wing's own notes win, and tell me. A rail line v2 (`wings/crossing_v2.tscn`, far room
moved to about z −262) is being built separately (`docs/arctic-prep/RAIL_V2.md`); assemble with v1
and keep the crossing/far-room placement easy to swap.

## Cross-wing wiring
- Crossing: `landing_a = ../../Observatory/ObsLandingA` (hence the node names). The observatory's
  `CallBoxA` needs `car = NodePath("../../Crossing/RailCar")` set from the master place (editable
  children or an override; don't edit the wing).
- Call box B in the far room: the crossing puts it at master (−1.25, 2.03, −141.3), which lands on
  the far room's west pilaster (x −1.585..−1.165, 6 cm proud, face at z −141.36). Use the free
  strip: (−1.06, 2.03, −141.3). If the box is in the crossing wing, override its position from the
  master place and tell me so the crossing builder can fix the source.
- Place root: `nav_partition = 2` (see `docs/recipes/arctic-observatory.md` for what it does; the cavern and
  crossing builders asked for it).
- Weather: one global `Weather` in the master place with `sound_blizzard = arctic_blizzard_howl.ogg`,
  `volume_db −8`, `indoor_volume_db −12`, `indoor_cutoff_hz 600` (SOUND_PLAN §4 "Orchestrator").
  The WA weather trigger in L-1 is still a placeholder `Area3D`; `weather_trigger.gd` now has an
  `advance` mode. Wire the triggers the wings expose as the brief describes (each underground /
  airlock / rail transition advances the sky state); list any you could not wire.
- Beacons: `fr_beacon` now fades its glow inside 30 m; the tower's `tw_beacon` copy is redundant
  (leave it; just note it).

## Snowfield (one, origin (60, 0, −10) unless the dev places show otherwise)
Settings: `dunes = 0.8`, `hollows = 1.0`, `sastrugi` off, `far_relief = 8`, `relief_margin = 18`,
`wind = Vector2(12, 3.5)`. Holes and flat areas below are in **master** coordinates unless marked
local; convert to Snowfield-local (subtract the snowfield origin's x and z).

Holes:
- Library back-aisle glass strips: local `Rect2(-52.5, 6.5, 144, 1.0)` and `Rect2(-52.5, 12.5, 144, 1.0)`.
- Library centre: master x 73.3..85.7, z −15.2..12.2 (local `Rect2(13.3, -5.2, 12.4, 27.4)`).
- Observatory: master x −5.2..22.4, z −91.6..−64.0.
- Crossing: local `Rect2(-215, -172, 310, 96)`.
- Far room (v1 position): master x −4.5..4.5, z −147.7..−141.0.
- L-1 shaft: master x 4.25..7.15, z −12.85..−5.15. L-1 light well: x −6.6..−3.4, z −12.3..−9.1.

Flat areas:
- Commons: master x −11.7..7.4, z −5.4..5.4.
- Arrival: master x 3..12, z 28..38 (local `Rect2(-57, 38, 9, 10)`); hut: x −34.7..−25.3, z 40.3..49.7.
- L-1 lantern kerb: x −6.7..−3.3, z −12.4..−9.0 plus about 2 m; shaft-top enclosure: x 4.1..7.3, z −13.0..−5.0.
- Tower: master x 149..161.5, z −6..6.
- Observatory: the dev place has `Rect2(−71, −84, 36, 32)` (check which frame).
- Crossing: local `Rect2(-218, -175, 316, 102)`.
- Far room: master x −6.5..6.5, z −149.7..−139, at about y 0.85.

With dunes on, Spawn and any waypoint on open snow must be lifted to the new ground (the arrival
builder's generator reads heights from a copy of `snowfield.gd`; arrival's Spawn is at y −0.43).
A ridge can hide the boot room from spawn; arrival's flat patch handles the known one. Check the
view from Spawn.

## Known issues to handle at assembly
- **Reflection probes on Intel.** The library's Indoors reflection probes returned NaN on the Intel
  GPU (a glowing white/magenta blob, usually after a camera cut); fixed there with
  `reflections = false`. Other wings still have probe reflections on (observatory 21 bands, cavern
  5, library_centre 4, tower 2, arrival 2, crossing 1). With everything assembled there are more
  probes in view. Render every wing's shots on Intel (`WANDER_GPU=intel`), and if any blob appears,
  propose (don't apply without telling me) the smallest fix: per-wing `reflections = false`, or a
  kit default in `core/kit/indoors.gd`.
- **Harness walk after the ride.** `walk` re-bakes the navmesh after the rail ride but waits only 2
  frames; fix in `core/harness/harness.gd` `_task_walk` (disable async iterations, or wait for the
  navigation map's iteration id to change). The crossing's dev place has a workaround, `nav_sync.gd`.
  This is a harness change you may make; keep it small and describe it.
- **Old armchair.** Replace any remaining instance of `arctic_reading_armchair` in the master place
  (not in wings; list the wings that still use it) with `assets/shared/props/reading_armchair.tscn`.
- **Observatory navmesh warning** ("navmesh sync had 30 edge errors"): find out whether it matters.
- **Unknown giant white mug** behind the dome in `places/as-observatory`'s `ObsShotFromNorth`
  (`20261206-111630-shots`): if it shows up in the assembled place, find what it is.
- **Night:** the library dims its snow and glass at night (`lib_storm_light.gd`); in arrival's dev
  place the library stand-in glows. Check the real thing from the arrival's `ArrShotNear` position.
- **Lamp snow cost.** `core/look/precip.gdshader` gained a per-pixel `light()` and `weather.gd`
  gained "lamp snow" emitters in `night_storm`; the cost was never measured cleanly. Measure it
  (same view, night storm, old vs new shader via git stash of that one file or a temporary switch)
  on a quiet machine.

## Measure
- Whole-place `walk` over a route that visits every wing (compose it from the wings' waypoints in
  the brief's route order: arrival → boot room → commons → library → centre → tower and back →
  L-1 → tunnel → observatory → rail car → far room → back → L-2 → airlocks → cavern → cavern room).
- `perf` on the Intel GPU at medium, 1600×900, on a quiet machine (state the load average before
  and after), with one view per wing at least and the worst views each wing's builder reported
  (library nave, tower lookout facing west, observatory deck, cavern view out). Then `perf --sweep`
  on the two worst views. Budget 30–40 ms. Don't fix frame time in this task: report where it goes
  (draw calls, primitives, which effect) and propose the three changes that would buy the most.
  `perf` blocks every other agent's renders, and other builders are working tonight: run it few
  times, and not in a loop.

## Rules
- Don't edit wing scenes or their generators; if a wing needs a change, say exactly what and where.
  Small kit/harness changes that assembly needs are allowed; describe each.
- Don't commit. Don't run `./wander play`. Never print the contents of `.env.local`.
- Look at full-size shots, not only sheets. Use `squeeze` for noisy output.
- You may spawn your own subagents at your discretion; be kind to them and pass that on.

## Report
Lead with whether the place is walkable end to end. Then: per wing, the best storm and night shot
paths; what you wired and could not wire; every disagreement between this brief and the wings; the
walk result; the perf table with load averages; the three proposed frame-time changes; and anything
you could not verify. Plain prose, short.
