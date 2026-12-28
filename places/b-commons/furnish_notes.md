# b-commons: furnishing notes (shell stage)

Place coordinates (metres). **N = -Z, S = +Z, E = +X, W = -X.** Every floor is at **y = 0**; ceilings
2.5-2.7. Rectangles are the INTERIOR floor `min x,z .. max x,z` (inside the wall faces).
Values come from `place.tscn` (module transforms) and the module files, worked out by hand: check
against `furniture_plan.png` once placed. Fixtures that exist are listed so a piece can match them.
Doors are 1.0 wide; keep 0.9 m clear in front of each door centre.

| room | interior rect (x,z) | notes |
|---|---|---|
| boot | (-2.2,-1.7) .. (2.2,1.7) | module `stn_airlock` (shared, not a copy) |
| hall | (2.5,-0.4) .. (8.9,1.6) | corridor, 2.0 wide, runs W-E |
| mess | (3.4,1.9) .. (8.0,6.5) | copy in modules/mess.tscn; floor oak |
| living | (3.2,-5.7) .. (7.8,-0.7) | copy in modules/living.tscn |
| hall2 | (9.2,-0.4) .. (15.6,1.6) | corridor, runs W-E |
| radio | (10.1,1.9) .. (14.7,5.7) | copy in modules/radio.tscn |
| laundry | (12.1,-3.7) .. (15.1,-0.7) | custom Room in place.tscn (node `Laundry`) |

## Keep clear (x,z): doors, waypoints, leaves
- **boot**: outside door (1.2,1.7) (swung-open leaf hugs the W jamb, x 0.7, z 0.8..1.7); hall door (2.2,0.6);
  waypoint (0.4,0.2). Path door to door: line (1.2,1.7)->(2.2,0.6).
- **hall**: boot door W end (2.5,0.6); mess door (4.5,1.6) S side; living door (6.9,-0.4) N side;
  hall2 door E end (8.9,0.6). Waypoints (3.7,0.6), (5.7,0.6). Keep the middle strip z 0..1.2 free.
- **mess**: hall door (4.5,1.9) on the N wall; E wall closed door (8.0,3.1); waypoint (4.6,3.6).
- **living**: hall door (6.9,-0.7) on the S wall; closed doors E (7.8,-2.0) and W (3.2,-1.4); waypoint (5.9,-2.2).
- **hall2**: radio door (11.2,1.6) S side; laundry door (13.6,-0.4) N side; library door (15.6,0.6) E end
  (closed, label above it); waypoints (10.6,0.6), (14.9,0.6).
- **radio**: hall2 door (11.2,1.9) on the N wall; closed door E wall (14.7,2.8); waypoint (12.1,3.3).
- **laundry**: door (13.6,-0.7) on the S wall. The open leaf stands along x 13.1, z -1.7..-0.7: keep
  x 12.9..13.4, z -1.7..-0.7 free. Waypoint (14.3,-2.0). Walk line (13.6,-0.7)->(14.3,-2.0).

## Already in the room (module dressing; do not overlap)
- **boot**: bench with boots along the W wall (x -2.2..-1.8, z -1.2..1.2); lockers on the S wall x -1.7..-0.3;
  hatch panel on the N wall x -1.0..0.2; extinguisher (0.35,1.54); wall panel E wall z -0.85; radiator on the
  N wall x 1.15..1.95; light switch E wall (2.17,1.2,1.4); label BOOT ROOM above the hall door.
  The brief's `boot_bench_one_parka` (N wall, centred x 0) therefore sits in front of the hatch decor
  (flat on the wall); the module's own bench on the W wall remains. `gear_shelf` fits the E wall z -1.7..-0.9 or the S wall x 0.3..0.9.
- **hall**: ceiling pipes, trays, valve, extinguisher, exit sign (module); side walls free below 1.2 m except the
  extinguisher. Panel: N wall x 2.6..3.6; thermostat beside it.
- **mess**: galley run on the S wall: counter z 5.86..6.5, x 3.46..6.95 (sink x 5.9..6.95, stove ~x 5.5); fridge
  (7.5,6.1); steel rack on the E wall (7.75,4.65); crates (7.7,3.85); notice board W wall (3.4,4.7);
  heater N wall (7.2,1.9); clock N wall x 4.1 (y 2.2); window S wall x 6.4. The centre floor
  (x 4.0..7.3, z 2.6..5.5) is EMPTY: table, dresser (N wall, x ~5.1..6.3 is the only gap between the door at 4.0..5.0 and the heater), coffee station
  (next to the hall door: W wall z 2.2..3.2 is the free spot), plants. Pendant bulb (2700 K) at (5.7,1.85,4.2): centre the table under it.
  Curtains from the brief were NOT added (the galley window is 0.8 wide over the counter).
- **living**: sofa on the W wall (centre (3.67,-3.9), 2.3 long, faces E); rug centre (5.0,-3.9) 2.6x1.9; radiator and
  curtains on the N wall under the window (window x 5.55..7.05); paintings on the E wall at z -4.1 and -5.1;
  quote card E wall (7.8,1.55,-3.1). Free: armchair in front of the window (about (6.3,-4.9) facing N),
  coffee table at the rug centre, bookcase behind the sofa on the W wall, plants in the NE corner. The `lamp`
  Fixture `ArmchairLamp` is at (7.35,1.15,-5.2) (inside `living` module node: place the armchair's
  lamp shade there, or move that Fixture in modules/living.tscn).
- **hall2**: pipes, extinguisher, exit sign (module). Fire hose cabinet: N wall at x ~11.2 (opposite the radio door), clear of the laundry door x 13.1..14.1.
- **radio**: desk along the S wall (x 10.8..14.0, z 4.9..5.7) with the single chair at (11.9,4.75); racks on the E wall
  (14.7, z 3.9 and 4.5); chest on the W wall (10.4,3.9); chart on the W wall; filing cabinet N wall (13.35,2.2);
  cork board (14.15,1.55) and weather log (13.35,1.72) on the N wall; equipment shelf over the desk.
- **laundry**: empty room, one panel light at the ceiling centre (13.6,2.6,-2.2). Suggested: shelf on the N wall
  centred x 13.6 (opposite the door), the 2 washers side by side on the W wall (x 12.1..12.9, z -3.55..-2.0).

## Not built here
Set pieces (all), curtains in the mess, the library join (hall2 N door is a closed capped door).
