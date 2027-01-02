# Furnished rooms

## Sun hall (`sun_hall.tscn`)

Furnishing only. Instance it at the origin, unrotated, beside `parts/centre/sun_hall.tscn`. Bench: `places/arm-room-sun`.

**Do not hand-edit the scene.** It is laid out by bearing and radius in `places/arm-room-sun/layout.py`, which writes
both this scene and the bench: `python3 places/arm-room-sun/layout.py` from the repo root.

- **Live survey map attaches at** `Work/Comparator/LiveMapDisplay`. Its markers `Optical` ("WHAT IS THERE") and `Magnetic`
  ("THE GHOST") lie on the two glasses, +Z out of the glass. The painted tubes stay until then.
- **Still point** (`Still`): nothing of iron within 1.3 m of the centre; the stand for pockets is at 1.95 m. Its lamp hangs from the crown.
- **Sound** (`Sound`): valve hum and relays come from the ranks and cut off at 7.6-8 m, so they are silent at the centre, 8.75 m
  away. Made by `rooms/audio/make_sun_sound.py`; levels set by number, not yet by ear.
- **Walk** needs `metadata/nav_partition = 2` on the place root, and the storm and exterior in group `nav_skip`.
- **Frame time** (ultra, 1920x1200, median, with storm and exterior): ShotBalcony 11.6 ms, ShotGallery 11.5, ShotAcross 11.0. Over the 10 ms budget.

### Shell lamps to turn down

The shell's own lamps wash out the pools. Put these overrides in the assembled place (`<shell>` is the shell's node path):

```
[node name="Corona" parent="<shell>/Lamps"]
light_energy = 2.3

[node name="CoronaGlobe0" parent="<shell>/Lamps"]
light_energy = 0.6

[node name="CoronaGlobe1" parent="<shell>/Lamps"]
light_energy = 0.6

[node name="CoronaGlobe2" parent="<shell>/Lamps"]
light_energy = 0.6

[node name="CoronaGlobe3" parent="<shell>/Lamps"]
light_energy = 0.6

[node name="CoronaGlobe4" parent="<shell>/Lamps"]
light_energy = 0.6

[node name="CoronaGlobe5" parent="<shell>/Lamps"]
light_energy = 0.6

[node name="Under0" parent="<shell>/Lamps"]
shadows = false
energy = 1.5

[node name="Under2" parent="<shell>/Lamps"]
shadows = false
energy = 1.5

[node name="Under4" parent="<shell>/Lamps"]
shadows = false
energy = 1.5

[node name="Under6" parent="<shell>/Lamps"]
shadows = false
energy = 1.5

[node name="Under1" parent="<shell>/Lamps"]
energy = 1.5

[node name="Under3" parent="<shell>/Lamps"]
energy = 1.5

[node name="Under5" parent="<shell>/Lamps"]
energy = 1.5

[node name="Under7" parent="<shell>/Lamps"]
energy = 1.5
```

## Stores (`stores.tscn`)

Furnishing only, in the drum's own frame: origin at the centre of the start disc, +X the window slot, −Z onward. Bench: `places/arm-room-stores`.

- **Instance it** either as a child of the `drum_stores.tscn` node with no transform, or as a sibling at `position = Vector3(9.79, 7.09, -39.18)`, `rotation_degrees = Vector3(0, -14.036, 0)`. (The drum scene carries that yaw itself; the room does not.)
- **Brings** lamps, reflection probes, `Indoors`, `StormShelter`, storm bed and one creak. It does not bring the storm; set `cloud_steps = 40` on that.
- **Hand-edit the scene.** Only the stock (racks, low shelf, hangings, curtain, week table, tasting table, dust sheet) is generated: `uv run --with numpy --with pillow python places/armillary/rooms/gen/stock.py` from the repo root. The racks read from both sides and can be reused in other rooms.
- **Landing:** `IndoorsLanding` and `ShelterLanding` cover the west gondola landing. Drop them if the assembler covers it.

### Lessons for the other drums

