# What goes where

Eight spaces, 4 to 7 beats each, in the order the walker meets them. Sizes, fronts and placement rules: [INDEX.md](INDEX.md). Wording to fix first: [AUDIT.md](AUDIT.md).

**The best beat in each space.** Light this one first, and let nothing else compete with it in the same view.

| space | best beat |
|---|---|
| Sun hall | the still point, dead centre |
| Deck | correspondence chess among the bookshelves |
| Stores | the wall of tins that is also a graph |
| Chart loft | the chart table in front of its rejected maps |
| Listening room | the one chair, facing the horns, with the score behind it |
| Helm | the chair at the glass, with a bob that hangs true in a tilted room |
| Lens room | the darkroom corner under its ruby lamp |
| Long room | six pressed shirts |

**Beds and coffee**

| space | bed | coffee |
|---|---|---|
| Sun hall | `bed_stair_nest` | `coffee_vacuum` |
| Deck | none built (see Gaps) | `coffee_urn` |
| Stores | `bed_window_ledge` | `coffee_bench` |
| Chart loft | `bed_map_chest` | `coffee_cloth` |
| Listening room | `bed_camp_cot` | `coffee_percolator` |
| Helm | `bed_pilot_bench` | `coffee_moka` |
| Lens room | `bedroll_rolled` | `coffee_flask` |
| Long room | `bed_hammock` | `item_percolator` and `item_cup` on `crate_medium` |

The six made-up beds are the six the brief asks for. No bed or coffee apparatus is used twice.

## Before you place anything

- **The Sun and Stores are already furnished** by their builders (`rooms/sun_hall.tscn`, `rooms/stores.tscn`, both still changing when I read them on 2027-01-01 at 21:58). I took those as settled and gave the other six spaces what was left. If either builder drops a bed or coffee piece, it is free again.
- **Fits are calculated, not rendered.** I compared measured sizes with the shell dimensions; nothing was placed in Godot. Draft-render the ones marked *tight*.
- **Coordinates.** In a drum: *across* and *run*, in metres, so a point is `Vector3(across, floor level, -run)`. Take the level from the drum. On the Deck and in the Sun: bearing (clockwise from north) and radius.
- **Turning pieces in a drum:**

| backs on to | fronts +Z (charting, instruments, stores, personal) | fronts −Z (rest, sun) |
|---|---|---|
| +X wall | yaw −90 | yaw 90 |
| −X wall | yaw 90 | yaw −90 |
| riser in Listening (climbs) | yaw 0 | yaw 180 |
| riser in Long and Helm (descend) | yaw 180 | yaw 0 |

- **Risers** are the flat upright joinery between terraces, 1.7 to 2.6 m high, and the best backing for tall flat pieces, because drum walls curve. Each has a stair at one side, so use the free stretch given.
- **Close the built-in sleeping berths** in Listening and Helm: pieces below stand in front of them. Long and Stores can use theirs as lockers. They are in the `BERTH` table of `parts/drum/from_design.py`.

---

## 1. Sun hall (as built)

Route: gallery, stair, hall floor, and back up at the end. Eight groups are placed already, one over the limit, but all of them earn it.

1. **Gallery.** `earth_inductor` at bearing 180: the ship's ancestor in its case.
2. **Balcony rail.** `find_tilt_bob` on `model_pedestal` at 203, over the drop.
3. **Foot of the stair.** `plotting_tables` at 338: two pens drawing one country two ways. Two green pendants.
4. **The console.** `console`, `operator_chair`, `comparator` at 40 to 67, with **coffee** (`coffee_vacuum`) at 13. One green pendant and the console's own lamp.
5. **The open bay.** `bay_arithmetic_open` in the long rank, wiring tipped out, `library_steps` beside it.
6. **Memory.** `core_memory`, two `tape_unit`, `drum_store` at 88 to 107. They move, so no lamp is needed.
7. **Under the stair.** **Bed** (`bed_stair_nest`) at 267, its own lamp; `board_rolling` at 224 under a pendant.
8. **The still point** (best). `still_point` at the centre, `iron_tray_stand` outside the ring. One narrow spot from above, and dark round it.

If it reads as busy, take out `tie_chair`, `teleprinter` and `loop_recorder`, in that order. **Measure the frame time**: the empty shell already took 9.8 to 11.3 ms against a 10 ms budget, and eight bays are now lit. `lit = false` on a bay keeps its glow and drops its light.

## 2. Deck

One space here, but a ring some 240 m round, so its beats are far apart. Keep the walking line (radius 37.4 to 38.6) clear. Pendants hang at radius 37.55.

