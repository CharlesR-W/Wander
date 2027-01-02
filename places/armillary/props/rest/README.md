# Rest, coffee and the kitchen

Six bedrolls, six coffee setups, a kitchen and a few extras. Judged on `places/arm-props-rest/_shots/20270101-214122-shots/sheet.png` (kept; one wide and one close shot per ensemble). Bench: `places/arm-props-rest`.

**Placing them.** Origin is on the floor. **Front is −Z**, back against the wall: yaw 180 against a north wall, 0 against a south wall. Sizes are width × depth × height in metres, with blankets, cords and a pulled-out chair included. Collision boxes cover the solid furniture only. Each bed brings its own reading light (one shadowed spot, or a `desk_brass` lamp); coffee and kitchen pieces need a pendant nearby.

## Bedrolls (one per outlying room)

| scene | size | suits | particular |
|---|---|---|---|
| `bed_window_ledge` | 2.21 × 1.09 × 1.14 | any room with slanted glass; back edge goes under it | binoculars, and a window-watch note: "03.15 a light? 03.16 me, reflected" |
| `bed_map_chest` | 2.17 × 1.37 × 1.45 | map or drawing room | the open top drawer is the bedside table: spectacles, alarm clock, cup; patchwork quilt, step stool |
| `bed_hammock` | 3.49 × 1.20 × 2.35 | a ribbed wall; brings its own two ribs, 3.2 m apart | a book hung open above the face on brass wire; a cord to pull for the swing |
| `bed_stair_nest` | 1.95 × 1.30 × 0.50 | under a stair (needs 1.05 m clear with the lamp) | slide rule as bookmark; slate: "∴ 11″ too wide (still)" |
| `bed_camp_cot` | 2.69 × 1.04 × 2.14 | radio or instrument room | headphones left on the pillow, aerial wire up the wall. The origin is under the cot; the radio crate reaches 1.6 m to the left |
| `bed_pilot_bench` | 2.13 × 1.07 × 2.24 | flight deck | flannel-lined sleeping bag, unfinished letter, tomorrow's shirt and tie on the grab rail |
| `bedroll_rolled` | 0.64 × 0.31 × 0.35 | anywhere | spare, strapped |

## Coffee (each with one used cup)

| scene | size | suits | particular |
|---|---|---|---|
| `coffee_percolator` | 0.61 × 0.44 × 0.83 | cold outlying room | spirit burner lit, on a stores crate |
| `coffee_vacuum` | 0.60 × 0.60 × 1.13 | study | extraction curve plotted on the pad beside it; free-standing, so it can stand away from a wall |
| `coffee_moka` | 0.55 × 0.45 × 1.01 | anywhere that tilts | hotplate in a brass gimbal |
| `coffee_cloth` | 0.74 × 0.42 × 1.18 | workshop, drawing room | hand mill, cloth filter, kettle; rinsed filters drying below |
| `coffee_urn` | 1.07 × 0.48 × 1.74 | the Deck | labelled "serves 40"; one cup on a rail of ten numbered hooks |
| `coffee_flask` | 0.61 × 0.51 × 0.65 | the farthest room, or a car | flask in a crate padded for a radio valve |
| `coffee_bench` | 1.50 × 0.58 × 1.34 | stores | flywheel mill bolted down, sacks, scale, coffee tally on a slate |

Loose: `item_cup`, `item_percolator`, `item_moka`, `item_kettle`, `item_hand_mill`, `item_sack`, `item_tin_night`, `item_tin_meridian`.

## Kitchen

Runs along one wall, left to right as you face it: sink, worktop, range, pans. Centres on the bench: sink 0, worktop +1.45, range +2.70, pans +3.90 m. Shelves hang above the worktop. The wall pieces keep their origin at floor level, so place them at y = 0.

| scene | size | particular |
|---|---|---|
| `kitchen_range` | 1.08 × 0.72 × 2.90 | flue ends at 2.9 m; socks airing, lentils on, note "runs hot back left" |
| `kitchen_sink` | 1.52 × 0.59 × 2.00 | washing-up rota with one name on it ("me"); one plate missing from the rack (it is on the table); a lemon pip sprouting in a milk tin |
| `kitchen_worktop` | 1.32 × 0.59 × 1.09 | cut loaf, butter, open marmalade, sourdough starter; drawers "Knives, sharp", "Knives, not", "String" |
| `kitchen_shelves` | 1.24 × 0.17, from 1.30 to 2.20 up | 26 labelled jars behind fiddle rails; marmalade by batch, a nearly empty "Tea (Sundays)" |
| `kitchen_pans` | 1.32 × 0.15, from 1.49 to 2.03 up | each pan's outline is painted on the wall; one is empty |
| `kitchen_table` | 1.04 × 1.42 × 0.99 | laid for one, book against the coffee pot, the only chair pulled out. Away from the wall; the chair is on the −Z side |

## Extras

| scene | size | particular |
|---|---|---|
| `rest_washing_line` | 2.62 × 0.48, line at 2.1 up | four dress shirts pegged and labelled Mon to Thu |
| `rest_ironing` | 1.30 × 0.50 × 0.99 | Friday's shirt, half done |
| `rest_birthday` | 0.40 × 0.42 × 0.92 | small cake, one slice gone, card "Many happy returns. — me" |

## Changing them

Scenes and meshes are generated, so edit `gen/` rather than the `.tscn`. From the repo root:

    uv run --with numba --with numpy --with pillow python places/armillary/props/rest/gen/make_rest.py [name ...]
    uv run --with numpy --with pillow python places/armillary/props/rest/gen/make_mats.py    # materials and textures
    python3 places/armillary/props/rest/gen/bench.py                                          # bench room

Blankets are simulated once and cached in `gen/.cache`. Materials (`materials/`) and art (`tex/`) here are free to reuse.
