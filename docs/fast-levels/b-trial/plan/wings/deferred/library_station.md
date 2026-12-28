# Wing: library (west and east arms)

Level 0 floor, +3.4 galleries, crown +8.1. Warmest part of the station: walnut/oak cases, moss-green
carpet, warm off-white steel, grey snow pressed against the glass to ~+3.0. **Architecture is kit**
(this wing is shelving, not set pieces); set pieces only furnish the nave and pauses.

## Rooms
- **West arm** x 7.5..73.5, **east arm** x 85.5..151.5. Kit `glass_vault` each, nave 6.8 m glass to
  glass (z ±3.4). Per LIBRARY_V4 v5:
  - galleries 1.75 deep (|z| 1.65..3.4) at +3.4 carried on full-height double walnut cases to +3.2
    (`shelf_run`); 3.34 m clear between case fronts;
  - back aisle |z| 2.17..3.08 behind the cases, walkable, shelves both sides;
  - pauses 1.5 m mid-bay on odd bays, 7 per side per arm; 2.1 m where a window seat stands;
  - glass-over-snow floor strip along each side; gallery wall shelves 1.9 high;
  - **dropped (too cramped):** the low oak cases in even bays.
- Stairs to the gallery: kit `steel_stairs`, straight, 20 risers (a): west arm south side
  x 25.9–31.5, east arm north side x 127.5–133.1, at |z| 1.05. Two `ladder`s per arm on the cases.
- Cross-bridges (`walkway`) at both outer ends of each gallery pair.

## Set pieces (by relation, per arm)
- Window seats: 4 per arm in 2.1 m pauses, alternating sides, each the armchair facing the glass:
  `armchair_footstool_ochre` (2) and `armchair_lamp_greygreen` (2), each with a
  `coffee_table_books_mug` beside it on the nave side, clear of the back aisle.
- `reading_table_open_books` ×2 in the west arm, ×2 in the east (a), long axis along the nave,
  pushed against the case fronts so ≥1.9 m stays clear.
- `book_trolley_wood`: 2 in the west arm, 1 in the east, parked at case ends.
- `card_catalogue_cabinet` at the east arm's W end, facing the centre.
- Galleries: `reading_table_walnut` + one `reading_chair_walnut` at each arm's middle pause
  (catalogue, 2 total).
- Cards: maths whiteboards on 3 case end panels per arm; `quote_card`s (Latin/Greek) at 4 pauses
  per arm; `fire_hose_cabinet` on the E arm's end wall by T22.

## Fixtures
- Use the v7 light budget: few long-range warm lamps (2700 K); one shadowed fixture per ~10 m of
  nave at most; window-seat lamps unshadowed; `lib_no_shadows.gd` style on fills.
- Storm light through the glass: `lib_storm_light.gd` (existing), dim grey.
- Cool `beacon_halo` row on the ridge (station outline seen from outside).

## Shots
1. `LibWEntry` at x 9 looking E down the west nave.
2. `LibWSeat` at a window seat looking across at the opposite pause and snow.
3. `LibWGallery` on the west gallery at +3.4 looking E toward the centre mezzanine.
4. `LibEEnd` at x 145 looking E at the glazed tower shaft and its stair.
5. `LibEBack` in the east back aisle looking along the cases.

## Waypoints
West: x 10, 25, 40, 55, 70 on the centreline; stair foot; gallery x 31.
East: x 88, 100, 115, 130 (gallery stair foot), 148, T22.

## Joins
- W end: commons T4 (1.8×2.4, floor 0). Centre: at x 73.5 and 85.5 the floor stops at the head of the
  pit steps (4×0.17 down); galleries continue level onto the centre mezzanine at +3.4.
- E end: T22 (floor 0, 1.0×2.1) and T23 (gallery +3.4) into the tower shaft, whose W face is glazed
  so the stair shows from the nave.

## Assumed
- 20-riser straight gallery stairs; table/trolley counts; even-bay low cases removed.
