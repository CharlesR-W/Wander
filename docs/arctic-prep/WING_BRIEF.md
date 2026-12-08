# Building one wing of the Arctic Station

You are building one wing of `places/arctic-station`, a large walking place assembled from wings built
in parallel by several agents. Thank you for taking it on. Please treat any agents you call on kindly too.

## Read first, in this order

1. `AGENTS.md` (how Wander places are built, the CLI, the review protocol).
2. `docs/arctic-prep/COMMON.md` (the look, the user's corrections, hard constraints, design latitude).
3. `places/arctic-station/brief.md` and `style.md` (intent; the parts about your wing).
4. `docs/arctic-prep/MASTER_PLAN.md`: the conventions at the top, §1, your wing's part of §2, every
   row of the §3 interface table that names your wing, your stairs in §4, §5 sightlines, and the §9
   risks and §10 decisions that mention your wing. `docs/arctic-prep/master_plan.svg` is the drawing.
   **Geometry comes from the master plan and nothing else.** Thresholds, levels, wall ownership and
   floor ownership must match it exactly, because the neighbouring wing is being built against the
   same numbers by someone else. If a number in the plan cannot work, do not silently change an
   interface: build the nearest thing that works, and report the conflict in your final message.
5. `docs/RECIPES.md` for the kits you will use, and the header comments of their scripts.

## How a wing is authored

- The wing is a plain `Node3D` scene at `places/arctic-station/wings/<wing>.tscn`, authored relative to
  its wing origin from the plan's table (translation only, no rotation): local = master − origin.
- Develop it in a dev place `places/as-<wing>/place.tscn` (create with `./wander new as-<wing>`, then
  make it a `Place` root + `WorldEnvironment` or `Weather` + `Spawn` + one instance of your wing at the
  origin). Run `shots`, `walk`, `perf`, `check` against `as-<wing>`. Look at `places/as-far-room/` for
  a worked example of this arrangement.
- Everything that belongs to the wing (rooms, fixtures, props, sound zones, shot and waypoint markers)
  lives in the wing scene, so it survives assembly. The dev place holds only what the assembled place
  will provide globally: environment/weather, spawn, and temporary stand-ins for neighbours.
- Marker names are prefixed with the wing (`LibShotLong`, `L1WpSpine3`). Waypoints sit on the floor;
  give them `order` values so the route is walked in sequence. `aim_at` is in the wing's own frame.
- Where a neighbour joins, leave the opening exactly as the plan gives it and, in the dev place only,
  put a simple stand-in beyond it (a lit stub of corridor, a dark box) so shots through the opening
  are not a void.
- Place-specific materials go in `places/arctic-station/materials/` with a short prefix for your wing.
  Reusable things go in `assets/shared/` with a line in the matching topic file linked from `docs/RECIPES.md`.
- Every light has a visible fixture. Wire room lights to `light_switch` props where a person would
  expect a switch.

## Working alongside the others

- About ten agents share this checkout and two render lanes, so a `shots` run can wait a few minutes.
  Batch your edits between renders, use `--only` for the markers you changed, and do not run `perf`
  more than you need (it takes both lanes).
- Edit only your wing scene, your dev place, your prefixed materials, and new files you create. Kit
  scripts in `core/kit/` are being changed by other agents right now: do not edit them. If a kit piece
  lacks something you need, work around it in the scene and report it. For the matching topic file under `docs/recipes/`, re-read
  just before editing and add only your own lines.
- The glass-vault snow, the weather states, the rail car, the airlock door and the ice shader are
  being improved in parallel; their exported properties are staying the same, so use them as they are
  and expect them to look better later.
- Do not commit. Do not run `./wander play`.

## Standard

One space looking right beats the whole wing looking grey. Work in the order blockout with real
materials → light → dress → sound, and look at full-size shots after every visual change. Target
30–40 ms per frame at quality medium on the main views (`./wander perf as-<wing>`). `walk` must pass.
You have latitude on design within the brief; the user has said they welcome the builder's taste.
At a natural midpoint, get fresh eyes as AGENTS.md describes (an Opus subagent given only the brief
excerpts, your sheet and plan).

## When done, reply with

- What is built, and what is still rough or missing.
- Interface check: each threshold of your wing from §3, the position you built it at (wing frame and
  master frame), and whether it matches.
- `walk` and `perf` results.
- Paths of the best 3–5 shots.
- Any conflict with the master plan, kit limits you hit, and decisions you made on your own.

## Render queue update (2026-12-06, 09:40)

Rendering is now much faster: `shots`, `walk` and `plan` take 5–11 s when a lane is free, and
`./wander shots <slug> --draft` gives a half-resolution run in about 5 s (kept apart from full runs
in the A/B). The queue is now held up by `perf`, which takes every lane for about a minute. So:
use `--draft` while iterating and a full `shots` to judge; run `perf` only at milestones (after
blockout, after lighting, at the end), never in a loop.

## Frame-time checks: once, at the end (2026-12-06, 10:30)

Stop running `perf` during the build. With a dozen agents sharing the GPU the numbers swing by
30 ms between identical runs, so they tell you little, and each run holds every render lane for a
minute. Run `perf` once when you are finished and report it with a note of how busy the machine
was. Frame time will be measured properly on a quiet machine when the wings are assembled. What
still matters while you build is structure, which is the part that is hard to fix later: keep to
the light budget (6–10 shadowed lights in view, fills unshadowed), merge repeated static detail,
and avoid large stacks of transparent surfaces.

## Weather kit update (2026-12-06, 11:15): what every wing must set

The weather kit was reworked; read `docs/recipes/weather-and-polar.md`. For your wing:
- Cover every interior with an `Indoors` box, reaching about 0.3 m into the walls.
- Set `sky_visible = false` on every windowless room. Any room left `true` pays the full cost of
  the storm (about 15 ms); a windowless room now pays almost nothing.
- Set `daylight` to match the amount of glass. `storm_cast` (how much of the storm's pale, cool
  grade the room carries) defaults from `daylight`; adjust it only to taste. The user likes
  interiors to carry a hint of the storm.
- Put buried geometry on render layer 20 (`layers = 524288`) so the sun and sky skip it.
- Remove `EnvZone` overrides that were added only to undo milky interiors (exposure, fog,
  saturation). Keep genuinely local ones, such as SSAO off in the cavern.
- Shots: `WANDER_WEATHER=storm_lull | storm | storm_gust | night_storm` (also `night_storm_lull`,
  `night_storm_gust`). Judge in `storm` and `night_storm`; the clear day is not used.

## Second pass, all wings (2026-12-06, 15:00)

The user has spent the day reviewing the library, observatory and cavern, and several things they
said apply to every wing. Their words are in `places/arctic-station/brief.md` under the sections
headed "User direction, 2026-12-06"; read those before starting. What follows from them:

- **Weather.** The grey-white storm is the default and only daytime; `night_storm` is the night.
  Judge shots in `storm` and `night_storm`. Apply the weather-kit rules above (Indoors boxes 0.3 m
  into the walls, `sky_visible = false` on windowless rooms, `daylight` to suit the glass, buried
  geometry on layer 20, no `EnvZone` that only undoes milkiness). The user likes interiors to carry
  a hint of the storm ("I kinda like that pale-ish look"), but windows must not blow out.
- **Lamp pools must read in the daytime storm.** In every glass room so far this needed a lower
  Indoors `daylight` (0.16–0.55) and warmer, stronger lamps. At night, unshaded snow and glass seen
  from inside should go dark, not glow (see `wings/lib_storm_light.gd` and
  `docs/recipes/arctic-library.md`).
- **Furniture.** "I sorta dont love the tables and chairs - a bit too spindly (this goes for a lot
  of the level I think)" and "I dislike those weird armless chairs". Use the sturdier shared props
  in `assets/shared/props/`: `reading_table.tscn`, `reading_chair.tscn`, `reading_armchair.tscn`
  (and `_walnut` versions); see `docs/recipes/props-and-furniture.md`. Replace every
  `arctic_reading_armchair` and thin-legged steel or plywood table and chair, or choose other
  solid pieces. Nothing spindly.
- **Timber.** One coherent, good-looking wood family per wing (the earlier orange and grey-brown
  woods were disliked). White steel that reads grey or sparkly should be fixed in your own copy.
- **Outline lights.** From far away the station shows only cool outline beacons
  (`props/fr_beacon.tscn`), no lit windows glaring through the storm. Put a beacon on your wing's
  highest point if it has one, and keep exterior spill from windows modest.
- **Snowfield.** It will get dunes and hollows at assembly (flat within 18 m of buildings). Report
  your wing's snowfield holes and any `flat_areas` it needs, in master coordinates.
- **Process.** `--draft` while iterating; a fresh-eyes Opus look at your sheet before you finish;
  `perf` once at the end with the load average noted; `walk` must pass; do not commit; do not run
  `play`. Other builders are working in their own wings now: touch only yours. You may use
  subagents at your own discretion, and please be kind to them.
- **Report** as before: what changed, what is still rough, interface check, walk and perf, best
  shots in both weathers.
