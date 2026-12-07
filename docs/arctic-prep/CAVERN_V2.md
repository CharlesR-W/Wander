# Cavern v2: layout

Wing frame throughout (master = wing + (−112, −23, −6.2)); x east, z south, y up. v1 is kept in
`places/arctic-station/wings/_old/cavern_v1.tscn`. Fixed and unchanged: T10, the L-2 hallway, the
flights, airlock 1 (T11 at x 24.7, T12 at x 22.1, sill y 4.5, z 0). Everything west of x 22 is new.

## Idea

The descent from L-2 is plain, cold and industrial. The cavern then builds: a modest ice chamber,
a blue slot that narrows, a low hall of pillars, a squeeze you duck through, and then the largest
space in the station, seen from a steel catwalk high on its wall: a hall 72 m long and 26 m high,
mostly black. You see its size from a few tiny far lights, a string of marker lamps across the floor,
a footbridge over a split in the floor, and a pale far wall lit from below. That line of lamps is the
obvious path, and it ends at the far wall by a frozen pool: the heart of the thing, and only ice.

The room is not on that line. It is under the catwalk you arrived on, down a short side bay at
floor level behind a fallen block, where one lamp on a stand is on. You find it by wandering, or
on the way back when you face east again and see that one light. Behind the steel door and its airlock
is a small, low, warm plywood cabin that people built at the bottom of the wonder so they could
have a kettle on. It has its back to all of it: no window, nothing that explains.

The far room is clean and never used. This one is used and ordinary.

## Regions in order (the main line)

```
                 N (−z)
   x −137                     −101                    −65      −53        −29   −1         22
     +------------------------------------------------+ . . . . . . . . . . . . . . . . . .
     |   E  GREAT HALL  floor −12, crown +14           |     C  PILLAR HALL     B  SLOT   A VESTIBULE
     |                                                 |  D  floor −3, 7.5 high  0 → −3    floor 0
     |  ~ ~ pool ~ ~  ‖fissure‖   o  o  o  o  shelf  ===C4==P2=squeeze===( pillars )====slot~~~~( ) [P0]=AL1
     |  ~ (−12) ~ ~ ~ ‖ −32   ‖=B1=  o   o  ramp   S2  |                                     S1 down
     |  ~ ~ ~ ~ ~ ~ ~ ‖       ‖        o    o          |   bay ]AL2[ room (−12)
     +------------------------------------------------+
                 S (+z)
```

| # | region | shape (IceCavern) | floor y | what it is for |
|---|---|---|---|---|
| A | Vestibule | chamber centre (10.5, 0, 2), size (23, 11, 26): x −1..22, z −11..15 | 0 | the arrival. Airlock 1 opens onto steel balcony P0 (y 4.5, x 18.6..22, z −1.5..1.5). Ahead: a dark chamber and, at its far west end, the slot's mouth with a faint blue glow. Stair S1 (2 flights of rise 2.25, run 3.64, landing 1.2) goes down along the east wall toward +z over a scree of fallen blocks, out of the central view, so the first view has no railings across it |
| B | Slot | passage (1, 0, 3) → (−7, −0.5, 6) → (−15, −1.4, 2) → (−23, −2.3, 5) → (−29, −3, 3), w 2.8, h 11 | 0 → −3 | narrow, tall, winding and blue; you walk on the ice. One bulb on a cable halfway; a cable run along the wall |
| C | Pillar hall | chamber centre (−41, −3, 3), size (24, 7.5, 24); 10 pillars r 0.6–1.6 | −3 | low and wide; you thread through ice columns. A lamp on a tripod in the middle, survey stakes |
| D | Squeeze | passage (−51, −3, −4) → (−57, −3.25, −6) → (−64, −3.5, −5), w 3.4, h 2.5 | −3 → −3.5 | low and pressing, about 13 m long, opening into E. Headroom ≥ 2.2 is guaranteed by `clear` |
| E | Great Hall | chamber centre (−101, −12, 0), size (72, 26, 44): x −137..−65, z −22..22, crown +14 | −12 | the reveal. The squeeze exits 8.5 m up the east wall onto platform P2 (−66.5, −3.5, −5). Catwalk C4 hugs the wall north to z −16; stair S2 (2 flights, 2.25 + 2.25, toward −x) goes down over scree to an ice **shelf** at −8; the shelf ramps on the ice down to the floor (4 m over ~18 m, 12°) along the north wall, with rope on stakes along its open edge. Marker lamps lead from the shelf foot across the floor to bridge B1 |
| E′ | Fissure | passage (−113, −32, −26) → (−111, −32, −6) → (−114, −32, 8) → (−112, −32, 26), w 4, h 21 | −32 (unreachable) | a split right across the hall, black below. Footbridge B1: walkway 9 m long, x −108..−117 at z 0, y −12, railings, no legs |
| E″ | Frozen pool + far wall | flat floor x −120..−135 (flat spots); dark glossy pool mesh at y −11.98 | −12 | the end of the obvious path. A floodlight on a stand at the pool's edge rakes the west wall upward; a last survey stake; a sledge of equipment |
| F | Bay | passage (−72, −12, 7) → (−64, −12, 8) → (−58.2, −12, 8), w 4.5, h 5; a fallen block (sharp blob) at (−73, −12, 4) screens the mouth from P2 and the shelf | −12 | the side passage with one lamp on |
| G | Airlock 2 | steel chamber x −58.2..−55.6, z 6.8..9.2 (interior 2.4 × 2.4 × 2.8), portal at (−58.2, −12, 8) facing −x; doors T13 at x −58.1, T14 at x −55.7, both slide | −12 | as airlock 1, a bulkhead plate in a flat cut of the ice |
| H | Cavern room | Room x −55.4..−50.6, z 6.0..10.0 (4.8 × 4.0), ceiling 2.4, door in its west wall | −12 | the room (below) |

