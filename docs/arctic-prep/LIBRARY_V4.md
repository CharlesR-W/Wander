# Library arms v4: cases carry the gallery (2026-12-06)

User: "better if the shelves go higher … bottom level of shelves move outward so the catwalk is over them. This
would narrow the middle … get rid of some of the struts. And the snow would be visible then through pauses in
the shelves rather than above or around." Also: carpet style disliked, wooden panelling not loved.

Cross-section (wing frame, |z| from the axis; glass at 3.4; vault columns 0.28 square at the glass, inner face ~3.26):

| element | numbers |
|---|---|
| gallery deck | **unchanged**: top +3.4, |z| 2.1..3.4 (1.3 deep), edge channel underside +3.2; bridges, T23, landings, centre mezzanine interface all as before |
| gallery wall shelves | unchanged: on the glass, faces |z| 3.08, h 1.9; gallery walk 0.98 clear |
| ground cases | fronts |z| 2.12 (just behind the gallery fascia), backs 2.44 (0.32 deep), floor to +3.2 (9 shelves, 0.34 pitch); walnut cornice into the deck underside, plinth, end panels, pilasters; plain boarded backs |
| struts | gallery posts (|z| 2.15) and glass-side knee brackets removed: the cases carry the deck; the column linings go too |
| nave | 4.24 clear between case fronts at floor level (was 6.16); open middle between gallery edges 4.2 as before |
| back aisle | |z| 2.44..3.4, 0.96 wide (0.68 at the vault columns, whose inner face is at 3.12; player needs 0.6, `walk` passes), 3.2 headroom; window seats (with collision) close it locally, so it is a run of alcoves reached from the pauses; floor boards 2.44..2.6, glass-over-snow strip 2.6..3.2 (trough to -0.6), boards 3.2..3.4 |
| pauses | 1.5 m breaks in the case wall, centred mid-bay (col(k) + 2.25, odd k), both sides, 7 per side per arm; through each, the aisle and floor-to-3.2 glass with the bank outside. Window seats and tied-back curtains live in some of them |
| panelling | frieze and dado panels removed |
| shelves gallery level | unchanged |

Interface: no level changes. Cases stop at |x| 6 like the old shelves; nothing new over the crossing.
Snowfield holes move with the strip (|z| 2.6..3.2): `Rect2(-52.5, 6.6, 144, 1.0)` and `Rect2(-52.5, 12.4, 144, 1.0)`
in a snowfield at master (60, 0, -10).

Other: carpet now a plain deep moss-green wool (recoloured Carpet012) with a darker border band at the case fronts;
grade a step less orange; furniture/stair/walkway steel a warm off-white (`lib_steel_warm.tres`), the vault keeps `lib_steel`.

## v5 (2026-12-06): the back aisle becomes a second route

User: "add shelves on both sides and make it walkable … chairs shouldn't block it. The outer aisle can feel a bit
more snowbound. Green carpet is good - maybe a bit brighter."

| element | v5 numbers |
|---|---|
| gallery deck | top +3.4 (unchanged), **inner edge |z| 1.65** (was 2.1): deck 1.65..3.4, 1.75 deep; gallery walk 1.43 clear in front of the gallery shelves (faces 3.08); bridges W/E 3.3 long; T23 still lands on the deck |
| double cases | nave face |z| 1.67 (0.28 deep), aisle face 2.17 (0.22 deep), back to back, floor to +3.2, one walnut cornice into the gallery underside |
| nave | 3.34 clear between case fronts (was 4.24) |
| back aisle | 2.17..3.08 = 0.91 clear at the column casings and the low cases, 1.2 in the open bays; continuous end wall to |x| 6; 3.2 headroom; colder dimmer spots (one per open bay) |
| glass side | walnut casings on every vault column (faces 3.08); low oak cases (1.25 high, faces 3.12) in even bays with the glass and banked snow above; odd bays (opposite the pauses) open glass: frost on the lower 1.9 m, glass-over-snow strip at the foot (2.75..3.37), tied-back curtains |
| pauses | 1.5 m, mid-bay on odd k, both sides; **2.1 m where a window seat stands** (armchair at one end facing the glass, 1.2 m clear beside it; its lamp across the aisle against the glass) |
| stairs | S7 stairs moved to |z| 1.05 to land on the narrower landings (|z| 0.34..1.65) |

**Interface change (forced by the aisle):** gallery inner edge |z| 2.1 → 1.65 at +3.4. library_centre's bridge decks
meet the galleries at |x| 6: their inner edge should move to |z| 1.65 to match (or say, and I'll step the last bay
back to 2.1). Snowfield holes: `Rect2(-52.5, 6.5, 144, 1.0)` and `Rect2(-52.5, 12.5, 144, 1.0)` (strip at |z| 2.75..3.37).