- **Tilt the `Indoors` boxes with the drum** (rotation x = its lean) and make them cover the whole circle, 7.6 × 7.6 m, overlapping 0.4 m, `probe_blend = 0.05`. Level boxes miss the vault and fade at the floor, and the storm's blue then gets in: teal floors, white ribs, seams across props. The box corners stick out of the hull, so check nearby exterior surfaces in the assembled ship.
- **Reflection probes stay level**, one per terrace, `ambient_mode = 0`, `reflections = false` on the `Indoors`.
- **Pools need little fill:** `base_ambient_energy` 0.085 and pendant `spill` 0.025. At 0.16 and 0.05 the cream wall was evenly beige and the room looked ambient-lit.
- **Break the axis with things that stand out from the wall**: racks across the drum, a table in the middle of the floor, something hung under a tie beam. Pieces along the walls only leave a tunnel of ribs over a bare floor.
- **One used thing in the middle of each terrace, under a lamp**, did more than more stock along the walls.
- Wall pieces on the left sit at yaw about 84 (+Z props) or −95.5 (−Z props); the wall line at a level is x = √(12.25 − ((level − 0.1756·run)·0.985)²).

## Long room (`long.tscn`)

Bench: `places/arm-room-long`. Exercise room and long gallery on three terraces.

- **Instance** at the drum's transform: position `(-9.79, -7.09, 39.18)`, yaw `165.964`. Inside the scene a point is (across, height, −run from the Deck door).
- **Brings** lamps, reflection probes, `Indoors`, shelters, storm bed and one creak. It does not bring the storm; set `cloud_steps = 40` on that. No shell lamps need turning down.
- **Landing:** `IndoorsLanding` and `ShelterLanding` cover the car landing outside the side door. Delete them if the landing brings its own.
- **Lectern:** the chalk outline (`LecternSpot`) marks its place, at about `(1.1, -2.08, -4.5)`. The reader stands on the chalked feet with the board behind, facing −Z, toward the chair marked Reserved.
- **Slot side:** everything against the rail (chart table, walking bench) is under 0.9 m. Keep it so.
- **Hammock:** its own reading beam reaches the pillow from behind the canvas, so `LampBed` lights the pillow. `LampBeam` and `Glow` are raised here through editable children.
- **Small pieces** (`voyage_desk`, `handle_board`, `pace_line`, `pace_counter`, `walks_bench`, `lectern_spot`, `reading_stool`, `reserved_card`, `board_back`, `board_feet`, `coffee_table`, `dinner_card`) come from `uv run --with numpy --with pillow python places/armillary/rooms/gen/long_bits.py`. `long.tscn` is edited by hand.
- **Numbers that must agree:** day 117, 585 km rowed at 5 km a day, 2 340 km home (arriving day 468), 67 turns of the line to 1 km.

## Listening room (`listen.tscn`)

Furnishing only, in the drum's own frame: origin at the centre of the start disc, +X the window slot, −Z onward. Bench: `places/arm-room-listen`.

- **Instance it** either as a child of the `drum_listen.tscn` node with no transform, or as a sibling at `position = Vector3(-105.96, 46.19, -18.13)`, `rotation_degrees = Vector3(0, 80.292, 0)`. (The drum scene carries that yaw itself; the room does not.)
- **Set `bilge_energy = 0.5` on the drum instance.** At its default of 2.2 the lamps hidden under the floors turn the slot side and the window ribs evenly orange, and the room stops being dark.
- **Brings** lamps, three reflection probes, five `Indoors`, `ShelterDrum`, storm bed and point sounds. It does not bring the storm; set `cloud_steps = 40` on that.
- **Landing:** `IndoorsLanding` and `ShelterLanding` cover the gondola landing at the entry door. Drop them if the assembler covers it.
- **Weather door:** `WeatherDoorSpot` (Marker3D) at (0, 8.96, −28.2), floor centre of the far end wall. The way to it from the last stair is clear.
- **Berth:** the sleeping berth under the top terrace (`berths`, edge 3) is hidden by `Baffle`, the felt screen behind the horns. Closing the berth in the shell would be cleaner.
- **Lightning:** `StormAnswer` listens to the storm's `strike`. Two pendants and the sign flutter, then a whistler falls from the horns 1.6 to 3 s later, at most once in 14 s.
- **Lamps:** the chair and cot lamps are overridden through `[editable path]` at the end of the scene. Keep the answer key lamp's `spill` at 0: its spill light shows in the end glass as a white moon.
- **Sound (dB):** storm bed −23, creak −21, sferics at the receivers −17, chorus at the horns −16, tape loop call −11, whistler from the horns −7.
- **Hand-edit the scene.** The sign, tape loop, rolls, baffle, flex, answer key and aerial feeders are generated: `uv run --with numpy --with pillow python places/armillary/rooms/gen/listen_bits.py` from the repo root. The flex and feeders are in the drum's frame and fit only this drum.

