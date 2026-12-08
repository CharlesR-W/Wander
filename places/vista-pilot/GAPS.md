# Gaps (kit work-arounds in vista-pilot)

- **Shoreline can't be limited to one cove.** `core/kit/ambient/shoreline.gd` draws surf along the whole coast
  (and costs about 2 ms where the surf fills the view). `cove_surf.gd` is a copy with `centre` / `limit` exports
  that skips coast segments farther than `limit` m from `centre`. It should become an option of the kit script.
- **`walk` navmesh is unreliable on the carved paths.** Since the out_tower / stone_chapel modules (which wrote
  `metadata/nav_partition = 2`) were replaced by `lm_*` props, the baked navmesh sits 0.4 to 0.6 m above or below
  the true ground on the paths, so a leg ends "stuck" 0.1 m short of a nav point (or "no nav path" to a marker).
  Which legs fail changes with nav_cell / partition and with the load of the machine (0.25 watershed: 3 legs;
  0.2 watershed: 1 leg, to Wp22 on the ridge, or 2; 0.15: 4; monotone: 10; layers: the bake did not finish in
  10 min with other agents rendering). Nothing is in the way on the ground (checked in the walk frames). `place.tscn`
  now carries `nav_cell = 0.2` by hand, so `scaffold` refuses until `--force`; re-add it after a forced re-scaffold.
- **Open ground in the low sun reads orange.** Layer A (coast_sand_rocks_02) lit by the orange sun on bare
  ground; tinting it green and darker helped only on the shaded side. A cooler fill or a place-local look would
  be the next step.
- **The stream reads dark and road-like** (white broken streaks on a flat dark ribbon) from 8 m; the water kit has
  no "stony bed" colour for shallow brooks.
