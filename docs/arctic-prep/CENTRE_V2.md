# Library centre v2 (2026-12-06)

**Superseded by CENTRE_V3.md** (the room now sits across the nave). Kept for history.

Nave narrowed to 6.8 m (z ±3.4, galleries |z| 2.1..3.4) per the orchestrator, 2026-12-06 11:20.
Replaces MASTER_PLAN §2.4, §4.5, the T24/T25/T27 rows and the centre rows of §7. Master coordinates
unless marked "wing" (wing = master − (79.5, 0, 0)). Built in `places/arctic-station/wings/library_centre.tscn`;
v1 kept in `wings/_old/library_centre_v1.tscn`.

## Idea
The T widens: the arm becomes a 12 m wide, two-storey glass hall whose floor is sunk 0.68 m (4 broad
steps) below the library. A wide horseshoe stair stands in the hall and climbs to a timber mezzanine at
+3.4 across the arm's north end, with a doorway under the stair's top landing into the low room
beneath the mezzanine. Two timber decks at +3.4 run along the hall's side glass and cross the nave as
bridges, so all four galleries land on them. The nave floor in the crossing stays the library's, at 0:
it becomes the overlook from which you see down into the hall.

No kit change needed: the sunken floor is the arm vault's own floor (the arm vault starts at −0.68).

## Footprint and levels
| piece | x | z | floor / deck | notes |
|---|---|---|---|---|
| centre zone (along the nave) | 73.5..85.5 | −3.4..3.4 | 0 (library floor) | 12 m; was 67.5..91.5 |
| arm hall, lower floor | 73.5..85.5 | −24..−3.4 | −0.68 | arm vault floor (dark timber) |
| steps down (4 × 0.17, going 0.45) | 73.5..85.5 | −5.2..−3.4 | 0 → −0.68 | top nosing on the main's north glass line |
| horseshoe stair | 75.7..83.3 | −17.0..−9.3 | −0.68 → +3.4 | §Stair |
| mezzanine (the lived-in room) | 73.5..85.5 | −24..−17 | +3.4 (slab 3.0..3.4) | low room under it: 3.68 clear |
| west deck + bridge | 73.5..75.0 | −17..+3.4 | +3.4 | crosses the nave at z −3.4..3.4 |
| east deck + bridge | 84.0..85.5 | −17..+3.4 | +3.4 | crosses the nave at z −3.4..3.4 |

## Vaults
- **Library trunk (`library`), change one entry:**
  `crossings = [{"at": 0.0, "side": "e", "width": 12.0, "wall_height": 5.4, "rise": R, "groin": true}]`
  (width 8 → 12), where R is the trunk's own `rise` (the arm uses the same rise, so both crowns are
  at 5.4 + R; built with R = 2.55, i.e. 3 × 6.8 / 8, crown +7.95: change both if the trunk differs). The trunk keeps its floor (lino, y 0) right across the crossing.
