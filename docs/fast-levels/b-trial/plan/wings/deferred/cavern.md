# Wing: cavern (L-2 hall, flights F1–F3, airlock 1, nave, elevated room)

v3 (12-10): one bright snow-coloured nave, ice-only light, icicle cascade on the walk round, rails
on the drop, the room in Falu red seen across from the entrance. **The nave is hero kit and not
suited to set pieces**; set pieces furnish only the room and a few benches.

## Rooms
- **L-2 hall**: Room 50×2.0×2.8 at −9.4 (x −18.2..−68.2); one decided character: utility
  (grey lino, white steel, galvanised conduits, CSG pipes along the ceiling).
- **Flights F1–F3**: concrete Room shaft 2.0 wide, three kit `stairs` flights −9.4 → −18.5 (3.03 m
  each, 17–18 risers) with 1.5 m landings; handrails on both walls (`railing`).
- **Airlock 1**: mod `stn_airlock` with two interlocked `airlock_door`s (slide), end walls flush
  with the ice (CSG, not `Room`, where it meets the cavern wall).
- **Nave**: kit `ice_cavern`, centre (−33, −3.5, 0) local, size 80×17.5×42, neck at x ≈ −66 onto
  the old great hall; cascade: 3 thin ice pillars (flare 1.5), 2 ice ledges, `icicle_fringe`
  curtains; `walkway` catwalk from the airlock, `steel_stairs`, `railing` LipRailS/N on the drop;
  `fall_return` boxes under lips. Route: catwalk → north shelf → terrace → basin → bridge → tower.
- **Room** ("house"): Room 8×13×3.4 (a), `skip_walls = "e"` with a long dark-tinted glass wall E
  looking back over the nave to the entrance; on white steel posts; Falu-red siding on pier and end
  walls, white trim. Reached by a switchback tower of three 4 m `steel_stairs` flights with
  `walkway` landings; hinged door in the N wall. Birch lining, limed oak floor, oak skirting,
  ceiling slats; CSG chimney breast with marble hearth (opening sheeted, bar heater on the slab);
  oak panelling for three bays of the W wall, then bare grounds and two spare panels leaning.

## Set pieces (by relation)
- Nave: `timber_viewing_bench` ×2 at the cascade viewpoint and the terrace; `equipment_cases_pallet`
  on the north shelf; `crystal_cluster_*`, `hex_columns_*`, `terrace_a`, `cavern_haze` (catalogue);
  2 small warm `floodlight`s "for fun".
- Room: `writing_desk_lamp_chair` facing the back (W) wall, pinboard card above;
  `bookcase_oak_tall` standing in front of the S end of the glass (window seat behind it);
  `moving_boxes_stack` + `moving_box_open` on the window seat, `moving_box` by the door (liked);
  curtain (`curtains_home_living`) drawn over one glass bay; `armchair_heater_rug` facing the
  hearth's bar heater; `seedling_trolley` by the N glass; `tea_cabinet_kettle` by the door;
  `coffee_table_books_mug` by the armchair; `map_chest_oak` on the W wall; `filing_cabinet`;
  `wall_clock` (wall evenly lit, or it reads as a lamp); `light_switch` (lights the nave).
- L-2 hall: `fire_hose_cabinet`, `electrical_panel_conduit`, `air_handler_ducts`, `station_label`s.

## Fixtures
- Nave: ice-only light (`IceGlow` directional on render layer 20, `InCave` ambient), crack-sky strip
  over the cascade; warm `BalconyLantern`, `CaveDoorLamp`, stair and door lamps on the room.
- Room: desk `lamp`, floor `lamp` by the armchair, two warm pendants; heater glow omni.
- L-2 hall and flights: `panel` every 6 m (4000 K, unshadowed).

## Shots
1. `CvHall` L-2 hall E end looking W.   2. `CvReveal` catwalk outside airlock 1, room framed in the neck.
3. `CvCascade` at the bench looking up the icicles.   4. `CvRoomIn` desk and boxes from the door.
5. `CvRoomView` from the window seat looking out over the nave to the entrance.

## Waypoints
S2 foot → hall x −30, −50 → F1 top → F3 foot → airlock (operate) → catwalk → north shelf →
terrace → basin → cascade bench → bridge → tower foot, landings → room door → room centre.

## Joins
- E: S2 bottom (−9.4). Airlock W door → catwalk at −18.5. Basin ≈ −23 (a); room floor basin +12.

## Assumed
- Absolute nave levels (v3 local frame), room height. See QUESTIONS 6.
