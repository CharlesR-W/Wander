# q2-house — "The Week Before"
Idea: grandmother's house at dusk, the week before sale. Environment `dusk`, look source, vision surprise.
Modules: out_yard -> out_porch -> home_hall; hall.E -> home_kitchen; hall.W -> home_living; living.W -> stair_half -> cur_attic.
Route: porch, hall, kitchen, living, stair, attic.
Touches: kitchen copy with one chair/one plate + readable note (grandmother's hand); living copy with armchair turned to window and CRT dark; clock_tick in hall; dust-sheet boxes in attic; gable wooden facade.

## Built / runs / bar
Runs used: 15 (shots draft, shots x3, walk x10, perf x1, counted generously).
Bar: 1 pass; 2 pass; 3 pass (not checked closely outside views); 4 pass (hall left wall bare-ish); 5 pass; 6 pass (coats, table for one, TV off, chair at window, sheeted attic; note unseen in frame); 7 FAIL — walk: porch stuck (0.12 m step) and stair/attic legs no_nav_path. Perf FAIL: spawn 39 ms, hall 55 ms.
Another hour: debug why the stair interior has no navmesh; replace box sheets with draped meshes; cut lights in the hall view.

## Polish pass (2026-12-07)
Runs: 5 draft shots, 1 full shots, 2 walk, 1 perf (9).
Done: dusk-gradient window panes (living, kitchen, attic) with warm window fixtures; floor sun patches; interior lamps dimmed 40-55%; rounded coats and a walking stick in the hall (module copy hall_coats); dull mirror; flat TV on cabinet; draped attic sheets, rolled rug and crates (stair copy stair_wood: wood treads, cream walls, three framed pictures, dimmer light).
Bar: 1 pass; 2 pass; 3 pass; 4 pass; 5 pass (neighbour boxes still plain); 6 pass; 7 FAIL (walk: porch stuck, stair/attic no_nav_path). Perf: spawn 39 ms, hall 52 ms (over target).
Another hour: solve the stair navmesh; real sun shafts; cut hall lights for perf.

## Polish pass 2 (2026-12-07)
Runs: 2 draft shots, 2 full shots, 2 walk, 1 perf (7). Done: armchair turned to window, CRT on cabinet, books on shelf, silhouettes in living/kitchen windows, stair/attic clad with siding+roof (the "blank boxes"), SOLD sign and moving boxes, fatter coats raised to the rack plus hat, brighter attic sheets, 10-riser stair. Bar: 1-6 pass; 7 FAIL (walk porch stuck, stair/attic no_nav_path). Perf: spawn 39 ms, hall 50 ms.
