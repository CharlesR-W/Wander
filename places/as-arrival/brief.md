# As Arrival (dev place for the arrival wing)

## Intent
A dev place for `places/arctic-station/wings/arrival.tscn`. The spec is MASTER_PLAN §2.1 and the outdoor rules are in §1.
The player spawns in a blizzard 54 m out and sees the door lamp and a lit window first. They follow an old track to
the storm door and enter a small, warm boot room: the wind is loud, then the door shuts and it is quiet. A guide rope
leads 40 m to a red instrument hut.

## Mood & references
Concept: `places/arctic-station/concept/r2-arrival-1.png`. White-out blizzard, a warm 2700 K window and door lamp,
galvanised trim, cladding panels, an orange rope and red boundary flags. Clear and night are checked with
`WANDER_WEATHER=clear|night`.

## Spaces
- Outdoors: the approach, drifts, boundary poles, and the rope to the hut.
- Boot room: 4 × 2.7 × 4, with a bench, hooks, coats, boots, a radiator and a window lamp.
- Instrument hut: 3 × 2.4 × 3, with a logger rack, desk and stool.
- Stand-ins (dev place only, not the wing): the commons, the laundry, and 40 m of the library vault.

## Sound
- Outdoors: arr_wind_zone (blizzard howl).
- Boot room: an HVAC room tone, muffled wind and a radiator tick. A door draught plays only while the door is open.
- Hut: logger hum and wind.

## Status log
- 2026-12-06: wing built.
  - walk: all ok. The hut door got a collision ramp to fix the snow lip, and its width went from 0.8 to 0.9.
  - Full shots: `_shots/20261206-101137-shots`.
  - Outdoor perf: 33–43 ms. Interiors measured 50–80 ms on a busy machine.
- 2026-12-06 later:
  - Changes after the fresh-eyes review:
    - Warm amber lamp lens, a volumetric doorstep cone and a warm frosted window.
    - Warmer boot-room walls; daylight lowered to 0.15.
  - Changes after the user's weather direction:
    - Cool obstruction lights on the roof corners of the boot room, commons, laundry and hut.
    - Mast beacon changed from red to cool.
  - Results: walk is all ok. Final full shots: `_shots/20261206-102936-shots`. Perf at load average 5.4 with other agents rendering: 40–61 ms.
- 2026-12-06 second pass:
  - Storm only. Snowfield `dunes` 0.8 and `hollows` 1.0, plus a flat saddle at master x 3..12, z 28..38 so the lamp and window show from spawn.
  - Spawn moved to y −0.43.
  - Commons/laundry cladding, drifts and roof mast removed (the commons owns them).
  - The hut mast now carries an fr_beacon.
  - Warm halos added, plus a warm upper pane.
  - Interiors re-lit; door leaves moved toward the outer face of the wall.
  - Sturdy bench, desk and stool.
  - The wind follows the gusts.
  - The stand-ins use the library and commons materials.
  - walk: all ok.
  - Shots: storm `_shots/20261206-172516-shots`, night `_shots/20261206-172542-shots`.
- 2026-12-06 sound pass (SOUND_PLAN §4 Arrival):
  - Weather howl added in the dev place; OutdoorWind is now drift hiss at −10 dB.
  - BootTone −23 dB, HutWind −15 dB, linoleum steps in the boot room.
  - HutScreen rattle placed outside the hut's west wall.
  - Night: a faint cool fill and reflective tape on the rope posts.
  - Boot room: a sign-out notice board, coloured mitts, and an inside frost face with no glow.
  - walk: all ok. Shots: storm `_shots/20261206-174053-shots`, night `_shots/20261206-174221-shots`; later partial re-shoots at 174721 and 174807.
- 2026-12-06 night glass: the hut pane and the boot room's upper pane now use the shaded `arr_glass_lit` (unshaded glass_clear stayed pale at night).
  - walk: all ok. Dev shots: storm `_shots/20261206-221927-shots-2`, night `_shots/20261206-221927-shots`. Assembled ArrShotSpawn/Near/HutApproach: `arctic-station/_shots/20261206-222024-shots` (storm), `-shots-2` (night).
