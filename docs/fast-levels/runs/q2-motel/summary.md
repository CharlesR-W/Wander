# q2-motel: quick-level summary

**Idea:** A roadside motel at night in light rain: a small front office with a buzzing sign glow through the window, a short covered walkway or corridor, and one guest room with a made bed, a lamp left on and a TV showing static. Lonely, warm pools of light, a place to stand and listen.

Settings: passes 2; builder claude-sonnet-5-5; reviewer claude-opus-5-5; vision surprise; look source; notes ; kit_modules corridor cur_attic cur_cellar cur_study cur_tower cur_workshop home_bathroom home_bedroom home_hall home_kitchen home_living inst_corridor_corner inst_corridor_t inst_office_small inst_plant_room inst_stair_full out_jetty out_lookout out_path_slope out_porch out_tower out_yard porch_pad road_diner road_laundromat road_office road_room road_walkway room_square stair_half stn_airlock stone_chapel

| stage | model | exit | wall min | fresh in / cache read / out tokens | weighted | API $ | render cmds |
|---|---|---|---|---|---|---|---|
| build | sonnet-5-5 | 0 COMPLETE | 9.6 | 58k / 741k / 8k | 0.19 M | $0.40 | 9 |
| pass1-review | opus-5-5 | 0 COMPLETE | 0.6 | 12k / 186k / 3k | 0.05 M | $0.20 | 0 |
| pass1-polish | sonnet-5-5 | 0 COMPLETE | 15.1 | 67k / 1365k / 16k | 0.31 M | $0.58 | 6 |
| pass2-review | opus-5-5 | 0 COMPLETE | 0.6 | 15k / 196k / 3k | 0.05 M | $0.22 | 0 |
| pass2-polish | sonnet-5-5 | 0 COMPLETE | 4.0 | 53k / 801k / 13k | 0.22 M | $0.43 | 4 |
| final-review | opus-5-5 | 0 COMPLETE | 0.5 | 18k / 193k / 3k | 0.06 M | $0.25 | 0 |
| **total** | | | **30.5** | 226k / 3485k / 48k | **0.88 M** | **$2.08** | **19** |

Weighted units: input + 1.25 cache_write + 0.1 cache_read + 5 output (no model price factor, so Opus and Sonnet units are not the same money; API $ carries the price). API $ is Claude Code's own total_cost_usd. Rows named `<stage>.tryN` are earlier failed attempts; their cost is included in the total. Render cmds counts `wander shots|walk|perf` in the builder's Bash calls.

**Final walk:** 2/2 legs ok

## Reviews (fresh Opus reviewer, images and idea only)
- **pass1-review**: 6/10. It mostly delivers its idea: rain, the neon MOTEL sign, a warmly lit walkway and a lamp-lit room with a static TV all read straight away. But the lot around it is an empty black void, and the room's curtains and bed look like stacked boxes, which takes the edge off the lonely-motel mood.
- **pass2-review**: 6/10. It mostly delivers its idea. The rain, the neon pools on wet asphalt and the warm porch-lit walkway feel like a lonely motel, but the blocky car, the black void past the lot and a flat, single-brown guest room keep it from being a place you'd stay in.
- **final-review**: 6/10. It mostly delivers the idea: a rain-soaked lot with a neon sign, a lit covered walkway, a warm office and a guest room with a lamp and static TV are all there. But the guest room is lit too flatly to feel like "a lamp left on", and the cut-out triangle trees break the night at every outdoor view.

## Sheets
- docs/fast-levels/runs/q2-motel/build/sheet.png
- docs/fast-levels/runs/q2-motel/pass1-polish/sheet.png
- docs/fast-levels/runs/q2-motel/pass2-polish/sheet.png
- final, live: places/q2-motel/_shots/shots/sheet.png
