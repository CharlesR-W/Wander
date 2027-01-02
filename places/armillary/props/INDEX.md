# Every prop, in one table

264 scenes in eight folders, under `res://places/armillary/props/`; add `.tscn`. Where each goes: [ALLOCATION.md](ALLOCATION.md). Wording problems: [AUDIT.md](AUDIT.md).

**How to read it**
- **Size** is width (x) × depth (z) × height (y) in metres, measured from the scenes themselves on 2027-01-01, chairs, lamps and cords included. Where a README gives a smaller figure, this one is right.
- **Front** is the scene's own axis that faces the viewer. To face a wall piece into the room, turn that axis away from the wall. `rest` and `sun` face −Z; `charting`, `instruments`, `stores`, `personal`, `fittings` and `furniture` face +Z.
- **Origin** is on the floor at the base centre unless the last column says otherwise.
- **Own lights** are already in the scene. "(shadow)" means at least one casts shadows; Sun bays and `core_memory` have `lit` to turn theirs off.
- **Triangles** are of the armillary meshes only (library models inside a scene are not counted). **Bold** is 30k or more: no more than two or three in one view.
- **Probe**: brass, steel, copper or glass that looks dead without a `ReflectionProbe` in the room. **[E]**: has a note to read, so leave standing room in front.

**Rules for all of them**
- Everything needs a level floor. Every terrace and tower floor in the ship is level; never stand a piece on a stair, a ramp or a gangway.
- Green enamel goes nearly black away from a lamp.
- In a drum, furniture stays inside radius 3.5 m, leaves the window-slot side clear above 0.9 m, and leaves 0.9 m at stair heads, stair feet and doors. Drum walls curve, so tall flat pieces go on the risers between terraces.


## Sun: machine bays and instruments of the centre (21)

| scene | what it is | w × d × h (m) | front | own lights | triangles | placement |
|---|---|---|---|---|---|---|
| `sun/bay_arithmetic` | Six tiers of shouldered valves behind a glazed door. | 0.84 × 0.66 × 2.48 | −Z | 1 omni | 19k | – |
| `sun/bay_arithmetic_open` | Door open with its circuit diagram hung inside, one chassis out on runners and tipped to show the wiring. | 0.84 × 1.05 × 2.48 | −Z | 1 omni | 20k | – |
| `sun/bay_focus` | A field of small dials over a row of large valves. | 0.84 × 0.65 × 2.48 | −Z | 1 omni | 12k | – |
| `sun/bay_patch` | Plugboard with hanging cloth cords, valves above and below. | 0.84 × 0.71 × 2.48 | −Z | 2 omni | 20k | – |
| `sun/bay_power` | Slate board with knife switches; a mercury-arc rectifier glowing blue. The one cold light: use it once. | 0.84 × 0.90 × 2.48 | −Z | 1 omni | 10k | **Once in the ship**: the only cold light; already inside rank_of_nine. |
| `sun/bay_register` | Twelve tiers of small valves. | 0.84 × 0.66 × 2.48 | −Z | 1 omni | 9k | – |
| `sun/comparator` | Two lit maps side by side, WHAT IS THERE and THE GHOST, with a BLINK lever. | 1.16 × 0.62 × 1.52 | −Z | 2 omni | 5k | – |
| `sun/console` | Control console: three scopes, depth-of-focus dial, Halo handwheel marked SLOWLY, log, cup, slide rule. | 3.02 × 1.32 × 1.25 | −Z | 1 omni, 1 spot (shadow) | 24k | – |
| `sun/core_memory` | 32 x 32 real cores on copper wires, with the sense wire on the diagonal. | 0.96 × 0.62 × 2.06 | −Z | 1 omni | 10k | Probe. |
| `sun/drum_store` | Copper-coloured drum turning under a row of heads in a glass case. | 1.06 × 0.72 × 1.41 | −Z | 1 omni | 16k | Probe. |
| `sun/iron_tray_stand` | Stand where keys, watch and knife are left. | 0.39 × 0.42 × 0.76 | −Z | – | 3k | Outside the no-iron ring. |
| `sun/loop_recorder` | Four pens on moving paper. | 0.66 × 0.58 × 1.47 | −Z | 1 omni | 4k | – |
| `sun/model_pedestal` | Plinth. | 0.44 × 0.44 × 0.93 | any | – | <1k | – |
| `sun/operator_chair` | Oak and leather swivel chair. | 0.55 × 0.56 × 0.81 | −Z | – | 3k | – |
| `sun/plotting_tables` | Two plotters drawing the optical and magnetic maps of the same ground. | 3.50 × 1.44 × 1.26 | −Z | – | 9k | – |
| `sun/rank_of_nine` | Ready-made curved rank of nine machine bays, 8.5 m radius; includes the open bay and the blue-lit power bay. | 7.79 × 1.69 × 2.48 | −Z | 10 omni | **139k** | Use once, and no other bay_power with it. |
| `sun/ship_model` | The ship in miniature, 1:512; the Halo can turn. | 0.54 × 0.56 × 0.56 | −Z | – | 8k | Table-top or shelf: origin on the surface. On model_pedestal at y .928. Probe. |
| `sun/spare_valves` | Boxed and loose valves; the bottom row are dead ones kept with handwritten labels. | 1.20 × 0.38 × 1.94 | −Z | – | 4k | – |
| `sun/still_point` | Needle on a fibre under a bell jar, lamp and scale, card of zeros; brass ring in the floor. | 2.61 × 2.74 × 1.53 | −Z | 1 spot (shadow) | 6k | Dead centre of the Sun; nothing iron inside the ring. Use once. Probe. |
| `sun/tape_unit` | Reels run 7 s, wait 3 s; tape loops in the columns. | 0.82 × 0.70 × 1.98 | −Z | 1 omni | 5k | – |
| `sun/teleprinter` | Readable printout running over the back into a basket. | 0.65 × 0.98 × 1.32 | −Z | – | 6k | – |

## Charting: maps, blackboards, library (50)

