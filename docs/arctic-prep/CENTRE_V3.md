# Library centre v3 (2026-12-06)

Replaces CENTRE_V2.md (kept for history). Wing frame unless marked: wing = master − (79.5, 0, 0),
+X east, −Z north. Trunk: nave 6.8 wide (z ±3.4), galleries +3.4 at |z| 1.65..3.4 (v5; was 2.1), eaves +5.4,
rise 2.7, crown +8.1.

## Idea (the user's correction, 2026-12-06)
"The nave line is cut by the center room, so one has to walk up/down to get across... something
more like a mezzanine, ... interrupting the long line of the library with an area that is just a bit
more dedicated to livability." So the room sits **in the crossing, across the nave**, not off its side:

- Walking the nave at floor level you reach broad steps and go **down 0.68 m into a sunken living
  room** (sofa, armchairs, rug, record player, lamps) under a timber mezzanine, then up the same
  kind of steps on the far side, back to the library floor.
- At gallery level the four galleries end on that **mezzanine at +3.4**, which spans the crossing
  (12 × 6.8 m): a writing desk at its west rail looking down the west arm, a daybed at its east rail
  looking down the east arm, two chairs and a lamp between. You cross the library there too.
- The T's stem shrinks from 24 m to a **12 m wide, 11.6 m deep double-height glass wing** north of the
  nave, floor also at −0.68, holding the **horseshoe stair turned round** (it climbs south and its top
  landing is the mezzanine's north edge), a dining/writing table in the U of the stair, and at the
  north end a kitchen corner and a stove with an armchair.
- Darker timber throughout, warm lamps under a low timber ceiling: the one place in the 144 m of
  glass that is lived in. The lower glass of the wing and the nave's south wall in the room is below
  the drift line; it is covered with timber panelling to +3.0.

## v3.1: the cross (user, 2026-12-06: "the T cross on both sides not just one")
The cross-arm continues **south** of the nave too: a second 12 m glass arm, z 0..+12 (8.4 m clear south
of the nave line), floor at −0.68, opening straight off the living room where its panelled south wall
was. It is the quieter half of the living quarters: **dining table and kitchen** (counter along the
south end, the island, a stove whose flue rises through the roof), a music corner on the east side
(record cabinet, turntable). The living room loses its back wall: the sofa now stands free with its
back to the dining table, so you look past it down the length of the cross.
- The north arm keeps the stair and becomes the stair hall with books: shelves down both sides and a
  full shelf wall at its north end, the map chest and catalogue, the table in the U. Its stair soffits
  go warm mid oak (lighter than the treads) with a fill light under the landing, so from the living
  room you see lit timber rather than a black underside.
- **The mezzanine stays over the crossing only** (a platform in the middle of the cross, open to both
  arms): rails on its north edge (gap for the landing) and its whole south edge. Over it a **suspended
  timber canopy** (x ±4.8, z ±2.9, underside +6.25, hung on rods from the groin) with warm pendants
  under it; mezzanine Indoors daylight down to 0.18. It stops reading as a cold glass loft.
- Step-end parapets on both ends of both step blocks (their south ends now face the south arm's floor).
- Nothing lies south of the library at x 73.5..85.5 (MASTER_PLAN §1: walkable outdoors ends at x 45).

## Footprint (wing frame)
| piece | x | z | level | notes |
|---|---|---|---|---|
| centre zone | −6..6 | +12..−15 | | master 73.5..85.5 |
| south arm | −6..6 | 3.4..12 | −0.68 | dining, kitchen, music corner; arm GlassVault floor |
| west steps (4 × 0.17, going 0.45) | −6..−4.2 | −3.4..3.4 | 0 → −0.68 | Stairs, climbing west; top nosing at x −6 |
| east steps | 4.2..6 | −3.4..3.4 | 0 → −0.68 | climbing east; top nosing at x 6 |
| living pit | −4.2..4.2 | −3.4..3.4 | −0.68 | own floor (CSG, collision); 3.68 clear under the mezzanine |
| step-end parapets | ±(4.2..5.7) | −3.4 | top +0.9 | the steps' open north ends face the wing floor: a timber half-wall each |
| north wing | −6..6 | −3.4..−15 | −0.68 | arm GlassVault floor |
| mezzanine | −6..6 | −3.4..3.4 | +3.4 (slab 3.0..3.4) | four timber posts at (±4.2, ±2.2) |
| horseshoe | −3.8..3.8 | −3.4..−11.1 | −0.68 → +3.4 | §Stair |

Walking lines kept clear: pit z −3.4..−0.3 (W steps ↔ E steps ↔ wing), mezzanine strips |z| 1.65..3.4
(the galleries' lines), landing x −1..1 at z −3.4.

## Vaults
- **Trunk (`library`)**: crossing entry two-sided (v3.1)
  `{"at": 0.0, "side": "ew", "width": 12.0, "wall_height": 5.4, "rise": 2.7, "groin": true}`.
  **Floor removed over x −6..6** (see "Trunk changes").
- **Arm (`library_centre`)**: `GlassVault` origin (0, −0.68, −7.5), `length` 15 (z 0..−15), `width` 12,
  `wall_height` 6.08, `rise` 2.7 (crown +8.1, equal to the trunk), `end_s` open, `end_n` glazed,
  `has_floor` true, crossing `{"at": 7.5, "side": "ew", "width": 6.8, "wall_height": 6.08, "rise": 2.7,
  "groin": false}` (removes its floor over z −3.4..3.4; the pit floor there is mine). Snow 3.68 both
  sides and the north end.
- **South arm (`library_centre`, v3.1)**: `GlassVault` origin (0, −0.68, 6), `length` 12 (z 0..12), same
  profile, `end_n` open, `end_s` glazed, crossing `{"at": -6.0, "side": "ew", ...trunk profile, "groin":
  false}`, snow both sides and the south end.
- **Snowfield**: hole over the whole room, master x 73.3..85.7, **z −15.2..12.2** (the ground at 0 must
  not show inside the pit or either arm). Station / trunk dev place (origin (60, 0, −10) and (−19.5, 0, −10)
  respectively, same local values): `Rect2(13.3, -5.2, 12.4, 27.4)`; flat area x 69.5..89.5, z −19..16.

## Stair
The v2 horseshoe unchanged inside its node; the `Horseshoe` node gets `position (0, 0, −20.4)`,
`rotation_degrees (0, 180, 0)`. Arc centre C = (0, ·, −7.2); legs' feet at z −11.12 (x ±(2.2..3.8));
landing edge at z −3.4, +3.4. 24 risers of 0.17. Clear floor north of the feet: 3.9 m.

## Trunk changes (made in `places/as-library/gen_library.py`, regenerated; 2026-12-06)
1. `Vault`: `has_floor = false` (and no `floor_material`); two floor boxes instead, `FloorW`/`FloorE`
   (`CSGBox3D`, `lib_floor`, collision, `metadata/footstep = "wood"`, 0.2 thick, top at 0): x −72..−6 and
   6..72, z ±3.4.
2. Indoors bands: each band is clipped to |x| ≥ 6 (`CENTRE_GAL`), so the centre room's own boxes are the
   only ones there (Weather uses the first box that contains the camera, so overlaps were order-dependent).
3. Walk: new waypoint `LibWp601` at (0, −0.68, −1.6), between 511 and 701, so the 511 → 701 leg crosses
   the nave through the pit. Without it, Godot's pathfinder took the gallery and came down `LadderN`
   (x −24.75), which the navmesh treats as a ramp but the walk can't climb (latent before this change).
4. Dev place only: v2 centre stand-ins replaced (15 m arm, pit floor, two ramps standing in for the
   steps, mezzanine slab over the crossing, lamp, Indoors); its Snowfield gets
   `holes = [Rect2(13.3, -5.2, 12.4, 18.6)]`.
Nothing else: galleries still end at x ±6 and now land on the mezzanine, shelves stay out of x −6..6.
5. (v3.1) `CENTRE_CROSSING` side `"e"` → `"ew"`; dev stand-in gets the south arm; snowfield hole grows to
   `Rect2(13.3, -5.2, 12.4, 27.4)`.
The station place (`places/arctic-station/place.tscn`) needs the same snowfield hole (master x 73.3..85.7,
z −15.2..12.2) in place of the v2 hole.

## Thresholds with the trunk
| id | joins | where | notes |
|---|---|---|---|
| T24a–d | galleries → mezzanine | x ±6, |z| 1.65..3.4, +3.4 | mezzanine edge flush with the gallery decks |
| T25w / T25e | nave floor → steps down | x ±6, z −3.4..3.4, y 0 | top nosing on the zone line |
| T27 | arm ↔ trunk groin | z −3.4, x −6..6, y 0..8.1 | trunk owns the groin |
| T27s | south arm ↔ trunk groin | z +3.4, x −6..6, y 0..8.1 | trunk owns the groin |

## Materials
Hall/arms family (match the trunk): `lib_floor` floors and steps, `lib_fascia` fascias, rails, stair,
`lib_oak` shelves, `lib_glass`, `lib_snow`. The lived-in parts depart warmer: `lc_wood_mid` panelling,
furniture and the mezzanine soffit boards, `lc_dark_timber` battens and posts, rugs and wool.

## v5 interface and furnishing (2026-12-06)
- **Gallery edge 1.65.** The trunk's galleries are 1.75 deep (|z| 1.65..3.4) and sit on full-height double cases
  (nave face |z| 1.67, aisle face 2.17, floor to +3.2) with a back aisle |z| 2.17..3.08 along the glass. The mezzanine's
  west/east rails now run z −1.65..1.65 (3.3 m) and its end fascias are 3.3 long, so the deck edge meets the gallery
  edge. The nave arrives at the steps as a 3.34 m canyon of books that opens at x ±6 onto the top nosing.
- **Back aisles open into the room.** They reach x ±6 on the step tops (|z| 2.17..3.08), clear of the step-end parapets
  (|z| 3.45) and the mezzanine posts (|z| 3.25), so you can come down the aisle and step straight down into the room.
  No trunk change was needed.
- **Furniture:** the shared Mission set replaces every armless cream armchair, plywood chair and thin-legged table:
  walnut reading tables at the dining place (5 chairs), the stair-hall table (2) and the mezzanine writing table (1);
  walnut Morris armchairs flank the coffee table; oak Morris chairs at the mezzanine low table (now a chunky
  dark-timber trestle) and in the music corner. The props carry their own collision.
- **Palette:** carpet → brown madder (Carpet004 × 0.58, 0.36, 0.27); `lc_wood_mid` panelling → cooler mid walnut
  (× 0.72, 0.60, 0.52). The rust sofa stays as the one red accent.
- **Perf:** one shadowed light in the room (the living pendant); the canopy has 5 ribs; `Panelling` and the canopy are
  `CSGCombiner3D`s (one mesh each). Intel, storm: StairFoot 34 ms, Mezz 39 ms (were 67, 75), all views 26–42 ms.
