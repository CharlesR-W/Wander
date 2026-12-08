# GAPS
- No dust-sheet / draped-furniture prop; used plain CSG boxes (look blocky).
- `walk` reports no_nav_path for stair_half joined at living.W (yaw 90) and the attic; reason unfound after ~8 runs (ruled out: facade, side table, terrain relief). Joining the stair east of the kitchen made the whole interior unnavigable. Hall-N join overlaps any side room (stair 2.7 wide vs hall 1.5).
- `walk` stuck at the out_porch step (-0.12) when the first leg starts from the yard; a Waypoint on the stoop fails.
- No grandmother-style props (photo frames, knitting, coats are module-only).
- ~35 min lost on the walk/stair nav; 0 downloads.

## Polish pass
- A `DirectionalLight3D` low sun did not light the interiors even with fake facade windows cut, pane shadows off and sun aimed through the window; cause unfound. Fell back to additive warm quads on the floor (SunPatches) plus warm `window` fixtures. A kit "sun patch through window" prop or a working `window` fixture shadow-cast would fix this.
- Facade window holes only help outside; the living room's north wall sits 1.8 m inside the facade's, so the fake window there is deeply recessed.
- Walk still fails: porch step (a ramp wedge made it worse, removed) and stair/attic `no_nav_path` (an added visible ramp slab under the treads changed nothing, removed). Navmesh "closest" point for the stair is outside the stair footprint.
- No hanging-coat prop and no draped-cloth prop; coats are squashed CSG cylinders, sheets are CSG cylinders and spheres with the Fabric034 material.
- Not done: yard neighbour buildings (in the out_yard module).
- 0 downloads.

## Polish pass 2
- Walk still fails (porch stuck at the yard step; stair/attic `no_nav_path`, "closest" point outside the stair footprint). New this pass, no effect: step_height 0.14 (10 risers), facades around stair/attic with door cuts. Unresolved; ~2 runs spent.
- No folded-cloth, cardigan, hat or coat prop; coats stay CSG. Cardigan on the chair is two thin boxes and does not read from the shot angle.
- Window backdrops are flat silhouette quads on the pane (the pane is opaque, so real distant objects can't show); a "window with a view" fixture would do.
- Still no sun shafts or dust motes. 0 downloads.
