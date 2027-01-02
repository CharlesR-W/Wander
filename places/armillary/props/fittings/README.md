# Fittings: instrument stations, the weather door, landings and cars

38 scenes, bench `places/arm-props-fittings/` (judged run: `places/arm-props-fittings/_shots/20270101-222717-shots`). All are in `props/INDEX.md` too.

- **Front faces +Z.** Origin is on the floor at the footprint centre, except wall and ceiling pieces: their back is at z = 0, and the last column says where the origin sits.
- **Needs a `ReflectionProbe`** in the room (the bench has one). Without it the brass, steel and glass go flat.
- Sizes are width × depth × height in metres. Lit pieces carry their own lights.
- **Overlap:** `props/furniture/` also has a lectern and picture, blackboard and standard lamps. Choose one set for each room.

| scene | size | triangles | own lights | where it goes | what it is | what the dresser must do |
|---|---|---|---|---|---|---|
| `floor_glass` | 2.09 × 2.36 × 1.11 | 19,178 | 1 omni | Lens room, floor 1, where no camera stands; the insert goes under the camera | Floor glass, 1.6 m: a round port to look down through, with a rail, two engraved timing bars and a drift sight over the middle. | Stands on the floor; no hole needed (the depth is painted by a shader). Keep pendants from hanging straight above: they mirror in the glass. [E] |
| `floor_glass_insert` | 1.59 × 1.59 × 0.06 | 5,280 | – | Under props/instruments/survey_camera, same position | The same glass and well without curb or rail, to lie inside the survey camera's own ring. | Same position and yaw as `instruments/survey_camera`. |
| `floor_glass_rail` | 2.91 × 2.66 × 0.65 | 14,678 | – | Round props/instruments/survey_camera, same position | Low guard rail for the survey camera: open at the front for whoever is at the eyepiece, with a chain across. | Same position and yaw as `instruments/survey_camera`. |
| `eyepiece_station` | 1.00 × 1.19 × 1.48 | 25,678 | 1 omni | Lens room, floor 2, directly above the survey camera | Eyepiece station: the camera's light brought up through the floor to a seat, with focusing wheels, plate holder and a lit note desk. | Put it directly above the survey camera. Over 20k triangles. |
| `forty_dials` | 2.89 × 0.94 × 2.24 | 53,854 | 5 omni | Helm, terrace 3, against the wall or as a half-round in the middle; the seat belongs at its focus | Engineer's panel: forty working dials in five groups, one loop or one question to each facet. One dial is taped over. | **Hero, 54k triangles**: one in the ship. The chair stands at the focus of the curve, about 1.5 m out. [E] |
| `proofing_press` | 1.28 × 0.88 × 1.40 | 20,002 | – | Chart loft, floor 3, 0.7 m clear at each end of the bed | Etching press for proofs, star-wheel driven, with a copper plate coming off the rollers and its proof half lifted. | Leave 0.7 m clear at each end of the bed. |
| `engraving_bench` | 1.25 × 1.01 × 1.24 | 15,010 | 1 omni, 1 spot | Chart loft, floor 3, facing a wall or a window | Engraver's bench: copper plate on a sandbag, burins, and a globe of water that gathers the lamp into one bright spot. | Origin is the centre: 0.62 m out from the wall. |
| `sink_draining` | 1.64 × 0.55 × 1.55 | 18,994 | – | Chart loft, floor 3, against a wall (plumbing at the back) | Deep sink and draining board for plates, trays and ink, with three taps: hot, cold and rain. | Origin is the centre: put it 0.285 m out from the wall. |
| `light_table` | 1.36 × 0.95 × 0.90 | 8,328 | 1 omni | Chart loft, floor 2 or 3, clear of the brightest pendants | Light table with two sheets on register pins: the measured range and the other one, drawn over each other. | Origin is the centre: 0.55 m out. Loses its glow under a strong pendant. |
| `weather_door` | 1.24 × 0.27 × 2.28 | 13,660 | – | Listening room, outer wall; the builder cuts a 1.00 x 2.10 m hole, sill at the floor | Weather door: steel, six dogs on one handwheel, a thick port, and a sill to keep the rain out. Opens into the room. | Back on the inner wall face. Cut the wall 1.00 × 2.10, sill at the floor. Opens into the room on [E]: wheel first, then door. Leave its swing clear. |
| `weather_platform` | 1.52 × 1.43 × 2.69 | 10,888 | – | Outside the Listening room, same position and yaw as weather_door | The small platform outside the weather door: open grating, three rails, a rain gauge, a wind vane and a line to clip on to. | Same position and yaw as `weather_door`. Nearly black at night without a light outside. |
| `storm_coat` | 1.17 × 0.45 × 2.20 | 25,416 | – | Listening room, on the hinge side of the weather door | Storm oilskin, sou'wester, harness and boots on their board, with the safety line flaked down beside them. | **Wall**, origin on the floor line, hinge side of the weather door. Over 20k triangles. |
| `plate_stores` | 0.49 × 0.02 × 0.18 | 474 | – | Landing wall, centre 1.55 m up; or beside the room's own door | Destination plate: Stores. | Fixing point, 1.55 m up. |
| `plate_long_room` | 0.49 × 0.02 × 0.18 | 474 | – | Landing wall, centre 1.55 m up; or beside the room's own door | Destination plate: Long Room. | Fixing point, 1.55 m up. |
| `plate_chart_loft` | 0.49 × 0.02 × 0.18 | 474 | – | Landing wall, centre 1.55 m up; or beside the room's own door | Destination plate: Chart Loft. | Fixing point, 1.55 m up. |
| `plate_lens_room` | 0.49 × 0.02 × 0.18 | 474 | – | Landing wall, centre 1.55 m up; or beside the room's own door | Destination plate: Lens Room. | Fixing point, 1.55 m up. |
| `plate_helm` | 0.49 × 0.02 × 0.18 | 474 | – | Landing wall, centre 1.55 m up; or beside the room's own door | Destination plate: Helm. | Fixing point, 1.55 m up. |
| `plate_listening_room` | 0.49 × 0.02 × 0.18 | 474 | – | Landing wall, centre 1.55 m up; or beside the room's own door | Destination plate: Listening Room. | Fixing point, 1.55 m up. |
| `car_indicator_inner` | 0.43 × 0.04 × 0.44 | 1,498 | – | Landing wall, centre 1.5 m up; set Pointer.ring to the GondolaRing | Car indicator for the Inner loop: shows where the car is, and moves with it. | Fixing point, 1.5 m up. Set `Pointer.ring` to the inner GondolaRing, or the pointer stays parked. |
| `car_indicator_middle` | 0.43 × 0.04 × 0.44 | 1,498 | – | Landing wall, centre 1.5 m up; set Pointer.ring to the GondolaRing | Car indicator for the Middle loop: shows where the car is, and moves with it. | Fixing point, 1.5 m up. Set `Pointer.ring` to the middle GondolaRing, or the pointer stays parked. |
| `call_lever` | 0.17 × 0.11 × 0.40 | 2,946 | – | Landing wall, centre 1.2 m up, in place of the built-in call box or beside it | Call lever with its bell: pull [E] and it rings; connect Lever.pressed to the car. | Fixing point, 1.2 m up. Connect `Lever.pressed` to `car.go_to.bind(index)`; unconnected it only rings. [E] |
| `landing_timetable` | 0.46 × 0.03 × 0.62 | 442 | – | Landing wall or a stair, centre 1.55 m up | Framed timetable of a railway with one passenger. | Fixing point, 1.55 m up. |
| `landing_bench` | 1.10 × 0.36 × 0.51 | 4,592 | – | Landing back wall where there is no built-in bench | Waiting bench, 1.1 m, cushioned at one end only, with a hat box under it. | Origin on the floor line, back at z = 0. Its plate reads 77 SECONDS TO THE HELM, which is true only at the Listening room. |
| `landing_hook` | 0.90 × 0.25 × 1.07 | 15,960 | – | Landing side wall, above the wainscot line; 0.30 m deep | Hook board with a tweed coat, a long scarf and an umbrella that is labelled for indoor use. | **Wall**, origin on the floor line. |
| `landing_shelf` | 0.52 × 0.17 × 0.37 | 9,850 | – | Landing wall, fixed at 1.12 m | A shelf for a book and a cup, and the cups it has collected. | **Wall**, origin on the floor line; shelf 1.12 m up. |
| `car_handle` | 0.05 × 0.08 × 0.51 | 6,544 | – | Car, each side of the doorway, centre 1.2 m up | Grab handle, turned brass with a leather grip worn on one side. | Fixing point, 1.2 m up. |
| `car_shelf` | 0.46 × 0.25 × 0.35 | 6,682 | – | Car side wall under the sill, shelf top 0.68 m, 0.24 m deep | Folding shelf on brass stays, let down, with a flask, a sandwich tin and a cup that will not slide. | Fixing point = top of the shelf, 0.68 m up. The car already has a ledge with a flask: replace it, do not add. |
| `car_lamp` | 0.20 × 0.27 × 0.15 | 3,368 | 1 omni, 1 spot | Car wall beside the seat, 1.35 m up, or any wall by a chair | Reading lamp on a stiff neck, shade dented on the side nearest the door. | Fixing point, 1.35 m up. The car already has a lamp: replace it. |
| `car_rug` | 1.63 × 0.85 × 0.02 | 6,324 | – | Car floor, the long way; also a landing or a berth side | Flat-woven rug in the colours of the charts, trodden thin where the door is. | Floor. |
| `car_net` | 0.78 × 0.23 × 0.15 | 7,784 | – | Car, over the windows or the blind end, rail 1.95 m up; 0.24 m deep | Luggage net with a book, gloves and an apple in it. | Fixing point = the rail, 1.55 to 1.95 m up. |
| `car_strap` | 0.65 × 0.06 × 0.53 | 5,144 | – | Car ceiling, rod 0.10 m below it | Two hanging straps on a brass rod, one shortened with a knot to suit a single height. | Fixing point = the ceiling. |
| `map_frame` | 3.40 × 0.74 × 2.36 | 13,056 | – | Chart loft and Lens room; hang a wall piece with its back at z = 0.03 | Freestanding oak frame with a brass rail and sliding hooks, for the 3.2 m maps and the drying line. | Hang a `charting` wall piece at the same yaw, 0.03 m in front. Blank without one. |
| `board_feet` | 1.29 × 0.56 × 2.12 | 4,872 | – | Same position as a props/charting board; set Left.x and Right.x to 0.1 m inside the board's ends | A pair of cast feet with oak posts, to stand any wall blackboard on the floor at its own height. | Same position and yaw as a `charting` board. Set `Left.x` and `Right.x` to 0.1 m inside the board's ends. |
| `lectern` | 0.66 × 0.46 × 1.16 | 1,768 | – | Long room or Chart loft, angled to the walker | Standing lectern with the big index open on it, and a shelf of finished volumes below. | [E] |
| `picture_lamp` | 0.43 × 0.25 × 0.13 | 1,420 | 1 spot | Over a framed sheet; origin at the wall plate, trough 0.2 m out | Picture lamp: brass trough on a swan neck, 0.42 m. | Fixing point, 0.34 m above the picture's centre. |
| `board_lamp` | 1.06 × 0.41 × 0.11 | 2,272 | 2 spot | On the wall or a board's top rail, 0.35 m above the writing | Blackboard lamp: a long green trough on two arms that lights the slate and not the reader. | Fixing point, 2.22 m up over a board. |
| `standard_lamp` | 0.45 × 0.45 × 1.64 | 7,864 | 1 omni | Beside an armchair or berth; 0.5 m across | Standard lamp: turned mahogany, parchment shade, a small table ring halfway up with a cup on it. | – |
| `two_altimeters` | 0.58 × 0.04 × 0.30 | 1,986 | – | Helm, Lens room or a stair; centre 1.5 m up | Two altimeters on one board: height over the rock, and height over the other range. | Fixing point, 1.5 m up. |

## Moving parts

- `weather_door.gd`: [E] spins the handwheel, draws the six dogs, then swings the door. [E] again reverses it.
- `indicator.gd`: turns the pointer to the angle of a GondolaRing's car.
- `spring.gd` and `use.gd`: the call lever. `flutter.gd`: the wind vane.

## Weak points

- `weather_platform` has been judged only in a dark bench, not against sky and rain.
- The stain in the sink has a hard lower edge when seen from above.
- Small lettering (tap labels, dial units, the umbrella's tag) is readable at arm's length only.
- The indicator, call lever and door have not been tried in the assembled ship.

## Rebuilding

From `gen/`: `uv run -q --with numpy,pillow python <module>.py [piece …]`. Modules: `lensroom helm loft weather landings cars extras`; `mats.py` writes the materials. `python3 bench.py` writes the bench from `layout.py`. Edit these, not the meshes.
