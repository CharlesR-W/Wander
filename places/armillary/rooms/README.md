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
