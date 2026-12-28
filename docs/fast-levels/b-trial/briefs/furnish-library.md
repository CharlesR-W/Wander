Hello, and thank you for taking this on. You are working in the Wander repo (Godot 4.7; small walkable
first-person places built by agents) at ~/Programming/Wander. This is a trial of a faster, coarser way to
build. Speed matters more than polish; lighting and look are secondary.

Read first: AGENTS.md (CLI table, golden rules, gotchas), the section "Placing set pieces by relation" in
docs/fast-levels/QUICK.md, then `places/b-library/furnish_notes.md` (room rectangles, keep-clear spots and
what already stands in each room; written by the agent who built the rooms) and `places/b-library/layout.toml`.

## This stage: FURNISH `places/b-library/`
The rooms exist. Your job is the furniture, placed with `tools/quick/place.py` from a
`places/b-library/placement.toml` you write: zones and clear spots from furnish_notes.md, then pieces by
relation. Look at `furniture_plan.png` after every run of the tool (it is free and instant); render only
when the plan looks right. Get `furniture.tscn` into the place once: through layout.toml and
`./wander scaffold` if the scaffold will regenerate this place without losing the hand edits already in
place.tscn (check first; the room builder added nodes by hand), otherwise as one hand-added instance at the
origin in place.tscn.

**Furniture source: the generated set-piece pack `assets/gen/arctic-b/`.** Read its CATALOG.md and LOOK
at its catalog.png (each piece beside a 1.75 m figure and a door outline). Use
`packs = ["res://assets/gen/arctic-b"]`. Names match the wing brief, with these notes:
- `boot_bench_one_parka` and `plant_stand_cluster` failed to generate. Use `spike_coat_rack` (one parka and
  boots on a hook rail) for the first, and an existing catalogue plant prop (`./wander catalog`) or nothing
  for the second.
- Other `spike_*` pieces (armchair, bookshelf, kitchenette island, radio desk, small reading table) are
  spare and may be used where they fit.
- Generated pieces are meant to face +Z, but some came out turned (likely `dining_table_one_chair`,
  `coffee_table_books_mug`, `reading_table_open_books`: long axis along Z). Check the front arrows on the
  plan against catalog.png and use `yaw_fix`.
- Sizes are only approximately what was asked. Where a piece is clearly too big or small beside the figure
  (e.g. `kitchen_island_block` is about 1.6 m high: around 0.72 is right), use `scale` / `[scales]`.
- Set pieces carry their own clutter (mugs, books, lamps). Do not add loose small objects. Catalogue props
  listed as "reuse" in the wing brief are fine. Fixtures: where a piece has a lamp, move the matching
  Fixture to its shade rather than the piece to the Fixture.

What each room should hold is in the wing brief at the end ("Set pieces per room"). Nothing may imply a
second person (one chair at each spot). Sturdy furniture. Not cluttered: more empty floor than you expect.
Where furnish_notes.md says a module already has its own version of something, do not double it.

Also fix or note, from the room builder's report (broken things, not taste):
- Stair B's lower flight: the approach to its foot is only about 0.8 m wide and the walk test avoids it.
  Widen or shift it if that is quick; otherwise note it.
- The stove cannot go on the west glass 3 m south of the bed (stair A is there); furnish_notes.md gives the
  free spot. The canopy has no posts, so the two quote cards go on the mezzanine rail or are left out.
- Floor lamps already stand where the room builder guessed furniture would go (window seats, sofa, bed).
  Where a set piece brings its own lamp, delete the standing lamp model and move its light to the piece's
  shade; otherwise keep it.
- The gallery reading tables and chairs were left out because they block the gallery route: keep them out.
- `./wander walk b-library` passes now (25 legs) and must still pass at the end. Pieces are solid (box
  colliders): keep the nave, back aisles, stairs and steps walkable, and at least 1.0 m clear past any piece.
- This is a long room with repeated bays: use `row` and place the same piece at several pauses, rather than
  designing each spot.

Hard limits (renders are shared and were the main cost of the original build): at most **4 picture runs**
(`shots`, `shots --draft`, `plan` each count) and **3 `walk` runs**. `./wander check b-library` is free. The last
picture run must be a full `./wander shots b-library` (not a draft); look at the full-size images, not only
the sheet. No `perf`, `bake`, `play`. No redesign after renders: fix only what is broken (floating or
sunk pieces, pieces facing the wall, blocked doors, wrong scale, black rooms). Only write inside
`places/b-library/`. No new scripts or downloaded assets. Do not commit or push.

