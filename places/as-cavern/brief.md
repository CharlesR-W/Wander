# as-cavern: dev place for the Arctic Station cavern wing

Builds `places/arctic-station/wings/cavern.tscn` (master plan §2.10, §4.3, T10–T14) at the wing origin, with a
Weather (storm), a spawn in a concrete stand-in for L-1's S2 stair beyond T10, and a dev-only return route
(orders 1801–1803) that crosses both airlocks again the other way.

Intent: L-2 hallway (ordinary, lit) → concrete flights (gloomier) → steel landing and airlock (cold) → the
cavern as a release: vast, old, quiet, mostly dark, a few floodlights making pools on frosted ice, black
beyond → a plain, warm-enough cavern room (chair, lamp, radiator; nothing symbolic).

## Status log
- 2026-12-06: wing built (blockout with real materials, lighting, dressing, sound, zones); walk ok both ways
  through both airlocks; perf 24–39 ms median (UHD 630, medium, storm, load ~3).
- 2026-12-06: v2 rebuilt on IceCavern (vestibule, slot, pillar hall, squeeze, great hall with fissure, bridge, shelf);
  the room is an elevated workroom on the hall's west wall (CAVERN_V2.md); airlock 2 and the bay removed; walk all ok
  (in, up to the room, back out through both airlocks); perf 26–43 ms median, 54 ms looking out from the room.
- 2026-12-06 (pass 3): hall sunk into a basin (floor −20; P2 16.5 m up), north terrace + S3, deeper fissure, ice ramp and
  a switchback tower up to the room at floor −2 on an ice buttress with steel brackets; grazing light in slot and pillar
  hall; capped stub north off the terrace. Walk 41/41 ok; perf 20–47 ms median (RoomView 46.6, was 54).
- 2026-12-06 (pass 4): room interior made legible (birch sheet joints, oak skirting and mullions, limed-oak floor,
  panelled window seat, plan chest, second bookcase, shared oak furniture, workroom moved to mid-floor); P2/C4 on a
  braced frame; ramp top runs into the south wall as a ledge; pool removed; fewer floods and posts, more grazing
  uplights; bluer ice in the fissure. Walk 41/41; perf 22–50 ms median at load average 26–36.
- 2026-12-06 (sound pass): SOUND_PLAN cavern list applied (ice footsteps, reverb layer, thrum bed, flight tone,
  creaks on walls, room tone, heater fan); bulb-cord warning fixed; lamp swapped, jacket removed, ceiling ice line fixed. Walk 41/41.
- 2026-12-06 (pass 5): room on a cast concrete base with piers, deep sill/head, bronze mullions; grating landings;
  oak plant cabinet; birch battens for wall joints; unused clearcoat material removed. Walk 41/41; Intel room shots clean.
- 2026-12-06 (pass 6): room exterior rebuilt to concept r8-cavern-room-exterior-3 (cast wall under a projecting slab,
  ice over roof, end and foot, grazing foot floods, warm glow at the glass). Walk 41/41; perf 17–46 ms median.
