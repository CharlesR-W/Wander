# Gaps (q-island)
- No outdoor terrain/vegetation kit: no trees, reeds, shrubs, hills, shoreline, water with waves. The island is a flat CSG box and a plane. A heightfield/island-terrain node would have made it feel like a place.
- No round-building kit (cylindrical wall with door/window cuts, spiral or curved stairs inside a tower). I hand-built the tower from subtracted CSGCylinders and a straight Stairs + deck hole, and the stair/door alignment was fiddly. `curved_stairs.gd` exists in core/kit but is not mentioned in QUICK.md, so I did not use it.
- No gable/pitched roof node: the roof is a CSGPolygon3D prism (reads as a hip-roof cottage, no eaves).
- Door prop `door_slab.tscn` is a plain collider slab, not an openable door; I left the doorways open. A ready hinged door prop with frame was missing.
- Room walls use one material for inside and outside, so a stone cottage has stone walls indoors too (plaster inside would be nicer).
- Window fixtures leave the windows blank white-grey; no glass/shutter/curtain part, and nothing visible through them.
- No brass instrument / scientific prop: built a small armillary from CSG torus + cylinders. No lighthouse, boat, lantern, rope or barrel props for a jetty (only posts).
- No fog-friendly distance props: the deck view looks out at nothing but fog (only a few CSG islets). A tiny distant light/buoy part would sell it.
- Footstep metadata on CSG nodes is not documented in QUICK.md (found it by grepping player.gd).
- Lost ~3 min: `Fixture kind=bulb cord=0` produced a normalize warning in `check` (bisected by trial); `perf --only` wants a comma list and is not obvious (one failed call).
- Wasted a walk render by running it twice by accident (my error).

## Improvement pass
- Downloads: none new (used existing library: gravel_ground_01, coast_sand_04, Carpet004, boulder_01, Barrel_02).
- CSG subtractions (tower Core) have no material by default: cut faces render plain grey until the cutter is given a material. Worth a line in QUICK.md.
- A retaining wall needs a stone body + grass cap by hand; a "Terrace/plinth" node with side and top materials would have saved this.
- Navmesh seems to include non-collision CSG: a decorative door leaf in the doorway broke the walk (no_nav_path) until moved aside.
- `Indoors` only works with a Weather node; there is no cheap way to clear plain depth fog inside one room, so the study stays slightly hazy (global fog density lowered instead).
- Windows are still blank pale rectangles: no glass/view-through part. Carpet004 tiles as a loud checker at this scale; a rug material with per-node uv scale was missing.
- Tools: `./wander walk` exceeds the 120 s foreground timeout; needs run_in_background.

## Review-fix pass 2
- No downloads. Boulders/lumps/stacks all hand-placed CSG or boulder_01 instances; a "scatter along an edge/ring" helper would have saved most of the time (I used a one-off script to write the .tscn lines).
- Still missing: hinged door prop with frame (leaf is a CSG slab, reads as floating), real glass/window-frame part (mullions and sills are hand CSG), shoreline/slope node, distant silhouette/buoy prop (stacks are CSG cylinders, very faint in fog).
- Boulder_01 texture reads orange-brown against the grey fog; a grey rock tint would suit it. Carpet004 rug is still a loud checker.
