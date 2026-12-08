# as-observatory (dev place for the Arctic Station `observatory` wing)

Wing: `places/arctic-station/wings/observatory.tscn`, origin (0, 0, -84). Geometry: master plan §2.7, §4.2,
interface rows T7 (tunnel south end, cut by L-1), T15-T19. This dev place adds only what the assembled place
provides: Weather, Snowfield (with holes), the crevasse (§2.8), a spine stub at T7, a rail-car stand-in at
the dock and rough base stand-ins 80+ m south. Check skies with `WANDER_WEATHER=clear|blizzard|night`.

## Status log
- 2026-12-06: blockout with real materials: tunnel + alcove, lobby, helix in a concrete drum, glass sphere
  (CSG shell + white steel ribs), glass floor, dock collar + landing A, furniture.
- 2026-12-06: helix walkable end to end (own helicoid collider + keep-out, nav_partition=2); single continuous helix
  rail (no doubled posts); collar mouth frame and glass gasket; lamp shade glows; buried meshes moved to the
  sun-free layer 20 (wings/obs_underground.gd); tunnel ambient lowered for pools of light. walk: 12/12 ok, 87 s.
  perf (Intel, medium, machine busy): 42-80 ms, dominated by Weather and the crevasse (see `docs/recipes/arctic-observatory.md`).
- 2026-12-06 (later): storm is the default (dev place Weather = blizzard). Glass made lit so the sphere goes dark at
  night; three cool obstruction beacons (crown, E, W); reading lamp dimmed. Final perf (blizzard, Intel, medium,
  load avg ~5, 3 other Godot processes): 40-55 ms median.
- 2026-12-06 (v2): top rebuilt as a low geodesic glass dome (docs/arctic-prep/OBSERVATORY_V2.md; v1 saved in
  wings/_old/observatory_v1.tscn). Tunnel, lobby and helix kept (helix now 39 risers). Raised green island (+1.76)
  with a kitchenette and sitting area, low parapet; a sunken oak ring with shelves, a desk, a whiteboard and a
  chair. Rail lowered to the dome floor (+0.8824); the car docks outside a closed vestibule behind a hinged door.
  Snow apron fills the hole corners. walk: all ok. perf (storm, Intel, medium, load avg ~3.5, 5 Godot processes):
  dome 35-43 ms median, tunnel 28-36, outside 26-33.
- 2026-12-06 (v3, user's layout note): dome moved 3.5 m east (R 9.6). A raised terrace (+1.76) against the west glass
  holds the helix top, kitchenette, armchairs, nook and window seat. The lower floor has radial low shelving, a
  reading clearing, a desk, and a glass-floor strip over snow on the east. The dock door is set in the skin with a
  glazed porch outside; the car reads only faintly in storm. v2 saved in wings/_old. walk all ok (158 s).
  perf (storm, Intel, medium, load avg ~2.7, 3 Godot processes): dome 35-46 ms, tunnel 28-37, outside 25-28.
- 2026-12-06 (v4, user: "a tiny pseudo-maze lined with shelves", bigger dome, more snow): dome R 12 centred (7.6, -1.6,
  4.2), frequency 4. The terrace is raised to +2.65 (10 risers over the floor, helix 49 risers) with a glass
  balustrade, a window seat moved in to r 9.6-10.15 and a ledge behind it. The lower floor holds a 2 m-grid maze of
  oak back-to-back shelving (46 runs, 66 m), with a clearing, a desk at the glass, nooks, a lounge and green
  pendants. The glass floor is a ring (r 9.9-11.05, -145..112 deg) plus a glass clearing, over snow banks with a
  strip light. v3 saved in wings/_old. Generator in gen/. walk all ok (164 s). perf (storm, Intel, medium, load
  avg ~2.9, 1 other Godot): dome 43-53 ms, maze 42-47, tunnel 31-36, outside 28-36.
- 2026-12-06 (v5): the lower level is enclosed. The terrace became a rectangular mezzanine (x <= 3.2, z -1.8..10.2 local) with an
  overhanging oak deck, a straight glass balustrade and shelved faces. A straight 10-riser stair (1.4 m) drops into
  a maze passage. The maze grew to 51 cells and wraps the mezzanine's front and both ends; the apron and the open
  lounge are gone, and the lounge is a nook beside the south end. Under-glass snow re-tuned; there are 9 under-floor
  omnis. walk all ok (175 s). perf (storm, Intel, medium, load avg 1.6, 1 other Godot): dome 51-64 ms, maze 43-54,
  tunnel 30-36, outside 28-34. That is about 8 ms slower than v4 in the dome.
- 2026-12-06 (v6): spacious and glassy.
  - The dome is now R 14 with slim white struts (0.07 x 0.15).
  - The lower level is a glass deck on deep white beams and columns, hovering over a scoured snow bowl. The snow uses a
    height-shaded snow shader (`obs_snow_bowl.tres`).
  - The maze is half the length (41.7 m vs 90.5): 3 m grid, two wall heights, a reading room on the axis, desk bays open to
    the north glass, a work table at the south glass, and a rim bench.
  - The mezzanine is smaller (x <= 2.6, z -1.3..7.7) and furnished. Rails are dark steel with oak caps.
  - Furniture is the shared reading_* set.
  - Snowfield hole: master x -5.2..22.4, z -91.6..-64.0.
  - walk: all ok (187 s).
  - perf (storm, Intel, medium, load avg 7-10, 3 Godot processes): dome and maze 48-68 ms (median about 54), tunnel 35-41,
    outside 32-36.
  - Dome-part A/B at load 30-45 (no floor glass, no drifts, no fixture shadows, no shelves, no dome glass, or an unshaded
    floor): each changed the dome by less than about ±5 ms of noise.
- 2026-12-06: sound pass from docs/arctic-prep/SOUND_PLAN.md §4 — TunnelTone plant thrum −24 (+alcove), LobbyTone −22 (+helix foot), DomeTone glass hall −22 / DomeWind −18 (cyl r 13 y −1..12 + porch box), two glass ticks, DeckGlass footstep glass, TunnelLight5 hum_db −32. Walk ok.
- 2026-12-06: night snow fix (obs_storm_light.gd: snow ambient, under-deck fills, floor glass follow the weather); return waypoints renumbered 1302 mezzanine / 1303 lobby / 1304 tunnel; draw probe: in the assembled station 80-85% of the dome's draws are the Library/Centre/Tower seen through the glass.
- 2026-12-07: frame time: under-deck fills cut to 4 m with the rest computed in the snow shader, pendants 0+1 share one light; same-run saving 0.6–2.6 ms; profile shows the rest is my pendants/lamps (the look), the Library seen through the glass, and the glass layers.
