# Wing: arrival (outside, boot room, instrument hut)

Level 0. Look `polar_blizzard`, environment `blizzard`. The first 54 m are the storm itself.

## Rooms
- **Outside**: bounds x −45..45, z −20..75, edged by flagged `marker_pole`s every ~8 m (a).
  Kit `snowfield` + `snow_drift` banks against every building to ~1.2 m; Weather node.
- **Boot room**: mod `stn_airlock` (4.4×3.4×2.6; spec 4×4×2.7, coarser accepted) centred near
  (3.5, 0, 7.3). S socket = T1, a hinged storm door (`door.gd`, 1.0×2.1) with a collision ramp from
  the snow (doors in snow need ramps). N socket = T2 to the commons. Linoleum floor, white steel walls.
- **Instrument hut**: Room 3×3×2.4 at (−30, 0, 45); door 0.9×2.1 in the E wall (a); one small
  window S (sill 1.0, head 1.6) (a). Galvanised steel cladding outside, birch ply inside.

## Set pieces (by relation)
- `boot_bench_one_parka` against the boot room's W wall, the parka facing the T1 door so it is the
  first thing seen on entering. Boots under it come with the piece.
- `gear_shelf_gloves_goggles` on the E wall opposite the bench.
- `air_handler_ducts` high on the N wall beside T2; `radiator_column` under the frosted window.
- `station_label` "BOOT ROOM" card beside T2; Horace `quote_card` on the inside of T1.
- Outside: `snowmobile_under_tarp` 4 m E of T1, parallel to the wall, drifted on its windward side;
  `prop_crate_stack` + `prop_barrel_plastic` against the boot room's E wall; `equipment_cases_pallet`
  by the hut door.
- Hut: `logger_rack` against the N wall; `hut_workbench_stool` under the window; `hand_note` (met
  log) on the bench; `floodlight` on the hut's SE corner aimed at the door.

## Fixtures
- Boot room: one `panel` ceiling fixture (4000 K); one `lamp` on the bench end (warm).
- Frosted window (S wall, 0.6×0.6) with a warm lamp behind: the beacon for the arrival walk.
- Hut: `bulb` caged over the bench; `floodlight` outside (shadowed).
- Mast on the hut roof (CSG, top +6.06) with `beacon_halo` (cool cyan); two halos on the boot room
  roof corners. No lit windows visible from far away except the frosted one.

## Shots
1. `ArrSpawn` spawn view (14, 1.62, 62) looking NW at the frosted window through the storm.
2. `ArrDoor` 4 m S of T1, door + snowmobile + window lamp.
3. `ArrBoot` inside, from T1 looking at the parka bench with T2 open behind.
4. `ArrHut` from the rope halfway, the hut floodlight and mast.
5. `ArrBack` from the hut door looking back along the rope to the base outline.

## Waypoints
Spawn → 20 m NW → 40 m → T1 outside (ramp foot) → boot room centre → T2.
Side leg: boot room → rope posts every ~12 m (4 waypoints) → hut door → hut centre → back.

## Joins
- T2 (N socket of the boot room, 1.0×2.1 at floor 0) = commons S wall door at x ≈ 3.5. The commons
  lists that wall section in its opening; boot room module wall + commons wall = 0.30 m reveal.
- Guide rope: from a post beside T1 to the hut door, 45.5 m, posts every 4 m (existing rope method).

## Assumed
- Boot room's module size kept rather than 4×4; module lights capped at 3 per module rules.
- Hut door on its E side facing the base.