Distances: airlock 1 → squeeze exit about 95 m; P2 → pool about 70 m; total wander there and back
4–6 minutes. Clearance to the rest of the station: the whole cave is master x −250..−87, z −32..+20,
y −55..−9; the crevasse (master z ≤ −91) and everything else are far away. The room's ceiling
(−9.6) is 6.6 m below the pillar hall floor (−3).

## The room

Interior 4.8 × 4.0 × 2.4: plywood walls and ceiling, a worn brown vinyl floor. You enter from the
airlock at the west end of the room. Kit (props in `assets/library/models`, CSG for the rest):

- a fluorescent batten on the ceiling, warm-white and slightly green, on a switch by the door. It is
  on when you arrive (someone left it on).
- a small steel-framed table with two chairs (SchoolChair_01 or similar), one pushed back;
- on a worktop: an electric kettle, two used mugs (one with a ring stain), a jar, and a tin;
- coat hooks with two winter jackets, boots under them;
- a wall-mounted bar heater, glowing orange (a dim warm OmniLight), with a fan heater hum;
- a calendar (`--art`) on an ordinary month with nothing written on it;
- a first-aid box, a closed logbook on the table with a pen, a handheld radio on its charger;
- a steel shelf with plastic crates and a cardboard box.

Nothing symbolic, no notes, no view out. The sound is the heater's tick and hum, and the
cavern goes quiet behind the airlock.

## Light (all unshadowed except where stated)

- A: one floodlight on a stand on the floor raking the north wall; the balcony's own lamp; the slot
  mouth glows from B's bulb.
- B: one bulb on a cable. C: one tripod lamp, two dim marker lamps.
- D: none inside. Light comes in from both ends.
- E: P2 lamp (shadowed, the only shadowed light in E); 2 tripod floods at the shelf and stair; 10–12
  tiny marker lamps (emissive bulb + omni range ≤ 2.5 m) across the floor to B1 and the pool; 3 far
  floods aimed up at the roof and far walls at low energy, so the size registers faintly; 1 flood
  at the pool raking the far wall. Fog: CaveEnv's near-black depth fog.
- F: one tripod lamp in the bay (the "one lamp on"), cool white. G: dome lamp. H: batten + heater.
- Budget: ≤ 8 lights affecting any one view in practice; occlusion comes from the squeeze and slot bends.

## Sound

Room tone per region: A/C cavern ambience; B, D quieter and closer; E the cavern ambience with the
reverb bus at its largest; the bay a faint generator/heater hum through the airlock. The room has the
heater tick and a fan hum.

## Kit

A new kit node, `IceCavern` (`core/kit/ice_cavern.gd`, built by a kit subagent from
`docs/arctic-prep/ICE_CAVERN_KIT_BRIEF.md`), makes all of A–F as one implicit surface: chambers, swept
passages, pillars, blobs, shelves, portals (a flat cut with a steel bulkhead plate) and guaranteed-air
boxes for the steelwork. The old crystals and column cascades are gone; pillars and fallen blocks are
part of the ice mesh.

