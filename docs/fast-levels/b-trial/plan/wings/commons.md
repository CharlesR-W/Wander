# Wing brief: commons (`places/b-commons/`)

**Idea.** The ground-level living rooms of a present-day polar research station where one person
lives alone. Outside: a grey-white blizzard. Inside: well kept and domestic, warm-ish, ordered and
not cluttered. White steel structure shows at the edges, broken by real materials: oak, linoleum,
painted plaster in a real colour, wool, birch ply. No brass, no leather, no CRT, no vintage. Nothing
may imply a second person: one coat, one chair at each spot, one mug. Furniture is sturdy, never
spindly. Coarse is fine.

**Environment** `blizzard` (look `polar_blizzard`), ground snow. One `[[facade]]` over the cluster.

## Modules and joins (layout tree; module ids in brackets)
| id | module | interior | joins |
|---|---|---|---|
| `boot` | `stn_airlock` | 4.4×3.4×2.6 | root at the origin. Its S socket is the outside door, its E socket leads to the hall |
| `hall` | `stn_corridor` | 2.0×6.4×2.5 | `join = "S boot.E"` |
| `mess` | copy of `stn_mess` → `modules/` | 4.6×4.6×2.6 | `join = "S hall.E"` |
| `living` | copy of `home_living` → `modules/` | 4.6×5×2.6 | `join = "S hall.W"` |
| `hall2` | `stn_corridor` | 2.0×6.4×2.5 | `join = "S hall.N"` |
| `radio` | copy of `stn_radioroom` → `modules/` | 4.6×3.8×2.7 | `join = "S hall2.E"` |
| `laundry` | custom `Room` (thickness 0.15) | 3.0×3.0×2.6 | on `hall2.W`: a 1.0×2.1 opening, `frame: false`, `Cap` leaf `none`, `door_slab` hinged |

hall2's N socket stays capped with a door: it is **the library join point** (a closed door with a
`station_label` card "LIBRARY ↓"). Joining the library place there later is optional.

**Module edits** (in the copies): `mess` gets an oak floor and warm off-white plaster walls; keep its
galley run and remove any extra chairs. `living`: remove the CRT TV (`tv_stand_crt`) and any second
chair; keep the sofa. `radio`: keep the long desk, but leave only one chair at it. Each module keeps
≤3 lights.

## Route (waypoints in order)
Spawn (8 m S of `boot`'s outside door, facing it, a line of 4 flagged `marker_pole`s leading in) →
`boot` → `hall` → `mess` → `hall` → `living` → `hall2` → `radio` → `laundry` → hall2's N door.

## Set pieces per room (see `setpieces.json`; placement by relation)
- **boot**: `boot_bench_one_parka` (against the wall facing the outside door, centred);
  `gear_shelf_gloves_goggles` (the opposite wall, beside the door to the hall). Reuse:
  `radiator_column`, `light_switch`, `station_label` "BOOT ROOM". Outside: `snow_bank` either side of
  the door.
- **hall**: `electrical_panel_conduit` (side wall, left of the boot-room door); `wall_thermostat`.
- **mess**: `dining_table_one_chair` (centre of the free floor, parallel to the galley, the chair at
  the end facing the door); `coffee_station_counter` (beside the door from the hall);
  `kitchen_dresser_plates` (opposite the galley, centred); `plant_stand_cluster` (beside the
  dresser, window side). Reuse: `wall_clock` over the dresser, `curtains_home_living`,
  `radiator_column`.
- **living**: `armchair_lamp_greygreen` (in front of the window, facing it); `coffee_table_books_mug`
  (in front of the sofa); `bookcase_low_birch` (behind the sofa, against the wall);
  `plant_stand_cluster` (the corner beside the window). Cards: one `quote_card` (a Latin line).
- **hall2**: `fire_hose_cabinet` (the side wall opposite the radio-room door).
- **radio**: module dressing plus `filing_cabinet` beside the desk and a `hand_note` card (the
  weather log in one hand). A plain cork notice board card with no names on it.
- **laundry**: `laundry_shelf_basket` (opposite the door); 2× `washer_front_load` side by side
  (the second stands in for the dryer).

## Fixtures
Keep the modules' own lights. Add: a warm (2700 K) pendant `bulb` over the mess table, a `lamp`
Fixture at the armchair's shade in `living`, and one `panel` in `laundry`. Storm light: the
modules' `Daylight<Wall>` windows, kept weak and grey. Interior light should be warmer than the
outside.

## Shots (keep 6–8)
1. Spawn view: the boot-room door and its window lamp through the storm.
2. `boot` from the outside door: the parka bench.
3. `mess` from the hall door: the table, galley and dresser.
4. `living` from its door: the armchair at the window.
5. `hall2` looking N to the library door.
6. `radio` from its door.
7. Look-back from `living` through the hall to the boot room.

## Extras (add individual items here later)
(none yet)
