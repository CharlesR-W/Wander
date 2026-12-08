# Brief: `IceCavern`, a multi-chamber ice cave kit node

Hello, and thank you for taking this on. You are building one new kit node for the Wander project
(`/home/crw/Programming/Wander`, Godot 4.7). Please read `AGENTS.md` first (the project rules), then
`core/kit/ice_cave.gd`, `core/kit/ice_mesh.gd` and `assets/shared/shaders/ice.gdshader` (or wherever
`ice.gdshader` lives: `grep -r "ice.gdshader" assets core`). You may use subagents at your own
discretion (any depth); please be kind to them and tell them they may do the same.

## Why

The Arctic Station's ice cavern wing (`places/arctic-station/wings/cavern.tscn`, being rebuilt in
parallel by another agent, the "wing agent") needs a cave of several distinct regions at different
levels: chambers, a narrow winding slot, a low squeeze, a vast hall whose floor is split by a deep
fissure, raised shelves, ice pillars and fallen blocks. `IceCave` makes one superellipsoid box with
rectangular openings, so it can't do this. Its *look* is good and liked by the user (smooth large
swells, scalloped dishes, vertical grain, soft facets, cavity-baked blue recesses); keep that look.

## What to build

`core/kit/ice_cavern.gd`, `class_name IceCavern`, `@tool`, `extends Node3D`, built at load like
`IceCave` (children INTERNAL, flagged, nothing generated saved in the `.tscn`). An implicit field
(signed distance, negative = air) made from primitives, displaced by noise, meshed with **naive
surface nets** on a uniform grid of spacing `cell`, handed to `IceMesh` for flat/soft shading, cavity
bake and trimesh collision.

### Exports (names are the contract with the wing agent; add others if useful)

- `cell := 0.8` grid spacing (m). `seed := 1`.
- Look (same meaning as IceCave): `relief := 1.2`, `ceiling_relief := 1.6`, `vertical_grain := 0.55`,
  `scallop_size := 5.0`, `scallop_depth := 0.5`, `jitter := 0.05`, `recess_blue := 0.5`,
  `cavity := 2.5`, `softness := 0.9`.
- `floor_relief := 0.15` gentle undulation of walkable floors (m). `berm := 1.0` fillet radius where
  floors meet walls. `blend := 2.0` smooth-union radius between voids.
- `chambers: Array` of `{"center": Vector3, "size": Vector3, "squareness": 4.0, "relief": 1.0, "floor_relief": -1}`:
  void whose floor is the exact plane y = center.y (the walkable floor), footprint x/z half-extents
  size.x/2, size.z/2, crown at center.y + size.y; superellipsoid like IceCave's `_se` (dome over a
  flat floor). Optional `"rot"` (degrees about Y). `relief` multiplies wall relief locally;
  `floor_relief` (-1 = node default) overrides floor undulation.
- `passages: Array` of `{"points": [Vector3, ...], "w": 3.0, "h": 4.0, "squareness": 3.0, "relief": 0.4, "floor_relief": -1}`:
  a swept void along a polyline. Each point is a **floor** point; between points the floor is the
  straight line (so ramps are exact). Cross-section: width w, height h above the floor,
  superellipse; ends rounded in plan. Use for slots (w 2.6, h 12), squeezes (w 3.2, h 2.4), tunnels,
  and fissures (floor far below, h tall enough to break into the floor of the chamber above).
- `solids: Array` of ice that stands inside the voids (subtracted from air, then displaced too):
  - `{"kind": "pillar", "base": Vector3, "top": float, "r": 0.9, "flare": 1.2}`: floor-to-ceiling
    column, hourglass (radius r at its waist, r + flare at both ends), base buried at base.y - 1,
    top merges into the ceiling.
  - `{"kind": "blob", "center": Vector3, "size": Vector3}`: ellipsoid lump (fallen blocks, a mass to
    walk round). Optional `"rot"` (Vector3 degrees) and `"sharp": true` for a blockier fallen-slab
    look (rounded box instead of ellipsoid, smaller relief).
  - `{"kind": "shelf", "points": [Vector3, ...], "w": 4.0, "bottom": float}`: a solid ledge/ramp whose
    flat walkable top follows the polyline points (y exact, linear between points), width w, sides
    falling to `bottom`. For raised walkable shelves and ice ramps inside a big chamber.
- `portals: Array` of `{"pos": Vector3, "normal": Vector3, "w": 2.0, "h": 2.8, "margin": 0.8, "air": 2.5}`:
  where an airlock door meets the ice. `pos` = bottom centre of the doorway in the wall plane;
  `normal` = unit axis vector pointing from the wall into the cave (air side). Guarantee:
  (1) the ice is cut to the exact flat plane through `pos` (solid behind it, i.e. on the -normal
  side) over the rectangle (w + 2*margin) x (h + margin) and blends back to natural ice outside it;
  (2) air in front of the plane over that rectangle shrunk by ~0.5 m, `air` m deep, plus the doorway
  hole w x h itself continuing 1 m behind the plane; (3) the ice boundary in the plane sits **inside**
  the rectangle (w + 2*margin) x (h + margin), so a flat steel bulkhead plate of exactly that size,
  put in the plane by the wing agent, has all its edges buried in ice. Document the plate size formula
  in the header. The sill (pos.y) may be above the floor (a door high in a wall opening onto a
  steel balcony) or at floor level.
- `clear: Array` of AABB: guaranteed air (smooth union, `blend` radius), for catwalks, stairs,
  ladders and headroom on the route.