- **Arm (`library_centre`):** `GlassVault` origin (79.5, −0.68, −12.0), no rotation, `length` 24
  (z 0..−24), `width` 12, `wall_height` 6.08 (eaves +5.4, same as the trunk), `rise` R = 2.55 (crown
  +7.95, equal to the trunk's), `end_s` open, `end_n` glazed, `has_floor` true (top −0.68),
  `crossings = [{"at": 12.0, "side": "ew", "width": 6.8, "wall_height": 6.08, "rise": R, "groin": false}]`
  (the trunk's profile in the arm's frame; it removes the arm floor over z −3.4..3.4).
  Snow `snow_height` 3.68 on both sides (top at +3.0, the trunk's height, so the drifts meet at the
  corners), `snow_ends` "n". The lower floor is below the drift line: lamp-lit, top-lit from the vault.
- **Snowfield (place.tscn):** the arm floor is below the ground, so the snowfield needs a **hole** over
  the hall: master x 73.3..85.7, z −24.2..−3.4 (edges under the glass sills; at the default origin
  (60, 0, −10) that is `Rect2(13.3, -14.2, 12.4, 20.8)`). Keep a flat area round it: x 69.5..89.5,
  z −28..−3.4.

## What the trunk must change
- **Galleries:** the west pair ends at x **73.5** (x 7.5..73.5, length 66), the east pair starts at
  **85.5** (85.5..151.5, length 66). Both at |z| 2.1..3.4 (1.3 deep), +3.4.
- **Gallery inner posts:** none needed nearer the centre than x 70.5 / 88.5. The ends at 73.5 / 85.5
  rest on my bridge columns at (73.5 + 1.25 = 74.75 and 84.25, ±2.2): 0.2 square, under the gallery ends.
- **Shelves (lower and gallery):** none inside x 73.5..85.5 on either wall (they may now run into the
  bay x 70.5..75.0 up to 73.5, and from 85.5). Inside the zone the south wall is dressed by me.
- **Snow, floor, columns:** unchanged. The trunk's south columns at x 75.0, 79.5, 84.0 stay; its north
  ones in 73.5..85.5 are removed by the crossing.

## Stair (horseshoe, S8)
Rise −0.68 → +3.4 = 4.08 = 24 × 0.17 per flight, two mirrored flights. Arc centre C = (79.5, ·, −13.2).
- **Legs:** `SteelStairs` origins (79.5 ± 3.0, −0.68, −9.28), no rotation (climb north), `rise` 2.38
  (14 × 0.17), `run` 3.92 (14 × 0.28), `width` 1.6, wood treads. Feet at z −9.28.
- **Curves:** `CurvedStairs` at (79.5, 1.53, −13.2), `inner_radius` 2.2, `width` 1.6, `rise` 1.87
  (11 × 0.17), `sweep` 75, rotation 0 for both: east flight `mirror` false, west flight `mirror` true. Their first tread
  (+1.70) is the legs' top landing; each turns inward and ends 15° short of due north at +3.4.
- Goings: inner edge 0.26, walking line (r 3.0) 0.36, outer 0.45. Inner-rail slope
  1.87 / (1.31 × 2.5) = 0.57 (kit limit 0.84): no guide walls.
- **Top landing:** the 30° wedge between the flights' tops (r 2.2..3.8) plus the strip to the mezzanine
  edge at z −17.0, at +3.4. Under it, the doorway (2.4 wide) into the low room.
- The U between the legs (x 77.3..81.7, z −15.4..−9.3) is part of the hall floor.

## Thresholds with the trunk
| id | joins | where | normal | clear | owner |
|---|---|---|---|---|---|
| T24a–d | galleries → bridge decks | x 73.5 (W) and 85.5 (E), z ±2.75 (|z| 2.1..3.4), +3.4 | ±X | 1.3 × open | bridge edge (centre); gallery decks end there (library) |
| T25 (new) | nave → steps down into the hall | x 73.5..85.5 at z −3.4, y 0 (top nosing) | −Z | shell opening 12 × 5.4 + groin; full height over x 75.0..84.0 (9 m), 3.0 under the decks at the sides | main crossing cut (library); steps (centre) |
| T27 | arm ↔ trunk groin | x 73.5..85.5 at z −3.4, y 0..7.95 | −Z | 12 × vault | trunk owns the groin |
| under-bridge passages | nave aisle under the two bridges | x 73.5..75.0 and 84.0..85.5 | ±X | 3.0 clear (underside +3.0); columns at |z| 2.2 (4.2 m between) | centre |

The nave aisle runs straight through the crossing at 0, under the two bridges. Inside the zone I lay a
dark timber inlay on the trunk floor (visual only, 0.02 thick, no collider).

## Materials
Darker and more wooden than the base, not a strong contrast: dark oiled oak floor and treads, timber
fascias and balustrade panels, wood handrails, warm-stained shelving with little white showing; white
steel only for columns, stair stringers and the vault. Lamps warm; storm light cold from above.
