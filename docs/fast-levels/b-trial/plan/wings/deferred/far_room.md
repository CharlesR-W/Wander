# Wing: far_room

On open snow at (0, 0.88, −262), half buried in drift. Owner's words define it: clean, not empty;
never used; windows that remind one of the hail; the base a faint outline with cool beacons; the
wall facing away from the base stubbornly blank. Understated: the journey gives it its weight.

## Room
- **Far room**: Room 8.2 × 6.0 × 3.8 interior, walls 0.3, its S wall (facing the base) holding the
  dock door 1.8×2.2 at the centre. Lino floor (`fr_floor`), birch trim, white painted walls.
- Windows: two in the S wall either side of the door and one in each side wall near the S corners
  (sill 1.0, head 2.3, 1.2 wide) (a), with frosted rimed glass (`fr_glass`, tint 0.3, alpha 0.42:
  darker than the walls, not light boxes).
- **N wall: blank**, no window, no fitting except the radiator.
- Outside: `snow_bank` drift banked against N and E walls to ~1.5 m; two `beacon_halo` outline
  beacons on the roof corners plus a cool halo on the door lamp. Delete `DockStub`.

## Set pieces (by relation)
- `table_one_chair_bare` in the room's middle third, slightly W of centre, chair tucked in.
- `sparse_shelf_five_books` on the W wall, mid-length.
- Kitchenette on the E wall: `kitchen_fridge` (empty; closed), `kitchen_base_sink`, and above the
  sink `wall_cupboard_open_mugs` with its door open.
- Empty whiteboard (flat card) on the S wall high and between the door and a window, or behind the
  fridge's door swing: placed just inconveniently (a: above head height, 1.9–2.9 m).
- `radiator_column` centred under the blank N wall. `light_switch` by the door; `rail_call_box`
  by the door outside.
- Nothing else. No quotes, no notes.

## Fixtures
- Two ceiling domes (`dome`/`panel`, cool-neutral 4000 K), switched on but dim; one bulkhead
  `sconce` over the door outside. Window light: `fr_storm_light.gd` cookie, soft blizzard edges.
- Indoors low `base_ambient_energy` (0.03) and daylight (0.16), so pools read.

## Shots
1. `FrDoor` from the car door looking N into the room (table, blank wall).
2. `FrShelf` from the E kitchenette looking W at the shelf and table.
3. `FrBack` from the N wall looking S through the windows to the base outline and beacons.
4. `FrMugs` close on the open cupboard over the sink.

## Waypoints
Dock door → room centre → kitchenette → N wall → back to the dock door.

## Joins
- Dock door (S wall centre, floor +0.88) = crossing far dock; car door aligns with it.

## Assumed
- Window positions and count; whiteboard position.