## Helm (`helm.tscn`)

Furnishing only, in the drum's own frame: origin at the centre of the start disc, −X the window slot, −Z onward and down to the glass. Bench: `places/arm-room-helm`.

- **Instance it** as a child of the `drum_helm.tscn` node with no transform, or as a sibling at `position = Vector3(105.96, -46.19, 18.13)`, `rotation_degrees = Vector3(0, -99.708, 0)`.
- **Set `bilge_energy = 0.5` on the drum instance**, as for the Listening room; `cloud_steps = 40` on the storm.
- **Brings** lamps, three reflection probes, five `Indoors`, `ShelterDrum`, the storm bed and a creak. `IndoorsLanding` and `ShelterLanding` cover the gondola landing at the entry door: drop them if the assembler covers it.
- **Lamps:** the chart desk's own lamp is raised to 1.0 through `[editable path="ChartDesk"]` at the end of the scene. The other levels are set on the instances. Keep the glass end dimmer than the terraces above it, or the storm disappears behind reflections.
- **Flight controls** are `helm_pedestal` (three loop-current levers, two trim wheels, heading card 072), not the wheel in `props/stores/helm_controls`. Place only one of the two in the ship.
- **Berth:** the shell's sleeping berth (`berths`, edge 1) is behind the forty dials. Closing it in the shell would be cleaner.
- **Passages that are only just wide enough:** behind the pilot's chair (`LampWatch` to `WatchTable`) and round the armchair on terrace 4. Run `walk` after moving anything there.
- **Ribs cross the plain wall every 2 m and slant.** Hang things midway between two: run × 0.9189 − level × 0.3946 = 8, 10, 18, 20.
- **Hand-edit the scene.** The pedestal, tilt bob, stair lockers and conduits are generated: `uv run --with numpy --with pillow python places/armillary/rooms/gen/helm_bits.py` from the repo root. The lockers fit this drum's stairs, the bob's line (4.65 m) fits its place by the chair, and the conduits are in the drum's frame.

## Lens room (`lens.tscn`)

Furnishing only, for the steep drum: eight floors climbed by stairs. Bench: `places/arm-room-lens`. Floors, from the ground door up: floor glass, survey camera, eyepiece and plates, darkroom, comparator, chair at the slot, navigator's table, wiped board.

- **Instance it** as a child of the `drum_lens.tscn` node with no transform, or as a sibling at `position = Vector3(-38.26, -98.33, -27.36)`, `rotation_degrees = Vector3(0, -125.569, 0)`. (The drum scene carries that yaw itself; the room does not.)
- **Set `bilge_energy = 0.35` on the drum instance.** At its default of 2.2 the lowest floor is washed orange and the floor glass no longer reads.
- **Brings** lamps, eight reflection probes, four tilted `Indoors`, `ShelterDrum`, storm bed and one creak. It does not bring the storm; set `cloud_steps = 40` on that.
- **Landings:** `IndoorsLandingLow/High` and `ShelterLandingLow/High` cover the landings outside the floor 1 and floor 8 doors. Drop them if the assembler covers those.
- **Lamps:** overridden through `[editable path]`. Keep `spill = 0` and `light_specular = 0` on the pendants' `Pool`: otherwise each shows in the slot glass, from several floors away, as a white ball.
- **Don't hand-edit the scene.** The layout is generated: edit `gen/lens_floors.py` (contents) or `gen/lens_layout.py` (frame, lamps, probes, markers), then run `python3 places/armillary/rooms/gen/lens_layout.py` from the repo root. It also writes the bench's `route.tscn`. The floor plates and the knock card come from `uv run --with pillow python places/armillary/rooms/gen/lens_bits.py`.

