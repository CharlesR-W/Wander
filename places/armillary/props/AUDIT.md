# Audit of the written matter

Read from the six generators, the text that gets painted on the props. Nothing has been changed. Paths are from `props/`; **fix** lines are suggestions. The current ship, from `brief.md` and the newer parts: rings at 77.4 / 115.4 / 144 m, 80 m/s, 78° N, about 2 400 m up, Halo moving ±25°.

## Fixed (day 117)

The text fixes below are applied in the generators and the affected images, meshes and scenes are regenerated. The sections after this one are the audit as first written, so their quotations and line numbers are the old ones.

**Changed**
- **A1.** Radiograms 13, 19, 25 and 31 December, New Year wishes on the newest. Calendar crossed off to 31 December. Pencil stubs 8 September to 27 December. Lemon-tree ruler ends at "now".
- **A2.** Milk: 80 laid in, 4 used, 76 left, and the tins wall matches. Coffee slate 29¼ / 30¾ kg. "Nailed shut again" is day 117, not 118.
- **B, D1.** Tea is for Sundays; "ask somebody", "say something aloud", "1 chair. Noted." and "shirker!" reworded. The lemon tag keeps the one visitor joke.
- **C1.** 0.905 km and 646 times round; 80 m/s and 144 m give 52 volts a turn. `em/SPEC.md` has the new radii.
- **C2.** Heading 072 on the binnacle, flight log and gravimeter (correction now +331 mGal). The binnacle's iron mark was on the reader's side, where the card shows 252; it is now on the far side.
- **C3, C5.** "Ship" for "station" on the maps; "flat ice" in the Sun log.
- **C4.** `em/SPEC.md` says the charts' growing shift is the true one.
- **C6.** Air speed to 200 knots; HALO ANGLE, 30-0-30; loop current "x 1400 turns".
- **D2 to D5.** Every listed cut made. "Dogs I Have Not Owned" is now "A History of Fog", "GLASS EYES" is "LENSES, ODD", "hello again" is "bigger again".
- Also: the washing-up rota is written smaller, since a line ran off the paper.

**Left, and why**
- **A3.** The Instruments barograph agrees with its own trace and is not placed.
- **A4, A5.** They hold if the ship flew earlier winters. "Third winter", "Station col" and "Station Ice" stay for the same reason.
- **B.** "serves 40" is a maker's mark.
- **C7, D6, D7, E.** Advice on what to place, not text.
- `em/prototype.html` still draws the old radii and the fixed shift.
- Not in the audit: air speed reads 155 knots and "WIND ON THE GLASS" 58. They want one explanation.

## First five to fix

1. **The Personal group runs 18 days ahead** (to day 135, not 117). A1.
2. **Milk: "80 laid in, 80 left"**, beside opened milk tins. A2.
3. **The Halo is its old size** on the rowing graph and a Chart loft board. C1.
4. **Five pieces give four headings**, and the maps call the ship a "station". C2, C3.
5. **Two kinds of joke are told too often**: "there is only me" (10 or more) and "nothing there, good" (5). D1, D2.

## A. Day count

Day 1 is 6 September (door shut), so **day 117 is 31 December**. The Stores pieces and the sextant card (`instruments/gen/record.py:291`, "Date: 31 xii.") agree.

**A1. Personal is at day 135.**
| file | exact text |
|---|---|
| `personal/gen/build2.py:14` | "(crossed off to 18 January)"; the drawn crosses are at `personal/gen/textures.py:70`, `n <= 18` |
| `personal/gen/textures.py:30-33`, repeated in `personal/gen/build.py:79-80` | radiograms "18 JAN", "12 JAN", "6 JAN", and "31 DEC" with "QUEEN H5. HAPPY NEW YEAR." |
| `personal/gen/textures.py:155` | pencil stubs "Sep 2\|Sep 21\|…\|Dec 22\|Jan 9". "Sep 2" is also before the door shut |

Fix: move every date back 18 days, cross off to 31 December, and move "HAPPY NEW YEAR" to the newest radiogram, which then falls on 31 December: today. The lemon on 14 January can stay as something to look forward to.

**A2. Stores ledger against the kitchen.**
- Milk. `stores/gen/art.py:125`: "Milk: 80 laid in, 80 left. I take it black." (`stores/gen/stores.py` repeats it: "80 laid in, 80 left: for ever.") Against it: an opened milk tin used as a planter (`rest/gen/kitchen.py:105`), and milk tins at `rest/gen/kitchen.py:139` and `rest/gen/coffee.py:108`. Fix: relabel those three tins. The ledger line is the better joke.
- Coffee. `rest/gen/coffee.py:183`: "used  28 kg / left   22 kg / days  plenty". The ledger has 29¼ kg used and 30¾ left. Fix: make the slate match; keep "plenty".

