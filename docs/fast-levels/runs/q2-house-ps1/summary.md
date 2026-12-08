# q2-house-ps1: quick-level summary

**Idea:** The house your grandmother lived in, at dusk, the week before it is sold: a small porch and garden, a hall with coats still on the hooks, a worn kitchen with the table set for one, a living room with the TV off and a chair facing the window, and a narrow stair up to an attic full of dust-sheeted furniture. Warm low sun through the windows, very quiet.

Settings: passes 2; builder claude-sonnet-5-5; reviewer claude-opus-5-5; vision surprise; look ps1; notes ; kit_modules corridor cur_attic cur_cellar cur_study cur_tower cur_workshop home_bathroom home_bedroom home_hall home_kitchen home_living inst_corridor_corner inst_corridor_t inst_office_small inst_plant_room inst_stair_full out_jetty out_lookout out_path_slope out_porch out_tower out_yard porch_pad road_diner road_laundromat road_office road_room road_walkway room_square stair_half stn_airlock stn_bunkroom stn_corridor stn_mess stn_radioroom stone_chapel stone_cloister stone_crypt stone_scriptorium stone_turret

| stage | model | exit | wall min | fresh in / cache read / out tokens | weighted | API $ | render cmds |
|---|---|---|---|---|---|---|---|
| build | sonnet-5-5 | 0 COMPLETE | 14.1 | 66k / 1768k / 20k | 0.36 M | $0.65 | 9 |
| pass1-review | opus-5-5 | 0 COMPLETE | 0.6 | 19k / 201k / 3k | 0.06 M | $0.26 | 0 |
| pass1-polish | sonnet-5-5 | 0 COMPLETE | 14.0 | 103k / 2763k / 29k | 0.55 M | $0.99 | 11 |
| pass2-review | opus-5-5 | 0 COMPLETE | 0.5 | 19k / 201k / 2k | 0.06 M | $0.25 | 0 |
| pass2-polish | sonnet-5-5 | 0 COMPLETE | 9.5 | 47k / 869k / 9k | 0.19 M | $0.37 | 5 |
| final-review | opus-5-5 | 0 COMPLETE | 0.8 | 18k / 196k / 3k | 0.06 M | $0.26 | 0 |
| **total** | | | **39.5** | 275k / 6001k / 68k | **1.29 M** | **$2.77** | **25** |

Weighted units: input + 1.25 cache_write + 0.1 cache_read + 5 output (no model price factor, so Opus and Sonnet units are not the same money; API $ carries the price). API $ is Claude Code's own total_cost_usd. Rows named `<stage>.tryN` are earlier failed attempts; their cost is included in the total. Render cmds counts `wander shots|walk|perf` in the builder's Bash calls.

**Final walk:** 6/6 legs ok

## Reviews (fresh Opus reviewer, images and idea only)
- **pass1-review**: 6/10. Indoors, the house mostly works: the warm hall runner, the checked tablecloth set for one and the armchair by the window feel lived-in, but the outside of the house is plain flat boxes, and the stair and attic go cold and generic just where the walk should end on its strongest image (the dust-sheeted furniture).
- **pass2-review**: 6/10. Inside, it mostly delivers the idea: the hall coats, the table set for one, the armchair facing the window and the sheeted attic all read clearly in warm dusk tones. But from outside the house looks like a cluster of separate boxes, and the "low sun through the windows" never shows up indoors.
- **final-review**: 5/10. It mostly delivers the idea: a quiet, warm-toned walk from a SOLD sign through hall, living room, kitchen and up to an attic reads clearly as "grandmother's house before the sale". But the key details (coats on hooks, the TV that is off, the chair facing the window, the dust sheets, low sun through windows) are weak or wrong, so it stays generic.

## Sheets
- docs/fast-levels/runs/q2-house-ps1/build/sheet.png
- docs/fast-levels/runs/q2-house-ps1/pass1-polish/sheet.png
- docs/fast-levels/runs/q2-house-ps1/pass2-polish/sheet.png
- final, live: places/q2-house-ps1/_shots/shots/sheet.png
