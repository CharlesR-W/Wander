# GAPS (stone modules, 2026-12-07)

- **No `stone` footstep kind**: `core/audio/footsteps/` has concrete, gravel, tile, wood… all modules use `concrete` for flags. A flagstone/stone set would be better.
- **Room has one wall material and `thickness` 0.15 is required for sockets**, so every stone wall is 15 cm of "rubble": it reads thin. I faked mass with pilasters, window linings (CSG blocks minus a recess) and the hearth breast. A `Room` option for an inner lining depth would help.
- **No arch/vault primitive**: arches are `CSGBox3D` minus a (scaled) `CSGCylinder3D`; the lancet is `CSGPolygon3D`s. A pointed-arch opening in `Room.openings` would remove ~12 nodes per window.
- **Scaffold warnings that look false**: `capped socket cloistera.N opens against crypt` (and similar for `W` doors opening against a neighbour's wall): the `open` N/S sockets of the cloister are reported as capped, and unused door sockets that happen to face a neighbouring module's wall get a cap inside that wall. Harmless in the showroom.
- **Turret is a dog-leg, not a spiral**: `curved_stairs.gd` is an open-riser steel helix about 5.4 m across; no stone newel stair fits in 3 m. The dog-leg is 3.0 x 4.6 m interior.
- **Sunken module**: `stone_crypt` joined by its raised socket sits 1.4 m below its neighbour. The scaffold's default ground contact (bounds footprint at y -0.04) is wrong for a half-buried building (its roof sticks 1 m out of the terrain; the S door opens into the hillside). A `no_ground`-style "carve" contact would be needed for a proper undercroft.
- **Window light on a lancet** only passes if the glass and leading have `cast_shadow = 0`; the module sets that, but anyone adding panes must too.
- `Doorway` casing is bright white and stands out hard against stone; a casing material option on the join (stone/oak) would suit this theme.
