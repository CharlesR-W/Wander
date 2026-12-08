# q2-island: quick-level summary

**Idea:** A Myst-like small foggy island: a wooden jetty where you arrive, a path up to a stone keeper's cottage with a study full of books and one odd brass instrument on the desk, and a short round tower you can climb to look out over the fog. Quiet, a little mysterious, overcast daylight.

Settings: passes 2; builder claude-sonnet-5-5; reviewer claude-opus-5-5; vision surprise; look source; notes ; kit_modules corridor cur_attic cur_cellar cur_study cur_tower cur_workshop home_bathroom home_bedroom home_hall home_kitchen home_living inst_corridor_corner inst_corridor_t inst_office_small inst_plant_room inst_stair_full out_jetty out_lookout out_path_slope out_porch out_tower out_yard porch_pad road_diner road_laundromat road_office road_room road_walkway room_square stair_half stn_airlock stone_chapel

| stage | model | exit | wall min | fresh in / cache read / out tokens | weighted | API $ | render cmds |
|---|---|---|---|---|---|---|---|
| build | sonnet-5-5 | 0 COMPLETE | 24.1 | 93k / 4335k / 32k | 0.71 M | $1.13 | 16 |
| pass1-review | opus-5-5 | 0 COMPLETE | 0.6 | 19k / 203k / 3k | 0.06 M | $0.26 | 0 |
| pass1-polish | sonnet-5-5 | 0 COMPLETE | 5.3 | 80k / 1668k / 17k | 0.36 M | $0.67 | 3 |
| pass2-review | opus-5-5 | 0 COMPLETE | 0.6 | 11k / 167k / 3k | 0.05 M | $0.19 | 0 |
| pass2-polish | sonnet-5-5 | 0 COMPLETE | 4.4 | 50k / 1079k / 8k | 0.21 M | $0.40 | 6 |
| final-review | opus-5-5 | 0 COMPLETE | 0.6 | 17k / 197k / 3k | 0.06 M | $0.24 | 0 |
| **total** | | | **35.6** | 273k / 7652k / 68k | **1.45 M** | **$2.89** | **25** |

Weighted units: input + 1.25 cache_write + 0.1 cache_read + 5 output (no model price factor, so Opus and Sonnet units are not the same money; API $ carries the price). API $ is Claude Code's own total_cost_usd. Rows named `<stage>.tryN` are earlier failed attempts; their cost is included in the total. Render cmds counts `wander shots|walk|perf` in the builder's Bash calls.

**Final walk:** 7/7 legs ok

## Reviews (fresh Opus reviewer, images and idea only)
- **pass1-review**: 6/10. The cottage study and the climb up the tower mostly deliver the quiet, mysterious keeper's island, but the arrival undercuts it: the "jetty" is a boardwalk laid over a lawn with no water under or around it, and the far treeline in light fog makes this read as a garden on a lakeshore, not an isolated island.
- **pass2-review**: 6/10. It mostly delivers the idea. The fog, the jetty, the stone cottage and an inviting book-lined study read clearly. But the "short round tower" is a tall, hard-edged faceted block crowding the jetty, and the climb ends at a blank fog wall. So the payoff the idea promises, looking out over the fog, never arrives.
- **final-review**: 6/10. It mostly delivers. The jetty, the path up, the stone cottage and the warm, book-lined study all read clearly in the overcast fog, but the tower climb (the payoff) ends in a cramped, smeared interior and a lookout where you mostly see the top of the parapet, not the fog-bound island.

## Sheets
- docs/fast-levels/runs/q2-island/build/sheet.png
- docs/fast-levels/runs/q2-island/pass1-polish/sheet.png
- docs/fast-levels/runs/q2-island/pass2-polish/sheet.png
- final, live: places/q2-island/_shots/shots/sheet.png
