# Arctic Station build plan (orchestrator draft, 2026-12-05)

Source of truth for intent/decisions: `places/arctic-station/brief.md`, `style.md`, `layout.html`,
concepts `concept/r2-*.png` (round 2 is the look; library target sits between r1 and r2).
The user is away; open decisions (library centre A/B, library walls S1/S2, sky-change proposal,
underground room list) are theirs. We build only what stays useful under either answer.

## Structure
- ~15 spaces is 3–7x the repo's "2–5 spaces" rule, so the place is split into **wings**. Each wing is
  a plain `Node3D` scene `places/arctic-station/wings/<wing>.tscn` (hand-authored from kit nodes,
  containing its own fixtures, markers, ambient zones) and is developed and judged in its own dev
  place `places/as-<wing>/place.tscn` (Place root + WorldEnvironment + Spawn + an instance of the wing),
  so `./wander shots|walk|perf as-<wing>` work per wing and agents can build wings in parallel
  without editing the same file. `places/arctic-station/place.tscn` only instances wings at their
  master-frame positions and holds weather, global sound and cross-wing things.
- Master frame: +X east, −Z north, Y=0 = surface floor (commons, library lower floor). Commons centred
  on the origin. Each wing documents its connection doors (position, width, facing) in a header
  comment so neighbours meet exactly; interface table below is fixed before wings are built.
- Perf: wings not near the player are hidden (visibility + lights off) by a small zone-based
  switcher in the main scene, added only if `perf` on the assembled place needs it. Underground
  wings never see the sky; surface wings share the weather node.

## Phase 0: kit (running now, 7 agents, each with its own testbed)
glass vault + snow-against-glass · polar looks/snowfield/weather node · shelf runs + books ·
white steel railings/walkways/straight+curved stairs/ladder · ice materials/formations/cave shell/
crevasse/breath · light switch/slide+airlock door/rail car · CC0 textures, props, audio.
Acceptance for each: looks like its concept at full size, `walk` ok where walkable, `perf` numbers
reported at the stated stress scale, recipe appended to the matching topic file linked from `docs/RECIPES.md`.

## Phase 1: wings (parallel, one agent each, start as their kit lands)
Order chosen so that nothing waits on the user's open decisions:
1. **far-room** (kit needed: door only). Concept `r2-far-room-1`: small windowless hall, grand
   doorway panelled over, a stair that stops at a wall, one chair, lamp, rug, plant, blanket.
2. **arrival + boot room + commons** (kitchen, coffee, laundry): exterior approach in blizzard
   (`r2-arrival-1`), insulated door, boot room, commons. Needs polar kit + assets.
3. **cavern**: L-2 hallway, 3 flights down, airlock, ice cavern with catwalk and formations,
   second airlock, cavern room (the other "opening unto grandeur, stifled and made nice" room).
   Needs ice + steel + door kits.
4. **observatory + tunnel + rail crossing**: tunnel from L-1, glass sphere on pedestal with glass
   floor and reading chair, crevasse beside it, rail car to the far room. Needs glazing, ice
   (crevasse), rail car, polar kits.