**A3. The week's weather.** `instruments/gen/record.py:169`: "the fall that has not stopped since Thursday". `stores/gen/helm.py:156`: "a hard drop at the end of Wednesday, and up since". Fix: place only the Stores barograph (ALLOCATION does).

**A4. Dates from before 6 September.** These need a rule, and the easy one is *the ship has flown earlier winters; the occupant is alone since 6 September*.
- `sun/gen/props.py:359`: the year card, which includes "21 Jun", "2 Aug" and "14 Nov".
- `sun/gen/props.py:300`: "first one, 14 Mar", and "ran 11 004 h" (458 days of running).
- `charting/gen/maps.py:40, 46, 130`: "Third winter".
- The Sun's reel shelves, labelled for twelve months.

Fine as they are, since they look ahead: "next, day 121" (`stores/gen/art.py:115`), "118  121" (`charting/gen/boards.py:110`).

**A5. The last sun.** "19 November: last sun" (`personal/gen/build2.py:14`, `textures.py:61`) and "cloud. 41st day." (`instruments/gen/record.py:291`) agree with each other. At 78° N the real last sun is in late October (from memory, not computed). Leave it, or change both together.

## B. One occupant

**No piece names the occupant or puts a second person aboard.** The chess partner, the cook and the letter writers are all elsewhere. Three texts could be misread as company:
- `rest/gen/coffee.py:147`: "serves 40" (an urn plate; fine as a maker's mark).
- `rest/gen/make_mats.py:129`: "TEA\n(guests)".
- `personal/gen/build.py:150`: "1 is for the first visitor."

Keep one of the last two.

## C. Fiction and magnitudes

**C1. Old ring sizes.**
- `stores/gen/art.py:141` and `stores/gen/gym.py:104`: "once round the Halo", "0.804 km", "727". That is a radius of 128 m. At 144 m: **0.905 km and 646 times** (585 km rowed is right: 5 km × 117).
- `charting/gen/boards.py:57`: "twenty metres a second, a gauss every ten metres:", "π (128)² × 20 × 10⁻⁵". At 144 m and 80 m/s this comes to **52**, not 10.3.
- `em/SPEC.md` (line 29) also has the old rings, 70 and 98. It is not a prop, but it is probably where these came from.

**C2. Headings.** Pick one. **072** has the most support.
| file | text |
|---|---|
| `sun/gen/logbook.py:12`, `sun/gen/art.py:93` | "Heading 072", "TRACK 072" |
| `stores/gen/art.py:147` and its neighbours (flight log) | 071 to 074: fits |
| `stores/gen/helm.py:84` (binnacle) | "Steering 031" |
| `instruments/gen/record.py:252` (gravimeter) | "hdg 090" |

If 072 is chosen, recheck the gravimeter's "+342 mGal", which depends on the heading.

**C3. The maps describe a fixed station.** `charting/gen/maps.py:40` "from the station col."; `:73` "the station recorder"; `:132` "The whole of the country the station passes over."; and the place name "Station Ice" (`:38`). Fix: "ship" on lines 73 and 132. "Station col" and "Station Ice" can stay if they mean an old ground station.

**C4. How far the ghost range is displaced.** `charting/gen/art.py:68`: "2217" and "31°". `charting/gen/maps.py:58`: "no shift in the west. 1 900 m by easting 420." `em/SPEC.md` uses a single fixed shift of (1100, −700) m, about 1 300 m. Fix: treat the charts as right, since the growing shift is the Chart loft's story, and add a line to the SPEC. What the visitor sees on the computer display will not match until then.

**C5. Ice or water below.** `sun/gen/logbook.py:14` "optical shows flat water."; `charting/gen/maps.py:47` "flat ice here on Sheet 1." Fix: "flat ice" in the log.

**C6. Dials.**
- `stores/gen/art.py:155`, AIR SPEED stops at 120 knots; 80 m/s is 155 knots. Fix: run it to 200.
- `stores/gen/art.py:155`, "HALO BEARING" is a full 0 to 360; the Halo moves ±25°. Fix: a centre-zero dial, "HALO ANGLE".
- `stores/gen/art.py:156`, "LOOP CURRENT … kiloamperes", 0 to 10. The Sun console works in mega-ampere-turns. Both can hold only if the turns are stated.

**C7. Compasses beside giant magnets.** The dip circle ("DIP  86°", `instruments/gen/record.py:303`) and the binnacle would read the loops, not the Earth. ALLOCATION leaves both out.

Checked and sound: coffee ledger arithmetic, rowing total, focus 1 200 m, E flat at about 620 Hz, log heights.

## D. Tone

Mostly right: dry, particular, and of its period. No steampunk in the writing. The trouble is repetition, because each group told the same joke.

**D1. "There is only me."** Keep three or four, in different rooms.
| keep | text |
|---|---|
| yes, Stores | `stores/gen/art.py:125` "Who ordered the milk?   (I did.)" |
| yes, Deck | `rest/gen/beds.py:22` "03.15 a light?\n03.16 me,\n  reflected" |
| yes, kitchen | `rest/gen/kitchen.py:109` the rota, but cut either "(2nd warning)" or "shirker!" |
| one of these | `personal/gen/build.py:150` "1 is for the first visitor."; `rest/gen/kitchen.py:201` "Many happy\nreturns.\n  — me" |
| cut | `charting/gen/art.py:62` "found. ask somebody."; `charting/gen/boards.py:102` "say something aloud today"; `personal/gen/build2.py:41` "1 chair. Noted."; `rest/gen/make_mats.py:129` "TEA\n(guests)" |

**D2. "Nothing there, good."** Keep the first two.
- `sun/gen/art.py:66` "nothing here." / "looked again 4:10, still nothing". Keep: it is the story.
- `instruments/gen/record.py:252` "A mountain\nwith no weight. Good." Keep.
- `stores/gen/art.py:147` "Ghost range to port. Not there." Plain it down.
- `sun/gen/props.py:63` "reads nothing. good." Cut "good."
- `personal/gen/build2.py:172` "suns   0, resting". Cut "resting".

**D3. The same device twice in the Listening room.** `instruments/gen/listen.py:211` "It is only the filter.\nIt is only the filter." and `:293` "(Lightning. It is lightning.)". Keep the filter; end the other at "from the far side of the world."

**D4. Two apologies.** `stores/gen/art.py:114` "opened day 61. sorry." (keep) and `charting/gen/art.py:114` "no. 6 added by me. sorry" (cut "sorry").

**D5. Too cute.**
- `sun/gen/props.py:300` "went out laughing"
- `rest/gen/make_mats.py:129` "STARTER\nfeed me"
- `charting/gen/art.py:15` book title "Dogs I Have|Not Owned"
- `stores/gen/art.py:129` drawer label "GLASS EYES"
- `instruments/gen/record.py:98` "left shoe" in the list of false signals: "kettle, lamp" is enough
- `instruments/gen/record.py:214` "one teaspoon nobody can explain" (description only)
- `charting/gen/boards.py:112` "hello again" (mild)

**D6. Repeated visual gag.** Coffee rings as data appear on `board_sash`, `board_rolling` and `find_coffee_rings`. Show one.

**D7. Steampunk watch (shapes, not words).** The binnacle, the coffee roaster, and the red flywheel mill on `coffee_bench`. Keep them out of hero views. In the shared library, avoid `industrial_pipe_lamp` and `wooden_candlestick`.

**Hold on to:** "Still watching." and "Rain, but a better sort."

## E. Duplicates across groups: which to use

| thing | use | leave |
|---|---|---|
| shirts drying or pressed | `shirt_rail` (Long room) | `shirt_and_tie`, `rest_ironing`, `ironing_board`, `rest_washing_line`. If an ironing board is wanted, the Personal one |
| barograph | Stores' (Helm) | Instruments' |
| iron-filings tray | Sun's `iron_tray_stand` | Instruments' `iron_tray` |
| still centre of the field | Sun's `still_point` | `magnetometer_pier` |
| strike recorder in the Sun | `loop_recorder`, already placed | `strip_recorder` |
| comparing two pictures | `comparator` (Sun) and `stereo_comparator` (Lens): different jobs | `stereo_stand` |
| valves | both `spare_valves` (Sun) and `valve_rack` (Stores): different stories | none |
| a bob showing the tilt | `find_tilt_bob` (Sun) and the one on `instrument_board` (Helm): far enough apart | a third |
| unfinished tune | `whistler_score` | `music_corner` |
| rug in the Listening room | the one built into `listening_chair` | a second rug under it |
| library steps | `library_steps` in the Sun and the Long room | Stores' `stepladder` outside the Stores |
| a row of computer ranks | separate bays, as built | `rank_of_nine`; it would repeat `bay_power` |
| binoculars | `binoculars_sill` on its own | other pieces with a pair, in the same view |
