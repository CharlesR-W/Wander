# Furniture: desks, library, seating, a bed, frames, lamps

39 scenes, bench `places/arm-props-furniture/` (judged run: `places/arm-props-furniture/_shots/20270101-223157-shots`). All are in `props/INDEX.md` too.

- **Front faces +Z.** Origin is on the floor at the footprint centre, except where the last column says otherwise.
- Sizes are width × depth × height in metres. Triangles leave out scenes placed inside (telescope, maps, book sets).
- **Over 15k triangles on purpose:** the main desk, sofa, dresser, bed, coat rail and wing chair are the ones to look at closely. The drum table, the inner bookcase and the window seat are slightly over.
- **Overlap:** `props/fittings/` also has a lectern, picture, blackboard and standard lamps, `map_frame` and `board_feet`. Choose one set for each room.
- Brass and glass need a `ReflectionProbe` in the room.

| scene | size | triangles | own lights | where it goes | what it is | placement |
|---|---|---|---|---|---|---|
| `sofa` | 2.21 × 0.89 × 0.79 | 31,492 | – | Deck, library (102.5–167.5°), facing the glass. | Buttoned oxblood leather sofa, worn to tan where the arms are leaned on; one end is slept at. | – |
| `armchair_wing` | 0.83 × 0.86 × 1.15 | 19,456 | – | Deck, library, beside `lamp_tripod` and `side_table`. | Green leather wing chair for reading, worn arms, a pressed linen antimacassar. | – |
| `armchair_campaign` | 0.65 × 0.70 × 0.93 | 9,800 | – | Deck library or Helm; light enough to have been moved. | Campaign chair: turned oak, saddle leather slings and arm straps, brass pins; takes apart. | – |
| `settle` | 1.58 × 0.57 × 1.43 | 12,232 | – | Deck or a landing. | High-backed oak settle, box seat; a horizon is cut along its top rail. | – |
| `bench_plain` | 1.62 × 0.32 × 0.48 | 4,552 | – | Landings, Deck, Long. | Plain plank bench, through-wedged tenons, a tusked stretcher; gloves left on it. | – |
| `window_seat` | 3.20 × 0.68 × 0.62 | 15,402 | – | Deck, under the outer glass. | Window seat for under the outer glass, three lockers, mitred ends so a run follows the ring. | A run follows the ring: turn 5° per piece. |
| `stool_drafting` | 0.36 × 0.36 × 0.68 | 5,590 | – | Chart loft, blackboards. | Revolving drafting stool: turned legs, brass foot ring, screw, green leather seat. | – |
| `car_seat` | 0.67 × 0.67 × 0.88 | 12,138 | – | The glazed cars. | Fixed seat for the small glazed car: bolted pedestal, channelled leather, lap strap. | Bolted down; faces +Z. |
| `footstool` | 0.57 × 0.70 × 0.37 | 8,640 | – | With `armchair_wing` or the sofa. | Buttoned footstool, two heel-worn places, slippers in front. | – |
| `desk_chair` | 0.71 × 0.59 × 0.83 | 10,624 | – | Main desk, on its +Z side, turned 180°. | Captain's swivel chair for the main desk, green leather, arms rubbed bare. | – |
| `lamp_desk_partners` | 0.58 × 0.32 × 0.48 | 3,288 | 1 omni, 2 spot | Any large desk. | Two-shade brass and green desk lamp for a desk worked from both sides, by one person. | Origin under the base: place at desk-top height. |
| `lamp_picture` | 0.48 × 0.25 × 0.24 | 1,536 | 1 omni, 1 spot | Over framed sheets. | Brass picture lamp on two thin arms; hangs over a frame and lights down it. | Wall piece, back at z = 0. Put it at the height of the frame's top, about 2.05 m. |
| `lamp_blackboard` | 1.60 × 0.49 × 0.79 | 3,816 | 1 omni, 2 spot | Over any blackboard, wall or easel. | Long shaded strip on two brass arms, clamped to a blackboard's top edge. | Clamps to the board's top edge: same x, z and yaw as the board, y = its top (2.13 m for `board_skin`). |
| `lamp_standard` | 0.58 × 0.51 × 1.75 | 3,730 | 1 omni, 1 spot (shadow) | Deck library, beside the sofa. | Standard lamp: mahogany column, fringed parchment shade, a tag for the day its bulb was changed. | – |
| `lamp_tripod` | 0.59 × 0.96 × 1.67 | 5,900 | 1 omni, 1 spot (shadow) | Beside the wing chair. | Reading lamp made from a spare theodolite tripod; its plumb bob still hangs where the instrument stood. | – |
| `desk_main` | 2.43 × 2.19 × 1.00 | 30,590 | – | Deck, main desk (45–100°). | The main desk: partner's desk in oak with a return; a drawer for each month, one for NOT YET; a brass metre let into the front edge. | Sitter at +Z; the return is on their right. Use this or the dressed one. |
| `desk_main_dressed` | 2.43 × 2.19 × 1.00 | 40,220 | – | Deck, main desk (45–100°). | The main desk in use: the sheet being drawn held under a spline by lead ducks, coffee, spectacles, the day book, waste paper. | [E] **Once in the ship.** Contains `desk_main`: about 40k in all. |
| `table_reading_long` | 2.60 × 1.02 × 0.98 | 8,206 | two desk lamps | Deck, library, along the ring. | Oak refectory table, its stretcher held by wedges; butterfly keys across a board that moved; a book trough down the middle. | Includes two `desk_brass` lamps. |
| `table_reading_drum` | 1.25 × 1.25 × 0.84 | 16,706 | – | Deck, library, or a drum's widest terrace. | Octagonal mahogany drum table, ox-blood leather; a drawer for each compass point, books in the niches between. | Stand clear on all sides. |
| `bookcase_ring_inner` | 3.02 × 0.62 × 2.26 | 16,590 | – | Deck, inner wall, r 35.5. | Bookcase for one 5-degree facet of a ring's inner wall: cupboards, a ledge to read at, four shelves with brass bars against the tilt. | Back at z = 0, against the wall. One per 5° facet, centred between ribs; neighbours meet. |
| `bookcase_ring_outer` | 3.36 × 0.38 × 0.60 | 6,532 | – | Deck, outer wall, r 40.4, under the glass. | Low case for a facet of the outer wall, under the glass: books, flat sheets by quadrant, a top to lean on. | Back at z = 0, against the wall. One per 5° facet. |
| `bookcase_ring_post` | 0.17 × 0.48 × 2.26 | 1,134 | – | Between two `bookcase_ring_inner`, on the rib. | Pilaster that closes the wedge over a rib between two inner bookcases; the loans list hangs on it. | Back at z = 0, against the wall. |
| `bookcase_revolving` | 0.72 × 0.72 × 0.98 | 8,370 | – | By an armchair. | Revolving bookcase, left part-turned; leather top, slatted corners, a novel face down. | – |
| `lectern` | 0.60 × 0.56 × 1.43 | 7,536 | 1 omni, 1 spot | Long room, before the one chair. | Lectern: the audience reads a brass plate, the speaker has a lamp, a glass of water, a watch and the minutes. | Audience at +Z, speaker at −Z. |
| `display_frame` | 3.22 × 0.80 × 2.13 | 5,556 | – | Anywhere a wide sheet is wanted off the wall. | Empty frame for sheets up to 3.1 m wide; one clip still holds the corner of whatever was taken down in a hurry. | Hang a wall piece at the same position and yaw. |
| `display_frame_maps` | 3.22 × 0.80 × 2.15 | 5,028 | – | Deck or Chart loft. | The three hanging sheets on wheels: the wall map that can be walked round. | Contains `charting/hanging_maps`; don't place both. |
| `display_frame_rejected` | 3.22 × 0.80 × 2.43 | 4,436 | – | Chart loft or Deck. | Cork-faced frame carrying the nine rejected sheets; the back is labelled as well. | Contains `charting/rejected_maps_wall`; don't place both. |
| `display_frame_drying` | 3.22 × 0.80 × 2.11 | 4,696 | – | Deck kitchen or Chart loft. | The drying line on wheels, an enamel drip tray under the prints. | Contains `instruments/drying_line`; don't place both. |
| `easel_wide` | 2.33 × 0.82 × 2.33 | 3,432 | – | Under `charting/board_two_ranges`. | Two oak trestles and a stretcher: feet for the 2.9 m blackboard. | Same position and yaw as the board. |
| `easel_mid` | 1.53 × 0.90 × 2.25 | 3,344 | – | Under `charting/board_skin`. | A-frame easel with a pegged ledge, for the 1.6 m blackboard. | Same position and yaw as the board; the third leg needs 0.8 m behind. |
| `easel_small` | 1.04 × 0.72 × 2.16 | 3,908 | – | Under `board_wiped` or `board_house`. | Crank-up studio easel in mahogany, for the small blackboards. | Same position and yaw as the board. Made for `board_wiped`; raise `board_house` by 0.07 m so that it sits on the ledge. |
| `coat_rail` | 1.54 × 0.36 × 1.93 | 20,696 | – | Helm, terrace 1. | Coat rail for the way out: greatcoat, hat, scarf, boots, and six labelled hooks for one wearer. | Back at z = 0, against the wall. |
| `kitchen_dresser` | 1.54 × 0.59 × 2.08 | 25,664 | – | Deck, kitchen (222.5–302.5°). | Painted kitchen dresser: blue-ringed plates in a rack with one gap, cups on hooks, a loaf, the open knife drawer. | Back at z = 0, against the wall. |
| `bed_deck_settle` | 2.79 × 1.31 × 1.55 | 23,708 | 1 omni, 1 spot (shadow) | Deck, under the glass, back to the outer wall. | Bed for the ring room: a canvas bedroll on an oak spindle settle, telescope at the foot, lamp, swing shelf and tonight's stars. | [E] **Once in the ship.** Contains `personal/telescope`, which aims −Z. |
| `coffee_drip` | 0.48 × 0.40 × 1.57 | 12,986 | – | Long room or Deck kitchen. | The eighth coffee: a cold-drip tower of laboratory glass, one drop a second, used to check the chronometer. | [E] The drops fall by script, one a second. |
| `side_table` | 0.51 × 0.54 × 0.72 | 5,766 | – | By any chair. | Piecrust tilt-top table for the arm of a chair, two books and a cup. | – |
| `folding_screen` | 1.67 × 0.37 × 1.76 | 2,332 | – | Deck, by the bed. | Three-leaf screen papered with superseded charts, a necktie over the last leaf. | – |
| `umbrella_stand` | 0.38 × 0.29 × 1.62 | 3,970 | – | By a landing door or the coat rail. | Stand for two ranging poles, a stick, a roll of chart, and an umbrella last used on day 1. | – |
| `supper_trolley` | 0.86 × 0.45 × 0.90 | 8,466 | – | Deck, between the kitchen and the library. | Two-tier supper trolley: one plate under a cover, one glass, a napkin in its ring, a card about dress. | – |

## Rebuilding

From the repo root: `gen/make_mats.py` (needs numpy, pillow), `gen/make.py [names]` (numpy, numba), `python3 gen/bench.py [names]`, `gen/docs.py`.
`seating, desks, library, lamps, displays, home` hold the pieces; `fkit.py` holds the joinery, upholstery and wear helpers.
