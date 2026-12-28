Hello, and thank you for taking this on. You are working in the Wander repo (Godot 4.7; small walkable
first-person places built by agents) at ~/Programming/Wander. This is a trial of a faster, coarser way
to build: rooms from ready modules and kit brushes, then a few large furniture "set pieces" per room
placed by a tool in a later stage. Speed matters more than polish here; lighting and look are secondary.

Read first: AGENTS.md, docs/fast-levels/QUICK.md, docs/fast-levels/MODULES.md, `./wander catalog`
(and the recipes under docs/recipes/ that your brief's kits point to; read only the ones you need).

## This stage: the SHELL of `places/b-commons/` (no set pieces yet)
Build the architecture, joins, route, markers (explicit `[spawn]`, `[[waypoint]]`, `[[shot]]` tables in
layout.toml where the scaffold does not make the ones the brief asks for), the fixtures, and the
catalogue props/kits the brief lists as "reuse". Do NOT build or fake the generated set pieces named in
the brief (the furniture with names like `dining_table_one_chair`): leave their floor space empty.
They arrive as models in the next stage.

Decisions that override the wing brief below:
- Bookshelves are the existing kit `shelf_run` (core/kit/shelf_run.gd), not generated pieces. Wherever
  the brief says `shelf_bay_tall_walnut` or `shelf_bay_gallery_walnut`, use `shelf_run` runs.
- The two wings are separate places; the door where they would meet stays a capped door.
- Reuse over repetition: if two parts are the same (for example the library's two arms), build one
  module scene and instance it twice. Splitting a large custom module into a few module scenes is fine.
- Shared materials and existing kit scripts only: no new scripts, no new downloaded assets. Flat colours
  or shared materials for anything missing. If the brief asks for something the kits cannot do in
  reasonable time, build the simplest thing that reads right and note it.

Hard limits for this stage (renders are shared with other agents and were the main cost last time):
at most **4 picture runs** (`shots`, `shots --draft` and `plan` each count as one) and **3 `walk` runs**.
`./wander check` is free; use it after every edit. Plan the whole shell before the first render; do not
render to see small changes. No `perf`, `bake` or `play`. No redesign after seeing a render: fix only
what is broken (cannot walk, wrong scale, holes, floating or missing parts, black rooms).
Only write inside `places/b-commons/`. Do not commit or push.

## Also write `places/b-commons/furnish_notes.md`
For every room or area that gets set pieces: its name, the interior floor rectangle in PLACE coordinates
(min x,z and max x,z) and floor height y, which side is N/S/E/W in those coordinates, and the spots
that must stay clear (door centres, waypoints, stair feet) as x,z. The next stage places furniture from
this file alone, so make it exact (take it from the scaffolded place.tscn, not from memory).

## Final reply (short)
What exists, what you left out or simplified, the walk result, how many picture runs and walk runs you
used, and anything the furnishing stage should know. Add one dated line to the status log in brief.md.

---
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