## Waypoints (walk)

Main: 1501–1506 approach (unchanged); 1601 P0, 1602 S1 foot, 1603 slot middle, 1604 pillar hall,
1605 squeeze, 1606 P2, 1607 C4 end, 1608 shelf, 1609 shelf foot, 1610 B1 east, 1611 B1 west, 1612 pool;
1701 bay, 1702 airlock 2, 1703 room. Dev return in `as-cavern`: hall floor, shelf, P2, slot, P0.

## Risks

- Generation time and triangle count of one 160 m implicit cave (the kit caches and splits into tiles).
- Walkability of ice floors and the shelf ramp: `walk` decides; flat spots under every stair foot.
- Light count in E: measure with `perf` after blockout and at the end, back to back.
- Too dark to read: the far lights and marker lamps carry the scale; tune by looking.

## Revisions after critique (Codex, 2026-12-06)

1. **Fissure banks**: pressure-ridge lips of ice (≥ 0.8 m, unsteppable) run along both banks
   wall to wall, broken only where bridge B1 lands, so no one can walk into the fissure.
2. **Airlock air**: `clear` boxes cover the whole of airlock 1, airlock 2 and the room, so the ice
   field can never close an airlock or show inside one; both locks are cycled both ways in `walk`.
3. **C4 clearance**: the catwalk follows the wall's contour (bending west as the hall rounds), with
   `clear` boxes over deck, rails, stair and landings; the squeeze's floor runs flush onto P2.
4. **Finding the room on the way back**: from B1's east landing, the bay lamp grazes one edge of the
   fallen block that hides the door (shot `CavShotReturn`, checked with fog on). There is a second
   path back across the floor past the bay as well as the shelf ramp.
5. **Lights**: distant marker lamps are emissive only (no light), local lights only where they show
   footing or relief; `perf` views at P2 and on the return from B1. `Indoors`, `CaveEnv`, `Cold`,
   ambience and reverb volumes are resized to the whole cave.
6. Airlock 2 is a copy of airlock 1 shifted by (−80.2, −16.5, +8): doors T13 at x −58.1 and T14 at
   x −55.5 (z 8), interior x −58.0..−55.6; the room interior is x −55.4..−50.4, z 6.2..10.6.

## Revision after the user's answer (2026-12-06, later)

User: the big cavern is right; "not too too dark, nor too bright … like exploring a natural wonder";
it should not feel dangerous but part of the base; the cavern room should not be small and should
hint at foregone grandeur (its concept is still open; the orchestrator is working it out with the user).

