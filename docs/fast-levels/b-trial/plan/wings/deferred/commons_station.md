# Wing: commons (commons room, laundry)

Level 0. Domestic: off-white plaster walls, oak floor, curtains; white steel at the edges.

## Rooms
- **Commons**: Room 14×10×3.2 centred on the origin (x −7..7, z −5..5).
  Openings: S wall T2 door 1.0×2.1 at x ≈ 3.5 (boot room); E wall T4 1.8×2.4 open at z 0 (library);
  W wall T3 door 0.9×2.1 at z 2 (a) (laundry); N wall T5 door 0.9×2.1 at x 5.7 (L-1 shaft).
  S wall: three storm windows (sill 0.9, head 2.2, 1.6 wide) with snow pressed to ~0.9.
- **Laundry**: Room 4×4×2.7 at x −11.3..−7.3 (gap = thickness), skip E wall shared with T3;
  linoleum, white tile to 1.2.

## Set pieces (by relation)
- N wall kitchen run, W to E: `fridge_kitchen`, `kitchen_base_two`, `stove_kitchen` under
  `kitchen_hood`, `kitchen_base_sink` under `kitchen_upper_wide`, `kitchen_base_one`; all catalogue.
- `coffee_station_counter` at the E end of the run, near T5, so it is passed going down to L-1.
- `dining_table_one_chair` mid-room, long axis E–W, under the pendant; the single chair at the W end
  facing E toward the library opening.
- `kitchen_dresser_plates` on the W wall between T3 and the NW corner.
- `armchair_lamp_greygreen` in front of the middle S window, turned to the window (the one chair by
  the windows; spec had several).
- `plant_stand_cluster` on the SE window sill line; `bookcase_low_birch` under the SW window.
- Cards: plain cork notice board (flat card, no names) by T2; one `quote_card` beside T4;
  `wall_clock` over the dresser; `radiator_column` under each S window; `wall_thermostat` by T2.
- Laundry: `washer_front_load` ×2 side by side on the N wall (second reads as dryer) (a);
  `laundry_shelf_basket` on the W wall; `hand_note` on the shelf.

## Fixtures
- One pendant `bulb` over the table (warm 2700 K, shadowed); one `panel` over the kitchen run
  (3500 K, unshadowed); armchair lamp is part of the set piece: add a `lamp` Fixture at its shade.
- Window light: `daylight_window` / Fixture `window` outside the S windows, grey storm, weak.
- Laundry: one `panel` (4000 K).

## Shots
1. `CmEntry` from T2 looking N across the table to the kitchen run.
2. `CmLibrary` from the W end looking E through T4 down the library nave.
3. `CmWindow` from the kitchen run looking S at the armchair against the storm windows.
4. `CmLaundry` from T3 into the laundry.

## Waypoints
T2 inside → table S side → T4 → (return leg) table → T5 → laundry centre (side).

## Joins
- S: boot room T2 (floor 0). E: library W arm, T4 1.8×2.4; library vault floor at 0, its W end
  wall is the commons E wall (0.30 m reveal). N: T5 → S1 shaft top landing at floor 0, x 4.4..7.0.
- W: laundry, T3.

## Assumed
- T3 at z 2, window widths, washer-as-dryer, armchair choice. Six-seat table with one chair is the
  plain partnerless read (see QUESTIONS 7).