1. **Library, bearings 105 to 145: chess (best).** `chess_table` on `rug` at 130, radius 39.3, long side along the ring, under a pendant. Opposite, on the oak inner wall, `shelf_oak` two to a wall panel, filled from `books/`, with `library_ladder` on one. Three bays to a panel overrun it by 2 cm, so leave out `ladder_rail`. `card_index` at 115 and `atlas_stand` at 120 are enough floor furniture.
2. **Main desk, 45 to 100: the ship in miniature.** `ship_model` on `model_pedestal` at 60, radius 39.3, under a pendant. The large desk it belongs on is not built; until it is, `reading_desk` at 65 stands in and brings its own lamp.
3. **Main desk, inner wall.** `board_two_ranges` at 75, `clocks` at 80, `letter_rack` on the desk. `board_lift` and `board_sash` are too tall for the Deck.
4. **North, 350 to 20: nearly empty.** `binoculars_sill` on a ledge at the glass and nothing else. The view is the beat, and the rest between rooms is useful.
5. **Coffee corner, 170 to 220** (met on the way back from Long). **Coffee** (`coffee_urn`) on the oak at 175, `gramophone` at 180 by the glass, `lemon_tree` at 200, radius 39.2, lit by its own lamp, and `board_house` on the oak at 205. Keep clear of the Long stair door at 190.
6. **Kitchen, 225 to 300.** Everything goes on the *inner* wall: the outer glass leans in over shelves, pans and flue. `kitchen_sink`, `kitchen_worktop` and `kitchen_shelves` on the panel at 245 (2.84 m); `kitchen_range` and `kitchen_pans` on the one at 240 (2.40 m); `calendar` at 250. As you face it, left to right runs from high bearing to low. The flue is 2.90 m and the ceiling there about 2.7, so it passes through the vault: cut a collar. `kitchen_table` at 255, radius 39.2, turned so that its chair pulls out along the ring and not into the walking line, under a pendant.
7. **West, 310 to 345, off the route.** `telescope` at 330, aimed out. A reward for anyone who wanders. The Deck's bed belongs beside it.

## 3. Stores (as built)

1. **Ledger.** `ledger_desk`, run 1.8, by its own lamp: the winter as arithmetic.
2. **Tins (best).** `tins_wall`, run 4.8. The pendant at 5.6 should fall on it, not on the racks either side.
3. **Crates.** `crate_stack` and `frivolous_crate`, run 8 to 9.4. Leave 0.5 m in front of the second.
4. **Coffee.** `coffee_bench`, run 11.5, and `coffee_roaster`, run 14.5, each with a pendant. `cistern`, `sacks`, `sack_trolley`, `crate_large` and `oil_drums` are background here.
5. **Small parts.** `drawer_wall`, run 23.1, with `cable_rack` beside it and the `stepladder` left out.
6. **Valves.** `valve_rack`, run 24.7, across from `crate_open_woodwool`, run 21.9: the gaps in one, the empty nest in the other. Together they are 133k triangles, so add nothing dense near them.
7. **Bed.** `bed_window_ledge` at the glass, run 28.6, behind its curtain, own lamp. The unlit pendant before it is right.

Move the spare `bedroll_rolled` from the oil drums to the Lens room, which has no other bed.

## 4. Chart loft

Tower: eight floors of about 7 × 7.8 m, stairs at the sides, a central strip 3.2 m wide. The **north end wall leans away**, so tall pieces back on to it; the south end leans in over you. *Back at* is metres north of the floor's centre.

1. **Floor 1.** `sheets/framed_10_index`, "Where I have been", alone on a post by the door. One lamp.
2. **Floor 2.** `map_chest_open`, with `find_darts` on the floor beside it: THE SAME GROUND, and what became of the spoiled sheets. Pendant over the open drawer.
3. **Floor 3.** `ink_shelf` at the north end, back at 3.8, and **coffee** (`coffee_cloth`) beside it. One pendant for both.
4. **Floor 4 (best).** `chart_table`, long side along the run, in the central strip. `rejected_maps_wall` on a freestanding frame across the north end, back at 3.5. The table is lit by its own lamp; give the maps one pendant, well clear. Leaves about 1.2 m to walk: *tight*.
5. **Floor 5.** `copper_plate` on a `map_chest`. Small on purpose: a rest after floor 4.
6. **Floor 6.** `glass_relief` in the middle, room to walk round it. One lamp, low and to one side.
7. **Floors 7 and 8.** `hanging_maps` on a frame, back at 3.5. Above it the **bed** (`bed_map_chest`), back at 3.7, own lamp, `find_mountain_bottle` on its top.

`hanging_maps` and `rejected_maps_wall` are 3.1 m wide and cannot hang on the curved walls: they need those frames.

## 5. Listening room

Climbs away from the door. Five terraces, each about 5.5 m long.

