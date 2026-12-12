# Rail line v2: along the crevasse (plan, 2026-12-06)

> **2026-12-10:** the long line is now the only one. It is `wings/crossing.tscn` in `places/arctic-station/`; the
> short crossing, `arctic-station-v2` and `make_v2.py` were retired (git ref `refs/backup/pre-fold-2026-12-10`).

## What the user asked for (verbatim)
> oh re far room and crevasse: I actually intended that the car would have a long ride _along_ the crevasse, not over it. The observatory would be overlooking the crevasse, and the cable car would go along it - in a straight line as the crevasse splays underneath it, sometimes the car is safely to the side looking across at it, sometimes directly over it. Now that I see yours though I like it more tbh - the only thing is that I find the slowness of the car hard to justify, and I think I meant for the far room to look back and see the whole base, not just the observatory. idk open to revising here since your vision is pretty good. I just kinda dislike the crevasse feeling like part of the metaphor there when that's not really what I intended. it's more a visual flourish for the whole area and base

Asked "turn the rail line to run about 170 m along the crevasse, with the far room on open snow
looking back at the whole base?", they answered: "i think so if it can be done well".
Also standing: "I kinda imagine wanting the base to be big ... I'd like it to take a good while to get around."

## Current state (v1, built)
- Master frame: +X east, −Z north, Y = 0 snow. Observatory dome centre about (8.6, 0, −77.8), radius 14.
- Landing A / porch face at z −90.0; rail head +0.4824, car floor +0.8824. Car parks at z −91.911.
- Line runs straight north 47.2 m in 130 s (0.36 m/s) across a crevasse that runs east–west
  (rim rect x −155..155, z −182..−86). Far room is cut into the far cliff at origin (0, 0.8824, −141),
  portal on its south wall, two south windows either side of the portal.
- Generator: `places/as-crossing/author_crossing.py` (`NEAR_DOCK_FACE`, `CAR_Y`), ride scripts
  `crossing_ride.gd`, `rail_car.gd`; far room `places/as-far-room/far_room_scene.py`.

## Proposal
1. **Line.** Keep landing A, the porch, the car and the heading (straight north from x 0). Lengthen
   the travel to about 170 m, ending near z −262. Ride time stays about 130 s, so the car moves at
   about 1.3 m/s: a believable speed for a small guideway car, and the slowness no longer needs excusing.
2. **Crevasse.** Turn it to run roughly north–south, generally following the line, and make it
   wander and splay: its centreline meanders in x by ±15–25 m over the 170 m and its width varies
   (about 6 m to 30 m), with one or two side branches. The straight line therefore crosses it
   obliquely two or three times: for stretches the car is over the void on trestles/girders, for
   stretches it runs on the snow beside the rim looking across. The crevasse's south end opens
   near the dome's north-east so the observatory's glass overlooks it; it carries on north past the
   far room. It is scenery for the whole area, not a gap the journey has to conquer: no "far cliff".
3. **Far room.** Moves to open snow at the line's end, about (0, 0.88, −262), standing clear of the
   crevasse, half-buried in a drift on its north and west sides. The docking interface stays (below),
   but **the windows and furniture may change**, because moving the room alone does not give the view:
   with today's openings a solid pier at x −1.85..−0.9 blocks the ray from the chair to the dome, the
   docked car blocks straight south, and the base lies south-east (x −12..160, z −90..12). So:
   **prove the look-back first**, in a blockout that instances the real wings (or dimensionally
   faithful silhouettes of them; beacons alone only for first aiming and for beacon visibility,
   since they can't show building shapes or one building hiding another), with the car docked, from the real sitting and standing positions (table chair, bench,
   standing at each window), in clear, lull, storm and night. Then choose the openings and seating
   to suit: e.g. a wider or corner window on the south-east, the table moved to face it. What must
   be seen: dome, library vault, tower and mast as shapes in clear/lull and as outline beacons in
   storm and night. From the base the far room is one more small beaconed outline at the line's end.
4. **Depth.** The current crevasse reads flat, although `ice_crevasse.tres` already has depth
   fading and there are already ledges; and dark fog in the void was tried and removed (see
   `author_crossing.py` near l.172: it made a hard ellipse at the volumetric-fog range, a black blob
   in lulls). So do not repeat that. First find out why it reads flat (wall lighting? no contrast
   between near and far wall? nothing to give scale?), then **demonstrate a treatment on one short
   section** (about 30 m), with views from the car and from the rim, including lull views across the
   fog-range boundary, before extending it along the route. The aim: looking down from the car, the
   walls deepen and there is a bottom you can't see.
5. **Ride.** Same interlocks and call boxes. Wind, hail and motor as now. Views are composed for the
   east and west windows alternately as the crevasse swings from side to side.

## Keep v1 until v2 is better
Build v2 beside v1 (`wings/crossing_v2.tscn`, v1 untouched in `wings/_old/` or under its present
name) and compare the same kinds of shots. If v2 is not visibly better, v1 stays and only the
far-room view is revisited.

## Things that must still hold
- Guideway structure within x ±1.3 between z −90.05 and −91.6 (observatory porch collar).
- `landing_a = ../../Observatory/ObsLandingA`; observatory `CallBoxA.car = ../../Crossing/RailCar`.
- Far-room wing interface (portal 1.8 × 2.2 at x 0 on the south wall, `DockStub`, marker names,
  footprint 8.8 × 6.6 × 4.4); call box B on the free wall strip at x −1.06.
- Snowfield: a hole following the crevasse (several rects or one generous rect), flat areas at the
  rim stretches the line runs on and around the far room; snowfield extent must reach z ≈ −300.
- Frame time. The existing crevasse is already 260 m long (`author_crossing.py` l.145); what grows
  3.5× is the ride. Its walls and rims are single mesh instances (`core/kit/ice_crevasse.gd` l.229,
  l.287), so unseen sections are not culled: if the new one is longer or more detailed, it needs
  partitioning into sections (a kit change, or several crevasse nodes end to end). The snowfield is
  the larger risk: it is a square about its centre (dev place: size 220), and reaching z −300 from
  the present centre would mean size ~580, about seven times the inner grid cells. Options: move the
  centre, a second snowfield for the north field, or a rectangular extent; say which and why.
  **Measure a representative blockout of v2 (terrain + crevasse + line, undressed) on the UHD 630
  against v1's numbers before dressing the route**, and stop to report if it is over v1's budget.
- `walk` must pass both directions including the ride (known harness bug: the navmesh re-bake after
  the ride waits only 2 frames; dev workaround `nav_sync.gd`).

## Order of work
1. Look-back proof (far room position, openings) and terrain/crevasse blockout with perf: report.
2. Depth treatment on one section: report with shots.
3. Only then the full route, ride, dressing, and the far room's exterior and interior changes.

## Who does what
- Crossing builder: 1, 2, 4, 5, the snowfield numbers, and the far room's new origin.
- Far-room builder: afterwards, the exterior for open snow (cladding, drift, beacon), and re-check
  the view south from the bench and table in storm, lull and night.
- Orchestrator: assembly, harness walk fix, whole-place perf.

## Correction, 2026-12-07 00:50 (orchestrator's error)
Proposal item 3 and my checkpoint note asked for the base to be seen in clear weather and for lights
that carry. That contradicts the user's earlier words (brief.md, "far room and weather"): the view
back is "only the faint outline of it through the grey, with a few external outlining lights visible
(... perhaps not a glaring red, but certainly not warm), but no light from inside the base", and
the weather is a grey-white blizzard of varying intensity, with no clear day. So: arrive in a storm
lull, not a clear spell; outline lights and line lamps are cool, few and faint; no amber, no red.
