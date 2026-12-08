# Gaps found while building the outdoor prefabs (2026-12-07)

- **`walk` treats Terrain grass cards as walls.** The navmesh is baked from visual meshes too, so
  `grass = N` blocks every route over open ground (no_nav_path from spawn). This showroom works around
  it with `clear` rects along the route; Terrain/harness should exclude the grass MultiMesh (and
  `veg_*` foliage without colliders) from navmesh parsing.
- **No 3D tree within budget.** Poly Haven trees are 0.4-4.8M triangles (island_tree_01-03,
  fir/pine trees and saplings); nothing suitable for the near field. Trees stay cards (Treeline) until a
  low-poly CC0 tree is found or made.
- **No dense leafy bush.** shrub_02 (used for veg_shrub_*) is a sparse, twiggy, reddish-leaved
  bush; shrub_01 is dense but 282k triangles. The island still lacks a full green bush or hedge.
- **No 3D grass clumps within budget.** grass_medium_01/02 and grass_bermuda_01 are 0.2-1.6M
  triangles. veg_grass_tuft is a 7-card fan with the terrain grass texture: better than crossed quads
  from the side, but still cards from above.
- **No rowing boat, bollard, signpost or dry-stone wall on Poly Haven**: built from CSG
  (prop_rowing_boat, prop_bollard, prop_signpost, prop_stone_wall).
- **Boats and the water plane.** The sea is a flat opaque plane, so anything hollow sitting below
  `water_level` shows the sea inside it. prop_rowing_boat keeps its inner floor 0.21 m above the
  keel and should float with y = water_level - 0.16 (draft 0.16 m).
- **Scatter metadata on gltf variants.** Several Poly Haven sets (shrub_02, fern_02, rock_moss_set_02,
  dry_branches) keep their variants at offsets with their own rotations; the prefabs hide the others
  with `[editable path]`. The hidden meshes are still loaded (no draw cost, some memory).