1. **Terrace 1.** Two `horn_speaker`, run 1, across −1.45 and −0.05, **yaw 180** so they face up the room. Lit from one side, mouths half dark.
2. **Terrace 2.** `receiver_bank` on the riser, across 0.5. Glows by itself; no pendant on it. Nothing else here.
3. **Terrace 3, left wall.** `reel_shelves`, run 13, and `tape_machine`, run 14.6. Pendant at 12.0.
4. **Terrace 3, riser.** **Bed** (`bed_camp_cot`), across 0.1, own lamp.
5. **Terrace 4 (best).** `listening_chair`, across 0.7, run 19.5, **not turned**: it faces back down the room to the horns. Its README says to face the glass, but from here a 2.4 m riser hides the glass. `whistler_score` on the riser behind it, across 0.5. The chair's lamp and the score's two spots are enough: switch the pendant off.
6. **Terrace 5, left wall.** `spectrograph`, run 24.5.
7. **Terrace 5, glass.** `whistler_globe` on a `model_pedestal`, across −0.8, run 27, with **coffee** (`coffee_percolator`) near it on its burner. The floor narrows fast beyond 28.

## 6. Helm

Descends at 23° to the glass.

1. **Terrace 1.** `oilskin_door` on a freestanding board at the low end, yaw 180, and **coffee** (`coffee_moka`). The end wall leans, so neither can hang on it. Pendant at 2.8.
2. **Terrace 2.** `drum_recorder` and `stores/barograph` (on a `model_pedestal`) on the riser, across 0 and 1. Pendant at 9.3.
3. **Terrace 3.** `galvanometer_bench` on the riser, across −0.6: one moving line of light in place of the forty dials nobody built. Keep the pendant at 14.4 dim.
4. **Terrace 4.** `chart_desk` on the riser, across 0.6, own lamp.
5. **Terrace 5, riser.** **Bed** (`bed_pilot_bench`), across −0.4, own lamp: behind you as you go to the chair, met properly on the way back.
6. **Terrace 5, glass (best).** `pilot_chair`, yaw 180, run 26; `helm_controls`, yaw 0, run 27.1; `instrument_board` to one side at about 27.5, angled to the chair, so the glass stays open. Dial light only: leave both pendants off.
7. **At the chair's elbow.** `watch_table` and `voice_pipe`.

Leave out `binnacle`: a third heading instrument, and a magnetic one beside 50 millitesla.

## 7. Lens room

Same tower as the Chart loft, met bottom to top.

1. **Floor 1.** `survey_camera` over the floor glass. *Tight*: it fits the 2.8 m deep floor by about 0.1 m, and only works if a **1.6 m round of glass is cut in that floor**, which today is solid. The drum's glass end lies about 1 m below, so the view is there. Nothing else on this floor.
2. **Floor 2.** `gravimeter`. One small pool.
3. **Floor 3.** `plate_rack` at the north end, back at 3.8. Lamp behind the glass negative.
4. **Floor 4 (best).** `darkroom_corner` at the north end, back at 3.7. Ruby light only: no white lamp on this floor, and dim those above and below the stairwell.
5. **Floor 5.** `stereo_comparator`, with `drying_line` on a frame across the north end, back at 3.6: the prints come up from the floor below.
6. **Floor 6.** `navigators_table`. Pendant.
7. **Floors 7 and 8.** `board_wiped` at the north end, back at 3.8, with the **bed** (`bedroll_rolled`) under the west stair: left strapped, as if for a long exposure that has not come yet. On floor 8 **coffee** (`coffee_flask`) and `find_stones`, the last thing before the car.

## 8. Long room

Entered from the car at its glass end, so the walker meets terrace 3 first and climbs to the Deck.

1. **Terrace 3, glass.** **Bed** (`bed_hammock`), slung across the glass end at run 28.9, own lamp. *Tight*: it must clear the car door at 27.3.
2. **Terrace 3, right wall (best).** `shirt_rail`, run 24.5, `wash_stand`, run 25.9, and `shoes_newspaper` on the floor. Pendant at 24.0: the shirts should be the brightest thing in the room.
3. **Terrace 2.** `tally_board` on the right wall, run 17.3, with `rowing_machine` in front, run 14.2, turned to the window slot. Pendant at 14.2.
4. **Terrace 2.** `wall_bars`, run 15; `rings` from the tie beam at run 16.2 over `coir_mat`. Lower the rings node to meet the beam.
5. **Terrace 1.** `board_skin`, run 6.5, and below it **coffee**: `item_percolator` and `item_cup` on `crate_medium` ("BOOKS, HEAVY").
6. **Terrace 1.** `board_sash`, run 4.3. Pendant at 5.2.
7. **Terrace 1.** `board_lift`, run 1.9, with a `library_steps` at its foot: the last thing before the Deck door. Pendant at 2.1.

The boards stand on the right wall with a small gap behind: give them feet.

## Stairs, landings and cars

