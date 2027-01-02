# Charting, maps, blackboards and the library

Judged sheet: `places/arm-props-charting/_shots/20270101-214614-shots/sheet.png` (kept). Bench: `places/arm-props-charting`.

**The thread through all of it:** the occupant has surveyed one range twice, once by eye and once by magnetic field,
and the two do not agree. Brown is *seen*, violet is *felt*, red is a correction, yellow chalk is *felt* on a board.
A mountain called the Absentee is felt and not seen. Nobody is named anywhere.

## Placing them

- **Everything faces +Z.** Floor pieces: origin on the floor at base centre. Wall pieces: back on z = 0, y = 0 is the floor.
  Books: origin on the shelf surface, centred in x, spines at z = 0. Table-top pieces: origin on the table top.
- **The chart table is bigger than the block-out's drawing board**: it needs about 2.6 × 2.0 m with the stool.
- Solid pieces carry their own collision. Sheets, books and table-top pieces have none.
- Put a `ReflectionProbe` in the room, or the brass, steel and copper go black.
- Paper bleaches close under a strong lamp. The chart table and reading desk bring their own lamps, so keep pendants off them.
- Sizes are width × depth × top height in metres. Paths are relative to this folder.

## Chart loft

| scene | size | particular about it |
|---|---|---|
| `chart_table.tscn` | 2.53 × 1.33 × 1.74 | Two sheets of one range, SEEN (finished, under plate glass) and FELT (bare paper, being drawn). One rail carries a microscope over the left and a pen over the right, held exactly 1 m apart: the microscope is over flat ice while the pen draws a summit. The note says "Do not correct the right-hand sheet to please the left." A spline is held by four lead weights. Arm lamp included. |
| `rejected_maps_wall.tscn` | 3.09 wide, top 2.31 | Nine rejected sheets with red corrections, the largest struck through ("these are not hills, they are my own rounding"), red string, note cards, a calculation slip |
| `map_chest.tscn`, `map_chest_open.tscn` | 1.20 × .83 × .96 (open: 1.23 deep) | Hand-lettered drawers; the open one shows THE SAME GROUND, with a force map held flat on top |
| `chart_rack.tscn` | .77 × .46 × 1.10 | Rolled charts, tied and tagged |
| `hanging_maps.tscn` | 3.10 wide, top 2.03 | Three sheets clipped to an oak rail |
| `stereo_stand.tscn` | .72 × .52 × 1.30 | Mirror stereoscope over a pair of air photographs |
| `glass_relief.tscn` | 1.00 × .70 × 1.37 | Painted plaster range with eight glass plates above it, one felt contour to a plate. Walk round it: the two ranges line up only in places. 83k triangles, so use one |
| `ink_shelf.tscn` | 1.02 × .16, top 1.55 | Ghost Violet (and No. 2, "too pink"), Correction Red, Doubt ("dilute before use"); T-square and set square below |
| `copper_plate.tscn` | .87 × .42 × .08 | Table-top. Sheet 2 half engraved, mirror-wise, with burins and a proof |
| `slate_globe.tscn` | .85 × .85 × 1.36 | Slate globe with the lines of force chalked on, chalk left on the ring |
| `sheets/framed_NN_*`, `sheets/pinned_NN_*` | .96 / .91 wide, centred at 1.5 | Ten sheets, each framed or pinned: 01 seen, 02 felt, 03 difference, 04 force, 05 crossings, 06 needle, 07 wall, 08 valley, 09 horizon, 10 index |

## Blackboards (any work room)

One hand on all of them, with ghosts of earlier work. The physics follows `em/`.

| scene | size | particular about it |
|---|---|---|
| `board_lift.tscn` | 2.01 wide, top 2.78 | Nearly floor to ceiling. Current that quiets the centre also carries the ship; boxed twice. Pair with `library_steps.tscn` (.50 × .49 × 1.06) |
| `board_sash.tscn` | 2.48 × .17 × 2.86 | Two counterweighted boards: the halo's servo, the delay line. Coffee ring on the ledge |
| `board_rolling.tscn` | 2.07 × .69 × 2.02 | On castors, worked both sides: induction crossing a summit (+Z), focusing down to depth (−Z). Coffee ring |
| `board_two_ranges.tscn` | 2.90 wide, top 2.25 | The section, seen against felt. "Why does it agree at the Saddle?" |
| `board_skin.tscn` | 1.60 wide, top 2.13 | Waves in the skin current |
| `board_wiped.tscn` | 1.30 wide, top 2.05 | Everything wiped but "no." |
| `board_house.tscn` | .97 wide, top 1.89 | Domestic: bread, calm nights, "turn the mattress, Sunday". Galley or hall |
| `slate_hand.tscn` | .40 × .27 | Table-top slate |

## Library

| scene | size | particular about it |
|---|---|---|
| `reading_desk.tscn` | 1.57 × .78 × .85 | Green lamp, sketchbook with one page drawn and the facing one barely begun, reading list, glasses |
| `shelf_oak.tscn` | 1.04 × .30 × 2.28 | One bay. Shelf tops at .09 .44 .79 1.14 1.49 1.84 |
| `ladder_rail.tscn` | 3.04 wide, rail 2.30 | Spans three bays, .28 in front of the wall; includes the ladder, with a novel left on a step |
| `library_ladder.tscn` | .45 × .61 × 2.36 | The ladder alone |
| `card_index.tscn` | 1.02 × .78 × 1.24 | Three of twenty drawers are Ice. Pulled card: "Ice, sound of … like a door: no reference; like a cello: see Wind" |
| `atlas_stand.tscn` | .92 × .61 × 1.21 | Comparative heights of mountains, with one added by hand |
| `books/books_science`, `books_science_2`, `books_personal` | .86 / .55 / .73 wide | Runs of survey proceedings; what they read for pleasure. Invented titles, no authors |
| `books/journals_tied.tscn` | .18 × .25 × .13 | Bundle tied with string |

## Rebuilding

From `gen/`, with numpy, scipy, Pillow and pycairo: `python build2.py [name …]` writes meshes and scenes (2 s for all),
`python bench.py` the bench, and `python art.py [name …]`, `maps.py` and `boards.py` the art. Edit the generator, not the `.tscn`.
