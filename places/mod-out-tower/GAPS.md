# Gaps (mod-out-tower, out_tower module, 2026-12-07)

- **Walk needs `nav_partition = 2` on the place root, and modules can't ask for it.** The helical
  stair overlaps itself in plan (flight 2 passes over the foot of flight 1), so with the default
  watershed partition `walk` reports `no_nav_path` to the upper floor. Today I add
  `metadata/nav_partition = 2` to `places/mod-out-tower/place.tscn` by hand after every
  `scaffold --force`. Fix: the scaffold should copy `nav_partition` from any module root that
  declares it (out_tower would declare 2). Only the harness is affected: the player climbs either way.
- **Moving visual meshes count as walk obstacles.** The navmesh parses every MeshInstance3D, so the
  lighthouse beam cones (rotating, purely visual) blocked the deck as a low ceiling. I raised the lens
  to deck + 2.25 m so the cones clear the 1.75 m agent. Better: a group or meta (e.g. `no_nav`) that
  the bake skips.
- **The yard-to-porch step-up gets the walker stuck.** Going from out_yard N up out_porch's 12 cm S step,
  `walk` reported `stuck at [0, -0.12, 0.54]` (route yard→porch→tower). mod-out only walks it downhill.
  I didn't investigate; the showroom route starts on the porch instead.
- **Porch canopy vs octagonal tower:** out_porch's canopy (3.2 m) is wider than the tower's 2.65 m door
  flat, so its back corners leave a small triangular gap against the angled flats. Harmless but visible
  from under the eaves.
- **No protrusions allowed at the door's height of the AABB:** bounds are one box, so any cornice,
  plinth or string course would stand proud of the S door flat and the porch join would be refused as
  overlapping. The tower is therefore a flush octagon (coping flush with the face). Per-socket
  clearance or a bounds list would allow mouldings.
- **Unexplained soft dark vertical bands on the interior walls** (ground floor and upper room, around
  0.5 m wide, floor to ceiling). They are not shadows: every light is unshadowed. They stayed the same
  with the second Indoors probe on or off. The cause may be the two overlapping axis-aligned Indoors
  boxes, which are needed because a single box can't cover an octagon. Not chased further, to stay
  within the render budget.
- Indoors is box-only: covering an octagonal or round interior needs two crossed boxes (IndoorsA/B).