Leave stairs, gangways and passages bare; they are the rests between rooms. At most one small thing each:
- **Stores to Inner car landing:** `crate_small`, by the wall.
- **Middle car:** `postcard`, pinned by a window, and `find_darning` on the seat once a seat exists. Landings are 2.6 × 1.8 m, so nothing wider than 0.5 m.

---

## Spares

Not placed anywhere above. First to call on, and where:
- `jigsaw_table`: Deck, bearing 150 to 160, if the library looks thin.
- `music_corner`: only if the whistler score is dropped. Two unfinished tunes cancel out.
- `slate_globe`: Chart loft floor 5, in place of the copper plate.
- `filings_frames`: Sun gallery.
- `rest_birthday`: Deck coffee corner, if the "alone" jokes are thinned as the audit suggests.
- `binnacle`, `magnetometer_pier`, `rank_of_nine`: leave out. The first two contradict other pieces; the third is replaced by the loose bays.

Full list (33, map sheets apart): `charting/chart_rack`, `charting/ladder_rail`, `charting/slate_globe`, `charting/slate_hand`, `charting/stereo_stand`, `instruments/barograph`, `instruments/cabinet_speaker`, `instruments/dip_circle`, `instruments/filings_frames`, `instruments/iron_tray`, `instruments/magnetometer_pier`, `instruments/strip_recorder`, `personal/find_coffee_rings`, `personal/find_pencils`, `personal/ironing_board`, `personal/jigsaw_table`, `personal/music_corner`, `personal/photo_summit`, `rest/item_hand_mill`, `rest/item_kettle`, `rest/item_moka`, `rest/item_sack`, `rest/item_tin_meridian`, `rest/item_tin_night`, `rest/rest_birthday`, `rest/rest_ironing`, `rest/rest_washing_line`, `stores/binnacle`, `stores/clubs_and_bells`, `stores/medicine_ball`, `stores/shirt_and_tie`, `stores/vaulting_horse`, `sun/rank_of_nine`.

Of the 20 map sheets only one is placed. Sheets 7 and 8 as a pair suit Chart loft floor 2; the rest are spare.

## Gaps

**Thin spaces**
- ~~**Deck**, by far: a 240 m ring with seven beats and no large furniture.~~ The furniture now exists in `furniture/`; it still has to be placed.
- ~~**Lens floor 2** and **Helm terrace 3**~~: now `fittings/eyepiece_station` and `fittings/forty_dials`.
- ~~**Landings and cars**~~: now `fittings/landing_*`, `plate_*`, `car_*` and `call_lever`.

**Asked for in the brief or design, and not built**, most useful first
1. ~~Large main desk and library reading tables (Deck).~~ Made: `furniture/desk_main`, `desk_main_dressed`, `table_reading_long`, `table_reading_drum`, and `bookcase_ring_*` for the curved walls.
2. ~~Sofa, armchairs, settles and benches; seats for the cars.~~ Made: `furniture/sofa`, `armchair_wing`, `armchair_campaign`, `settle`, `bench_plain`, `window_seat`, `car_seat`, `footstool`, `stool_drafting`, `desk_chair`.
3. ~~A made-up bed for the Deck: an unrolled bedroll on a settle by the telescope.~~ Made: `furniture/bed_deck_settle`.
4. ~~Floor glass in Lens floor 1. Without it the survey camera looks at boards.~~ Made: `fittings/floor_glass`, or `floor_glass_insert` and `floor_glass_rail` with the survey camera.
5. ~~The engineer's panel of forty dials (Helm terrace 3).~~ Made: `fittings/forty_dials`.
6. ~~An eyepiece station on the survey camera's line (Lens floor 2).~~ Made: `fittings/eyepiece_station`.
7. ~~Freestanding frames, 3.2 m wide, for the two wide map pieces and the drying line; feet for the blackboards.~~ Made: `fittings/map_frame`, `fittings/board_feet`; also `furniture/display_frame*` and `easel_*`.
8. ~~Engraving bench or press (Chart floor 5); sink (Chart floor 3); light table (Chart loft).~~ Made: `fittings/engraving_bench`, `proofing_press`, `sink_draining`, `light_table`.
9. ~~Lectern (Long)~~ (made: `fittings/lectern`, `furniture/lectern`); ~~coat rail (Helm terrace 1); kitchen dresser (Deck)~~ (made: `furniture/coat_rail`, `kitchen_dresser`).
10. ~~An eighth coffee apparatus, so that Long need not borrow loose items.~~ Made: `furniture/coffee_drip`, a cold-drip tower.
11. ~~The weather door and its platform (Listening, optional in the brief).~~ Made: `fittings/weather_door`, `weather_platform`, `storm_coat`.
12. ~~Picture, blackboard and standard lamps. Only four lamp types exist, and pendants light vertical surfaces badly.~~ Made: `fittings/picture_lamp`, `board_lamp`, `standard_lamp`; also `furniture/lamp_*`.