- **Light**: a show cave belonging to the station. Lamps at regular intervals on every walkway
  and stair, the best formations (pillars, the far wall, the fissure's lips) softly washed, and
  darkness kept for depth and distance. Distant marker lamps stay.
- **Safety**: broad stairs (1.5 m), proper steel handrails everywhere there is a drop, a steel
  balustrade along the shelf ramp's open edge instead of rope, a broad railed bridge. The fissure is
  something to look into from the bridge, never something to fall into.
- **The room is a reserved site**, not built: x −65..−57, z 0..16.3, y −12..−3 (16 × 8 m, up to 9 m
  high), at the Great Hall's floor level in its east wall (plane x −65), so its west face could become
  a glass wall looking down the whole 72 m of the hall toward the pool and the far wall. Nothing
  else in the wing intrudes on it, and the hall floor in front of it (x −72..−65) stays open.
- **Approach and door**: the bay leaves the hall floor near its south-east corner, (−72, −12, 14) →
  (−66, −12, 21.5) → (−61, −12, 22.5), and ends at airlock 2: airlock 1's design turned 90°, T13 at
  (−61, −12, 19.1) facing +z (the bay is to the south), T14 at (−61, −12, 16.5) opening north into
  the site's south wall. A bare stand-in box fills the site so `walk` can cycle the lock.
- The room section above (the crew hut) is superseded.

## The room above the hall (2026-12-06; supersedes the house, the reserved site and airlock 2)

The user: "home or house is too much - the focus is the look out onto the cave, and implying ... this was built
to be something more and isnt ... I like that it'd be elevated and able to look down and see the whole cavern".
Concept: `places/arctic-station/brief.md`. Wing frame.

- **Site.** High on the west end wall of the great hall: interior x −138.4..−130.4 (8 m deep, the back 1.5 m
  set into the ice), z −6.5..6.5 (13 m), floor −4.0 (8 m above the hall floor), ceiling −0.4. Its east face
  is one long dark-tinted glass wall looking down the whole hall (72 m) and back to P2, C4 and S2, the way in;
  the line to P2 clears the columns. Underneath, a dark timber soffit on white steel columns.
- **Approach.** A processional steel stair with birch treads, 1.6 m wide, in line along the room's north
  side: flight A from the hall floor at x −117 (west of the fissure, z −9.2) up 4 m to a landing at −8.0,
  flight B up another 4 m to an upper landing (−4.0) beside the room's north wall, and an ordinary door at
  the room's north-east corner. A white lamp at the foot and the landing; a small warm light by the door.
- **The room.** The best finishes on the base, unexplained: oak floor, birch lining with shadow gaps, a
  slatted birch ceiling between white steel beams with a shielded warm cove and a few small downlights,
  white steel posts on the glass, and a long built-in window seat the length of the glass. Its present use
  is laid over it: desk facing the back wall (pinboard, radio, task lamp), a bookcase standing in front of
  the seat, boxes put on the seat by the door, a curtain drawn across the south bay, one armchair turned to
  a heater, seedlings on a trolley, a clock. One bay of the glass stays clear: the view is the room.
- **Zones.** CaveEnv's fog runs through (so the view keeps its depth); the room is cut out of Cold,
  CaveSound and CaveReverb; its own Indoors box (before InCave in the tree), room tone.
- **Removed / moved.** Airlock 2, the bay passage, the reserved site; the pool and one great column moved
  clear of the stair.

## Pass 3: a vertical hall, a higher room (2026-12-06)

After the fresh-eyes review ("peaks at the reveal, then flat snow; the room sits too low, a box on stilts").
Wing frame.

- **Basin.** The great hall's floor drops from −12 to −20 (crown stays at +14), so P2 (−3.5) is 16.5 m up
  the east wall. The way down, all railed and broad: C4 and S2 to the north shelf (−8, as before), the shelf ramp
  to a wide **north terrace** at −12 (x −100..−110), then **S3**, two in-line steel flights with a landing
  (−16), south off the terrace edge to the basin floor (−20). The fissure deepens (floor −44); bridge B1 crosses
  it at basin level. The pool moves to a lower corner of the basin floor (south-east). Lamp posts, floods and
  column uplights all drop to the basin.
- **The climb to the room.** West of the fissure an **ice ramp** (shelf solid, about 26°, railed) climbs along the
  south side from the basin to a small terrace at −14; from there a **switchback steel stair**: three flights
  of 4 m with landings at −10 and −6 (the −6 landing looks back down the hall), arriving at −2 on a landing
  outside the room's south door.
- **The room** rises to floor −2 (18 m above the basin, a little above P2's eye), unchanged inside. It now sits
  on an **ice buttress** grown out of the west wall (a shelf solid, top −2.8) with steel brackets under the
  overhang, not on columns. The window seat is lower (0.36) with a pale cushion; more warm ambient, stronger cove.
- **Earlier regions.** Grazing light on chosen formations, the rest dimmer: one pillar grazed blue at the end of
  the slot's line of sight, two in the pillar hall; the even pillar-hall flood is turned down.
- **Second way out (stub).** A short tunnel north off the north terrace, from (−104, −12, −19) to a steel bulkhead
  with a locked airlock door at about (−103, −10.5, −33.5) facing south: capped, for a future link toward the
  observatory tunnel.
- **Perf.** Basin post lamps with shorter ranges; no new shadowed lights.

## Pass 4: the room made legible, details (2026-12-06)

- Room: limed-oak floor, birch lining in 1.22 × 2.44 sheets with joints, oak skirting, oak mullion fins, deep birch
  head, a built-in seat the length of the glass (oak top, panelled front, three cushions). Workroom moved toward the
  middle: the oak reading table as a desk facing the back wall's plan chest and pinboard, its chair's back to the glass;
  a second bookcase on the back wall; boxes on the seat and stacked by it; a jacket dropped on the seat by the door;
  the oak armchair turned to the heater on a rug; a low oak table. Glass alpha 0.38.
- Cave: P2 and C4 on a braced frame; the ramp's top continues as a ledge into the south wall; the pool removed; three
  floods and five column uplights removed, posts cut to six, grazing uplights added on the terrace wall, the wall behind
  the stair tower, the ledge, the slot wall and the squeeze exit; ice bluer in the fissure (`depth_mid`/`abyss`).

## Sound pass and picture fixes (2026-12-06)

Applied the Cavern list from `SOUND_PLAN.md` §4: ice footsteps on the cavern floor; CaveReverb on layer 20; hall bed
`arctic_plant_thrum` at −22; CaveSound at −17; a FlightTone zone over the steel flights and airlock 1; four creaks on
ice walls; room tone `arctic_room_quiet` at −21; the heater fan moved to the heater. Picture: the desk lamp is now
`arctic_table_lamp`; the jacket that read as a figure was removed; the blue line in the ceiling (ice through the
slab) was fixed by raising the exclude box; the soffit is concrete over a deeper plinth with heavier struts.

## Pass 5: the room on a cast base (2026-12-06)

The steel struts, bearers and plinth are gone. A cast concrete base (`cv_base_concrete`) runs from the room's floor down
into the ice buttress, battered back about 21°, with two piers; the glass sits 0.39 m back behind a concrete sill, a head
that hides the roof, and end piers, so from below it is one dark glass band on a solid base. Posts and upstand are dark
bronze. `UpButtress` now aims at the base. Landings are steel grating (quieter from below); the plant trolley is an oak
cabinet with a seedling trough; wall joints are 12 mm birch-edge battens, not black gaps. The unused clearcoat
`pool_ice` material was deleted.

## Pass 6: the room's exterior from concept (2026-12-06)

Concept: `places/arctic-station/concept/r8-cavern-room-exterior-3.png` (built to its arrangement, at the distance of -1).
The battered base is replaced by a vertical cast wall (`cv_base_concrete`, cool mid grey) set 0.55 m back under a thin
projecting floor slab, a stepped middle bay with two pour joints, and a thin roof slab. Ice shelves swallow its foot and
north end and form a brow over the roof and its south front corner. Two small bracketed floods at the wall's foot graze
it, a dim ice-blue omni fakes bounce, `UpButtress` is down to 1.0, and two warm omnis by the glass light the ceiling so
the window reads as a glow from the hall. Glass alpha 0.26.

## The room (agreed concept, 2026-12-06; superseded by the room above the hall)

Concept: `places/arctic-station/brief.md` "Cavern room, agreed concept". Wing frame throughout.

- **Shell.** Interior x −63.0..−55.8 (7.2 m), z 4.1..16.1 (12 m), floor −12, ceiling −8.8 (3.2 m).
  Entered from airlock 2 (T14 at z 16.4), 2 m from the west corner, so you arrive at the north end
  with the room running away from you and the glass on your left. Walls birch ply with reveals,
  white steel ceiling beams every 3 m and posts at the glass, dark carpet, white ceiling.
- **Glass.** The whole east wall (x −55.8, z 4.1..16.1, floor to ceiling): five bays between white
  steel posts. Behind it a private ice pocket that nothing else in the cave can see: chamber
  centre (−44, −15.5, 10), size (22, 10, 20) (floor 3.5 m below the room, crown −5.5, under the
  pillar hall's floor at −3), four columns, a few blocks, a portal cut flat at the glass plane.
  Its five uplights (Fixtures, `on = false`, group `cv_pocket`) are on the third switch by the door.
  Off: the glass is a near-black mirror (local glass material + an interior ReflectionProbe).
  A plain curtain drawn across the southernmost bay.
- **Use.** Backs to the glass. North end by the door: coat hooks with one coat, the switch bank
  (three unlabelled switches: ceiling pendants, desk-wall lights, the pocket). West wall: a long
  desk facing the ply wall with a task lamp, chair, a radio set opened up for repair, a pinboard of
  survey sheets; a seed tray of seedlings under a small lamp on a trolley. East side: a free-standing
  bookcase 3.6 m long standing against the glass, books facing into the room. South end: one
  armchair on a rug turned toward a small bar heater against the south wall, floor lamp, side table
  with a mug and a book. Most of the floor empty.
- **Light.** Four warm pendants down the centre (unshadowed but one), task lamp, floor lamp,
  heater glow; Indoors box with `sky_visible = false`; room tone + clock tick.
- **Cave changes.** `exclude` moves to the room box; the old site stand-in goes; waypoint 1706
  moves into the room. Nothing in the hall or bay changes.