| scene | what it is | w × d × h (m) | front | own lights | triangles | placement |
|---|---|---|---|---|---|---|
| `charting/atlas_stand` | Atlas open at the comparative heights of mountains, one added by hand. | 0.92 × 0.61 × 1.21 | +Z | – | 1k | – |
| `charting/board_house` | Domestic blackboard: bread, calm nights, "say something aloud today". | 0.97 × 0.09 × 0.92 | +Z | – | <1k | **Wall**, placed at y = 0 on the floor line; occupies 0.96 to 1.88 m up. |
| `charting/board_lift` | Blackboard: the current that quiets the centre also carries the ship; boxed twice. | 2.01 × 0.09 × 2.73 | +Z | – | 1k | **Wall**, placed at y = 0 on the floor line; occupies 0.04 to 2.77 m up. Needs 2.8 m of wall. |
| `charting/board_rolling` | Blackboard on castors, written on both sides: induction over a summit (+Z), focusing at depth (−Z). | 2.07 × 0.69 × 2.02 | both | – | 2k | – |
| `charting/board_sash` | Two counterweighted blackboards: the Halo servo and the delay line. | 2.48 × 0.17 × 2.86 | +Z | – | 2k | Against a wall: back at z = 0, stands on the floor. Needs 2.9 m of wall. |
| `charting/board_skin` | Blackboard: waves in the skin current. | 1.60 × 0.09 × 1.12 | +Z | – | <1k | **Wall**, placed at y = 0 on the floor line; occupies 1.01 to 2.13 m up. |
| `charting/board_two_ranges` | Blackboard: the section, seen against felt. "Why does it agree at the Saddle?" | 2.90 × 0.09 × 1.27 | +Z | – | <1k | **Wall**, placed at y = 0 on the floor line; occupies 0.97 to 2.24 m up. |
| `charting/board_wiped` | Blackboard wiped clean but for "no." | 1.30 × 0.09 × 1.02 | +Z | – | <1k | **Wall**, placed at y = 0 on the floor line; occupies 1.03 to 2.05 m up. |
| `charting/books/books_personal` | Run of books read for pleasure. | 0.73 × 0.19 × 0.24 | +Z | – | 1k | Table-top or shelf: origin on the surface. |
| `charting/books/books_science` | Run of survey proceedings. | 0.86 × 0.20 × 0.27 | +Z | – | <1k | Table-top or shelf: origin on the surface. |
| `charting/books/books_science_2` | Shorter run of survey proceedings. | 0.55 × 0.23 × 0.27 | +Z | – | <1k | Table-top or shelf: origin on the surface. |
| `charting/books/journals_tied` | Journals tied in a bundle with string. | 0.19 × 0.25 × 0.13 | +Z | – | 2k | Table-top or shelf: origin on the surface. |
| `charting/card_index` | Twenty-drawer card index, three drawers of them Ice; one card pulled. | 1.02 × 0.78 × 1.24 | +Z | – | 5k | – |
| `charting/chart_rack` | Rolled charts, tied and tagged. | 0.77 × 0.46 × 1.10 | +Z | – | 6k | – |
| `charting/chart_table` | The drawing table: two sheets of one range, SEEN (finished) and FELT (being drawn); a microscope and a pen held 1 m apart on one rail; arm lamp; stool. | 2.53 × 1.33 × 1.74 | +Z | 1 spot (shadow) | 17k | Keep pendants off it: it has its own lamp. Walk round all sides. |
| `charting/copper_plate` | Copper map plate half engraved in mirror writing, with burins and a proof. | 0.91 × 0.47 × 0.09 | +Z | – | 3k | Table-top or shelf: origin on the surface. Probe. |
| `charting/glass_relief` | Painted plaster range under eight glass plates, one felt contour to a plate; the two ranges line up only from some places. | 1.00 × 0.70 × 1.37 | all round | – | **83k** | Use once. Room to walk round. |
| `charting/hanging_maps` | Three sheets clipped to an oak rail. | 3.10 × 0.11 × 0.74 | +Z | – | 4k | **Wall**, placed at y = 0 on the floor line; occupies 1.29 to 2.03 m up. |
| `charting/ink_shelf` | Ink bottles (Ghost Violet, Correction Red, Doubt); T-square and set square below. | 1.02 × 0.16 × 1.01 | +Z | – | 5k | **Wall**, placed at y = 0 on the floor line; occupies 0.54 to 1.55 m up. |
| `charting/ladder_rail` | Brass rail across three shelf bays with its ladder, a novel left on a step. | 3.04 × 0.66 × 2.36 | +Z | – | 4k | Against a wall: back at z = 0, stands on the floor. Spans three shelf_oak; stands .28 off the wall. |
| `charting/library_ladder` | The library ladder alone. | 0.45 × 0.61 × 2.36 | +Z | – | 3k | – |
| `charting/library_steps` | Small oak library steps; pair with a tall board or shelf. | 0.50 × 0.49 × 1.06 | +Z | – | <1k | – |
| `charting/map_chest` | Plan chest, hand-lettered drawers, shut. | 1.20 × 0.83 × 0.96 | +Z | – | 5k | Near-double of `map_chest_open`: use one. |
| `charting/map_chest_open` | The same chest, one drawer open on THE SAME GROUND with a force map held flat on top. | 1.20 × 1.23 × 1.03 | +Z | – | 8k | – |
| `charting/reading_desk` | Small desk: green lamp, sketchbook, reading list, spectacles. | 1.57 × 0.78 × 1.25 | +Z | 1 spot (shadow) | 6k | Keep pendants off it: it has its own lamp. |
| `charting/rejected_maps_wall` | Nine rejected map sheets with red corrections, string and note cards. | 3.09 × 0.09 × 1.66 | +Z | – | 9k | **Wall**, placed at y = 0 on the floor line; occupies 0.65 to 2.31 m up. |
| `charting/shelf_oak` | One bay of bookshelf, empty: fill with books/. Shelf tops at .09 .44 .79 1.14 1.49 1.84. | 1.04 × 0.30 × 2.28 | +Z | – | <1k | Against a wall: back at z = 0, stands on the floor. |
| `charting/slate_globe` | Slate globe with the lines of force chalked on, chalk left on the ring. | 0.85 × 0.85 × 1.36 | all round | – | 8k | – |
| `charting/slate_hand` | Hand slate with chalk. | 0.40 × 0.27 × 0.03 | +Z | – | <1k | Table-top or shelf: origin on the surface. |
| `charting/stereo_stand` | Mirror stereoscope over a pair of air photographs. | 0.72 × 0.52 × 1.30 | +Z | – | 2k | – |
| `charting/sheets/framed_01_seen` | Framed map, sheet 1, "The range as seen". | 0.96 × 0.03 × 0.70 | +Z | – | <1k | **Wall**, placed at y = 0 on the floor line; occupies 1.15 to 1.85 m up. Same sheet as its pinned twin: hang one of the two. |
| `charting/sheets/framed_02_felt` | Framed map, sheet 2, "The range as felt". | 0.96 × 0.03 × 0.70 | +Z | – | <1k | **Wall**, placed at y = 0 on the floor line; occupies 1.15 to 1.85 m up. Same sheet as its pinned twin: hang one of the two. |
| `charting/sheets/framed_03_difference` | Framed map, sheet 3, "The difference". | 0.96 × 0.03 × 0.70 | +Z | – | <1k | **Wall**, placed at y = 0 on the floor line; occupies 1.15 to 1.85 m up. Same sheet as its pinned twin: hang one of the two. |
| `charting/sheets/framed_04_force` | Framed map, sheet 4, "Lines of equal force". | 0.96 × 0.03 × 0.70 | +Z | – | <1k | **Wall**, placed at y = 0 on the floor line; occupies 1.15 to 1.85 m up. Same sheet as its pinned twin: hang one of the two. |
| `charting/sheets/framed_05_crossings` | Framed map, sheet 5, the survey lines over the Absentee. | 0.96 × 0.03 × 0.70 | +Z | – | <1k | **Wall**, placed at y = 0 on the floor line; occupies 1.15 to 1.85 m up. Same sheet as its pinned twin: hang one of the two. |
| `charting/sheets/framed_06_needle` | Framed map, sheet 6, "How the needle lies". | 0.96 × 0.03 × 0.70 | +Z | – | <1k | **Wall**, placed at y = 0 on the floor line; occupies 1.15 to 1.85 m up. Same sheet as its pinned twin: hang one of the two. |
| `charting/sheets/framed_07_wall` | Framed map, sheet 7, "The Anvil wall"; hang beside 8. | 0.96 × 0.03 × 0.70 | +Z | – | <1k | **Wall**, placed at y = 0 on the floor line; occupies 1.15 to 1.85 m up. Same sheet as its pinned twin: hang one of the two. |
| `charting/sheets/framed_08_valley` | Framed map, sheet 8, "The same ground": by the magnet, a valley; hang beside 7. | 0.96 × 0.03 × 0.70 | +Z | – | <1k | **Wall**, placed at y = 0 on the floor line; occupies 1.15 to 1.85 m up. Same sheet as its pinned twin: hang one of the two. |
| `charting/sheets/framed_09_horizon` | Framed map, sheet 9, "The northern horizon, twice". | 0.96 × 0.03 × 0.70 | +Z | – | <1k | **Wall**, placed at y = 0 on the floor line; occupies 1.15 to 1.85 m up. Same sheet as its pinned twin: hang one of the two. |
| `charting/sheets/framed_10_index` | Framed map, sheet 10, index of lines, "Where I have been". | 0.96 × 0.03 × 0.70 | +Z | – | <1k | **Wall**, placed at y = 0 on the floor line; occupies 1.15 to 1.85 m up. Same sheet as its pinned twin: hang one of the two. |
| `charting/sheets/pinned_01_seen` | Pinned map, sheet 1, "The range as seen". | 0.91 × 0.03 × 0.65 | +Z | – | <1k | **Wall**, placed at y = 0 on the floor line; occupies 1.17 to 1.82 m up. Same sheet as its framed twin: hang one of the two. |
| `charting/sheets/pinned_02_felt` | Pinned map, sheet 2, "The range as felt". | 0.91 × 0.04 × 0.65 | +Z | – | <1k | **Wall**, placed at y = 0 on the floor line; occupies 1.17 to 1.82 m up. Same sheet as its framed twin: hang one of the two. |
| `charting/sheets/pinned_03_difference` | Pinned map, sheet 3, "The difference". | 0.91 × 0.02 × 0.65 | +Z | – | <1k | **Wall**, placed at y = 0 on the floor line; occupies 1.18 to 1.83 m up. Same sheet as its framed twin: hang one of the two. |
| `charting/sheets/pinned_04_force` | Pinned map, sheet 4, "Lines of equal force". | 0.91 × 0.02 × 0.65 | +Z | – | <1k | **Wall**, placed at y = 0 on the floor line; occupies 1.18 to 1.83 m up. Same sheet as its framed twin: hang one of the two. |
| `charting/sheets/pinned_05_crossings` | Pinned map, sheet 5, the survey lines over the Absentee. | 0.90 × 0.03 × 0.64 | +Z | – | <1k | **Wall**, placed at y = 0 on the floor line; occupies 1.18 to 1.82 m up. Same sheet as its framed twin: hang one of the two. |
| `charting/sheets/pinned_06_needle` | Pinned map, sheet 6, "How the needle lies". | 0.91 × 0.03 × 0.65 | +Z | – | <1k | **Wall**, placed at y = 0 on the floor line; occupies 1.18 to 1.83 m up. Same sheet as its framed twin: hang one of the two. |
| `charting/sheets/pinned_07_wall` | Pinned map, sheet 7, "The Anvil wall"; hang beside 8. | 0.90 × 0.03 × 0.65 | +Z | – | <1k | **Wall**, placed at y = 0 on the floor line; occupies 1.18 to 1.83 m up. Same sheet as its framed twin: hang one of the two. |
| `charting/sheets/pinned_08_valley` | Pinned map, sheet 8, "The same ground": by the magnet, a valley; hang beside 7. | 0.91 × 0.04 × 0.65 | +Z | – | <1k | **Wall**, placed at y = 0 on the floor line; occupies 1.18 to 1.83 m up. Same sheet as its framed twin: hang one of the two. |
| `charting/sheets/pinned_09_horizon` | Pinned map, sheet 9, "The northern horizon, twice". | 0.90 × 0.01 × 0.64 | +Z | – | <1k | **Wall**, placed at y = 0 on the floor line; occupies 1.18 to 1.82 m up. Same sheet as its framed twin: hang one of the two. |
| `charting/sheets/pinned_10_index` | Pinned map, sheet 10, index of lines, "Where I have been". | 0.90 × 0.02 × 0.64 | +Z | – | <1k | **Wall**, placed at y = 0 on the floor line; occupies 1.18 to 1.82 m up. Same sheet as its framed twin: hang one of the two. |