## Final reply (short)
What you placed per room and from which source, what you substituted or left out and why, the walk
result, picture runs and walk runs used, how many times you ran place.py, and the two or three things
that cost you the most time. Add one dated line to the status log in brief.md.

---
# Wing brief: library (`places/b-library/`)

**Idea.** The heart of a present-day polar station where one person lives alone: a long two-storey
library half-sunk in the snow at the end of a tunnel, interrupted halfway by a warmer living room
that crosses it. White steel structure with **walnut shelves along white walls**; moss-green carpet;
the warmest place in the base, trying to be warm and not quite getting there. Snow shows only
through pauses in the shelving (packed, grey, pressed flat on the glass) and through the vault
above. Ordered, uncluttered, more empty floor than you expect, sturdy furniture, one chair at each
spot, no brass, leather or vintage. Coarse is fine.

**Levels** (place frame): vault floor y 0; snow surface outside +3.4 (galleries at snow level);
crown +8.1. Environment `blizzard`; the ground and drifts sit at +3.4.

## Modules and joins
| id | module | interior | joins |
|---|---|---|---|
| `stub` | `stn_corridor` | 2.0×6.4×2.5 | root, `at = [0, 3.4, 0]`. Its S door stays capped ("COMMONS" card: the join point to `b-commons`) |
| `stair` | `inst_stair_full` | 2.8×5.6, dog-leg | `join = "E stub.N"` (E socket at +3.4, S socket at the floor, 0) |
| `t1`…`t8` | `stn_corridor` ×8 | 2.0×6.4×2.5 each, ≈51 m | `t1: join = "N stair.S"`, then `tN: join = "N t(N-1).S"`. Utility character |
| `alcove` | custom `Room` | 2.0×1.5×2.5 | on `t4.E`. Ice window: a CSG frame on the back wall, with a milky-white ice card lit from behind (cool) |
| `b_library` | **new module** in `places/b-library/modules/` | below | `join = "W t8.S"` (a 1.0×2.1 door in the middle of the vault's W end wall) |

**`b_library`**, built from kit brushes, origin at the W end, floor 0, nave along +X:
- **West arm** x 0..66 and **east arm** x 78..144: kit `glass_vault`, 6.8 m wall to wall
  (z ±3.4), crown +8.1. Lower storey (0..3.4): white painted steel panel walls, glazed only at the
  pauses (pane 0.4..3.0 high, with a CSG snow slab flush behind it). Upper storey: vault glazing above
  the snow line, with drift against the glass to about +4.0.
- **Galleries** at +3.4 on both sides: kit `walkway` decks 1.75 deep (|z| 1.65..3.4) with a `railing`
  on the nave edge, carried visually by the inner shelf row. Cross-bridges at both outer ends.
- **Shelving** (set pieces, repeated): an inner row of `shelf_bay_tall_walnut` (3.2 h) whose fronts
  stand on |z| 1.65 under each gallery edge, so 3.3 m of nave stays clear. An outer row of
  `shelf_bay_gallery_walnut` (1.9 h) stands against the white wall, with white wall showing above it.
  Between the rows runs the **back aisle**, about 0.85 m clear and walkable end to end. On the
  galleries, `shelf_bay_gallery_walnut` runs along the glass.
- **Pauses**: 7 per side per arm, numbered 1–7 from the arm's outer end, staggered between the two
  sides. Each is a gap through both rows and the gallery shelves, 1.5 m wide, or 2.1 m where there is a
  window seat, with a snow pane behind it.
- **Gallery stairs**: kit `steel_stairs`, straight, 20 risers, 1.0 wide. West arm against the
  S case fronts at 1/3 of its length; east arm against the N case fronts at 2/3. A `ladder` leans on
  the inner row once per arm. **No low cases in the nave** (the owner found it too cramped).
- **Centre** x 66..78, crossing the nave. Kit `stairs` (4 risers, rise 0.68, run 1.8) lead down
  from each arm to a **pit** (8.4 × 6.8) at −0.68. The pit opens into a **north arm** (12 wide ×
  11.6 deep) and a **south arm** (12 × 8.4), both at −0.68. Their lower walls are glass with packed
  snow behind, which is the dark snow around the bed. A **mezzanine** at +3.4 covers the whole T
  (CSG oak deck, `railing` on every edge). The galleries land on it level, on both sides of both arms.
  **Two plain straight stairs** (`steel_stairs` with oak treads, 1.4 wide, 12 + 12 risers of 0.17
  with a 1.4 m half landing): A along the W glass of the north arm rising N, B along the E glass of
  the south arm rising S. A suspended CSG timber canopy hangs 2.4 m over the mezzanine's middle.
  Darker timber and brown madder carpet below, oak deck above. Glass vault roof over the arms.
- **East end**: a glazed end wall with snow behind it; a capped door at floor level (the future
  tower stair; leave it plain).

## Route (waypoints in order)
Spawn in `stub` facing the stair → stair landing → stair foot → t2 → alcove → t6 → W door → west
arm x 10 → window seat (pause 2) → back aisle at x 30 → gallery stair → gallery x 45 → down →
x 60 → pit → north arm (bed) → stair A → mezzanine → E gallery onto east arm → down the E
gallery stair → x 110 → x 140 (E end) → back to the pit via stair B.

## Set pieces per room (see `setpieces.json`)
- **Arms** (per arm): window seats in 3–4 pauses. Each seat is `armchair_lamp_greygreen` or
  `armchair_footstool_ochre`, facing the snow pane, with a `coffee_table_books_mug` on the nave
  side. There are 2× `reading_table_open_books` in the nave against the case fronts, at 1/3 and 2/3
  of the arm, on alternating sides, and 1–2× `book_trolley_wood` at case ends. On each gallery at
  mid-arm stand a `reading_table_walnut` and one `reading_chair_walnut` (reuse). West arm: a
  `card_catalogue_cabinet` right of the tunnel door, facing down the nave.
- **Pit**: `living_pit_sofa_set` (centre, back to the south arm, facing N);
  `record_cabinet_turntable` (against the side of stair A's lower flight, facing the sofa).
- **North arm**: `makeshift_bed_pillows` (in corner NE against the end glass, foot to the SW) with a
  CSG timber screen on its open side; `wood_stove_logs` (W glass, 3 m S of the bed, facing E) with
  `reading_armchair_walnut` facing it; 2× `shelf_bay_tall_walnut` along the E side; `radiator_column`.
- **South arm**: `dining_table_one_chair` (centre, chair at the N end facing the pit);
  `kitchen_island_block` (between the table and the S end); along the S glass are the reused
  `kitchen_base_one`, `kitchen_base_sink` and `kitchen_base_two`, plus `coffee_station_counter`.
- **Mezzanine**: `writing_desk_lamp_chair` (W rail, on the nave axis, facing W down the west arm);
  `armchair_footstool_ochre` with `coffee_table_books_mug` (E rail, facing E); 2× `quote_card` on
  the canopy posts.
- **Tunnel**: `fire_hose_cabinet` (t2, t7), `electrical_panel_conduit` (t4), `station_label` cards
  "LIBRARY → 50 m / 25 m"; `timber_viewing_bench` in the alcove under the ice window; a
  `quote_card` beside it.
- Cards elsewhere: maths whiteboards on 3 inner-row end panels per arm; Latin/Greek `quote_card`s
  at 4 pauses per arm. No other loose small objects.

## Fixtures (target ≤ 8 lights in any view, ≤ 2 shadowed)
- Arms: a warm (2700 K) unshadowed light under each gallery edge every ~11 m, with long ranges
  rather than many lights; a `lamp` Fixture at each window-seat shade; one shadowed warm pendant
  over each reading table. Storm light from above: a weak grey `DirectionalLight3D`. Snow panes
  are dim.
- Centre: 4 warm pendants (`bulb`, 2400 K) on the canopy, one of them shadowed; a sofa-end lamp;
  a dim lamp by the bed; a small orange unshadowed omni for the stove glow.
- Tunnel: the modules' own lights. Turn off one in three if the tunnel reads too bright or costs too
  much.
- `b_library` breaks the 3-lights-per-module rule. Accept modlint's warning (assumed), or split it
  into `arm_w`, `centre` and `arm_e`.

## Shots (keep 6–8)
1. The tunnel from t1, looking along it to the far door.
2. The west arm from the W door, looking E down the nave.
3. A window seat in the west arm (pause 2), looking across at the snow pane.
4. The back aisle at x 30, looking along it.
5. The west gallery at x 55, looking E to the mezzanine.
6. The pit from the W step head, looking E under the mezzanine to the north arm and bed.
7. The mezzanine at the W rail, looking W down the whole arm.
8. The bed in the north arm, against the dark snow.

## Extras (add individual items here later)
(none yet)
