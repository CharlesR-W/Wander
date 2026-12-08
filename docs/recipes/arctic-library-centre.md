## Arctic Station: library centre wing (`places/arctic-station/wings/library_centre.tscn`, 2026-12-06)
- Dev place `places/as-library-centre/` (stand-in main vault per master plan §2.3, short galleries, commons box).
  Wing frame = master − (79.5, 0, 0). Platform slab + plinth + four columns, arm `GlassVault` with
  `has_floor = false` (the slab is the floor), horseshoe of two `CurvedStairs` + `SteelStairs` J flights.
- **Doubled railing posts** where stair, platform and gallery rails meet: hide them with CSG newels/cheek
  plates (0.1 thick, 1.12 high) on the platform edge over the end posts; no kit change needed.
- **Steep winders**: `CurvedStairs` ramps reach the top one tread early, so with `inner_radius` 1.15 and a
  1.02 m rise over 55° the inner edge is ~49° (> the player's 45.8° `floor_max_angle`) and `walk` gets stuck
  there. Fix in the scene: a `StaticBody3D` of thin boxes (2.4 high) along r = 1.3 inside each curve keeps
  walkers on the walkable part; r = 1.45 closes the navmesh (agent radius 0.3 from both sides).
- **Gltf material override without touching the model**: `[editable path="X/Bag"]` plus a node entry
  `[node name="defaultMaterial" parent="X/Bag/Sketchfab_model/Collada visual scene group/Cube_001" index="0"]`
  with `material_override` (used to make the Sketchfab sleeping bag olive).
- Cheap soft cushions: `CSGCombiner3D` of a thin `CSGBox3D` core plus a flattened `CSGSphere3D` (16×8).
- `lc_oak_floor.tres`: Poly Haven oak planks turned 90° (`materials/lc_textures.py` rotates the normal map's
  channels too) so planks run along a north–south room under world-triplanar projection.


## Arctic Station: library centre v2 (2026-12-06)
- Geometry: `docs/arctic-prep/CENTRE_V2.md`. Scene `places/arctic-station/wings/library_centre.tscn` (v1 kept in `wings/_old/`).
- **Sunken floor without a kit change:** give the perpendicular vault its own floor and set its origin below the
  main floor (arm origin y −0.68, `wall_height` 6.08 so the eaves still meet the main's 5.4). Its `crossings`
  entry for the main uses the same lowered frame. Cut a `Snowfield` `holes` rectangle over it, or the ground
  fills the room.
- **Wide horseshoe without guide walls:** `SteelStairs` legs (rise 2.38, run 3.92, width 1.6) into a mirrored pair
  of `CurvedStairs` (inner_radius 2.2, width 1.6, sweep 75, rise 1.87, origin 1 riser below the leg top, so the
  curve's first tread is the leg's landing). West flight = `mirror` true, rotation 0 (mirror already starts on −X).
  Kit rails off; timber `Railing` nodes with `points` along the nosing line, one continuous inner rail over the landing.
- Materials: `places/arctic-station/materials/lc_dark_floor.tres` (mid-dark oak boards), `lc_dark_timber.tres`
  (dark oak veneer for fascias, treads, stringers, rails); bookcases use the library's `lib_oak.tres`.
- Gotchas: `Indoors` origin is the FLOOR (size.y goes up from it); a box centred mid-air leaves fog in the
  room below it. `arctic_white_mug.gltf` needs scale 0.006 (it is 19 m tall raw) — forgetting it gives a giant
  grey blob that looks like a fog or snow bug.


## Arctic Station: library centre v3 (`wings/library_centre.tscn`, 2026-12-06)
  - *A room the nave passes through*: Stairs kit steps (rise 0.68, run 1.8, width = nave) on both sides down into a
    pit with its own CSG floor; the trunk vault gets `has_floor = false` plus two floor boxes that stop at the room.
    The arm vault's `"ew"`/`groin: false` crossing removes its floor under the nave, so the pit floor there is yours.
  - *Turning a finished stair round*: wrap it in a Node3D with `rotation_degrees (0, 180, 0)` and an offset
    (`Horseshoe` at (0, 0, −20.4)): nothing inside needs re-authoring.
  - *Panelling over buried glass*: a 0.04 box just inside the wall columns (x ±5.69 here, columns' inner face 5.72),
    floor to the drift line, with battens on the column lines, a cap rail and skirting. Hides the bright fog of
    buried panes and the white steel at eye level.
  - *Walk gotchas*: the walk navmesh takes a climbable `ladder.gd` as a ramp, so a route may come down a ladder
    the walker can't climb: add a waypoint that pins the route you mean. A dev place's Snowfield needs a `holes`
    rect over any floor below 0, or the flat snow plane closes it.
  - *Daybed*: the sleeping corner without its headboard, turned 90°, reads as a daybed facing over a rail.
  - *v3.1, the cross*: a second arm is a copy of the first GlassVault with `end_n`/`end_s` swapped, origin on the
    other side and crossing `at` negated; the trunk's crossing becomes `"side": "ew"`.
  - *Warm materials that read*: `lc_wood_mid` (Poly Haven walnut_veneer_02 tinted 0.8/0.62/0.48) and
    `lc_dark_timber` (black_walnut_veneer_02 at 0.5/0.37/0.28); `lc_carpet` (ambientCG Carpet004, a grey, tinted
    madder 0.78/0.33/0.24). Tinting a neutral CC0 carpet is the quickest way to any carpet colour.
  - *A hung timber canopy* (boards + ribs + edge + four rods, ~2.9 m over a mezzanine floor) turns an open glass loft
    into a room without closing the vault; hang the pendants from it.
  - *`arctic_sofa`* is 1 m long raw: scale 2.2, y offset 0.18 × 2.2, rotation 180 to face −Z; recolour the beige
    linen with a material on its `Object_4` (`[editable path=...]`).


## Library centre v5 notes (2026-12-06)
- **Merge decorative CSG cheaply:** turn a `Node3D` group of non-colliding CSG boxes (panelling, battens, a canopy's ribs)
  into a `CSGCombiner3D` by changing its type in the `.tscn`. The children become one mesh with one surface per material,
  and non-CSG children (fixtures) are unaffected. Don't do it to groups whose children carry `use_collision` (only the
  combiner's own flag counts).
- **Walk flake:** a `walk` can come back with every leg `no_nav_path (closest -)` and an empty route, even though the
  navmesh baked. Rerun before you start bisecting: in the library centre the identical file passed on its next run.


- **No clearcoat (Intel NaN):** `clearcoat_enabled` on a StandardMaterial3D yields NaN pixels on the Intel UHD 630 in the
  storm look. TAA spreads them and glow blooms them into a white/magenta blob over the whole room, seen from outside. The
  NVIDIA lane renders it clean, so check with `WANDER_GPU=intel`. The shared `furniture_oak`/`furniture_walnut` have it;
  the library centre overrides them with `lc_furniture_*.tres` (copies without clearcoat) via `[editable]`.