5. **library trunk** (the two 70 m arms, galleries, straight stairs, reading spots, whiteboards,
   tower at the east end). Wall treatment is parametrised until S1/S2 is answered: build one 20 m
   sample of each (S2 = agent's pick) for the user to compare; do not build the full length first.
6. **library centre** (warm room, U stair, kitchenette, sleeping corner): wait for A/B; meanwhile
   render both as rough massing studies with real materials for the user to choose from.
7. **L-1 underground rooms** (bed, bath, gym, pantry, lounge under a light well): room list is
   only proposed; build the stair/corridor spine and the gym (explicitly requested), hold the rest.
Each wing agent follows AGENTS.md workflow: blockout with real materials → light → dress → sound →
`walk` ok → fresh-eyes review against the concept → `perf`.

## Phase 2: assemble
Instance wings in `place.tscn`; route from arrival through everything (`walk` over the whole place);
weather states and the "sky changes only where unseen" triggers (if the user accepts the proposal;
otherwise a slow visible cycle); global wind bed muffled per wing via AmbientZones; rail-car ride
sound; toggleable lights wired to switches per room; whole-place `perf` and wing hiding if needed.

## Phase 3: review
Fresh-eyes subagent per wing and for the walkthrough sheet (concept vs render, 3 biggest gaps);
fix; then show the user shots per wing and ask the open questions with pictures (A/B massing
studies, S1/S2 samples).

## Interface table (master frame, metres; Y is floor level)
| wing | footprint / key dims | connects at |
|---|---|---|
| commons | interior 14 x 10, h 3.2, centred (0,0,0) | E wall → library (door 1.8 w at x=+7); S wall → boot room; W wall → laundry; stair down to L-1 in NW corner |
| boot room | 4 x 4 south of commons, exterior door facing S-E approach | commons S wall |
| library | interior 9 wide (z −4.5..4.5), x = 7.2..147.2; gallery floor +3.0; crown +7.5 | commons E; centre crossing x = 71..83 (arm to north, to z = −22); tower stair at x ≈ 147 |
| tower | 5 x 5 shaft at library east end, room floor +15 | library east end |
| L-1 spine | floor −6 under commons | stair from commons; tunnel north; stair to L-2 |
| tunnel | 66 m, floor −6, from (0,−6,−8) to (0,−6,−74) | L-1; observatory stair up (to +3) |
| observatory | sphere r 4, floor +3, centre (0,+3,−80) | tunnel below; rail dock on north side |
| crevasse | z = −90..−145, long axis E–W | — |
| rail car | from (0,+3,−85) to (0,+3,−150): 65 m in 120 s | observatory dock; far-room dock |
| far room | ~9 x 8, h 4.5, floor +3, south wall at z = −150 | rail dock in south wall |
| L-2 hallway | floor −9.5, 50 m west from under commons, then 3 flights down to −18.5 | L-1 stair; cavern airlock |
| ice cavern | ~45 x 40 x 14, floor −23, catwalk −18.5, centred about (−85,−23,+25) | airlock from L-2 stair (east wall, at −18.5); cavern-room airlock (north wall) |
| instrument hut | 3 x 3 at (−30,0,+45) | guide rope from boot room (if accepted) |

## Revisions after Codex critique (2026-12-05)
1. Harness (do after the interactions agent finishes, it is editing `harness.gd`): fall limit below
   the lowest floor (place-configurable, not a fixed −8 m); arrival checks waypoint height, not only
   X/Z; `walk` uses slide doors' `open_for_walk()`; explicit route order (waypoint `order` or a route
   list on the Place) so the master walk can revisit junctions; per-view state for any wing hiding.
2. Rail car and airlocks get their own traversal test (board, ride, disembark, return; both leaves).
3. Marker convention: `aim_at` is now in the authoring scene's space (`markers.gd`); marker node names
   are prefixed with the wing (`FarShotArrive`), one Spawn (arrival) in the assembled place.
4. Before the observatory, cavern approach, tower and commons-stair wings are briefed: one
   dimensioned section each (observatory: sphere centre raised so the glass floor is a low chord
   with snow visible beneath, stair with ~14.4 m developed run for the 9 m rise, tunnel end moved to
   suit; tower: folded stair, ~24 m developed run for 15 m; cavern approach: bearings and landings
   from hall end x=−50 to cavern east face), and every shared threshold gets master XYZ, normal,
   clear size and an owning wing (owner cuts the wall/slab and places the door). Re-check with Codex.
5. Library: before repeating 140 m, one fully dressed bay repeated to full length in a dev scene,
   shot seated and axial in clear day and hail with fixtures fixed; median and p95 frame time.
6. Rail car: opaque forward bulkhead, side/down views only; check sightlines at start, middle, dock.
7. Sound: no global wind bed. Exterior wind in exterior zones; separately attenuated wind loops in
   glazed rooms; none underground.
