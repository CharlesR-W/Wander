# q3-motel: quick-level summary

**Idea:** A roadside motel at night in light rain: a small front office with a buzzing sign glow through the window, a short covered walkway or corridor, and one guest room with a made bed, a lamp left on and a TV showing static. Lonely, warm pools of light, a place to stand and listen.

Settings: passes 1; builder claude-sonnet-5-5; reviewer claude-opus-5-5; vision surprise; look source; notes ; kit_modules corridor cur_attic cur_cellar cur_study cur_tower cur_workshop home_bathroom home_bedroom home_hall home_kitchen home_living inst_corridor_corner inst_corridor_t inst_office_small inst_plant_room inst_stair_full out_jetty out_lookout out_path_slope out_porch out_tower out_yard porch_pad road_diner road_laundromat road_office road_room road_walkway room_square stair_half stn_airlock stn_bunkroom stn_corridor stn_mess stn_radioroom stone_chapel stone_cloister stone_crypt stone_scriptorium stone_turret

| stage | model | exit | wall min | fresh in / cache read / out tokens | weighted | API $ | render cmds |
|---|---|---|---|---|---|---|---|
| build | sonnet-5-5 | 0 COMPLETE | 5.9 | 46k / 924k / 9k | 0.20 M | $0.37 | 8 |
| pass1-review | opus-5-5 | 0 COMPLETE | 0.6 | 17k / 191k / 2k | 0.06 M | $0.24 | 0 |
| pass1-polish | sonnet-5-5 | 0 COMPLETE | 5.0 | 58k / 940k / 11k | 0.23 M | $0.45 | 4 |
| final-review | opus-5-5 | 0 COMPLETE | 0.7 | 12k / 152k / 3k | 0.05 M | $0.20 | 0 |
| **total** | | | **12.1** | 134k / 2209k / 27k | **0.53 M** | **$1.25** | **12** |

Weighted units: input + 1.25 cache_write + 0.1 cache_read + 5 output (no model price factor, so Opus and Sonnet units are not the same money; API $ carries the price). API $ is Claude Code's own total_cost_usd. Rows named `<stage>.tryN` are earlier failed attempts; their cost is included in the total. Render cmds counts `wander shots|walk|perf` in the builder's Bash calls.

**Final walk:** 2/2 legs ok
**Walk gate (make.sh):** ok


## Reviews (fresh Opus reviewer, images and idea only)
- **pass1-review**: 6/10. It mostly delivers the idea: the rain-swept covered walkway, the warm office with its neon sign in the window, and a guest room with a lamp on and a static TV all read clearly. But the room's key objects are crude boxes, and the lot and road around it are empty and dark, so the lonely roadside feeling only half lands.
- **final-review**: 6/10. It mostly works. The office, the walkway and the guest room are all there and lit in warm pools against a rainy dark lot, and the neon sign reads through the office window. But the large bare plaster walls, the black room window and the blown-out lamps make it feel like a mock-up more than a lonely place to linger.

## Sheets
- docs/fast-levels/runs/q3-motel/build/sheet.png
- docs/fast-levels/runs/q3-motel/pass1-polish/sheet.png
- final, live: places/q3-motel/_shots/shots/sheet.png
