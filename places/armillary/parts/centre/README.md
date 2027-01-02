# parts/centre: the Sun hall and the Deck ring

Architecture only: shells, floors, glazing, stairs, lamps, room tone. Bench: `places/arm-centre`.

Origin of both scenes = the Sun's centre, at Deck floor level. x east, z south, y up.
**Bearing** b = degrees clockwise from north, so a point is `(r sin b, y, -r cos b)`. Yaw `-b` makes a node's
-Z face outward; yaw `180 - b` makes it face the centre.

## Instancing

    [node name="Sun" instance=sun_hall.tscn]     at the origin, no rotation
    [node name="Deck" instance=deck.tscn]        at the origin, no rotation

- Use them together: the gangways belong to `deck.tscn` and meet the Sun's doors (bearings 150 and 285).
- Set `metadata/nav_partition = 2` on the place root and put the storm node in group `nav_skip`. Without the
  second, `walk` takes the storm's ground mesh for a surface inside the hall and finds no path on the curved stair.
- Positions are laid out by `make_scenes.py` (run from the repo root). It **overwrites** `sun_hall.tscn`,
  `deck.tscn` and `places/arm-centre/place.tscn`, so put furniture in other scenes.

## Furnishable floor: Deck (floor y = 0, all six rooms)

Inner wall at r 35.5. Outer limit for furniture: r 40.4 up to 0.6 m high, then the glass leans in:
r 40.4 at 0.9 m, 40.0 at 1.8 m, 39.8 at 2.1 m. Panelled outer bays (S) stop at r 39.6. Ceiling 2.5 m at the walls,
3.04 m at the crown. Keep a walking line about 1.2 m wide near r 38.

| room | bearings | middle (x, z) | length at r 38 | floor | inner wall |
|---|---|---|---|---|---|
| library | 102.5 to 167.5 | 26.9, 26.9 | 43 m | boards | oak panelling; gangway door at 150 |
| main desk | 42.5 to 102.5 | 36.2, -11.4 | 40 m | cork | steel with high windows, some oak |
| north gallery | -22.5 to 42.5 | 6.6, -37.4 | 43 m | cork, lino lane | leaning glass; Stores stair door at 10 |
| west gallery | 302.5 to 337.5 | -24.4, -29.1 | 23 m | cork, lino lane | leaning glass |
| kitchen | 222.5 to 302.5 | -37.7, 5.0 | 53 m | lino | steel, windows; gangway door at 285; high outer sill (0.95 m) for counters at 242.5 to 277.5 |
| coffee | 167.5 to 222.5 | -9.8, 36.7 | 36 m | cork | oak and windows; Long room stair door at 190 |

- In the two galleries the inner glass leans in too: usable from r 35.6 at the floor, 36.0 at 1.8 m.
- Walls are straight 5 degree facets, 3.1 m long at the inner wall and 3.5 m at the outer, with ribs at 2.5, 7.5,
  12.5 ... degrees. Centre furniture on multiples of 5 degrees and turn it to that bearing.
- Openings between rooms (centre r 37.7 to 37.8): 2.4 m at 102.5 and 167.5, 2.2 m at 222.5, 2.0 m at 42.5, 302.5, 337.5.
- Keep clear: 1.5 m in front of the doors at 10, 150, 190 and 285.
- Pendants hang at r 37.55, 7.5 degrees after the room's start and every 10 degrees from there.

## Furnishable floor: Sun hall (floor y = -4)

| zone | radius | notes |
|---|---|---|
| the plinth's slab | 0 to 1.5 | slate, left empty |
| clear floor | 1.56 to 7.7 | boards, brass lines for the three gimbal axes; keep open |
| cabinet ring | 7.75 to 9.72 | lino. The bench stands `rank_of_nine` here at r 8.81, bearings 20, 75, 130, 185, 335 |
| behind the ranks | 9.75 to 11.9 | cork; under the gallery, soffit about 3.7 m, lower toward the glass |

- Twelve columns (0.16 m, with colliders) at r 9.62, bearings 7.5, 37.5, 67.5 ...
- The curved stair fills r 7.84 to 9.28 from bearing 240 (top) to 290 (foot). Keep 290 to 310 clear.
- Gallery: y 0, r 9.5 to 12.45, walkway about 2.9 m; balcony in to r 7.6 at bearings 195 to 240. Small things only.
- The big lamp ring hangs at y 3.5, radius 3.7.

## Attachment points

| to | floor point in the doorway | facing out | floor y |
|---|---|---|---|
| Stores drum, door 0 | (9.661, 6.17, -38.646), r 39.835 | bearing 14.036 | 6.17 |
| Long room drum, door 0 | (-9.622, -9.17, 38.490), r 39.675 | bearing 194.036 | -9.17 |

Measured from the drum scenes with the drums at (9.68, 7.01, -38.72) and (-9.68, -7.01, 38.72). If their floors or
doors move, change the `stair(...)` calls in `make_scenes.py` and run `walk`. The drum's sill collider reaches 0.4 m
into the passage, so a rising stair needs `top_flat` (level floor at the top) of about 0.48, and then `top_lift` for headroom.

## Cost per frame

One run, 2027-01-01, ultra at 1920x1200, median ms. Includes the storm, both drum shells and five stand-in
computer ranks. Budget is 10 ms.

| hall, looking up | hall, across | gallery | gangway | library | desk | north | kitchen | outside |
|---|---|---|---|---|---|---|---|---|
| **11.3** | 9.8 | 9.3 | 8.5 | 6.7 | 6.9 | 6.6 | 6.8 | **10.7** |

The Deck rooms have about 3 ms left for furniture; the Sun hall has none. If it must come down, try `shadows` off on the
`Under*` pendants, and check what the ranks and drums cost. Neither was measured separately.

## Known limits

- The drums have no `StormShelter` or `Indoors` of their own: through their doorways you see snow blowing inside and
  bluish-white walls. The place that assembles them must add both.
- Bench depends on `props/sun/rank_of_nine.tscn` and `parts/drum/`; if either is mid-edit the bench fails to load.
- Above each drum door the wall between passage roof and door head is unlit and reads black.
- The galleries are dark on purpose (low lamps only) so the glass shows the storm.
- The passages are glass boxes with steel frames; outside the lit rooms they alias a little at medium quality.
- `walk` prints "Navigation region synchronization had 2 edge error(s)"; all 22 waypoints still pass.