- `flat_spots: Array` of `Vector3(x, z, radius)`: floor undulation forced to 0 within radius, blended
  over 2 m (stair feet, lamp stands, doorways).
- `dark_below := -1000.0`: vertex COLOR.g (the shader's depth brightness, as in IceCrevasse) fades
  from 1 at y = dark_below to 0.05 at dark_below - 12, so fissures fade to black. Check the shader
  actually uses COLOR.g for the cave material; if not, say so and use what the shader offers.
- `wall_material`, `floor_material`: faces whose normal.y > ~0.6 go to the floor mesh (floor
  material), the rest to the wall mesh. `visual_layers` (render layers, as IceCave), `cast_shadows`,
  `footstep := "snow"` (set as meta on node and collision bodies, as IceCave/IceMesh do).
- `chunk := 24.0`: emit one MeshInstance3D (+ collision) per chunk x chunk (x, z) tile per material,
  so frustum culling works in a 160 m cave.
- `func floor_height_at(x, z) -> float` is NOT required. A debug `func air_at(p: Vector3) -> bool`
  (field < 0) is welcome.

### Field and displacement (guidance; improve where you see fit)

- Each primitive returns an approximate *Euclidean* signed distance near its surface. For
  superellipsoids use `(F - 1) / |grad F|`; don't scale by the minimum half-extent (relief would be
  exaggerated on long walls).
- Union voids with polynomial smooth-min (`blend`), then subtract solids (smooth-max).
- Floor and wall fillet: the floor half-space joined to the dome with a smooth max of radius `berm`.
- Displacement after the base field: compute the base field on the grid, take its gradient from the
  grid itself (central differences, no extra evaluations), and weight by orientation: upward-facing
  surfaces (floors, shelf tops) get only `floor_relief` (scaled by flat_spots), walls get `relief`
  with vertical grain and scallops, downward-facing get `ceiling_relief`. Per-primitive `relief`
  multiplier from the dominant (nearest) primitive. Floors stay exactly at their planes where floor
  relief is 0.
- Apply `portals` and `clear` *after* displacement so they stay crisp.
- Only evaluate where it matters: grid points outside every primitive's AABB (+ relief margin) are
  solid; noise only within a band of the surface. Report generation time; aim for under ~4 s for a
  160 x 45 x 50 m cave at cell 0.8 on this laptop. Cache the generated meshes (and collision faces)
  in `user://ice_cavern_cache/<hash of all exports>.res` (or similar) so an unchanged cave loads
  instantly; regenerate on any change.
- Vertex colours as IceCave: COLOR.r < 1 = blue recess core (from the relief noise, `recess_blue`),
  COLOR.g = depth brightness, COLOR.b = cavity (IceMesh bakes it).
- Surface nets: one vertex per sign-changing cell at the mean of its edge crossings; one quad per
  sign-changing grid edge; orient each quad to face the air side. Watch for non-manifold or flipped
  faces where thin features (slots, pillars) are under two cells across.

### Walkability (hard requirements)

- Player capsule r 0.3, h 1.75; it cannot step up more than ~0.15 m; slopes up to ~35 deg are fine.
- Chamber floors, passage floors and shelf tops must be walkable surfaces at their stated heights
  (within ~0.05 m at flat spots and portals).
- No ceiling lower than 2.1 m above any passage floor whose `h` >= 2.4.

## Test place

Make `places/kit-ice-cavern/` (`./wander new kit-ice-cavern --look void`, then edit) with one
`IceCavern` showing every feature at modest size: two chambers at different floor levels joined by a
ramped passage; a tall narrow slot; a low squeeze; a fissure across a chamber floor; three pillars;
two blobs (one `sharp`); a shelf ramp; one portal at floor level and one 4.5 m up a wall, each with a
flat steel plate (CSGBox3D, any steel material in `assets/shared/materials/`) of the documented size;
a few unshadowed lights (`Fixture` or OmniLight3D), shot markers and waypoints so `./wander walk`
crosses chambers, ramp, slot and squeeze. Use the ice materials the cavern wing uses:
`places/arctic-station/materials/cv_ice_wall.tres` and `cv_ice_floor.tres` (read only; don't edit
them) and `visual_layers = 524288` (layer 20). An `EnvZone` with SSAO off as the cavern wing does is
optional.

Look at the shots at full size. It should read as glacial ice, like the existing cavern
(`places/as-cavern/_shots/` latest run): smooth swells and scallops, no stair-stepping, no grid-aligned
terracing, no holes or slivers, no faceted low-poly look.

## Rules

- Don't edit `core/kit/ice_cave.gd`, `ice_formation.gd`, `ice_crevasse.gd` or the ice shader
  unless something is genuinely needed; if you do, keep `./wander check kit-ice` and
  `./wander shots kit-ice --draft` looking unchanged. Don't edit `ice_mesh.gd` except additively.
- Don't touch `places/arctic-station/` or `places/as-cavern/` (the wing agent's files).
- Don't commit or touch git state. Don't run `./wander play`. `perf`/`bake` stop everyone's renders:
  skip them.
- Run `./wander check kit-ice-cavern` after every edit, and `walk` must pass in the test place.
- Write the full contract in the script's header comment (like ice_cave.gd), and append 2-4 lines
  about `IceCavern` to `docs/recipes/ice.md` (re-read it just before editing; add only your lines).

## Reply

Under 300 words: the final export list with any changes from this brief, the portal plate-size
formula, generation time and triangle count for the test cave, walk result, the best 3 shot paths,
and anything you couldn't make work.
