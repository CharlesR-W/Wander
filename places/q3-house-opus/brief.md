# q3-house-opus: "Under Offer"
Idea: grandmother's house at dusk, the week before it is sold. Very quiet; low warm sun through north windows.
Environment: `dusk` (sun from the north-west, so it pours into every N window); field terrain, ring of trees.
Modules: out_yard (origin side) → out_porch → home_hall (S); hall.E → home_kitchen (W); hall.W → home_living (E);
living.W → stair_half (S) → cur_attic (S) at +1.4 m. Facades: [hall, kitchen], [living], [stair, attic], each gabled,
so every module window is on its own envelope and gets a real sun cut.
Route: garden gate → porch → hall (coats) → kitchen (one place set) → back through hall → living (chair at window) → stair → attic.
Touches: (1) a FOR SALE / UNDER OFFER board on a post by the gate; (2) hall coats as real coat-rail props, letters on the mat,
moving boxes by the door; (3) kitchen table set for one, two chairs pushed in; (4) living: TV off, one armchair turned to face
the window in the sun patch, a blanket over it; attic: real dust-sheeted sofa/chest/table/armchair.
Sound: dusk birds outside, hall clock tick, the house's quiet room tone; no music.

## Result
Built: a dusk cottage of three cross-gabled masses behind a picket fence. An estate agent's FOR SALE / UNDER OFFER board stands at the gate, a covered car is parked by the fence, and there are letters on the hall floor under two real coat rails. The kitchen table is laid for one beside a readable note from "J." about the van on Thursday. In the living room the old TV is off, the bookshelves are empty, there are moving boxes, and one armchair is turned to the window while low sun lies across the east wall. A wood-finished half stair climbs to an attic of dust-sheeted sofa, armchair and chest, with a dressmaker's dummy and an open box.
Render runs: 10 (shots: 1 draft + 3 full; walk: 4; perf: 2).
Quality bar (final shots 20261207-134512):
1. Light source + darkness, none blown out: PASS (window/pendant/porch lamp in every interior; attic relies on its window).
2. No grey/untextured/stretched: PASS.
3. Nothing floating/intersecting: PASS (kitchen place setting fixed onto the cloth).
4. No bare half-view: PASS, marginal on the living west wall and the attic's plain gable wall.
5. Outdoors edge/windows: PASS (treeline ring and haze; windows show sky and trees).
6. Each named element visible: PASS (porch and garden: spawn; coats: hall_Length; table for one: kitchen_Table; TV off + chair to window: living_Window; stair: stair_Climb; dust sheets: attic_Roof).
7. Walk all ok, spawn invites: PASS (the sign and the lit porch at the end of the path).
Perf: 00_spawn 35.4 ms, ShotJoin_hall-S_porch 41.7 ms (just over 40).
Another hour: make the sun fall on the armchair itself; dress the living west wall and the attic gable; add a faint dust-in-sunbeam effect; cut the treeline or terrain props to get the hall look-out under 40 ms.

## Polish pass (from REVIEW.md)
Fixes, in the review's order:
1. Windows: daylight exposure 2.0→1.0 and veil 0.35→0.05 on the living, kitchen and attic windows. The garden, trees and dusk sky now show through. Added shrubs and two conifers north of the living window.
2. Armchair: turned square to the window on the rug's edge, with a side table, a mug and a book beside it.
3. Sun: amber tint on the sun patches and shafts, toned down. Hall pendant dimmed; the stair's ceiling dome replaced by a dim bare bulb.
4. Stair: narrowed to 1.1 m, ten 14 cm risers, a red runner, and three frames up the walls.
5. Kitchen: the broken cloth mesh is replaced by a CSG gingham cloth; added a tea towel on the oven and a calendar on the fridge.
6. Living room: books on the emptied shelves, a box in front, pale outlines where three frames hung. Attic: a dust-sheeted table with a rolled rug, a second rolled rug, and the open box and frame moved.
Minor: a washing line with sheets in the back garden.
Render runs: 6 (shots: 1 draft + 3 full; walk: 2).
Quality bar (shots 20261207-135756, walk 20261207-135821): 1 pass (the stair is dark but lit from the attic door; the living-room sun patch is still a hard-edged rectangle). 2 pass (the cloth is fixed). 3 pass. 4 pass. 5 pass (windows show trees and sky). 6 pass (chair to window: living_Window). 7 pass (walk all ok).
Not done: rafter/knee-wall check in the attic (not visible in any view). Perf not re-measured.
