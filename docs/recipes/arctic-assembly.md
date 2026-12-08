## Arctic Station v2 (rail v2 assembled; `places/arctic-station-v2/`, 2026-12-07)
- **A second place from one master, without copying**: `places/arctic-station-v2/make_v2.py` rewrites the v1
  master (`places/arctic-station/place.tscn`) into `arctic-station-v2/place.tscn`. It swaps the Crossing to
  `wings/crossing_v2.tscn`, moves FarRoom to z −262, drops the master nodes the v2 wing makes redundant
  (DockAGapPlate, DockALink/DockBLink, the CallB override), re-centres the Snowfield to (60, −100), size 400,
  with v1's rects shifted plus the v2 rail rects and `noise_offset` (0, −90), so the base keeps v1's dunes.
  It also adds the CarPose node (`CROSS_P` parks the car for shots) and V2* shot markers. Inherited scenes
  can't swap an instance or delete nodes, hence a generator. **Re-run it after any edit to the v1 master**;
  it asserts if the v1 nodes it edits have moved.
- **`walk` bakes in tiles past 12M columns** (`harness.gd` `_walk_bake_tiles`). The v2 route is 432 × 380 m
  (16.4M columns). Baked in one go, it didn't crash, but Recast silently lost the library and tower
  (27 no_nav_path). The area is now split into z strips, each baked with `border_size` 1 m on its own
  NavigationRegion3D, and joined by the map's edge connections. v1 (10.8M) still bakes as one region,
  same polygon count as before.

