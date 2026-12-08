# q3-house-opus: quick-level summary

**Idea:** The house your grandmother lived in, at dusk, the week before it is sold: a small porch and garden, a hall with coats still on the hooks, a worn kitchen with the table set for one, a living room with the TV off and a chair facing the window, and a narrow stair up to an attic full of dust-sheeted furniture. Warm low sun through the windows, very quiet.

Settings: passes 1; builder claude-opus-5-5; reviewer claude-opus-5-5; vision surprise; look source; notes ; kit_modules corridor cur_attic cur_cellar cur_study cur_tower cur_workshop home_bathroom home_bedroom home_hall home_kitchen home_living inst_corridor_corner inst_corridor_t inst_office_small inst_plant_room inst_stair_full out_jetty out_lookout out_path_slope out_porch out_tower out_yard porch_pad road_diner road_laundromat road_office road_room road_walkway room_square stair_half stn_airlock stn_bunkroom stn_corridor stn_mess stn_radioroom stone_chapel stone_cloister stone_crypt stone_scriptorium stone_turret

| stage | model | exit | wall min | fresh in / cache read / out tokens | weighted | API $ | render cmds |
|---|---|---|---|---|---|---|---|
| build | opus-5-5 | 0 COMPLETE | 18.3 | 126k / 5323k / 43k | 0.91 M | $2.95 | 10 |
| pass1-review | opus-5-5 | 0 COMPLETE | 0.6 | 18k / 197k / 3k | 0.06 M | $0.25 | 0 |
| pass1-polish | opus-5-5 | 0 COMPLETE | 9.4 | 125k / 5356k / 42k | 0.90 M | $2.92 | 6 |
| final-review | opus-5-5 | 0 COMPLETE | 0.6 | 21k / 203k / 3k | 0.06 M | $0.28 | 0 |
| **total** | | | **28.9** | 291k / 11081k / 92k | **1.94 M** | **$6.40** | **16** |

Weighted units: input + 1.25 cache_write + 0.1 cache_read + 5 output (no model price factor, so Opus and Sonnet units are not the same money; API $ carries the price). API $ is Claude Code's own total_cost_usd. Rows named `<stage>.tryN` are earlier failed attempts; their cost is included in the total. Render cmds counts `wander shots|walk|perf` in the builder's Bash calls.

**Final walk:** 6/6 legs ok
**Walk gate (make.sh):** ok


## Reviews (fresh Opus reviewer, images and idea only)
- **pass1-review**: 6/10. It mostly works: the For Sale sign, the coats on the hooks, the table set for one and the dust-sheeted attic all come across warm and quiet, but every window is a blank white glow, so the "low sun through the windows" part of the idea never quite lands.
- **final-review**: 6/10. It mostly delivers the idea: the FOR SALE sign, the coats on the hooks, the chair facing the window and the dust-sheeted attic read clearly in warm dusk light. A few flat placeholder shapes and a box-like kitchen table stop it from feeling quite real.

## Sheets
- docs/fast-levels/runs/q3-house-opus/build/sheet.png
- docs/fast-levels/runs/q3-house-opus/pass1-polish/sheet.png
- final, live: places/q3-house-opus/_shots/shots/sheet.png