### What a tower needs that a gallery does not

- **Work per floor, not along an axis.** The generator places things as (x, metres north of the floor's centre, height above it), since each floor's centre shifts with the lean.
- **The stairs own the plan.** They arrive at the north on one side and leave from the south on the other, swapping sides each floor, so the route crosses every floor diagonally. Put the ensemble beside that diagonal and keep the last stair tread and the next stair foot clear. Run `walk` after every move; most first placements blocked it.
- **Arrivals have no floor to furnish.** On odd floors the stair comes up against the north-east wall. A small lamp and one object on the wainscot ledge (top at 0.92 m) give the climber something to see.
- **Light leaks between floors** through the stair wells and the slot, so use fewer, lower pendants than in a gallery: one pool per floor, plus the ledge lamp.
- **One probe per floor, level; `Indoors` tilted** along the drum's axis, each box covering about two floors.
- **Number the floors.** They look alike from the stairs, so each has an enamel plate on the arrival side.

## Chart loft (`chart.tscn`)

Furnishing only, in the drum's own frame: a point is (across, level, −run). Bench: `places/arm-room-chart`. Eight floors, one job each: index, map chest, print shop, mathematics, rest, glass relief, looking out, chart table.

- **Instance it** as a child of the `drum_chart.tscn` node with no transform, or as a sibling at `position = Vector3(27.73, 71.26, 19.83)`, `rotation_degrees = Vector3(0, -125.569, 0)`.
- **Brings** lamps, reflection probes, `Indoors`, a shelter, storm bed and one creak. It does not bring the storm; set `cloud_steps = 40` on that. No shell lamps need turning down.
- **Landings:** `IndoorsLandingLow/High` and `ShelterLandingLow/High` cover the landings outside the floor 1 (south) and floor 8 (east) doors. Drop them if the assembler covers those.
- **Lamp overrides:** the bed's `Set/LampBeam` and `Set/Glow` are raised, and every pendant's `Pool` has `light_specular = 0` (with `spill = 0`), through editable children; the tripod, standard, desk and picture lamps also have `light_specular = 0`. Without that each lamp is a white ball in the slot glass. Everything else uses the lamps' own properties.
- **Generated, so don't hand-edit:** change `gen/chart_plan.py` (one `put(name, prop, floor, x, metres north, yaw, height)` per piece, plus shots and waypoints), then `python3 places/armillary/rooms/gen/chart_layout.py`. It writes `chart.tscn` and the bench.
- **Small pieces** (`chart_strip`, `chart_line_seps`, `chart_line_high`, `chart_stand`, `chart_stand_pair`, `chart_cords`, `chart_hoist`, `chart_chalk_yes`, `chart_chalk_no`, `chart_bin`, `chart_pile`, floor plates `chart_plate_1..8`, pinboards `chart_pins_1..7`, the hanging contour mountain `chart_absentee`) come from `uv run --with numpy --with pillow python places/armillary/rooms/gen/chart_bits.py`.
- **Frame time** (ultra, 1920x1200, median, in the bench): M_Maps 7.6 ms (p95 12.2), N_Chart 7.4, P_Back 7.2; other views not measured.

### What the first tower needed that the galleries did not

- **Lay out by floor, not by run.** Every floor has the same plan, mirrored: stairhead on one side, next stair's foot on the other. Hence the generator.
- **You arrive facing the glass and turn round.** So each floor has two pictures: something low by the window, and the floor's main piece against the south wall.
- **Keep 0.7 m or more between the stairhead rail corner and whatever stands by the window.** Less than that closes the floor; it was the only thing that broke the walk.
- **Walls lean and carry a rail at 1.05 m.** Flat pieces go on feet, on cords from a beam, or beside the stairs where the lining is near vertical. Wall brackets end up hanging in the air.
- **At each stair foot you walk straight at a bare wall.** Floors 1 to 7 have a lit pinboard there, tilted to lie on the lining (`lie()` in `chart_layout.py`), and floors 3, 5 and 7 a lamp on the ledge you face as you arrive.
- **The well is only the stair holes.** Long vertical things (flight strip, hoist) go beside a stair, where you pass them twice.

## Deck (`deck.tscn`)

Furnishing only, all round the ring. Bench: `places/arm-room-deck`.

- **Instance it** at the origin, unrotated, as `DeckRoom`, beside `parts/centre/deck.tscn`.
- **Don't hand-edit the scene.** Edit `places/arm-room-deck/layout.py` (things placed by bearing and radius) and run `python3 places/arm-room-deck/layout.py` from the repo root. It writes this scene and the bench, and warns about things through walls or glass, overlaps, and passages under 2 m.
- **Copy the shell overrides** or the pools wash out: every node with `parent="Deck/..."` in `places/arm-room-deck/place.tscn`, with `Deck` changed to the shell's path. They switch off the pendants between stops, set the rest (`spill = 0.03`), dim each `EndLamp` to 0.25, and set `base_ambient_energy = 0.05` on each `IndoorsN`.
- **Brings** its own lamps and local pendants. It brings no `Indoors`, shelter, storm or sound.
- **Frame time** (ultra, 1920x1200, median, in the bench): ShotLongLibrary 9.5 ms (p95 14.7), ShotLongDesk 7.5. The library is the heaviest stretch; add no more shadowed lamps there.

## Status in the assembled ship (2027-01-01)

- **In `place.tscn`:** every room. Chart loft, Lens room and Helm are `Room` under their drum nodes, with no transform; the Deck is `DeckRoom` at the origin, with its shell overrides copied from the bench.
- **Passing at the bench is not enough.** The walk's 5 cm grid lands differently in the ship, and gaps that pass narrowly at the bench closed there: the survey camera, the Chart loft sink, the pilot's watch table and the pedestal each moved 6 to 15 cm. Leave 0.7 m, not the minimum.
- Pendants: `lamp.gd` swaps in `shade_inner_lit.tres` while a pendant is on, so the lining glows. Spill is 0.03 in Lens (0.12 made the rails glare) and 0.12 in Chart.
- `ship_lod.gd` stops anything drawn with a shader that reads `TIME` from casting shadows.
- **`SunGlow`** (`parts/centre/sun_glow.gdshader`) is a warm veil inside the globe, seen only from outside it and faded out within 24 m. Brightness: `strength` on its material in `place.tscn`.
- **Things that move and need no shadow** (clock hands, needles, the record, the recorder drum) are listed in `NO_SHADOW` in `ship_lod.gd`. Add new ones there, or their lamp's shadow is redrawn every frame.
- **Sun hearth (`sun_hearth.tscn`)**, hand-written, same frame as `sun_hall.tscn`: chart table, rug, wing chair, standard lamp, revolving bookcase.
- **Reflection probes:** `project.godot` allows 160 (was 96). Godot crashes ("Index p_index = -1") when the ship has more than the limit, so count them when adding rooms.
- `ship_lod.gd` captures every one-shot probe while loading. Without it the first frames in a drum are pale blue.
- In the hall, `CoronaGlobe1/3/5` are off and `0/2/4` are at 1.2, to save frame time.
- `ship_lod.gd` turns off the five lamps under the hall floor (`Keel*`) while the camera is inside the hall: 0.5 ms, and nothing there shows them. Lamp shadows cost little here; most of the frame is lit surface at native resolution.
