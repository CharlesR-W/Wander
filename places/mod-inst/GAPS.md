# GAPS: institutional modules (2026-12-07)

- **L and T corridors have no kit support.** `Room` is a box, so each is three or four `Room`s (a 1.9 m
  cell plus arms) with a full-width opening (`w` = wall length, `h` = ceiling height) in the cell's wall and
  `skip_walls` on the arm's matching wall. This works and the walls close without gaps (see
  `inst_corridor_corner.tscn`), but MODULES.md doesn't mention it. Worth a paragraph so other themes can do L/T/cross rooms.
- **`Fixture.flicker` flickers the whole fixture.** "One tube flickering in a panel" is approximated by
  a second panel that flickers. A per-tube option would need a change to `fixture.gd`.
- **`lights` metadata undercounts.** A panel `Fixture` is a SpotLight3D plus a fill OmniLight3D, and `crt.tscn` carries
  its own OmniLight3D. Real `Light3D` counts: office 5, corner 6, T 6, stair 3, plant 4 (the batten panel
  adds two). The `lights` metadata counts Fixtures only (office 2, corner 3, T 3, stair 3, plant 3). `perf` should measure.
- **Several Poly Haven models are variant sets** (`metal_trash_can`, `industrial_caged_sconce`, `modular_industrial_pipes_01`:
  parts laid out side by side). They need `[editable path]` overrides to be usable, so I spent three of my
  six downloads on parts I then built from CSG instead (cage lamp, pipes, bin). `asset search` doesn't
  say "set". `./wander info` does, but only after the download.
- **`place.tscn` markers don't follow module anchor edits.** Moving an `Anchor*` in a module needs
  `scaffold --force` (fine with no hand edits). I hit it once: a view anchor inside a bookshelf.
- **Stair modules and `AnchorWaypoint2`:** the walk order of multiple anchors (`Waypoint`, `Waypoint2`)
  isn't written down. The stair module relies on `AnchorWaypoint` = mid landing, `AnchorWaypoint2` = upper landing,
  and the route being S-in, E-out.
- **No kit way to hang a guard/balustrade on a slope.** The stairwell uses `CSGPolygon3D` prisms rotated
  90° about Y (polygon x = -world z). Fine, but undocumented; no collision on them (the 0.4 m well is narrower than the player capsule).
