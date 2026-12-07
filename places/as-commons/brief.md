# as-commons: dev place for the Arctic Station commons wing

The wing itself is `places/arctic-station/wings/commons.tscn` (MASTER_PLAN §2.2). This dev place adds
only what the assembled place provides: `Weather`, `Snowfield`, the spawn, and stand-ins for the boot
room (south), the library vault per §2.3 with four shelf runs a side (east), and the L-1 shaft top (north).

## Concept (chosen: `concept/20261206-081104-1.png`)
- Palette: grey-green painted plaster, oiled oak floor, white ceiling and white steel beams,
  off-white kitchen units, birch worktop and table; colour only in a bottle-green pendant and tin,
  a slate rug, linen curtains.
- Light: ceiling domes (neutral white), one warm pendant over the table, one warm wall lamp at the
  coffee counter, cold daylight through the library doorway and the windows.
- Shapes: long low room, three exposed steel beams N-S, kitchen run on the buried north wall,
  wide steel-lined doorway east into the vault.

## Status log
- 2026-12-06: built the wing (rooms, kitchen, dining, coffee corner, laundry, exterior, drifts,
  lights, sound, markers) and this dev place; blizzard and clear checked.
- 2026-12-06 (round 2): zoned the room. Stub wall under the middle beam, soffit (2.45) with downlights
  over the kitchen, a peninsula with open shelves facing the table, a dresser, a sofa facing the south
  windows (rug, coffee table, floor lamp, armchair), a long low bookcase with two pictures, a station
  desk with filing cabinet and binders under the map, a sideboard, coats and a hall runner by the boot
  door, a radiator, pipes and coving. Night light is now pools. Removed the steel glitter and the
  ceiling moiré. Floor changed to pale oak (Wood090A). Fixed the laundry/boot-room ceiling z-fight.
- 2026-12-06 (round 3): sturdier furniture (shared reading-room meshes in pale birch and sage fabric as
  `cm_table/chair/armchair`; all `arctic_reading_armchair`s gone), a reading corner on a rug mid-room,
  cooler lamps and wood so the library stays the warm room, lamp pools in the daytime storm, glass that
  goes dark at night (pane faces out, `lib_storm_light.gd`), white beams, roof-mast beacon plus four
  corner beacons, laundry `sky_visible = false`, EnvZone reduced to `reflected_light_source`.
- 2026-12-06 (round 4): sound per SOUND_PLAN §4 (quiet room loop for the commons, laundry -25, fridge
  reach 7 m, latch on the stair door); night pools (pendant leads, kitchen and hall lights dimmed, floor
  lamp tamed, ambient 0.08); built floor lamp and a wooden clothes horse; blue-rimmed plates on a dark
  dresser back.
- 2026-12-06 (round 5): south windows from outside at night: dark glass with the room behind (cm_glass outside_alpha 0.28, `wings/cm_storm_glass.gd`).
