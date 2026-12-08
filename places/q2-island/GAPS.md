# Gaps (q2-island)
- **Porch step-up blocks `walk` (and the player's capsule may snag too).** out_porch's 12 cm stoop riser
  got the walker `stuck` from yard.E, yard.N and slope.N. Fixed by hand with two invisible tilted
  box colliders (`Ramp1`, `Ramp2`, 13.5 deg) in place.tscn. The module should ship its own ramp.
- **Tower walk needs `metadata/nav_partition = 2` on the place root** (known from mod-out-tower);
  added by hand. Scaffold should copy it from out_tower.
- **No way to place a module's terrain relationship:** with a jetty off the yard the island size/shore
  decide whether the deck is buried or a cliff stands in front of it. ~6 draft renders spent on
  centre/radius/shore. The final jetty still runs over grass; the sea shows only at the sides. Wanted:
  a `beach`/`landing` module or a terrain flag that lowers ground along a module's footprint.
- out_path_slope has a "LOOKOUT" fingerpost with no lookout in this level; no way to retext it
  without copying the module.
- cur_study already has the armillary, so my "one odd brass instrument" touch was only a note.
- Tower beam sprite is visible in fog as a faint cone; nice, but not asked for.
- Time lost: ~25 min on terrain/jetty and walk-stuck diagnosis. Downloads: 0.
- Mistake: line-number sed on place.tscn after its header changed clobbered the root node (restored).

## Polish pass
- Dark vertical bands in the tower interior survived `smooth_faces=false` on the inner wall; likely shadow from the window splay cuts. Needs a look in the module itself.
- Blue Barrel_02 (jetty module, tower module) still reads modern; the model's texture is blue, so a re-skin or wine_barrel_01 swap in those module copies is needed.
- Green cross glow beside the armillary is the module's CoreLight; cannot be changed without copying cur_study.
- Wanted: a terrain flag that sets island centre separately from the Ground node (pads are local, so moving the island means shifting every pad); a rowboat model; a module-level `fog` override.
- Added a local copy of the foggy_island look (thicker fog) in modules/; tower/yard/slope copies live in modules/.
- Renders used this pass: 3 (shots --draft, shots, walk). Downloads: 0.

## Polish pass 2 (REVIEW.md)
- Done: round tower (24 sides, radius adjusted so the door cut still meets the wall — a door cut sized for an octagon missed the wall and broke `walk` once), stone coping; thinner fog (end 62->110 m); 4 far rock stacks; lookout shot re-aimed at the cottage; gravel path in yard/slope copies; wine barrels (jetty copy, tower); study fill + desk lights.
- Skipped: shorter tower (needs re-cutting both floors/stairs), stair-shaft stains and landing, bigger brass instrument and the study door-leaf slab (shared cur_study, would need a module copy), fence recolour, lanterns for street lamps, rowing boat (no model).
- Wanted: round-tower module with a `sides`/`height` parameter; a jetty-with-boat prop.
- Renders this pass: shots x3, walk x2, perf x1 (6 of 10). Downloads: 0.
