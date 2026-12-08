# q3-house: quick-level summary

**Idea:** The house your grandmother lived in, at dusk, the week before it is sold: a small porch and garden, a hall with coats still on the hooks, a worn kitchen with the table set for one, a living room with the TV off and a chair facing the window, and a narrow stair up to an attic full of dust-sheeted furniture. Warm low sun through the windows, very quiet.

Settings: passes 1; builder claude-sonnet-5-5; reviewer claude-opus-5-5; vision surprise; look source; notes ; kit_modules corridor cur_attic cur_cellar cur_study cur_tower cur_workshop home_bathroom home_bedroom home_hall home_kitchen home_living inst_corridor_corner inst_corridor_t inst_office_small inst_plant_room inst_stair_full out_jetty out_lookout out_path_slope out_porch out_tower out_yard porch_pad road_diner road_laundromat road_office road_room road_walkway room_square stair_half stn_airlock stn_bunkroom stn_corridor stn_mess stn_radioroom stone_chapel stone_cloister stone_crypt stone_scriptorium stone_turret

| stage | model | exit | wall min | fresh in / cache read / out tokens | weighted | API $ | render cmds |
|---|---|---|---|---|---|---|---|
| build | sonnet-5-5 | 0 COMPLETE | 9.1 | 66k / 2030k / 17k | 0.37 M | $0.64 | 9 |
| pass1-review | opus-5-5 | 0 COMPLETE | 0.6 | 19k / 231k / 3k | 0.06 M | $0.27 | 0 |
| pass1-polish | sonnet-5-5 | 0 COMPLETE | 8.8 | 79k / 2024k / 19k | 0.40 M | $0.72 | 5 |
| final-review | opus-5-5 | 0 COMPLETE | 0.7 | 20k / 233k / 3k | 0.07 M | $0.29 | 0 |
| **total** | | | **19.2** | 186k / 4519k / 43k | **0.90 M** | **$1.91** | **14** |

Weighted units: input + 1.25 cache_write + 0.1 cache_read + 5 output (no model price factor, so Opus and Sonnet units are not the same money; API $ carries the price). API $ is Claude Code's own total_cost_usd. Rows named `<stage>.tryN` are earlier failed attempts; their cost is included in the total. Render cmds counts `wander shots|walk|perf` in the builder's Bash calls.

**Final walk:** 6/6 legs ok
**Walk gate (make.sh):** ok


## Reviews (fresh Opus reviewer, images and idea only)
- **pass1-review**: 6/10. It mostly works: every room in the brief is there and reads at a glance (SOLD sign, table set for one, chair facing the window, sheeted attic), but the hall coats are boxes and the windows are blank and white, which weakens the dusk feeling.
- **final-review**: 6/10. It mostly delivers the idea: the coats on the hook, the one-place kitchen table, the chair facing the window and the dust-sheeted attic all come through, but the exterior has almost no windows, the living-room window looks onto a wall, and an even peach light over everything flattens the "low sun at dusk" mood it depends on.

## Sheets
- docs/fast-levels/runs/q3-house/build/sheet.png
- docs/fast-levels/runs/q3-house/pass1-polish/sheet.png
- final, live: places/q3-house/_shots/shots/sheet.png
