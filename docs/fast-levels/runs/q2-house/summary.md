# q2-house: quick-level summary

**Idea:** The house your grandmother lived in, at dusk, the week before it is sold: a small porch and garden, a hall with coats still on the hooks, a worn kitchen with the table set for one, a living room with the TV off and a chair facing the window, and a narrow stair up to an attic full of dust-sheeted furniture. Warm low sun through the windows, very quiet.

Settings: passes 2; builder claude-sonnet-5-5; reviewer claude-opus-5-5; vision surprise; look source; notes ; kit_modules corridor cur_attic cur_cellar cur_study cur_tower cur_workshop home_bathroom home_bedroom home_hall home_kitchen home_living inst_corridor_corner inst_corridor_t inst_office_small inst_plant_room inst_stair_full out_jetty out_lookout out_path_slope out_porch out_tower out_yard porch_pad road_diner road_laundromat road_office road_room road_walkway room_square stair_half stn_airlock stn_bunkroom stn_corridor stn_mess stn_radioroom stone_chapel stone_cloister stone_crypt stone_scriptorium stone_turret

| stage | model | exit | wall min | fresh in / cache read / out tokens | weighted | API $ | render cmds |
|---|---|---|---|---|---|---|---|
| build | sonnet-5-5 | 0 COMPLETE | 18.9 | 97k / 4412k / 44k | 0.78 M | $1.27 | 16 |
| pass1-review | opus-5-5 | 0 COMPLETE | 0.6 | 12k / 157k / 2k | 0.05 M | $0.19 | 0 |
| pass1-polish | sonnet-5-5 | 0 COMPLETE | 12.4 | 85k / 2339k / 23k | 0.46 M | $0.81 | 10 |
| pass2-review | opus-5-5 | 0 COMPLETE | 0.5 | 16k / 191k / 2k | 0.05 M | $0.23 | 0 |
| pass2-polish | sonnet-5-5 | 0 COMPLETE | 17.5 | 78k / 2204k / 18k | 0.41 M | $0.72 | 7 |
| final-review | opus-5-5 | 0 COMPLETE | 0.6 | 13k / 159k / 3k | 0.05 M | $0.20 | 0 |
| **total** | | | **50.5** | 303k / 9466k / 95k | **1.80 M** | **$3.43** | **33** |

Weighted units: input + 1.25 cache_write + 0.1 cache_read + 5 output (no model price factor, so Opus and Sonnet units are not the same money; API $ carries the price). API $ is Claude Code's own total_cost_usd. Rows named `<stage>.tryN` are earlier failed attempts; their cost is included in the total. Render cmds counts `wander shots|walk|perf` in the builder's Bash calls.

**Final walk:** 3/6 legs ok (FAILING: Waypoint_porch: stuck, Waypoint_stair: no_nav_path, Waypoint_attic: no_nav_path)

## Reviews (fresh Opus reviewer, images and idea only)
- **pass1-review**: 6/10. The layout and props land the idea (porch and garden, a long hall, a set-for-one kitchen, a chair at the living-room window, a sloped attic), but it reads as a lamp-lit house at night rather than one lit by low warm sun at dusk, and the two most personal touches, the coats and the dust sheets, are flat boxes.
- **pass2-review**: 6/10. It mostly delivers the idea: a warm, quiet dusk house with a garden, a coat hall, a kitchen set for one, a living room and an attic. A few emotional beats are missing or wrong, though, and outside the windows there is nothing to see.
- **final-review**: 6/10. It mostly delivers the idea. The warm dusk light, the SOLD sign, the set-for-one kitchen and the attic under the rafters come through, but several of the key props (the coats, the dust sheets, the chair facing the window) read wrong, and they weaken the feeling of a home someone has just left.

## Sheets
- docs/fast-levels/runs/q2-house/build/sheet.png
- docs/fast-levels/runs/q2-house/pass1-polish/sheet.png
- docs/fast-levels/runs/q2-house/pass2-polish/sheet.png
- final, live: places/q2-house/_shots/shots/sheet.png