## Instruments: survey, magnetic, listening (25)

| scene | what it is | w × d × h (m) | front | own lights | triangles | placement |
|---|---|---|---|---|---|---|
| `instruments/barograph` | Barograph in a bevelled oak and glass case: stacked aneroid capsules, a long pen arm, a week on the drum, and the fall that has not stopped since Thursday. Table-top. | 0.36 × 0.22 × 0.21 | +Z | – | 3k | Table-top or shelf: origin on the surface. Near-double of `stores/barograph`: use one. Probe. |
| `instruments/cabinet_speaker` | Corner-rounded oak loudspeaker cabinet with a woven grille; a saucer has lived on top of it. For the near field. | 0.75 × 0.48 × 1.14 | +Z | – | 2k | – |
| `instruments/darkroom_corner` | Darkroom corner under a ruby lamp: enlarger, three enamel trays with a summit coming up in the first, tongs, bottles, a clock, a blackout curtain on a rail. | 1.94 × 1.34 × 2.10 | +Z | 1 omni, 1 spot (shadow) | **34k** | Turn white lamps nearby down. [E]. |
| `instruments/dip_circle` | Dip circle: a needle free to point straight into the Earth, in a glazed brass drum over a divided circle. This far north it stands almost upright. Table-top. | 0.25 × 0.22 × 0.36 | +Z | – | 5k | Table-top or shelf: origin on the surface. Probe. |
| `instruments/drum_recorder` | Slow drum recorder under glass: one turn an hour, a day to a sheet; tonight's strikes ring down round the cylinder. On an oak cabinet of past sheets. | 0.76 × 0.50 × 1.19 | +Z | – | 5k | Probe. |
| `instruments/drying_line` | Line of drying summit prints; on each clean sky the missing summit is drawn in red. | 2.55 × 0.25 × 0.33 | +Z | – | 21k | **Wall**, placed at y = 0 on the floor line; occupies 1.66 to 1.99 m up. Brackets to a wall. |
| `instruments/earth_inductor` | Earth inductor (Delezenne's circle, c. 1868): a silk-wound coil in a mahogany hoop, turning in a hinged mahogany frame on a base. | 0.84 × 0.56 × 1.51 | +Z | 1 spot | 15k | Probe. |
| `instruments/filings_frames` | Four framed sheets of iron filings fixed in lacquer, hung in order: one magnet, two, a ring, and one marked only with a question mark: a range that is not there. | 1.62 × 0.02 × 0.46 | +Z | – | 2k | **Wall**, placed at y = 0 on the floor line; occupies 1.32 to 1.78 m up. |
| `instruments/galvanometer_bench` | Reflecting galvanometer on a slate slab, with its lamp and a translucent half-metre scale across the bench: the line of light drifts, kicks and settles. | 1.56 × 0.55 × 1.18 | +Z | 1 omni | 13k | Probe. [E]. |
| `instruments/gravimeter` | Spring gravimeter on its levelling dish, on a stool beside its open padded case, with a field book that admits the ship's own speed drowns the reading. | 1.37 × 0.68 × 0.98 | +Z | – | 9k | Probe. [E]. |
| `instruments/horn_speaker` | Great horn loudspeaker on an oak cabinet, mouth 1.3 m across. | 1.35 × 1.27 × 2.20 | +Z | – | 22k | In pairs, 1.4 m apart. |
| `instruments/iron_tray` | Oak stand and baize tray with keys, penknife, tie clip, spectacles, stopped watch, teaspoon. | 0.38 × 0.30 × 0.99 | +Z | – | 13k | Outside the no-iron ring. Near-double of `sun/iron_tray_stand`: use one. |
| `instruments/listening_chair` | Leather club chair on a red rug, throw over the arm, side table with coffee, headphones, notebook and lamp, slippers. | 2.34 × 1.72 × 1.04 | sitter looks +Z | 1 spot (shadow) | **30k** | Brings its own rug, 2.25 × 1.5. [E]. |
| `instruments/magnetometer_pier` | Unifilar magnetometer (Kew pattern) on a sandstone pier: suspended magnet in a glazed box, silk fibre in a glass tube, divided circle, telescope, deflection bar. | 2.43 × 2.43 × 1.52 | all round | – | 9k | No iron inside the painted ring, 2.44 m across. Probe. |
| `instruments/navigators_table` | Two chronometers in gimbals (one keeps the far side of the world's time), a sextant in its fitted box, three slide rules worn to different degrees, a sight form. | 1.15 × 0.86 × 0.90 | +Z | – | 7k | Probe. [E]. |
| `instruments/plate_rack` | Oak rack of numbered dark slides, one drawn half out; most of the newer spines say only 'sky'. On top, a glass negative leaned to the light. | 1.18 × 0.53 × 1.68 | +Z | – | 5k | – |
| `instruments/receiver_bank` | Three big receivers, one for each loop, with half-metre lit tuning arcs, magic eyes, a patch panel with its cords in, a log desk, and headphones on a hook. | 2.06 × 0.82 × 1.92 | +Z | 3 omni | **58k** | [E]. |
| `instruments/reel_shelves` | A year of strikes on tape: some 230 labelled boxes by month, thin in summer and crowding by December; one drawn out, one shelf kept for 'the good ones'. | 1.69 × 0.38 × 2.01 | +Z | – | 14k | – |
| `instruments/spectrograph` | Sound spectrograph, drawing: every whistler in the loudspeaker falls as a curve under the stylus (roll and audio/whistlers.ogg are in step). | 0.98 × 0.63 × 1.20 | +Z | 1 omni | 6k | – |
| `instruments/stereo_comparator` | Stereo comparator: a pair of back-lit plates of the same ice taken a mile apart, merged in a binocular microscope, heights read off a parallax drum. | 1.62 × 1.31 × 1.13 | +Z | 1 omni | 15k | [E]. |
| `instruments/strip_recorder` | Three-pen strip-chart recorder for the three loops' currents, running: ink starts under the nibs, paper falls into an oak tray. Floor console, green and cream enamel. | 0.63 × 0.81 × 1.37 | +Z | 1 omni | 10k | [E]. |
| `instruments/survey_camera` | The great instrument: a plate camera pointing down through the floor, on a fork; guide telescope with an eyepiece at standing height, step, kneeling pad. | 2.23 × 2.67 × 2.54 | +Z (eyepiece), worked all round | 1 omni | 30k | Needs a 1.6 m round of **floor glass** inside its open ring. Use once. Probe. [E]. |
| `instruments/tape_machine` | Studio tape machine, running; edit block with china marker, razor and a curl of tape. | 0.78 × 0.67 × 1.34 | +Z | 1 omni | 16k | Probe. [E]. |
| `instruments/whistler_globe` | Globe on a mahogany stand with brass wires bent along the Earth's field: each joins a lightning stroke in the south (red pin) to where its whistler comes down. | 0.46 × 0.59 × 0.53 | +Z | – | 12k | Table-top or shelf: origin on the surface. Probe. |
| `instruments/whistler_score` | Spectrograph rolls marked up as music, staves in pencil, a harmonium with its lid up; one roll runs off across the floor. | 1.85 × 1.09 × 2.26 | +Z | 2 spot | 13k | [E]. |

## Stores: provisions, exercise, helm (34)

| scene | what it is | w × d × h (m) | front | own lights | triangles | placement |
|---|---|---|---|---|---|---|
| `stores/barograph` | Barograph under glass, pen on the week's sheet: a hard drop at the end of Wednesday, and up since. Table piece, origin at its base. | 0.38 × 0.24 × 0.30 | +Z | – | 2k | Table-top or shelf: origin on the surface. Near-double of `instruments/barograph`: use this one. Probe. |
| `stores/binnacle` | Octagonal oak binnacle, brass half-hood, compass card lit from inside under a glass dome, red and green iron spheres at the sides. Steering 072. Read it from +Z. | 0.68 × 0.50 × 1.37 | read from +Z | 1 omni | 4k | Probe. |
| `stores/cable_rack` | Hanks of cable and manila on oak pegs, each tagged with its core and length, over a half-used cable drum. Back to the wall. | 1.50 × 0.48 × 1.96 | +Z | – | 28k | – |
| `stores/chart_desk` | Chart desk: flight log, parallel rule on the course, dividers, a chart whose free edge curls. | 1.55 × 1.02 × 1.27 | +Z | 1 spot (shadow) | 6k | [E]. |
| `stores/cistern` | Riveted drinking-water cistern: a brass sight glass with a red float, and a slate beside it where the level is chalked. Mug on a chain under the tap. | 0.86 × 0.97 × 2.09 | +Z | – | 8k | Probe. |
| `stores/clubs_and_bells` | Oak rack: six Indian clubs with a navy band (one laid down), globe dumbbells in 5, 8 and 12 kg, a tin of chalk. | 1.18 × 0.80 × 1.32 | +Z | – | 11k | – |
| `stores/coffee_roaster` | A small drum roaster, flywheel and copper hopper, with the last batch cooling in the tray. The card gives three times: light, medium, and right. | 0.75 × 1.05 × 1.53 | +Z | – | 29k | Probe. |
| `stores/coir_mat` | Coir tumbling mat, canvas-bound, leather corners, rope handles. Low enough to step onto. | 2.01 × 1.04 × 0.06 | any | – | <1k | Lies flat on the floor. |
| `stores/crate_large` | Large provisions crate, rope handles, count chalked on the end. | 1.02 × 0.65 × 0.56 | +Z | – | 2k | – |
| `stores/crate_medium` | Medium crate: BOOKS, HEAVY. | 0.69 × 0.47 × 0.41 | +Z | – | 2k | – |
| `stores/crate_open_woodwool` | Instrument crate opened with care: two great transmitting valves in wood wool, and a third nest still holding the shape of the one that was taken. | 1.17 × 0.81 × 0.74 | +Z | – | **47k** | – |
| `stores/crate_small` | Small crate of lamps. | 0.42 × 0.35 × 0.27 | +Z | – | <1k | – |
| `stores/crate_stack` | Seven crates stacked by someone who reads the labels: BOOKS, HEAVY under BOOKS, ALSO HEAVY; counts in chalk, the crowbar left on top where it was last wanted. | 1.84 × 0.66 × 1.22 | +Z | – | 8k | – |
| `stores/drawer_wall` | Thirty labelled drawers, from FUSES to CHALK, RED. STRING is shut; SHORT STRING is open, and is. KEYS, UNKNOWN is kept on principle. | 1.56 × 0.56 × 1.29 | +Z | – | 29k | – |
| `stores/frivolous_crate` | The frivolous crate. Stencilled SUNDRIES, NOT BEFORE MIDWINTER; chalked underneath, 'opened day 61. sorry.' Whisky in straw sleeves, chocolate, and thirteen records. | 0.99 × 0.82 × 0.89 | +Z | – | 13k | Leave 0.5 m clear in front. |
| `stores/helm_controls` | The big wheel that turns the Halo, lit bearing dial, three levers. Card: "She steers herself. Do not help." | 1.62 × 0.62 × 1.16 | operator at +Z | 1 omni | 11k | Turn the pilot's chair 180° to face it. Probe. |
| `stores/instrument_board` | Six lit dials round a long clinometer whose scale lies over at 23° while its bob hangs true. | 1.58 × 0.38 × 1.45 | +Z | 1 omni | 9k | Level floor of a drum pitched **23°** only (its scale is built for that); face it to the pilot's chair. Use once. Probe. |
| `stores/ledger_desk` | Standing desk with the stores ledger open at day 117, every line extrapolated to the day it runs out. | 0.80 × 0.79 × 1.65 | +Z | 1 spot (shadow) | 5k | [E]. |
| `stores/medicine_ball` | Medicine ball, eight leather panels and a laced mouth, parked in a rope ring so that it stays put when the ship does not. | 0.35 × 0.34 × 0.35 | any | – | 3k | – |
| `stores/oil_drums` | Three drums on an oak cradle: gear oil, lamp oil, paraffin; brass taps over a drip tray, one still dripping into a can, a copper funnel and the rag. | 0.96 × 0.81 × 1.09 | +Z | – | 6k | Probe. |
| `stores/pilot_chair` | Oak and leather chair on a turning pedestal, blanket over one arm, flask in a holster. | 0.90 × 0.89 × 1.25 | sitter looks +Z | – | **32k** | Yaw 180 to face controls and board. |
| `stores/rings` | Gymnastic rings on leather straps with brass buckles, taped where the hands go. Hangs from 2.9 m above the origin: raise or lower the node to meet the rib. | 0.72 × 0.11 × 1.19 | any | – | 4k | Hangs from 2.9 m above its origin; no collision. |
| `stores/rowing_machine` | Oak rowing machine: sliding leather seat, strapped foot boards, and an iron flywheel whose oak vanes brake on the air. The stroke counter stands at 620. | 0.56 × 2.17 × 1.03 | +Z | – | 6k | 2.2 m along Z. |
| `stores/sack_trolley` | Sack trolley with a flour sack strapped on, leather-wrapped grips, leaning on its own wheels. | 0.56 × 0.75 × 1.22 | +Z | – | 7k | – |
| `stores/sacks` | Green coffee in jute and strong flour in canvas. The open sack has a scoop standing in the beans and a few spilt on the floor. | 1.65 × 0.60 × 0.75 | +Z | – | **32k** | – |
| `stores/shirt_and_tie` | A white dress shirt, pressed, on a hanger; the tie over the next hook; polished shoes under the bench and the watch taken off. Work starts after exercise. | 0.90 × 0.34 × 1.83 | +Z | – | 11k | Against a wall: back at z = 0, stands on the floor. |
| `stores/stepladder` | Oak stepladder on rope stays. Stock-taking has stopped for coffee: a mug and the clipboard sit on the top tread. | 0.57 × 0.94 × 1.74 | +Z | – | 1k | – |
| `stores/tally_board` | Slate with 117 days of five-barred gates and not one missing. Underneath: rowed 5 km a day, 585 km; once round the Halo is 0.905 km; so, 646 times round. | 1.72 × 0.11 × 1.11 | +Z | – | <1k | **Wall**, placed at y = 0 on the floor line; occupies 0.94 to 2.05 m up. |
| `stores/tins_wall` | A wall of tins that is also a graph: each shelf one food, each bay thirty days, and a red plumb line slid along to today. | 2.87 × 0.41 × 2.12 | +Z | – | **38k** | – |
| `stores/valve_rack` | Spare valves laid down like wine, sixty in felt-lined cells, silvered domes outward. The gaps say where they went. | 1.25 × 0.29 × 1.41 | +Z | – | **86k** | Probe. |
| `stores/vaulting_horse` | Leather vaulting horse, oak legs on steel extensions, brass-nailed. | 1.45 × 0.79 × 1.17 | +Z | – | 5k | – |
| `stores/voice_pipe` | Brass voice pipe to the centre. Its whistle has been pulled and left hanging; the tag says why: 'leave open: kettle'. | 0.20 × 0.28 × 1.41 | +Z | – | 3k | Probe. |
| `stores/wall_bars` | Oak wall bars, towel over the ninth. | 1.93 × 0.16 × 2.45 | +Z | – | 7k | Against a wall: back at z = 0, stands on the floor. |
| `stores/watch_table` | What a long watch needs, within reach of the chair: flask and its cup, binoculars, a novel face down, three squares of something. | 0.50 × 0.53 × 0.83 | +Z | – | 3k | – |

## Rest: beds, coffee, kitchen, laundry (31)

| scene | what it is | w × d × h (m) | front | own lights | triangles | placement |
|---|---|---|---|---|---|---|
| `rest/bed_camp_cot` | Camp cot by a radio on a crate, headphones on the pillow, aerial wire up the wall. | 2.72 × 1.04 × 2.14 | −Z | 1 omni, 1 spot (shadow) | **32k** | Origin under the cot; the crate reaches x = +1.6, on the left as you face it. Wall behind. |
| `rest/bed_hammock` | Hammock between its own two ribs, a book hung open above the face on wire, a cord to pull. | 3.49 × 1.20 × 2.35 | −Z | 1 omni, 1 spot (shadow) | **39k** | Brings its own ribs 3.2 m apart. Height is the catalogue's: the box measured 7.35 from y −5, so look for a stray mesh. |
| `rest/bed_map_chest` | Bed on map chests: open top drawer as bedside table, spectacles, alarm clock, patchwork quilt, step. | 2.17 × 1.37 × 1.45 | −Z | 1 omni, 1 spot (shadow) | **35k** | – |
| `rest/bed_pilot_bench` | Bench bed: flannel sleeping bag, unfinished letter, tomorrow's shirt and tie on the grab rail. | 2.13 × 1.07 × 2.24 | −Z | 1 omni, 1 spot (shadow) | **55k** | Wall behind, 2.3 m high. |
| `rest/bed_stair_nest` | Bedroll made up under a stair, slide rule as bookmark, slate. | 1.95 × 1.30 × 0.50 | −Z | 1 spot (shadow) | **52k** | 1.05 m headroom; size leaves out the lamp. |
| `rest/bed_window_ledge` | Bed under slanted glass: binoculars and a window-watch note. | 2.21 × 1.18 × 1.14 | −Z | 1 omni, 1 spot (shadow) | **32k** | Back edge goes under slanted glass. |
| `rest/bedroll_rolled` | Bedroll, rolled and strapped. | 0.64 × 0.31 × 0.34 | any | – | 14k | – |
| `rest/coffee_bench` | Coffee bench: flywheel mill, sacks, scale, tally on a slate. | 1.50 × 0.58 × 1.34 | −Z | – | 27k | Probe. |
| `rest/coffee_cloth` | Hand mill, cloth filter and kettle on a stand, filters drying below. | 0.74 × 0.42 × 1.18 | −Z | – | 18k | Probe. |
| `rest/coffee_flask` | Flask in a crate padded for a radio valve. | 0.61 × 0.51 × 0.65 | −Z | – | 9k | – |
| `rest/coffee_moka` | Moka pot on a hotplate in a brass gimbal, on a stand. | 0.55 × 0.45 × 1.01 | −Z | 1 omni | 12k | Probe. |
| `rest/coffee_percolator` | Percolator on a lit spirit burner, on a stores crate. | 0.61 × 0.44 × 0.83 | −Z | 1 omni | 12k | Probe. |
| `rest/coffee_urn` | Brass urn labelled "serves 40"; one cup on a rail of ten hooks. | 1.07 × 0.48 × 1.74 | −Z | – | 14k | Probe. |
| `rest/coffee_vacuum` | Vacuum pot on a small stand, extraction curve on the pad beside it. | 0.60 × 0.60 × 1.13 | −Z | – | 29k | Probe. |
| `rest/kitchen_pans` | Pans, each with its outline painted on the wall; one missing. | 1.32 × 0.15 × 0.54 | −Z | – | 14k | **Wall**, placed at y = 0 on the floor line; occupies 1.49 to 2.03 m up. Kitchen run: +3.90. Probe. |
| `rest/kitchen_range` | Range with flue, lentils on, socks airing. | 1.08 × 0.72 × 2.90 | −Z | 1 omni | 16k | Kitchen run: +2.70. Flue needs 2.9 m. Probe. |
| `rest/kitchen_shelves` | Twenty-six labelled jars behind fiddle rails. | 1.24 × 0.17 × 0.90 | −Z | – | **34k** | **Wall**, placed at y = 0 on the floor line; occupies 1.30 to 2.20 m up. Above the worktop, +1.45. |
| `rest/kitchen_sink` | Sink, washing-up rota with one name on it, plate rack one plate short, lemon pip in a milk tin. | 1.52 × 0.59 × 2.00 | −Z | – | 24k | Kitchen run, left to right: sink 0. Probe. |
| `rest/kitchen_table` | Kitchen table laid for one, book against the coffee pot, the one chair pulled out. | 1.04 × 1.42 × 0.99 | chair at −Z | – | 17k | – |
| `rest/kitchen_worktop` | Worktop: cut loaf, butter, marmalade, sourdough starter, labelled drawers. | 1.32 × 0.59 × 1.09 | −Z | – | 9k | Kitchen run: +1.45. |
| `rest/rest_birthday` | Small cake on a stool, one slice gone, card. | 0.40 × 0.42 × 0.93 | −Z | – | 5k | – |
| `rest/rest_ironing` | Ironing board, Friday's shirt half done. | 1.30 × 0.50 × 0.99 | −Z | – | 9k | Near-double of `personal/ironing_board`: use one. |
| `rest/rest_washing_line` | Four dress shirts pegged out, labelled Mon to Thu. | 2.62 × 0.48 × 0.95 | −Z | – | **34k** | – |
| `rest/item_cup` | Coffee cup. | 0.10 × 0.09 × 0.08 | any | – | 2k | Table-top or shelf: origin on the surface. |
| `rest/item_hand_mill` | Hand coffee mill. | 0.18 × 0.18 × 0.25 | any | – | 1k | Table-top or shelf: origin on the surface. |
| `rest/item_kettle` | Kettle. | 0.25 × 0.18 × 0.22 | any | – | 3k | Table-top or shelf: origin on the surface. Probe. |
| `rest/item_moka` | Moka pot. | 0.16 × 0.09 × 0.21 | any | – | <1k | Table-top or shelf: origin on the surface. Probe. |
| `rest/item_percolator` | Percolator. | 0.24 × 0.15 × 0.23 | any | – | 3k | Table-top or shelf: origin on the surface. Probe. |
| `rest/item_sack` | Coffee sack. | 0.47 × 0.45 × 0.51 | any | – | 5k | Floor or bench. |
| `rest/item_tin_meridian` | Coffee tin, Meridian label. | 0.11 × 0.11 × 0.14 | any | – | <1k | Table-top or shelf: origin on the surface. |
| `rest/item_tin_night` | Coffee tin, Night label. | 0.11 × 0.11 × 0.14 | any | – | <1k | Table-top or shelf: origin on the surface. |

## Personal: pastimes, clothes, small finds (26)

| scene | what it is | w × d × h (m) | front | own lights | triangles | placement |
|---|---|---|---|---|---|---|
| `personal/binoculars_sill` | Binoculars and a tally of what has been seen. | 0.80 × 0.24 × 0.10 | +Z | – | <1k | Table-top or shelf: origin on the surface. [E]. |
| `personal/calendar` | The winter on one sheet, days crossed off; pencil on a string. | 0.50 × 0.02 × 0.74 | +Z | – | <1k | **Wall**, origin on the wall plane: hang at y 1.5. [E]. |
| `personal/chess_table` | Correspondence chess in progress, radiograms on a spike, its chair. | 1.04 × 1.28 × 0.91 | White at +Z | – | **142k** | Use once (**triangles**). [E]. |
| `personal/clocks` | Three running clocks: ship, home, the stars. | 1.03 × 0.06 × 0.39 | +Z | – | 4k | **Wall**, origin on the wall plane: hang at y 1.9. Probe. |
| `personal/gramophone` | Gramophone, lid up, sleeves against the leg. | 0.64 × 0.68 × 1.26 | +Z | – | 4k | Probe. |
| `personal/ironing_board` | Ironing board, iron on its heel, a shirt half done. | 1.31 × 0.42 × 1.08 | +Z | – | 4k | – |
| `personal/jigsaw_table` | Jigsaw: edge and town done, 99 sky pieces sorted by shape. | 1.12 × 0.80 × 0.96 | +Z | – | **50k** | [E]. |
| `personal/lemon_tree` | Lemon tree in a bucket with four lemons, herbs, a ruler against the trunk, dustpan of leaves. | 1.70 × 1.01 × 2.05 | +Z | 1 omni, 1 spot (shadow) | 30k | Brings its own lamp. [E]. |
| `personal/letter_rack` | Five letters written and not sent. | 0.37 × 0.25 × 0.25 | +Z | – | <1k | Desk top or wall. [E]. |
| `personal/music_corner` | Violin in its open case, stand with "Slow air for a tilting floor", unfinished. | 1.65 × 0.48 × 1.32 | +Z | – | 7k | [E]. |
| `personal/oilskin_door` | Oilskin, sou'wester, boots on a drip tray. | 0.84 × 0.39 × 1.83 | +Z | – | 8k | Against a wall: back at z = 0, stands on the floor. |
| `personal/photo_summit` | Theodolite on a summit with a coat hung on it. Nobody in it. | 0.42 × 0.02 × 0.30 | +Z | – | <1k | **Wall**, origin on the wall plane: hang at y 1.6. |
| `personal/postcard` | Postcard of somewhere warm, pinned up; the back can be read. | 0.15 × 0.01 × 0.10 | +Z | – | <1k | **Wall**, origin on the wall plane: hang at y 1.5. [E]. |
| `personal/rug` | Worn red rug, fringed ends. | 1.25 × 2.00 × 0.01 | any | – | 3k | Lies flat on the floor. |
| `personal/shirt_rail` | Rail of six pressed shirts, tomorrow's turned to face the room with its tie. | 1.24 × 0.49 × 1.54 | +Z | – | 27k | – |
| `personal/shoes_newspaper` | Polished shoes on "The Evening Tide", with tin, brush and rag. | 0.54 × 0.72 × 0.10 | +Z | – | 4k | Lies flat on the floor. |
| `personal/telescope` | Brass telescope on a tripod, lens cap on a string. | 0.78 × 1.07 × 1.54 | aims −Z, 22° up | – | 3k | Probe. |
| `personal/tie_chair` | Tie over the back, folded jersey on the seat. | 0.48 × 0.54 × 0.92 | +Z | – | <1k | – |
| `personal/wash_stand` | Enamel basin and jug, shaving mirror, razor, towel. | 0.67 × 0.46 × 1.35 | +Z | – | 5k | Probe. |
| `personal/find_coffee_rings` | Mug rings worked up into Johnson's three-circles theorem (it is true). | 0.39 × 0.19 × 0.09 | +Z | – | 1k | Table-top or shelf: origin on the surface. |
| `personal/find_darning` | Navy sock darned in red, needle still in it. | 0.30 × 0.26 × 0.10 | +Z | – | 5k | Table-top or shelf: origin on the surface. |
| `personal/find_darts` | Darts folded from spoiled charts, parked by distance, with the record sheet. | 0.95 × 0.30 × 0.08 | +Z | – | <1k | Table-top or shelf: origin on the surface. [E]. |
| `personal/find_mountain_bottle` | A summit of card contour layers in a bottle, red pin on top. | 0.35 × 0.13 × 0.15 | +Z | – | 3k | Table-top or shelf: origin on the surface. [E]. |
| `personal/find_pencils` | Eight pencils in the order they were used up, each dated. | 0.37 × 0.25 × 0.02 | +Z | – | <1k | Table-top or shelf: origin on the surface. |
| `personal/find_stones` | Five stones labelled only by latitude, going south. | 0.40 × 0.15 × 0.06 | +Z | – | 3k | Table-top or shelf: origin on the surface. |
| `personal/find_tilt_bob` | Plumb bob over a plate dotted with everywhere "down" has been. It hangs true if the floor tilts. | 0.34 × 0.35 × 0.54 | any | – | 1k | Table-top or plinth. Hangs true if the floor tilts. Probe. [E]. |

## Fittings: instrument stations, weather door, landings, cars (38)

Details, scripts and wiring: [fittings/README.md](fittings/README.md).

| scene | what it is | w × d × h (m) | front | own lights | triangles | placement |
|---|---|---|---|---|---|---|
| `fittings/floor_glass` | Floor glass, 1.6 m: a round port to look down through, with a rail, two engraved timing bars and a drift sight over the middle. | 2.09 × 2.36 × 1.11 | +Z | 1 omni | 19k | Stands on the floor; no hole needed (the depth is painted by a shader). Keep pendants from hanging straight above: they mirror in the glass. [E] |
| `fittings/floor_glass_insert` | The same glass and well without curb or rail, to lie inside the survey camera's own ring. | 1.59 × 1.59 × 0.06 | +Z | – | 5k | Same position and yaw as `instruments/survey_camera`. |
| `fittings/floor_glass_rail` | Low guard rail for the survey camera: open at the front for whoever is at the eyepiece, with a chain across. | 2.91 × 2.66 × 0.65 | +Z | – | 15k | Same position and yaw as `instruments/survey_camera`. |
| `fittings/eyepiece_station` | Eyepiece station: the camera's light brought up through the floor to a seat, with focusing wheels, plate holder and a lit note desk. | 1.00 × 1.19 × 1.48 | +Z | 1 omni | 26k | Put it directly above the survey camera. Over 20k triangles. |
| `fittings/forty_dials` | Engineer's panel: forty working dials in five groups, one loop or one question to each facet. One dial is taped over. | 2.89 × 0.94 × 2.24 | +Z | 5 omni | **54k** | **Hero, 54k triangles**: one in the ship. The chair stands at the focus of the curve, about 1.5 m out. [E] |
| `fittings/proofing_press` | Etching press for proofs, star-wheel driven, with a copper plate coming off the rollers and its proof half lifted. | 1.28 × 0.88 × 1.40 | +Z | – | 20k | Leave 0.7 m clear at each end of the bed. |
| `fittings/engraving_bench` | Engraver's bench: copper plate on a sandbag, burins, and a globe of water that gathers the lamp into one bright spot. | 1.25 × 1.01 × 1.24 | +Z | 1 omni, 1 spot | 15k | Origin is the centre: 0.62 m out from the wall. |
| `fittings/sink_draining` | Deep sink and draining board for plates, trays and ink, with three taps: hot, cold and rain. | 1.64 × 0.55 × 1.55 | +Z | – | 19k | Origin is the centre: put it 0.285 m out from the wall. |
| `fittings/light_table` | Light table with two sheets on register pins: the measured range and the other one, drawn over each other. | 1.36 × 0.95 × 0.90 | +Z | 1 omni | 8k | Origin is the centre: 0.55 m out. Loses its glow under a strong pendant. |
| `fittings/weather_door` | Weather door: steel, six dogs on one handwheel, a thick port, and a sill to keep the rain out. Opens into the room. | 1.24 × 0.27 × 2.28 | +Z | – | 14k | Back on the inner wall face. Cut the wall 1.00 × 2.10, sill at the floor. Opens into the room on [E]: wheel first, then door. Leave its swing clear. |
| `fittings/weather_platform` | The small platform outside the weather door: open grating, three rails, a rain gauge, a wind vane and a line to clip on to. | 1.52 × 1.43 × 2.69 | +Z | – | 11k | Same position and yaw as `weather_door`. Nearly black at night without a light outside. |
| `fittings/storm_coat` | Storm oilskin, sou'wester, harness and boots on their board, with the safety line flaked down beside them. | 1.17 × 0.45 × 2.20 | +Z | – | 25k | **Wall**, origin on the floor line, hinge side of the weather door. Over 20k triangles. |
| `fittings/plate_stores` | Destination plate: Stores. | 0.49 × 0.02 × 0.18 | +Z | – | <1k | Fixing point, 1.55 m up. |
| `fittings/plate_long_room` | Destination plate: Long Room. | 0.49 × 0.02 × 0.18 | +Z | – | <1k | Fixing point, 1.55 m up. |
| `fittings/plate_chart_loft` | Destination plate: Chart Loft. | 0.49 × 0.02 × 0.18 | +Z | – | <1k | Fixing point, 1.55 m up. |
| `fittings/plate_lens_room` | Destination plate: Lens Room. | 0.49 × 0.02 × 0.18 | +Z | – | <1k | Fixing point, 1.55 m up. |
| `fittings/plate_helm` | Destination plate: Helm. | 0.49 × 0.02 × 0.18 | +Z | – | <1k | Fixing point, 1.55 m up. |
| `fittings/plate_listening_room` | Destination plate: Listening Room. | 0.49 × 0.02 × 0.18 | +Z | – | <1k | Fixing point, 1.55 m up. |
| `fittings/car_indicator_inner` | Car indicator for the Inner loop: shows where the car is, and moves with it. | 0.43 × 0.04 × 0.44 | +Z | – | 1k | Fixing point, 1.5 m up. Set `Pointer.ring` to the inner GondolaRing, or the pointer stays parked. |
| `fittings/car_indicator_middle` | Car indicator for the Middle loop: shows where the car is, and moves with it. | 0.43 × 0.04 × 0.44 | +Z | – | 1k | Fixing point, 1.5 m up. Set `Pointer.ring` to the middle GondolaRing, or the pointer stays parked. |
| `fittings/call_lever` | Call lever with its bell: pull [E] and it rings; connect Lever.pressed to the car. | 0.17 × 0.11 × 0.40 | +Z | – | 3k | Fixing point, 1.2 m up. Connect `Lever.pressed` to `car.go_to.bind(index)`; unconnected it only rings. [E] |
| `fittings/landing_timetable` | Framed timetable of a railway with one passenger. | 0.46 × 0.03 × 0.62 | +Z | – | <1k | Fixing point, 1.55 m up. |
| `fittings/landing_bench` | Waiting bench, 1.1 m, cushioned at one end only, with a hat box under it. | 1.10 × 0.36 × 0.51 | +Z | – | 5k | Origin on the floor line, back at z = 0. Its plate reads 77 SECONDS TO THE HELM, which is true only at the Listening room. |
| `fittings/landing_hook` | Hook board with a tweed coat, a long scarf and an umbrella that is labelled for indoor use. | 0.90 × 0.25 × 1.07 | +Z | – | 16k | **Wall**, origin on the floor line. |
| `fittings/landing_shelf` | A shelf for a book and a cup, and the cups it has collected. | 0.52 × 0.17 × 0.37 | +Z | – | 10k | **Wall**, origin on the floor line; shelf 1.12 m up. |
| `fittings/car_handle` | Grab handle, turned brass with a leather grip worn on one side. | 0.05 × 0.08 × 0.51 | +Z | – | 7k | Fixing point, 1.2 m up. |
| `fittings/car_shelf` | Folding shelf on brass stays, let down, with a flask, a sandwich tin and a cup that will not slide. | 0.46 × 0.25 × 0.35 | +Z | – | 7k | Fixing point = top of the shelf, 0.68 m up. The car already has a ledge with a flask: replace it, do not add. |
| `fittings/car_lamp` | Reading lamp on a stiff neck, shade dented on the side nearest the door. | 0.20 × 0.27 × 0.15 | +Z | 1 omni, 1 spot | 3k | Fixing point, 1.35 m up. The car already has a lamp: replace it. |
| `fittings/car_rug` | Flat-woven rug in the colours of the charts, trodden thin where the door is. | 1.63 × 0.85 × 0.02 | +Z | – | 6k | Floor. |
| `fittings/car_net` | Luggage net with a book, gloves and an apple in it. | 0.78 × 0.23 × 0.15 | +Z | – | 8k | Fixing point = the rail, 1.55 to 1.95 m up. |
| `fittings/car_strap` | Two hanging straps on a brass rod, one shortened with a knot to suit a single height. | 0.65 × 0.06 × 0.53 | +Z | – | 5k | Fixing point = the ceiling. |
| `fittings/map_frame` | Freestanding oak frame with a brass rail and sliding hooks, for the 3.2 m maps and the drying line. | 3.40 × 0.74 × 2.36 | +Z | – | 13k | Hang a `charting` wall piece at the same yaw, 0.03 m in front. Blank without one. |
| `fittings/board_feet` | A pair of cast feet with oak posts, to stand any wall blackboard on the floor at its own height. | 1.29 × 0.56 × 2.12 | +Z | – | 5k | Same position and yaw as a `charting` board. Set `Left.x` and `Right.x` to 0.1 m inside the board's ends. |
| `fittings/lectern` | Standing lectern with the big index open on it, and a shelf of finished volumes below. | 0.66 × 0.46 × 1.16 | +Z | – | 2k | [E] |
| `fittings/picture_lamp` | Picture lamp: brass trough on a swan neck, 0.42 m. | 0.43 × 0.25 × 0.13 | +Z | 1 spot | 1k | Fixing point, 0.34 m above the picture's centre. |
| `fittings/board_lamp` | Blackboard lamp: a long green trough on two arms that lights the slate and not the reader. | 1.06 × 0.41 × 0.11 | +Z | 2 spot | 2k | Fixing point, 2.22 m up over a board. |
| `fittings/standard_lamp` | Standard lamp: turned mahogany, parchment shade, a small table ring halfway up with a cup on it. | 0.45 × 0.45 × 1.64 | +Z | 1 omni | 8k | – |
| `fittings/two_altimeters` | Two altimeters on one board: height over the rock, and height over the other range. | 0.58 × 0.04 × 0.30 | +Z | – | 2k | Fixing point, 1.5 m up. |

## Furniture: desks, library, seating, bed, frames, lamps (39)

Placement in full: [furniture/README.md](furniture/README.md).

| scene | what it is | w × d × h (m) | front | own lights | triangles | placement |
|---|---|---|---|---|---|---|
| `furniture/sofa` | Buttoned oxblood leather sofa, worn to tan where the arms are leaned on; one end is slept at. | 2.21 × 0.89 × 0.79 | +Z | – | **31k** | Deck, library (102.5–167.5°), facing the glass. |
| `furniture/armchair_wing` | Green leather wing chair for reading, worn arms, a pressed linen antimacassar. | 0.83 × 0.86 × 1.15 | +Z | – | 19k | Deck, library, beside `lamp_tripod` and `side_table`. |
| `furniture/armchair_campaign` | Campaign chair: turned oak, saddle leather slings and arm straps, brass pins; takes apart. | 0.65 × 0.70 × 0.93 | +Z | – | 10k | Deck library or Helm; light enough to have been moved. |
| `furniture/settle` | High-backed oak settle, box seat; a horizon is cut along its top rail. | 1.58 × 0.57 × 1.43 | +Z | – | 12k | Deck or a landing. |
| `furniture/bench_plain` | Plain plank bench, through-wedged tenons, a tusked stretcher; gloves left on it. | 1.62 × 0.32 × 0.48 | +Z | – | 5k | Landings, Deck, Long. |
| `furniture/window_seat` | Window seat for under the outer glass, three lockers, mitred ends so a run follows the ring. | 3.20 × 0.68 × 0.62 | +Z | – | 15k | Deck, under the outer glass. A run follows the ring: turn 5° per piece. |
| `furniture/stool_drafting` | Revolving drafting stool: turned legs, brass foot ring, screw, green leather seat. | 0.36 × 0.36 × 0.68 | +Z | – | 6k | Chart loft, blackboards. |
| `furniture/car_seat` | Fixed seat for the small glazed car: bolted pedestal, channelled leather, lap strap. | 0.67 × 0.67 × 0.88 | +Z | – | 12k | The glazed cars. Bolted down; faces +Z. |
| `furniture/footstool` | Buttoned footstool, two heel-worn places, slippers in front. | 0.57 × 0.70 × 0.37 | +Z | – | 9k | With `armchair_wing` or the sofa. |
| `furniture/desk_chair` | Captain's swivel chair for the main desk, green leather, arms rubbed bare. | 0.71 × 0.59 × 0.83 | +Z | – | 11k | Main desk, on its +Z side, turned 180°. |
| `furniture/lamp_desk_partners` | Two-shade brass and green desk lamp for a desk worked from both sides, by one person. | 0.58 × 0.32 × 0.48 | +Z | 1 omni, 2 spot | 3k | Any large desk. Origin under the base: place at desk-top height. |
| `furniture/lamp_picture` | Brass picture lamp on two thin arms; hangs over a frame and lights down it. | 0.48 × 0.25 × 0.24 | +Z | 1 omni, 1 spot | 2k | Over framed sheets. Wall piece, back at z = 0. Put it at the height of the frame's top, about 2.05 m. |
| `furniture/lamp_blackboard` | Long shaded strip on two brass arms, clamped to a blackboard's top edge. | 1.60 × 0.49 × 0.79 | +Z | 1 omni, 2 spot | 4k | Over any blackboard, wall or easel. Clamps to the board's top edge: same x, z and yaw as the board, y = its top (2.13 m for `board_skin`). |
| `furniture/lamp_standard` | Standard lamp: mahogany column, fringed parchment shade, a tag for the day its bulb was changed. | 0.58 × 0.51 × 1.75 | +Z | 1 omni, 1 spot (shadow) | 4k | Deck library, beside the sofa. |
| `furniture/lamp_tripod` | Reading lamp made from a spare theodolite tripod; its plumb bob still hangs where the instrument stood. | 0.59 × 0.96 × 1.67 | +Z | 1 omni, 1 spot (shadow) | 6k | Beside the wing chair. |
| `furniture/desk_main` | The main desk: partner's desk in oak with a return; a drawer for each month, one for NOT YET; a brass metre let into the front edge. | 2.43 × 2.19 × 1.00 | +Z | – | **31k** | Deck, main desk (45–100°). Sitter at +Z; the return is on their right. Use this or the dressed one. |
| `furniture/desk_main_dressed` | The main desk in use: the sheet being drawn held under a spline by lead ducks, coffee, spectacles, the day book, waste paper. | 2.43 × 2.19 × 1.00 | +Z | – | **40k** | [E] Deck, main desk (45–100°). **Once in the ship.** Contains `desk_main`: about 40k in all. |
| `furniture/table_reading_long` | Oak refectory table, its stretcher held by wedges; butterfly keys across a board that moved; a book trough down the middle. | 2.60 × 1.02 × 0.98 | +Z | two desk lamps | 8k | Deck, library, along the ring. Includes two `desk_brass` lamps. |
| `furniture/table_reading_drum` | Octagonal mahogany drum table, ox-blood leather; a drawer for each compass point, books in the niches between. | 1.25 × 1.25 × 0.84 | +Z | – | 17k | Deck, library, or a drum's widest terrace. Stand clear on all sides. |
| `furniture/bookcase_ring_inner` | Bookcase for one 5-degree facet of a ring's inner wall: cupboards, a ledge to read at, four shelves with brass bars against the tilt. | 3.02 × 0.62 × 2.26 | +Z | – | 17k | Deck, inner wall, r 35.5. Back at z = 0, against the wall. One per 5° facet, centred between ribs; neighbours meet. |
| `furniture/bookcase_ring_outer` | Low case for a facet of the outer wall, under the glass: books, flat sheets by quadrant, a top to lean on. | 3.36 × 0.38 × 0.60 | +Z | – | 7k | Deck, outer wall, r 40.4, under the glass. Back at z = 0, against the wall. One per 5° facet. |
| `furniture/bookcase_ring_post` | Pilaster that closes the wedge over a rib between two inner bookcases; the loans list hangs on it. | 0.17 × 0.48 × 2.26 | +Z | – | 1k | Between two `bookcase_ring_inner`, on the rib. Back at z = 0, against the wall. |
| `furniture/bookcase_revolving` | Revolving bookcase, left part-turned; leather top, slatted corners, a novel face down. | 0.72 × 0.72 × 0.98 | +Z | – | 8k | By an armchair. |
| `furniture/lectern` | Lectern: the audience reads a brass plate, the speaker has a lamp, a glass of water, a watch and the minutes. | 0.60 × 0.56 × 1.43 | +Z | 1 omni, 1 spot | 8k | Long room, before the one chair. Audience at +Z, speaker at −Z. |
| `furniture/display_frame` | Empty frame for sheets up to 3.1 m wide; one clip still holds the corner of whatever was taken down in a hurry. | 3.22 × 0.80 × 2.13 | +Z | – | 6k | Anywhere a wide sheet is wanted off the wall. Hang a wall piece at the same position and yaw. |
| `furniture/display_frame_maps` | The three hanging sheets on wheels: the wall map that can be walked round. | 3.22 × 0.80 × 2.15 | +Z | – | 5k | Deck or Chart loft. Contains `charting/hanging_maps`; don't place both. |
| `furniture/display_frame_rejected` | Cork-faced frame carrying the nine rejected sheets; the back is labelled as well. | 3.22 × 0.80 × 2.43 | +Z | – | 4k | Chart loft or Deck. Contains `charting/rejected_maps_wall`; don't place both. |
| `furniture/display_frame_drying` | The drying line on wheels, an enamel drip tray under the prints. | 3.22 × 0.80 × 2.11 | +Z | – | 5k | Deck kitchen or Chart loft. Contains `instruments/drying_line`; don't place both. |
| `furniture/easel_wide` | Two oak trestles and a stretcher: feet for the 2.9 m blackboard. | 2.33 × 0.82 × 2.33 | +Z | – | 3k | Under `charting/board_two_ranges`. Same position and yaw as the board. |
| `furniture/easel_mid` | A-frame easel with a pegged ledge, for the 1.6 m blackboard. | 1.53 × 0.90 × 2.25 | +Z | – | 3k | Under `charting/board_skin`. Same position and yaw as the board; the third leg needs 0.8 m behind. |
| `furniture/easel_small` | Crank-up studio easel in mahogany, for the small blackboards. | 1.04 × 0.72 × 2.16 | +Z | – | 4k | Under `board_wiped` or `board_house`. Same position and yaw as the board. Made for `board_wiped`; raise `board_house` by 0.07 m so that it sits on the ledge. |
| `furniture/coat_rail` | Coat rail for the way out: greatcoat, hat, scarf, boots, and six labelled hooks for one wearer. | 1.54 × 0.36 × 1.93 | +Z | – | 21k | Helm, terrace 1. Back at z = 0, against the wall. |
| `furniture/kitchen_dresser` | Painted kitchen dresser: blue-ringed plates in a rack with one gap, cups on hooks, a loaf, the open knife drawer. | 1.54 × 0.59 × 2.08 | +Z | – | 26k | Deck, kitchen (222.5–302.5°). Back at z = 0, against the wall. |
| `furniture/bed_deck_settle` | Bed for the ring room: a canvas bedroll on an oak spindle settle, telescope at the foot, lamp, swing shelf and tonight's stars. | 2.79 × 1.31 × 1.55 | +Z | 1 omni, 1 spot (shadow) | 24k | [E] Deck, under the glass, back to the outer wall. **Once in the ship.** Contains `personal/telescope`, which aims −Z. |
| `furniture/coffee_drip` | The eighth coffee: a cold-drip tower of laboratory glass, one drop a second, used to check the chronometer. | 0.48 × 0.40 × 1.57 | +Z | – | 13k | [E] Long room or Deck kitchen. The drops fall by script, one a second. |
| `furniture/side_table` | Piecrust tilt-top table for the arm of a chair, two books and a cup. | 0.51 × 0.54 × 0.72 | +Z | – | 6k | By any chair. |
| `furniture/folding_screen` | Three-leaf screen papered with superseded charts, a necktie over the last leaf. | 1.67 × 0.37 × 1.76 | +Z | – | 2k | Deck, by the bed. |
| `furniture/umbrella_stand` | Stand for two ranging poles, a stick, a roll of chart, and an umbrella last used on day 1. | 0.38 × 0.29 × 1.62 | +Z | – | 4k | By a landing door or the coat rail. |
| `furniture/supper_trolley` | Two-tier supper trolley: one plate under a cover, one glass, a napkin in its ring, a card about dress. | 0.86 × 0.45 × 0.90 | +Z | – | 8k | Deck, between the kitchen and the library. |
