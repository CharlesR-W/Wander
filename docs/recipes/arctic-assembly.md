## Arctic Station assembly: one station with the long rail line (`places/arctic-station/`, 2026-12-10)
- **One master, hand-edited.** `places/arctic-station/place.tscn` instances every wing, with the Crossing
  (`wings/crossing.tscn`, the 170 m line) at z −116 and FarRoom at (0, 0.8824, −262). The Snowfield is centred
  at (60, −100), size 400, so it reaches z −300; its `noise_offset` (0, −90) keeps the dunes of the old centre
  (60, −10), and its rail rects are the rift rim bands from `places/as-crossing-v2/rift.json`. `CarPose`
  (`car_pose.gd`, `CROSS_P=0..1`) parks the car mid-ride for shots.
- **History.** From 2026-12-07 to 2026-12-10 there were two stations: this one with a short 47 m crossing, and
  `arctic-station-v2`, generated from it by `make_v2.py` (inherited scenes can't swap an instance or delete
  nodes, hence a generator). The short line was retired and the long layout written into this file; both
  are in git ref `refs/backup/pre-fold-2026-12-10`.
- **`walk` bakes in tiles past 12M columns** (`harness.gd` `_walk_bake_tiles`). The station's route is 432 × 380 m
  (16.4M columns). Baked in one go, it didn't crash, but Recast silently lost the library and tower
  (27 no_nav_path). The area is now split into z strips, each baked with `border_size` 1 m on its own
  NavigationRegion3D, and joined by the map's edge connections. The short-line station (10.8M) baked as one
  region and always failed one leg, `LibWp309`: the path came down the library's west gallery stair and dropped
  to the floor under it 2 m from the foot (stuck at x 27.9, y 1.4). The same library in the 2-strip bake, and in
  `as-library`, never did: a single-bake Recast artefact, not a geometry fault.

